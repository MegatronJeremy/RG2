#!/usr/bin/env python3
"""The reflection a-trous pair of ch.4 ("The same filter is harmful on reflections"): FLIP, PSNR and SSIM
with render.reflections.denoise.iterations at 0 against 3. Needs a GPU.

The protocol is the one the engine records for these numbers (its AGENTS.md): quality-motion's all-rt
technique on Sponza-Motion.world, averaged over the route probes against per-frame path-traced
references. Capture, references and metrics are quality-motion's own functions.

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


def load_engine_script(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), REPO_ROOT / "Scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def arm_env(qm, iterations: int) -> dict:
    return {**qm.qb.TECHNIQUES["all-rt"], "SS_RENDER_REFLECTIONS_DENOISE_ITERATIONS": str(iterations)}


def measure(qm, exe: Path, layer_path: Path, tmp: Path) -> dict:
    names = list(qm.PROBES)
    frames = qm.probe_frames(names)
    refs, arms, first_poses, devices = {}, {}, None, set()
    for n in ITERATIONS:
        print(f"=== all-rt, reflection a-trous iterations {n} ===")
        imgs, poses, device = qm.run_motion_capture(arm_env(qm, n), tmp / f"reflab_{n}", exe, REPO_ROOT, 600,
                                                    layer_path, qm.MOTION_SCENE, frames, 4000)
        if not imgs:
            raise RuntimeError(f"route capture failed at iterations {n} ({device or 'no device'})")
        if first_poses is None:
            first_poses = poses
        elif poses != first_poses:
            raise RuntimeError("the two arms were captured at different route poses")
        devices.add(device)
        for f in frames:
            if f not in refs:
                img, _dev, _cached = qm.capture_motion_reference(f, qm.qb.REF_FRAMES_DEFAULT, exe, REPO_ROOT, 600,
                                                                 layer_path, qm.MOTION_SCENE, tmp)
                if img is None:
                    raise RuntimeError(f"reference capture failed for route frame {f}")
                refs[f] = img
        r = qm.evaluate(imgs, refs, names)
        if r["flip"] is None:
            raise RuntimeError("FLIP unavailable")
        arms[str(n)] = {k: r[k] for k in ("flip", "psnr", "ssim", "tflip", "perFrame")}
        print(f"  FLIP={r['flip']:.4f} PSNR={r['psnr']:.2f} SSIM={r['ssim']:.4f}")
    if len(devices) != 1:
        raise RuntimeError(f"the two arms ran on different adapters: {sorted(devices)}")
    return {"device": devices.pop(), "technique": "all-rt", "scene": qm.MOTION_SCENE, "probes": names,
            "iterations": arms}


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
