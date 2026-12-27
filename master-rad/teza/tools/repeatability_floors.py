#!/usr/bin/env python3
"""Repeatability floors of tab:metrics (FLIP, PSNR, SSIM): capture the same quality-bench configurations
twice and keep the largest absolute difference. Needs a GPU.

The floor is read over the five techniques that do not run the denoiser's spatial filter, at quality-bench's three
viewpoints (15 captures), the set the thesis states and the one that yields 0.0024 / 0.06 dB / 0.0033
from the baselines before and after engine commit 1fab18e7. Those were two different engine builds;
this compares two captures of one build. Both captures are scored against the same path-traced
reference (quality-bench's cache), so reference noise is not part of the floor.

Writes repeatability_results.json next to this file. The engine's committed baselines are not touched.
"""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

THESIS_DIR = Path(__file__).resolve().parents[1]           # master-rad/teza
REPO_ROOT = THESIS_DIR.parent / "Snowstorm-Engine"          # the engine submodule
OUT = THESIS_DIR / "tools" / "repeatability_results.json"

TECHNIQUES = ("raster", "ssao", "ssr", "rtrefl", "rtshadow")
METRICS = ("flip", "psnr", "ssim")


def load_engine_script(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), REPO_ROOT / "Scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def floors(first: dict, second: dict) -> dict:
    """{metric: {"floor", "at"}} from two {"viewpoint/technique": {flip, psnr, ssim}} captures."""
    if first.keys() != second.keys() or not first:
        raise ValueError("the two captures cover different or no configurations")
    out = {}
    for m in METRICS:
        deltas = {k: abs(second[k][m] - first[k][m]) for k in first}
        worst = max(deltas, key=deltas.get)
        out[m] = {"floor": deltas[worst], "at": worst}
    return out


def capture_matrix(qb, refs: dict, exe: Path, layer_path: Path, tmp: Path):
    """One pass over viewpoints x TECHNIQUES. Returns ({"vp/tech": scores}, device)."""
    scores, devices = {}, set()
    for vp, pose in qb.VIEWPOINTS.items():
        for tech in TECHNIQUES:
            img, dev = qb.run_capture({**qb.TECHNIQUES[tech], **qb.camera_env(pose)}, tmp / f"{vp}_{tech}", 90,
                                      exe, REPO_ROOT, 300, layer_path, qb.DEFAULT_SCENE, max_frames=200)
            if img is None:
                raise RuntimeError(f"capture failed: {vp}/{tech}")
            s = {"flip": qb.flip(refs[vp], img), "psnr": qb.psnr(refs[vp], img), "ssim": qb.ssim(refs[vp], img)}
            if s["flip"] is None:
                raise RuntimeError("FLIP unavailable")
            print(f"  {vp}/{tech}: FLIP={s['flip']:.4f} PSNR={s['psnr']:.2f} SSIM={s['ssim']:.4f}")
            scores[f"{vp}/{tech}"] = s
            devices.add(dev)
    if len(devices) != 1:
        raise RuntimeError(f"captures ran on different adapters: {sorted(devices)}")
    return scores, devices.pop()


def main() -> int:
    qb = load_engine_script("quality-bench")
    exe = REPO_ROOT / "build" / "Snowstorm-Runtime" / "Debug" / "Snowstorm-Runtime.exe"
    layer_path = REPO_ROOT / "vcpkg" / "installed" / "x64-windows" / "bin"
    if not exe.exists():
        print(f"FAIL: {exe} not found (build Snowstorm-Runtime first)")
        return 1
    tmp = Path(tempfile.gettempdir()) / "thesis-repeatability"
    tmp.mkdir(parents=True, exist_ok=True)

    refs = {}
    for vp, pose in qb.VIEWPOINTS.items():
        img, _dev, _cached = qb.capture_reference(vp, pose, qb.REF_FRAMES_DEFAULT, exe, REPO_ROOT, 300,
                                                  layer_path, qb.DEFAULT_SCENE, tmp)
        if img is None:
            print(f"FAIL: no path-traced reference for '{vp}'")
            return 1
        refs[vp] = img

    captures = []
    for run in (1, 2):
        print(f"=== capture {run} of 2 ===")
        captures.append(capture_matrix(qb, refs, exe, layer_path, tmp))
    (first, device), (second, device2) = captures
    if device != device2:
        print(f"FAIL: the two captures ran on different adapters: {device} / {device2}")
        return 1

    result = {"device": device, "floors": floors(first, second), "capture1": first, "capture2": second}
    OUT.write_text(json.dumps(result, indent=2))
    for m, f in result["floors"].items():
        print(f"floor {m}: {f['floor']:.4f} (at {f['at']})")
    print(f"Results JSON: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
