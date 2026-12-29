#!/usr/bin/env python3
"""Print variants of the dark ch.5 renders for the Serbian edition (latex-sr/figures overrides latex/figures).

No new rendering: each file is derived from latex/figures, so rerun after thesis_shots.py. Gamma 0.4
makes the renders readable in black and white on paper. The two AO renders are inverted, so
occlusion is dark.
"""
from pathlib import Path

from PIL import Image, ImageOps

THESIS = Path(__file__).resolve().parents[1]
SRC, DST = THESIS / "latex" / "figures", THESIS / "latex-sr" / "figures"

BRIGHTEN = ("dbg_gi_raw", "dbg_gi_denoised", "gi_off", "gi_on")
INVERT = ("ssvsrt_ssao", "ssvsrt_rtao")


def brighten(img: Image.Image) -> Image.Image:
    return img.point([round(255 * (i / 255) ** 0.4) for i in range(256)] * 3)


def load(name: str) -> Image.Image:
    return Image.open(SRC / f"{name}.png").convert("RGB")


def main() -> None:
    DST.mkdir(exist_ok=True)
    for name in BRIGHTEN:
        brighten(load(name)).save(DST / f"{name}.png")
    for name in INVERT:
        ImageOps.invert(load(name)).save(DST / f"{name}.png")
    print(f"wrote {len(BRIGHTEN) + len(INVERT)} figures to {DST}")


if __name__ == "__main__":
    main()
