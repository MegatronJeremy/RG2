#!/usr/bin/env python3
"""Cost and quality of the occlusion of environment specular by traced GI (engine #607). Needs a ray tracing GPU.

The engine has no runtime switch for it (render.gi.spec_skip_ao and spec_ambient_fade are other things), so the
"off" arm runs the same executable with the one shader statement that applies the occlusion commented out. The
engine compiles shaders from source and keys its cache on their text; the file is restored after every run.

A separate study, like ddgi_run.py: the engine is newer than the one the thesis tables are measured on, so the
numbers are quoted with their own card and engine commit and never set beside the tables.

  cost     GPU ms per pass, perf-bench's "+gi" configuration (all ray-traced effects) with the occlusion
           against without, in interleaved pairs after one discarded warm-up run of each arm.
  quality  FLIP, PSNR and SSIM against a fresh path-traced reference at quality-bench's three viewpoints,
           for ssgi, rtgi and all-rt, each with and without the occlusion. rtgi is captured a second time:
           the FLIP between its two captures is the run-to-run spread (flipAgainstFirst).

quality fails if rtgi with and without differ by no more than the spread allows at every viewpoint: the edit
did not reach the frame.

    python specocc_run.py                 every unit not done yet
    python specocc_run.py --units         list the units and which are done (no GPU)
    python specocc_run.py --unit NAME     one unit

The engine must be checked out at the commit named by specocc_engine.txt next to this script, with
Snowstorm-Editor (cost) and Snowstorm-Runtime (quality) built in Debug. Results go to --out (default
teza/gpu-runs/specocc-<engine, 12 digits>): manifest.json, cost.json, quality.json. The engine's baselines are
not written.

Exit: 0 done, 1 failed or refused.
"""
import argparse
import contextlib
import shutil
import sys
from pathlib import Path

import reflection_denoise_ab as refl
from ddgi_run import CAPTURE_FRAMES, COST_CONFIG, EFFECT_OVER_SPREAD, FRAMES, MIN_EFFECT, PAIRS, same_adapter
from motion_run import git_head, pinned_engine, read_json, thesis_commit, write_json

refl.REPO_ROOT = refl.REPO_ROOT.resolve()

THESIS_DIR = Path(__file__).resolve().parents[1]           # master-rad/teza
PIN_FILE = Path(__file__).resolve().with_name("specocc_engine.txt")

UNITS = ("cost", "quality")
SHADER = Path("Engine") / "Shaders" / "DefaultLit.frag.hlsl"
STATEMENT = (b"specular *= saturate(dot(giIrradiance, lumaWeights) / "
             b"max(dot(skyIrradiance, lumaWeights) * max(GIIntensity, 1e-3), 1e-6));")
REMOVED = b"// specocc_run.py: occlusion by traced GI removed"
TECHNIQUES = ("rtgi", "ssgi", "all-rt")     # the first one is repeated for the spread and judged
OFF = "-noocc"


def restore_shader(repo: Path) -> None:
    """Undo an edit left by a killed run, then require the statement the study removes, exactly once."""
    path = repo / SHADER
    text = path.read_bytes()
    if REMOVED in text:
        text = text.replace(REMOVED, STATEMENT)
        path.write_bytes(text)
    if text.count(STATEMENT) != 1:
        raise RuntimeError(f"{path} holds the occlusion statement {text.count(STATEMENT)} times, not once")


@contextlib.contextmanager
def occlusion(repo: Path, on: bool):
    path = repo / SHADER
    original = path.read_bytes()
    if not on:
        path.write_bytes(original.replace(STATEMENT, REMOVED))
    try:
        yield
    finally:
        path.write_bytes(original)


def cost(pb, exe: Path, repo: Path, layer: Path, expected: str = None) -> dict:
    env = dict(pb.CONFIGS)[COST_CONFIG]

    def one(arm: str) -> dict:
        with occlusion(repo, arm == "on"):
            run = pb.run_config(f"specocc-{arm}", env, exe, repo, FRAMES, 900, layer, pb.DEFAULT_SCENE, "")
        if not isinstance(run, dict):
            raise RuntimeError(f"perf run failed (arm {arm}): {pb.LAST_FAILURE or 'no GPU timestamps'}")
        same_adapter(run["device"], expected)
        return run

    arms = ("off", "on")
    for arm in arms:
        one(arm)                # warm-up: the first run of an arm compiles its shaders
    runs = {arm: [] for arm in arms}
    for i in range(PAIRS):
        for arm in (arms if i % 2 == 0 else arms[::-1]):
            runs[arm].append(one(arm))
    devices = {r["device"] for rs in runs.values() for r in rs}
    if len(devices) != 1:
        raise RuntimeError(f"the runs were on different adapters: {sorted(devices)}")
    deltas = [on["totalGpuMs"] - off["totalGpuMs"] for off, on in zip(runs["off"], runs["on"])]
    return {"device": devices.pop(), "config": COST_CONFIG, "scene": pb.DEFAULT_SCENE, "frames": FRAMES,
            "off": pb.aggregate_runs(runs["off"]), "on": pb.aggregate_runs(runs["on"]),
            "totalDeltaMsPerPair": deltas, "totalDeltaMs": pb.median(deltas),
            "runs": runs}


def quality(qb, exe: Path, repo: Path, layer: Path, tmp: Path, expected: str = None) -> dict:
    first = TECHNIQUES[0]
    arms = []
    for t in TECHNIQUES:
        arms += [(t, t, True), (t + OFF, t, False)]
    arms.append((f"{first}-repeat", first, True))

    views, devices, seen = {}, set(), False
    for vp, pose in qb.VIEWPOINTS.items():
        ref, device, _ = qb.capture_reference(vp, pose, qb.REF_FRAMES_DEFAULT, exe, repo, 900, layer,
                                              qb.DEFAULT_SCENE, tmp, fresh=True)
        if ref is None:
            raise RuntimeError(f"reference capture failed at viewpoint {vp}")
        same_adapter(device, expected)
        devices.add(device)
        images, views[vp] = {}, {}
        for name, technique, on in arms:
            print(f"--- {vp} / {name} ---")
            with occlusion(repo, on):
                img, device = qb.run_capture({**qb.TECHNIQUES[technique], **qb.camera_env(pose)},
                                             tmp / f"{vp}_{name}", CAPTURE_FRAMES, exe, repo, 900, layer,
                                             qb.DEFAULT_SCENE, max_frames=CAPTURE_FRAMES)
            if img is None:
                raise RuntimeError(f"capture failed: {name} at viewpoint {vp}")
            devices.add(device)
            images[name] = img
            score = {"flip": qb.flip(ref, img), "psnr": qb.psnr(ref, img), "ssim": qb.ssim(ref, img)}
            if score["flip"] is None:
                raise RuntimeError("FLIP unavailable")
            views[vp][name] = score
            print("  " + " ".join(f"{k}={v:.4f}" for k, v in score.items()))
        spread = qb.flip(images[first], images[f"{first}-repeat"])
        direct = {t: qb.flip(images[t], images[t + OFF]) for t in TECHNIQUES}
        if spread is None or None in direct.values():
            raise RuntimeError("FLIP unavailable")
        views[vp][f"{first}-repeat"]["flipAgainstFirst"] = spread
        for t in TECHNIQUES:
            views[vp][t + OFF]["flipAgainstOn"] = direct[t]
        seen = seen or direct[first] > max(EFFECT_OVER_SPREAD * spread, MIN_EFFECT)
    if not seen:
        raise RuntimeError(f"{first} looks the same with and without the occlusion at every viewpoint")
    if len(devices) != 1:
        raise RuntimeError(f"the captures ran on different adapters: {sorted(devices)}")
    mean = {name: {m: sum(v[name][m] for v in views.values()) / len(views) for m in ("flip", "psnr", "ssim")}
            for name, _, _ in arms}
    return {"device": devices.pop(), "scene": qb.DEFAULT_SCENE, "captureFrames": CAPTURE_FRAMES,
            "refFrames": qb.REF_FRAMES_DEFAULT, "viewpoints": views, "mean": mean}


def measure(pb, qb, repo: Path, out: Path, engine: str, tmp: Path, only: str = None, rg2: str = "unknown") -> int:
    if only is not None and only not in UNITS:
        raise RuntimeError(f"no unit '{only}': see --units")
    exes = {"cost": repo / "build" / "Snowstorm-Editor" / "Debug" / "Snowstorm-Editor.exe",
            "quality": repo / "build" / "Snowstorm-Runtime" / "Debug" / "Snowstorm-Runtime.exe"}
    layer = repo / "vcpkg" / "installed" / "x64-windows" / "bin"
    manifest_file = out / "manifest.json"
    if manifest_file.exists() and read_json(manifest_file)["engine"] != engine:
        raise RuntimeError(f"{out} was measured on another engine commit")
    todo = [u for u in (UNITS if only is None else (only,)) if not (out / f"{u}.json").exists()]
    for unit in todo:
        if not exes[unit].exists():
            raise RuntimeError(f"{exes[unit]} not found (build it first)")
    if todo:
        restore_shader(repo)
    if not manifest_file.exists():
        write_json(manifest_file, {"engine": engine, "rg2": rg2, "build": "Debug",
                                   "shader": SHADER.as_posix(), "removed": STATEMENT.decode()})
    tmp.mkdir(parents=True, exist_ok=True)
    for unit in todo:
        print(f"\n######## {unit} ########")
        other = [out / f"{u}.json" for u in UNITS if u != unit and (out / f"{u}.json").exists()]
        expected = read_json(other[0])["device"] if other else None
        if unit == "cost":
            result = cost(pb, exes[unit], repo, layer, expected)
        else:
            result = quality(qb, exes[unit], repo, layer, tmp, expected)
        write_json(out / f"{unit}.json", result)
    shutil.rmtree(tmp, ignore_errors=True)      # the captures; kept when a unit fails
    left = [u for u in UNITS if not (out / f"{u}.json").exists()]
    print(f"{len(left)} units left" if left else f"DONE: {out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, help="folder of the results (default: gpu-runs/specocc-<engine>)")
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--unit", help="run only this unit")
    which.add_argument("--units", action="store_true", help="list the units and which are done")
    args = ap.parse_args(argv)
    try:
        engine = pinned_engine(PIN_FILE)
        out = (args.out or THESIS_DIR / "gpu-runs" / f"specocc-{engine[:12]}").resolve()
        if args.units:
            for unit in UNITS:
                print(f"{'done   ' if (out / f'{unit}.json').exists() else 'pending'} {unit}")
            return 0
        repo = refl.REPO_ROOT
        head = git_head(repo)
        if head != engine:
            raise RuntimeError(f"the engine is at {head}, {PIN_FILE.name} names {engine}")
        return measure(refl.load_engine_script("perf-bench"), refl.load_engine_script("quality-bench"), repo, out,
                       engine, repo / "Scripts" / ".specocc-tmp", args.unit, thesis_commit())
    except (RuntimeError, ValueError, OSError) as e:
        print(f"FAIL: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
