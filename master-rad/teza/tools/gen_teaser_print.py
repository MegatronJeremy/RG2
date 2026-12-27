#!/usr/bin/env python3
"""Figure 1.1 for the Serbian edition, readable on a black-and-white printout.

Both frames get the same gamma and the same crop, so the comparison stays fair: the gamma lifts the
dark parts of the ray-traced frame out of black, the crop keeps the arches, curtains and floor where
the two differ and prints them larger. Reads the thesis_shots.py captures; needs Pillow only.

    py gen_teaser_print.py
"""
from pathlib import Path

from PIL import Image

FIGURES = Path(__file__).resolve().parent.parent / "latex" / "figures"
GAMMA = 0.5  # the caption in latex-sr/chapters/01-uvod.tex states it
CROP = 0.75  # kept share of the width, from the left edge
NAMES = ("teaser_raster", "teaser")


def main(figures: Path = FIGURES):
    lut = [round(255 * (i / 255) ** GAMMA) for i in range(256)]
    for name in NAMES:
        frame = Image.open(figures / f"{name}.png").convert("RGB")
        frame = frame.crop((0, 0, round(frame.width * CROP), frame.height))
        out = figures / f"{name}_print.png"
        frame.point(lut * 3).save(out, optimize=True)
        print(out)


if __name__ == "__main__":
    main()
