#!/usr/bin/env python3
"""Cost and quality of the DDGI probe volume (render.ddgi, off by default). Needs a GPU with ray tracing.

A separate study: the engine that has the volume is newer than the one the thesis tables are measured on,
so these numbers are quoted with their own card and engine commit and never set beside the tables.

  cost     GPU ms per pass, perf-bench's "+gi" configuration (all ray-traced effects) with render.ddgi 0
           against 1, in interleaved pairs after one discarded warm-up run of each arm.
  quality  FLIP, PSNR and SSIM against a fresh path-traced reference at quality-bench's three viewpoints,
           for rtgi and all-rt, each without and with the volume. rtgi is captured a second time: the
           FLIP between its two captures is the run-to-run spread (flipAgainstFirst).

Each unit fails if the switch did not take effect. cost: DDGI passes exactly in the "on" arm. quality: at
every viewpoint the FLIP between rtgi and rtgi+ddgi must exceed both 3x the spread and 1e-4 (two captures of
one configuration are not bit-equal, or by chance are). all-rt has no repeat of its own, so its difference is
recorded and not judged; it uses the same executable and variable as rtgi.

    python ddgi_run.py                 every unit not done yet
    python ddgi_run.py --units         list the units and which are done (no GPU)
    python ddgi_run.py --unit NAME     one unit

The engine must be checked out at the commit named by ddgi_engine.txt next to this script, with
Snowstorm-Editor (cost) and Snowstorm-Runtime (quality) built in Debug. Results go to --out (default
teza/gpu-runs/ddgi-<engine, 12 digits>): manifest.json, cost.json, quality.json. The engine's baselines are
not written.

Exit: 0 done, 1 failed or refused.
"""
import argparse
import shutil
import sys
from pathlib import Path

import reflection_denoise_ab as refl
from motion_run import git_head, pinned_engine, read_json, thesis_commit, write_json

refl.REPO_ROOT = refl.REPO_ROOT.resolve()

THESIS_DIR = Path(__file__).resolve().parents[1]           # master-rad/teza
PIN_FILE = Path(__file__).resolve().with_name("ddgi_engine.txt")

UNITS = ("cost", "quality")
DDGI = {"SS_RENDER_DDGI": "1"}
COST_CONFIG = "+gi"
PAIRS = 5
FRAMES = 300                    # perf-bench's default
CAPTURE_FRAMES = 200            # quality-bench's --tech-maxframes default
TECHNIQUES = ("rtgi", "all-rt")
EFFECT_OVER_SPREAD = 3          # rtgi+ddgi must differ from rtgi by more than this many spreads
MIN_EFFECT = 1e-4               # FLIP; for a pair of repeats that happens to be (almost) bit-equal


def ddgi_passes(run: dict) -> list:
    return sorted(p for p in run["passes"] if p.startswith("DDGI"))


def same_adapter(device: str, expected: str) -> None:
    if expected is not None and device != expected:
        raise RuntimeError(f"this unit runs on '{device}', the other one ran on '{expected}'")


def cost(pb, exe: Path, repo: Path, layer: Path, expected: str = None) -> dict:
    base = dict(pb.CONFIGS)[COST_CONFIG]
    arms = {"off": base, "on": {**base, **DDGI}}

    def one(arm: str) -> dict:
        run = pb.run_config(f"ddgi-{arm}", arms[arm], exe, repo, FRAMES, 900, layer, pb.DEFAULT_SCENE, "")
        if not isinstance(run, dict):
            raise RuntimeError(f"perf run failed (arm {arm}): {pb.LAST_FAILURE or 'no GPU timestamps'}")
        if bool(ddgi_passes(run)) != (arm == "on"):
            raise RuntimeError(f"arm {arm} has DDGI passes {ddgi_passes(run)}: render.ddgi did not take effect")
        same_adapter(run["device"], expected)
        return run

    for arm in arms:
        one(arm)                # warm-up: the first run of an arm compiles its shaders
    runs = {arm: [] for arm in arms}
    for i in range(PAIRS):
        for arm in (("off", "on") if i % 2 == 0 else ("on", "off")):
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
    arms = []
    for t in TECHNIQUES:
        arms += [(t, qb.TECHNIQUES[t]), (f"{t}+ddgi", {**qb.TECHNIQUES[t], **DDGI})]
    arms.append((f"{TECHNIQUES[0]}-repeat", qb.TECHNIQUES[TECHNIQUES[0]]))

    views, devices = {}, set()
    for vp, pose in qb.VIEWPOINTS.items():
        ref, device, _ = qb.capture_reference(vp, pose, qb.REF_FRAMES_DEFAULT, exe, repo, 900, layer,
                                              qb.DEFAULT_SCENE, tmp, fresh=True)
        if ref is None:
            raise RuntimeError(f"reference capture failed at viewpoint {vp}")
        same_adapter(device, expected)
        devices.add(device)
        images, views[vp] = {}, {}
        for name, env in arms:
            print(f"--- {vp} / {name} ---")
            img, device = qb.run_capture({**env, **qb.camera_env(pose)}, tmp / f"{vp}_{name}", CAPTURE_FRAMES,
                                         exe, repo, 900, layer, qb.DEFAULT_SCENE, max_frames=CAPTURE_FRAMES)
            if img is None:
                raise RuntimeError(f"capture failed: {name} at viewpoint {vp}")
            devices.add(device)
            images[name] = img
            score = {"flip": qb.flip(ref, img), "psnr": qb.psnr(ref, img), "ssim": qb.ssim(ref, img)}
            if score["flip"] is None:
                raise RuntimeError("FLIP unavailable")
            views[vp][name] = score
            print("  " + " ".join(f"{k}={v:.4f}" for k, v in score.items()))
        first = TECHNIQUES[0]
        spread = qb.flip(images[first], images[f"{first}-repeat"])
        direct = {t: qb.flip(images[t], images[f"{t}+ddgi"]) for t in TECHNIQUES}
        if spread is None or None in direct.values():
            raise RuntimeError("FLIP unavailable")
        views[vp][f"{first}-repeat"]["flipAgainstFirst"] = spread
        for t in TECHNIQUES:
            views[vp][f"{t}+ddgi"]["flipAgainstOff"] = direct[t]
        need = max(EFFECT_OVER_SPREAD * spread, MIN_EFFECT)
        if direct[first] <= need:
            raise RuntimeError(f"{first} at {vp}: FLIP {direct[first]:.2g} with against without render.ddgi, "
                               f"needs more than {need:.2g} (spread {spread:.2g}): no effect seen")
    if len(devices) != 1:
        raise RuntimeError(f"the captures ran on different adapters: {sorted(devices)}")
    mean = {name: {m: sum(v[name][m] for v in views.values()) / len(views) for m in ("flip", "psnr", "ssim")}
            for name, _ in arms}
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
    if not manifest_file.exists():
        write_json(manifest_file, {"engine": engine, "rg2": rg2, "build": "Debug"})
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
    ap.add_argument("--out", type=Path, help="folder of the results (default: gpu-runs/ddgi-<engine>)")
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--unit", help="run only this unit")
    which.add_argument("--units", action="store_true", help="list the units and which are done")
    args = ap.parse_args(argv)
    try:
        engine = pinned_engine(PIN_FILE)
        out = (args.out or THESIS_DIR / "gpu-runs" / f"ddgi-{engine[:12]}").resolve()
        if args.units:
            for unit in UNITS:
                print(f"{'done   ' if (out / f'{unit}.json').exists() else 'pending'} {unit}")
            return 0
        repo = refl.REPO_ROOT
        head = git_head(repo)
        if head != engine:
            raise RuntimeError(f"the engine is at {head}, {PIN_FILE.name} names {engine}")
        return measure(refl.load_engine_script("perf-bench"), refl.load_engine_script("quality-bench"), repo, out,
                       engine, repo / "Scripts" / ".ddgi-tmp", args.unit, thesis_commit())
    except (RuntimeError, ValueError) as e:
        print(f"FAIL: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
