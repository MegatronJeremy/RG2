#!/usr/bin/env python3
"""Motion re-measure after the capture fault of engine #642. Needs a GPU.

SkyNet's thesis runner imports pin, gate and the start frame from here and splits the units itself.

  1. Alignment gate: raster with render.aa=0, captured in motion at route frame N, against the frozen
     capture at N. Both are scored against the same path-traced reference and must agree within the
     still-image limits; the frozen capture at N+1 must NOT, or the gate could not see the fault.
     A failed gate stops the set for good.
  2. Two complete runs of quality-motion (every technique) plus reflection_denoise_ab.

The work is cut into units (`gate`, `run1/<technique>`, `run1/reflections`, `run2/...`). A finished unit is
skipped and every unit writes its own results, so the same command continues an interrupted set:

    python motion_run.py                  every unit not done yet
    python motion_run.py --units          list the units and which are done (no GPU)
    python motion_run.py --unit NAME      one unit; the gate must have passed first

The set is --out (default teza/gpu-runs/motion-<engine, 12 digits>). Its manifest.json keeps the engine
commit and the tag of the reference and control cache; another engine or start frame is refused.

The engine must be checked out at the commit named by motion_engine.txt next to this script (one full
commit id; without the file there is no run), built, with its shaders warmed up. It must hold the #645 fix and the camera.path.start_frame CVar. Every capture is checked
to have started the route at exactly that renderer frame; one that started elsewhere (a slow load) is retried
by the engine scripts, and one that does not log its start at all stops the run.

Nothing is installed or pushed and ColorVideoVDP is not needed: each unit keeps the 8-bit images it scores
as PNG, and motion_jod.py computes the JOD column from them afterwards. The engine's baselines are not written.

Exit: 0 done, 1 failed or refused, 3 alignment gate failed (gate.json says where).
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
from PIL import Image

import reflection_denoise_ab as refl

# The engine folder may be a link on the measuring machine, and quality-motion works with resolved paths.
# Set here, not in reflection_denoise_ab, so that the tool behind the published numbers stays as it was.
refl.REPO_ROOT = refl.REPO_ROOT.resolve()

THESIS_DIR = Path(__file__).resolve().parents[1]           # master-rad/teza
PIN_FILE = Path(__file__).resolve().with_name("motion_engine.txt")
RUNS = (1, 2)

# Largest repeatability differences of the still-image scores (thesis Table 3.4).
LIMITS = {"flip": 0.0024, "psnr": 0.06, "ssim": 0.0033}
MOVING_PROBES = ("dolly", "strafe", "reversal")

# Renderer frames: loading ends between about 20 and 480 (run t3), and the engine's capture cap is 3000.
DEFAULT_START_FRAME = 600
CAPTURE_CAP, LOAD_MARGIN, SETTLE, LAST_ROUTE_FRAME = 3000, 500, 400, 901

METRICS = ("flip", "psnr", "ssim", "tflip", "motionPenalty")     # cvvdpJod: motion_jod.py


class Unpinned(RuntimeError):
    pass


def check_start_frame(start: int) -> None:
    worst = start + LAST_ROUTE_FRAME + SETTLE + LOAD_MARGIN
    if start <= LOAD_MARGIN or worst >= CAPTURE_CAP:
        raise ValueError(f"start frame {start}: must be above the load time ({LOAD_MARGIN}) and below "
                         f"{CAPTURE_CAP - LAST_ROUTE_FRAME - SETTLE - LOAD_MARGIN}")


def pin(qm, exe: Path, start: int, tag: list) -> None:
    """Make quality-motion's own captures correct with a pinned route start.

    The engine counts capture windows in renderer frames from the end of loading, so both kinds of frozen
    capture must also wait out the start frame, or they fire before the route reaches the frozen frame.
    The cache keys do not know the start frame, so each run gets its own tag and reuses nothing.
    """
    os.environ["SS_CAMERA_PATH_START_FRAME"] = str(start)
    logged = "Camera path: started at renderer frame "
    line = f"{logged}{start}."

    def run(cmd, *a, **k):
        proc = subprocess.run(cmd, *a, **k)
        if Path(cmd[0]).resolve() == exe.resolve() and proc.returncode == 0 and line not in proc.stdout:
            if logged not in proc.stdout:
                raise Unpinned(f"the Runtime did not log '{line}': the engine lacks camera.path.start_frame")
            # A slow load: fail this capture only, so that the engine script's retry loop repeats it.
            got = proc.stdout.split(logged, 1)[1].splitlines()[0]
            print(f"  route started at renderer frame {got} instead of {start}.")
            proc.returncode = 1
        return proc

    shim = types.SimpleNamespace(run=run, TimeoutExpired=subprocess.TimeoutExpired)
    qm.subprocess = qm.qb.subprocess = shim

    capture = qm.qb.run_capture

    def run_capture(env, out_base, frames, *a, max_frames=0, **k):
        if max_frames > 0:                      # frozen static control
            max_frames += start
        elif "SS_SIM_FREEZE_FRAME" in env:      # path-traced reference
            frames = start + int(env["SS_SIM_FREEZE_FRAME"]) + SETTLE
        return capture(env, out_base, frames, *a, max_frames=max_frames, **k)

    qm.qb.run_capture = run_capture

    for name in ("_control_key", "_motion_reference_key"):
        def keyed(*a, _key=getattr(qm, name), **k):
            return f"{_key(*a, **k)}-{tag[0]}"
        setattr(qm, name, keyed)


def scores(qm, ref, img) -> dict:
    s = {"flip": qm.qb.flip(ref, img), "psnr": qm.qb.psnr(ref, img), "ssim": qm.qb.ssim(ref, img)}
    if s["flip"] is None:
        raise RuntimeError("FLIP unavailable")
    return s


def gate(qm, exe: Path, repo: Path, layer: Path, tmp: Path) -> dict:
    env = {**qm.qb.TECHNIQUES["raster"], "SS_RENDER_AA": "0"}
    frames = qm.probe_frames(MOVING_PROBES)
    moving, poses, device = qm.run_motion_capture(env, tmp / "gate_motion", exe, repo, 900, layer,
                                                  qm.MOTION_SCENE, frames, 4000)
    if not moving:
        raise RuntimeError("gate: motion capture failed")
    frozen, rows = {}, []
    for f in frames:
        frozen[f], _ = qm.qb.run_capture({**env, **qm.MOTION_ENV, "SS_SIM_FREEZE_FRAME": str(f)},
                                         tmp / f"gate_frozen_f{f}", 30, exe, repo, 900, layer,
                                         qm.MOTION_SCENE, max_frames=f + SETTLE)
        ref, _, _ = qm.capture_motion_reference(f, qm.qb.REF_FRAMES_DEFAULT, exe, repo, 900, layer,
                                                qm.MOTION_SCENE, tmp)
        if frozen[f] is None or ref is None:
            raise RuntimeError(f"gate: frozen or reference capture failed at route frame {f}")
        m, s = scores(qm, ref, moving[f]), scores(qm, ref, frozen[f])
        diff = {k: abs(m[k] - s[k]) for k in LIMITS}
        direct = qm.qb.flip(frozen[f], moving[f])
        # direct FLIP too: two different pictures can score alike against the reference
        ok = direct <= LIMITS["flip"] and all(diff[k] <= LIMITS[k] for k in LIMITS)
        rows.append({"frame": f, "moving": m, "frozen": s, "diff": diff, "flipFrozenMoving": direct, "ok": ok})
    # Each probe is a pair (N, N+1): the still at N+1 is what the fault produced under the label N.
    blind = {}
    for name in MOVING_PROBES:
        f0, f1 = qm.PROBES[name]
        blind[name] = qm.qb.flip(frozen[f1], moving[f0])
    sees = all(v > LIMITS["flip"] for v in blind.values())
    return {"passed": sees and all(r["ok"] for r in rows), "device": device, "limits": LIMITS,
            "frames": rows, "flipOneFrameOff": blind, "detectsOneFrameOff": sees}


def write_json(path: Path, data) -> None:
    """Whole or not at all: a unit killed half way must not leave a file that reads as a result."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2))
    os.replace(tmp, path)


def read_json(path: Path):
    return json.loads(path.read_text())


def unit_names(qm) -> list:
    return ["gate"] + [f"run{i}/{t}" for i in RUNS for t in (*qm.qb.TECHNIQUES, "reflections")]


def marker(out: Path, unit: str) -> Path:
    return out / "done" / f"{unit}.json"


def is_done(out: Path, unit: str) -> bool:
    return (out / "gate.json" if unit == "gate" else marker(out, unit)).exists()


def keep_images(qm, target: list) -> None:
    """Replace quality-motion's ColorVideoVDP step: store exactly the images it would have scored."""
    def png(path: Path, img) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(img[..., :3].astype(np.uint8)).save(path)

    def keep(imgs, refs, probe_names, fps: float = 60.0):
        run_dir, technique = target[0]
        probes = {}
        for name in probe_names:
            probes[name] = []
            for f in qm.PROBES[name]:
                test = f"png/{technique}/f{f:06d}.png"
                # by content: techniques share a reference, unless a resumed run had to capture it again
                digest = hashlib.sha256(refs[f][..., :3].astype(np.uint8).tobytes()).hexdigest()[:16]
                ref = f"png/reference/f{f:06d}-{digest}.png"
                png(run_dir / test, imgs[f])
                png(run_dir / ref, refs[f])
                probes[name].append({"frame": f, "test": test, "ref": ref})
        write_json(run_dir / "png" / f"{technique}.json", {"fps": fps, "probes": probes})
        return None, {}

    qm.colorvideovdp = keep


def watch_poses(qm, seen: list) -> None:
    capture = qm.run_motion_capture

    def run_motion_capture(*a, **k):
        imgs, poses, device = capture(*a, **k)
        if poses:
            seen.append(poses)
        return imgs, poses, device

    qm.run_motion_capture = run_motion_capture


def check_poses(qm, out: Path, seen: list) -> None:
    """quality-motion compares route poses only within one process: compare them across units too."""
    frames = qm.probe_frames(list(qm.PROBES))
    path = out / "poses.json"
    for poses in seen:
        poses = {str(f): poses[f] for f in frames}
        if not path.exists():
            write_json(path, poses)
        elif not refl.same_poses(poses, read_json(path), [str(f) for f in frames]):
            raise RuntimeError("the route was flown at other poses than in the first unit")


def technique_unit(qm, repo: Path, tmp: Path, run_dir: Path, technique: str) -> str:
    """quality-motion for one technique; its result goes under run_dir."""
    # quality-motion prints result paths relative to the engine, so it writes into its scratch folder first.
    scratch = tmp / f"results-{run_dir.parent.name}-{run_dir.name}-{technique}"
    shutil.rmtree(scratch, ignore_errors=True)

    def baseline_path(_repo, device, name, route="nave"):
        return scratch / qm.qb.device_slug(device) / f"{name}.json"

    qm.baseline_path = baseline_path
    # No --fresh-ref: the cache keys carry the run's tag, so only this run's references are found.
    argv, sys.argv = sys.argv, ["quality-motion.py", "--update-baseline", "--timeout", "900",
                                "--only", technique]
    try:
        code = qm.main()
    finally:
        sys.argv = argv
    if code != 0:
        raise RuntimeError(f"quality-motion exited {code}")
    found = list(scratch.glob(f"*/{technique}.json"))
    if not found:
        raise RuntimeError(f"no result for: {technique}")
    record = read_json(found[0])
    empty = [f"{technique}.{m}" for m in METRICS if record.get(m) is None]
    if empty:
        raise RuntimeError(f"empty values: {', '.join(empty)}")
    write_json(run_dir / "quality-motion-baseline" / found[0].parent.name / found[0].name, record)
    return record["device"]


def git_head(path: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True,
                              text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as e:
        why = (getattr(e, "stderr", None) or str(e)).strip()
        raise RuntimeError(f"cannot read the git commit of {path}: {why}") from e


def thesis_commit() -> str:
    """Recorded only, so an exported copy without git must not stop the run."""
    try:
        return git_head(THESIS_DIR)
    except RuntimeError:
        return "unknown"


def open_set(out: Path, engine: str, rg2: str, start: int, now: datetime.datetime) -> dict:
    path = out / "manifest.json"
    if not path.exists():
        write_json(path, {"engine": engine, "rg2": rg2, "startFrame": start, "build": "Debug",
                          "resolution": "1920x1080", "tag": f"{now:%Y%m%dT%H%M%S}", "complete": False})
    manifest = read_json(path)
    if manifest["engine"] != engine:
        raise RuntimeError(f"{out} was measured on engine {manifest['engine']}, this one is {engine}")
    if manifest["startFrame"] != start:
        raise RuntimeError(f"{out} was measured with start frame {manifest['startFrame']}, not {start}")
    return manifest


def drop_cache(repo: Path, tag: str) -> None:
    for f in (repo / "Scripts" / ".quality-ref-cache").glob(f"*{tag}*"):
        f.unlink()


def measure(qm, exe: Path, repo: Path, layer: Path, start: int, out: Path, engine: str,
            now: datetime.datetime, only: str = None, rg2: str = "unknown") -> int:
    repo, exe = repo.resolve(), exe.resolve()
    units = unit_names(qm)
    if only is not None and only not in units:
        raise RuntimeError(f"no unit '{only}': see --units")
    manifest = open_set(out, engine, rg2, start, now)
    gate_file = out / "gate.json"
    if gate_file.exists() and not read_json(gate_file)["passed"]:
        print(f"ALIGNMENT GATE FAILED earlier, nothing is measured in this set: {gate_file}")
        return 3
    if only not in (None, "gate") and not gate_file.exists():
        raise RuntimeError("run the gate first")

    tag, target, seen = [""], [None], []
    pin(qm, exe, start, tag)
    keep_images(qm, target)
    watch_poses(qm, seen)
    tmp = repo / "Scripts" / ".quality-motion-tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    for unit in units if only is None else [only]:
        if is_done(out, unit):
            print(f"{unit}: already done")
            continue
        run_name, _, technique = unit.partition("/")
        tag[0] = f"{manifest['tag']}-{run_name}"
        started = out / "started" / unit
        if started.exists():
            drop_cache(repo, tag[0])    # the interrupted attempt may have left a half written capture
        started.parent.mkdir(parents=True, exist_ok=True)
        started.touch()
        print(f"\n######## {unit} ########")

        if unit == "gate":
            report = gate(qm, exe, repo, layer, tmp)
            manifest["device"] = report["device"]
            write_json(out / "manifest.json", manifest)
            write_json(gate_file, report)
            for r in report["frames"]:
                print(f"gate f{r['frame']}: {'ok  ' if r['ok'] else 'FAIL'} diff "
                      + " ".join(f"{k}={v:.4f}" for k, v in r["diff"].items())
                      + f"  FLIP(frozen,moving)={r['flipFrozenMoving']:.4f}")
            print("gate: FLIP one frame off "
                  + " ".join(f"{k}={v:.4f}" for k, v in report["flipOneFrameOff"].items()))
            if not report["passed"]:
                print(f"ALIGNMENT GATE FAILED, nothing else measured: {gate_file}")
                return 3
            continue

        seen.clear()
        run_dir = out / run_name
        if technique == "reflections":
            result = refl.measure(qm, exe, layer, tmp)
            device = result["device"]
            write_json(run_dir / "reflection_denoise_results.json", result)
        else:
            target[0] = (run_dir, technique)
            device = technique_unit(qm, repo, tmp, run_dir, technique)
        if device != manifest["device"]:
            raise RuntimeError(f"{unit} ran on '{device}', the gate on '{manifest['device']}'")
        check_poses(qm, out, seen)
        write_json(marker(out, unit), {"rg2": rg2, "device": device})

    left = [u for u in units if not is_done(out, u)]
    if left:
        print(f"{len(left)} units left, next: {left[0]}")
        return 0
    manifest["complete"] = True
    write_json(out / "manifest.json", manifest)
    drop_cache(repo, manifest["tag"])      # nothing can reuse them
    print(f"DONE: {out}")
    return 0


def pinned_engine(pin_file: Path) -> str:
    if not pin_file.exists():
        raise RuntimeError(f"no {pin_file.name}: no engine commit is named for this run, so there is no run")
    commit = pin_file.read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise RuntimeError(f"{pin_file.name} must hold one full 40-digit commit id and nothing else")
    return commit


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start-frame", type=int, default=DEFAULT_START_FRAME)
    ap.add_argument("--out", type=Path, help="folder of the set (default: gpu-runs/motion-<engine>)")
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--unit", help="run only this unit")
    which.add_argument("--units", action="store_true", help="list the units and which are done")
    args = ap.parse_args(argv)
    try:
        check_start_frame(args.start_frame)
        engine = pinned_engine(PIN_FILE)
        out = (args.out or THESIS_DIR / "gpu-runs" / f"motion-{engine[:12]}").resolve()
        repo = refl.REPO_ROOT
        qm = refl.load_engine_script("quality-motion")
        if args.units:
            for unit in unit_names(qm):
                print(f"{'done   ' if is_done(out, unit) else 'pending'} {unit}")
            return 0
        head = git_head(repo)
        if head != engine:
            raise RuntimeError(f"the engine is at {head}, {PIN_FILE.name} names {engine}")
        exe = repo / "build" / "Snowstorm-Runtime" / "Debug" / "Snowstorm-Runtime.exe"
        if not exe.exists():
            raise RuntimeError(f"{exe} not found (build Snowstorm-Runtime first)")
        return measure(qm, exe, repo, repo / "vcpkg" / "installed" / "x64-windows" / "bin", args.start_frame,
                       out, engine, datetime.datetime.now(datetime.timezone.utc), args.unit,
                       thesis_commit())
    except (RuntimeError, ValueError) as e:
        print(f"FAIL: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
