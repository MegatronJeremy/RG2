#!/usr/bin/env python3
"""Runs thesis_shots.main() without a GPU: a fake capture writes synthetic frames, and every figure must
come out non-empty at its expected size, and every image-difference number must be computed. Needs the engine submodule, numpy and Pillow. Writes to a temporary
directory, plus the short-lived scene copy thesis_shots.py makes in the engine tree."""
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
import thesis_shots as ts

qb = ts._qb
W, H = qb.CAPTURE_RESOLUTION
FRAME = np.random.default_rng(0).integers(0, 256, (H, W, 4), dtype=np.uint8)
METRIC = np.zeros((qb.CANON_H, qb.CANON_W, 4))


def fake_capture(env, out_base, *args, **kwargs):
    np.save(out_base.with_name(out_base.name + "_ldr.npy"), FRAME)
    return METRIC, "fake"


def fake_motion(env, out_base, exe, root, timeout, layers, scene, frames, maxframes):
    return {f: METRIC for f in frames}, {}, "fake"


def main() -> int:
    ts.run_capture, ts._qm.run_motion_capture = fake_capture, fake_motion
    with tempfile.TemporaryDirectory() as tmp:
        ts.THESIS_DIR, ts.FIG_DIR, ts.EXE = Path(tmp), Path(tmp), Path(tmp)
        (Path(tmp) / "tools" / ".capture-cache").mkdir(parents=True)
        with contextlib.redirect_stdout(io.StringIO()) as log:
            code = ts.main()
        problems = [] if code == 0 else [f"main() returned {code}:\n{log.getvalue()}"]
        names = [s[0] for s in ts.SHOTS] + [s[0] for s in ts.ROUTE_SHOTS]
        for name in names:
            png = Path(tmp) / f"{name}.png"
            if not png.exists():
                problems.append(f"{name}: not written")
                continue
            with Image.open(png) as im:
                size = im.size
            if name in ts.POST and name in ts.NATIVE:
                ok = 0 < size[0] < W and 0 < size[1] < H
            else:
                ok = size == ((W, H) if name in ts.NATIVE else (qb.CANON_W, qb.CANON_H))
            if not ok:
                problems.append(f"{name}: unexpected size {size}")
        results = Path(tmp) / "tools" / "image_diff_results.json"
        missing = json.loads(results.read_text())["missing"] if results.exists() else ["the whole file"]
        if missing:
            problems.append(f"image_diff_results.json: missing {missing}")
    for p in problems:
        print(f"FAIL: {p}")
    print(f"{len(names)} shots, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
