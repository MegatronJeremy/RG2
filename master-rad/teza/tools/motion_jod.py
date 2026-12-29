#!/usr/bin/env python3
"""ColorVideoVDP JOD for a finished motion_run.py set, from its PNGs. No GPU and no engine build needed.

    pip install "git+https://github.com/gfxdisp/ColorVideoVDP.git@v0.5.8"
    python motion_jod.py <set folder>

The score is quality-motion's own colorvideovdp() (same display, probe pairs and frame rate) on the same
8-bit images, so it is filled into the set's result files: cvvdpJod and cvvdpPerProbe. A filled file is
skipped, so an interrupted call can be repeated. Exit: 0 all filled, 1 failed.
"""
import argparse
import importlib.metadata
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import motion_run as mr

CVVDP_VERSION = "0.5.8"


def load(path: Path) -> np.ndarray:
    with Image.open(path) as img:
        return np.asarray(img.convert("RGB"))


def fill(qm, out: Path, version: str) -> int:
    if version != CVVDP_VERSION:
        raise RuntimeError(f"ColorVideoVDP {version} is installed, the thesis uses {CVVDP_VERSION}")
    manifest = mr.read_json(out / "manifest.json")
    if not manifest["complete"]:
        raise RuntimeError("the set is not complete: finish motion_run.py first")
    for i in mr.RUNS:
        run_dir = out / f"run{i}"
        for technique in qm.qb.TECHNIQUES:
            (path,) = run_dir.glob(f"quality-motion-baseline/*/{technique}.json")
            record = mr.read_json(path)
            if record["cvvdpJod"] is not None:
                continue
            index = mr.read_json(run_dir / "png" / f"{technique}.json")
            rows = [row for pair in index["probes"].values() for row in pair]
            imgs = {r["frame"]: load(run_dir / r["test"]) for r in rows}
            refs = {r["frame"]: load(run_dir / r["ref"]) for r in rows}
            mean, per = qm.colorvideovdp(imgs, refs, list(index["probes"]), index["fps"])
            if mean is None:
                raise RuntimeError(f"ColorVideoVDP gave no score for run{i}/{technique}")
            record["cvvdpJod"], record["cvvdpPerProbe"] = mean, per
            mr.write_json(path, record)
            print(f"run{i} {technique:<18} {mean:.4f} JOD")
    manifest["cvvdp"] = version
    mr.write_json(out / "manifest.json", manifest)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path, help="folder of the set")
    args = ap.parse_args()
    try:
        version = importlib.metadata.version("cvvdp")
        return fill(mr.refl.load_engine_script("quality-motion"), args.out.resolve(), version)
    except (RuntimeError, ValueError, OSError, importlib.metadata.PackageNotFoundError) as e:
        print(f"FAIL: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
