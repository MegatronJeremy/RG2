#!/usr/bin/env python3
"""Motion re-measure after the capture fault of engine #642. Needs a GPU; run_motion.ps1 drives it.

  1. Alignment gate: raster with render.aa=0, captured in motion at route frame N, against the frozen
     capture at N. Both are scored against the same path-traced reference and must agree within the
     still-image limits; the frozen capture at N+1 must NOT, or the gate could not see the fault.
     A failed gate stops the run.
  2. Two complete runs of quality-motion (every technique) plus reflection_denoise_ab.
  3. Results go to teza/gpu-runs/<date>-motion-<adapter>/; the engine's baselines are not written.

The engine must hold the #645 fix and the camera.path.start_frame CVar. Every capture is checked to have
started the route at exactly that renderer frame; one that started elsewhere (a slow load) is retried by the
engine scripts, and one that does not log its start at all stops the run.

Exit: 0 done, 1 failed, 3 alignment gate failed (gate.json says where).
"""
import argparse
import datetime
import importlib.metadata
import json
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import numpy as np

import reflection_denoise_ab as refl

THESIS_DIR = Path(__file__).resolve().parents[1]           # master-rad/teza
CVVDP_PIN = "git+https://github.com/gfxdisp/ColorVideoVDP.git@v0.5.8"

# Largest repeatability differences of the still-image scores (thesis Table 3.4).
LIMITS = {"flip": 0.0024, "psnr": 0.06, "ssim": 0.0033}
MOVING_PROBES = ("dolly", "strafe", "reversal")

# Renderer frames: loading ends between about 20 and 480 (run t3), and the engine's capture cap is 3000.
DEFAULT_START_FRAME = 600
CAPTURE_CAP, LOAD_MARGIN, SETTLE, LAST_ROUTE_FRAME = 3000, 500, 400, 901

METRICS = ("flip", "psnr", "ssim", "tflip", "motionPenalty", "cvvdpJod")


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
        if cmd[0] == str(exe) and proc.returncode == 0 and line not in proc.stdout:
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


def one_run(qm, exe: Path, repo: Path, layer: Path, tmp: Path, out: Path) -> str:
    """quality-motion over every technique, then the reflection filter pair, all written under out."""
    # quality-motion prints result paths relative to the engine, so it writes into its scratch folder first.
    scratch = tmp / f"results-{out.parent.name}-{out.name}"
    shutil.rmtree(scratch, ignore_errors=True)

    def baseline_path(_repo, device, technique, route="nave"):
        return scratch / qm.qb.device_slug(device) / f"{technique}.json"

    qm.baseline_path = baseline_path
    argv, sys.argv = sys.argv, ["quality-motion.py", "--update-baseline", "--fresh-ref", "--timeout", "900"]
    try:
        code = qm.main()
    finally:
        sys.argv = argv
        if scratch.exists():
            shutil.move(str(scratch), str(out / "quality-motion-baseline"))
    if code != 0:
        raise RuntimeError(f"quality-motion exited {code}")
    records = {p.stem: json.loads(p.read_text()) for p in out.glob("quality-motion-baseline/*/*.json")}
    missing = sorted(set(qm.qb.TECHNIQUES) - set(records))
    if missing:
        raise RuntimeError(f"no result for: {', '.join(missing)}")
    empty = [f"{t}.{m}" for t, r in sorted(records.items()) for m in METRICS if r.get(m) is None]
    if empty:
        raise RuntimeError(f"empty values: {', '.join(empty)}")
    result = refl.measure(qm, exe, layer, tmp)
    (out / "reflection_denoise_results.json").write_text(json.dumps(result, indent=2))
    devices = {r["device"] for r in records.values()} | {result["device"]}
    if len(devices) != 1:
        raise RuntimeError(f"the captures ran on different adapters: {sorted(devices)}")
    return devices.pop()


def ensure_cvvdp() -> str:
    try:
        import pycvvdp  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", CVVDP_PIN], check=True)
        import pycvvdp  # noqa: F401
    return importlib.metadata.version("cvvdp")


def git_head(path: Path) -> str:
    return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True,
                          text=True).stdout.strip()


def try_cvvdp(qm) -> None:
    """One probe on a synthetic pair: the engine script swallows ColorVideoVDP errors and returns None,
    which one_run would notice only after a whole technique set."""
    frames = qm.PROBES[MOVING_PROBES[0]]
    ref = np.zeros((qm.qb.CANON_H, qm.qb.CANON_W, 4), np.uint8)
    ref[:, : qm.qb.CANON_W // 2] = 200
    mean, _ = qm.colorvideovdp({f: ref // 2 for f in frames}, {f: ref for f in frames}, MOVING_PROBES[:1])
    if mean is None:
        raise RuntimeError("ColorVideoVDP does not work here (see the note above); nothing measured")


def measure(qm, exe: Path, repo: Path, layer: Path, start: int, gpu_runs: Path, manifest: dict,
            now: datetime.datetime) -> int:
    try_cvvdp(qm)
    stamp = now.strftime("%Y%m%dT%H%M%S")
    tag = [f"{stamp}-gate"]
    pin(qm, exe, start, tag)
    tmp = repo / "Scripts" / ".quality-motion-tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    report = gate(qm, exe, repo, layer, tmp)
    out = gpu_runs / f"{now:%Y-%m-%d-%H%M}-motion-{qm.qb.device_slug(report['device'])}"
    out.mkdir(parents=True)  # never into an earlier set
    (out / "gate.json").write_text(json.dumps(report, indent=2))
    manifest = {**manifest, "startFrame": start, "device": report["device"], "complete": False}
    save = lambda: (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    save()
    for r in report["frames"]:
        print(f"gate f{r['frame']}: {'ok  ' if r['ok'] else 'FAIL'} diff "
              + " ".join(f"{k}={v:.4f}" for k, v in r["diff"].items())
              + f"  FLIP(frozen,moving)={r['flipFrozenMoving']:.4f}")
    print("gate: FLIP one frame off " + " ".join(f"{k}={v:.4f}" for k, v in report["flipOneFrameOff"].items()))
    if not report["passed"]:
        print(f"ALIGNMENT GATE FAILED, nothing else measured: {out / 'gate.json'}")
        return 3

    for i in (1, 2):
        print(f"\n######## run {i} of 2 ########")
        tag[0] = f"{stamp}-run{i}"
        if one_run(qm, exe, repo, layer, tmp, out / f"run{i}") != report["device"]:
            raise RuntimeError("a run used another adapter than the gate")
    manifest["complete"] = True
    save()
    for f in (repo / "Scripts" / ".quality-ref-cache").glob(f"*{stamp}-*"):
        f.unlink()  # nothing can reuse them
    print(f"DONE: {out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start-frame", type=int, default=DEFAULT_START_FRAME)
    args = ap.parse_args()
    check_start_frame(args.start_frame)
    repo = refl.REPO_ROOT
    exe = repo / "build" / "Snowstorm-Runtime" / "Debug" / "Snowstorm-Runtime.exe"
    layer = repo / "vcpkg" / "installed" / "x64-windows" / "bin"
    if not exe.exists():
        print(f"FAIL: {exe} not found (build Snowstorm-Runtime first)")
        return 1
    manifest = {"engine": git_head(repo), "rg2": git_head(THESIS_DIR), "cvvdp": ensure_cvvdp(),
                "build": "Debug", "resolution": "1920x1080"}
    qm = refl.load_engine_script("quality-motion")
    return measure(qm, exe, repo, layer, args.start_frame, THESIS_DIR / "gpu-runs", manifest,
                   datetime.datetime.now(datetime.timezone.utc))


if __name__ == "__main__":
    sys.exit(main())
