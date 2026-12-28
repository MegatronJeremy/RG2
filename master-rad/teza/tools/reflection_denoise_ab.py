#!/usr/bin/env python3
"""The reflection a-trous pair of ch.4 ("The same filter is harmful on reflections"): FLIP, PSNR and SSIM
with render.reflections.denoise.iterations at 0 against 3. Needs a GPU.

The protocol is the one the engine records for these numbers (its AGENTS.md): quality-motion's all-rt
technique on Sponza-Motion.world, averaged over the route probes against per-frame path-traced
references. Capture, references and metrics are quality-motion's own functions.

The first arm is captured a second time ("repeatOfFirstArm"). Motion captures have no measured
repeatability, so without it a difference from quality-motion's all-rt (the same configuration, RG2 #126)
cannot be told apart from run-to-run spread.

Writes reflection_denoise_results.json next to this file. The engine's committed baselines are not touched.
"""
import importlib.util
import json
import sys
from pathlib import Path

THESIS_DIR = Path(__file__).resolve().parents[1]           # master-rad/teza
REPO_ROOT = THESIS_DIR.parent / "Snowstorm-Engine"          # the engine submodule
OUT = THESIS_DIR / "tools" / "reflection_denoise_results.json"

ITERATIONS = (0, 3)
POSE_TOLERANCE = 1e-4  # per pos/rot component, quality-motion's own same-route check


def load_engine_script(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), REPO_ROOT / "Scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def arm_env(qm, iterations: int) -> dict:
    return {**qm.qb.TECHNIQUES["all-rt"], "SS_RENDER_REFLECTIONS_DENOISE_ITERATIONS": str(iterations)}


def same_poses(a: dict, b: dict, frames) -> bool:
    return all(abs(x - y) <= POSE_TOLERANCE
               for f in frames for x, y in zip(a[f]["pos"] + a[f]["rot"], b[f]["pos"] + b[f]["rot"]))


def measure(qm, exe: Path, layer_path: Path, tmp: Path) -> dict:
    names = list(qm.PROBES)
    frames = qm.probe_frames(names)
    refs, arms, first_poses, devices = {}, [], None, set()
    runs = (*ITERATIONS, ITERATIONS[0])  # last: the first arm again
    for i, n in enumerate(runs):
        print(f"=== all-rt, reflection a-trous iterations {n}{' (repeat)' if i == len(ITERATIONS) else ''} ===")
        imgs, poses, device = qm.run_motion_capture(arm_env(qm, n), tmp / f"reflab_{i}", exe, REPO_ROOT, 600,
                                                    layer_path, qm.MOTION_SCENE, frames, 4000)
        if not imgs:
            raise RuntimeError(f"route capture failed at iterations {n} ({device or 'no device'})")
        if first_poses is None:
            first_poses = poses
        elif not same_poses(poses, first_poses, frames):
            raise RuntimeError("the captures are at different route poses")
        devices.add(device)
        for f in frames:
            if f not in refs:
                img, _dev, _cached = qm.capture_motion_reference(f, qm.qb.REF_FRAMES_DEFAULT, exe, REPO_ROOT, 600,
                                                                 layer_path, qm.MOTION_SCENE, tmp)
                if img is None:
                    raise RuntimeError(f"reference capture failed for route frame {f}")
                refs[f] = img
        r = qm.evaluate(imgs, refs, names)
        # evaluate() averages whatever has a value and flip stays None after its first failure
        if any(p["flip"] is None for p in r["perFrame"]) or any(p["tflip"] is None for p in r["perPair"]):
            raise RuntimeError("FLIP unavailable")
        # HDR-FLIP needs HDR captures, which this A/B does not load: evaluate() reports it as None, so drop it.
        rows = [{k: v for k, v in p.items() if k != "flipHdr"} for p in r["perFrame"]]
        arms.append({**{k: r[k] for k in ("flip", "psnr", "ssim", "tflip")}, "perFrame": rows})
        print(f"  FLIP={r['flip']:.4f} PSNR={r['psnr']:.2f} SSIM={r['ssim']:.4f}")
    if len(devices) != 1:
        raise RuntimeError(f"the captures ran on different adapters: {sorted(devices)}")
    return {"device": devices.pop(), "technique": "all-rt", "scene": qm.MOTION_SCENE, "probes": names,
            "iterations": {str(n): arm for n, arm in zip(ITERATIONS, arms)}, "repeatOfFirstArm": arms[-1]}


def main() -> int:
    qm = load_engine_script("quality-motion")
    exe = REPO_ROOT / "build" / "Snowstorm-Runtime" / "Debug" / "Snowstorm-Runtime.exe"
    layer_path = REPO_ROOT / "vcpkg" / "installed" / "x64-windows" / "bin"
    if not exe.exists():
        print(f"FAIL: {exe} not found (build Snowstorm-Runtime first)")
        return 1
    tmp = REPO_ROOT / "Scripts" / ".quality-motion-tmp"  # quality-motion's own scratch folder
    tmp.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(measure(qm, exe, layer_path, tmp), indent=2))
    print(f"Results JSON: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
