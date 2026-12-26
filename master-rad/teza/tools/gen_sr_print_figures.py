#!/usr/bin/env python3
"""Print variants of the dark ch.5 renders for the Serbian edition (latex-sr/figures overrides latex/figures).

No new rendering: each file is derived from latex/figures, so rerun after thesis_shots.py or
raycount_denoise_sweep.py. Gamma 0.4 makes the renders readable in black and white on paper; the noise
figures are also cropped to a region lit only indirectly, because the grain is invisible at full frame.
The two AO renders are inverted, so occlusion is dark as in the debug view of Figure 5.2.
"""
from pathlib import Path

from PIL import Image, ImageOps

THESIS = Path(__file__).resolve().parents[1]
SRC, DST = THESIS / "latex" / "figures", THESIS / "latex-sr" / "figures"

CROP = (40, 40, 488, 292)  # of 1024x576: left arches, same in every noise figure
NOISE = ("spp_sweep_1", "spp_sweep_8", "denoise_compare_noisy", "denoise_compare_denoised",
         "denoise_compare_reference")
BRIGHTEN = ("sponza_motion", "gi_halfres", "gi_fullres", "dbg_gi_raw", "dbg_gi_denoised",
            "gi_off", "gi_on")
INVERT = ("ssvsrt_ssao", "ssvsrt_rtao")


def brighten(img: Image.Image) -> Image.Image:
    return img.point([round(255 * (i / 255) ** 0.4) for i in range(256)] * 3)


def load(name: str) -> Image.Image:
    return Image.open(SRC / f"{name}.png").convert("RGB")


def main() -> None:
    DST.mkdir(exist_ok=True)
    for name in NOISE:
        crop = brighten(load(name).crop(CROP))
        crop.resize((crop.width * 2, crop.height * 2), Image.NEAREST).save(DST / f"{name}.png")
    for name in BRIGHTEN:
        brighten(load(name)).save(DST / f"{name}.png")
    for name in INVERT:
        ImageOps.invert(load(name)).save(DST / f"{name}.png")
    print(f"wrote {len(NOISE) + len(BRIGHTEN) + len(INVERT)} figures to {DST}")


if __name__ == "__main__":
    main()
