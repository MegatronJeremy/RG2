#!/usr/bin/env python3
"""Cube shadow under camera motion: path traced, inline and stochastic, one crop of one motion probe.

    py gen_motion_shadow_figure.py <run>/png

<run>/png is the frame folder of a quality-motion run (frames 1024x576). The figure comes from the run of
2026-12-29 on an RX 9060 XT, engine 815d6ea; SOURCES pins those frames. In that run `rtshadow` is the
inline variant and `megalights` the stochastic one. Writes latex/figures/motion_shadow_*.png.
"""
import hashlib
import sys
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "latex" / "figures"
BOX = (394, 455, 554, 545)  # floor shadow of one cube in dolly frame 61
SCALE = 4
# output name -> (frame file, SHA-256)
SOURCES = {
    "reference": ("reference/f000061-a571bdafbb5ec8f7.png", "906715aa82164e006c48869e4f1943279b8e278b6143f14250531fd28131915d"),
    "inline": ("rtshadow/f000061.png", "73e5449b85c674ee954da2f92ce3a290ff9e22adfa3afa6782a270fcae054180"),
    "stochastic": ("megalights/f000061.png", "53408e194d93c6a249e73cb9c83e563e12fa24da5c8cc0db4b1bd148dbbf9abf"),
}


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for name, (rel, digest) in SOURCES.items():
        path = Path(sys.argv[1]) / rel
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            sys.exit(f"{path} is not the frame the figure was made from")
        crop = Image.open(path).convert("RGB").crop(BOX)
        out = OUT / f"motion_shadow_{name}.png"
        crop.resize((crop.width * SCALE, crop.height * SCALE), Image.LANCZOS).save(out)
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
