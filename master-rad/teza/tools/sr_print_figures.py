#!/usr/bin/env python3
"""Print variants of renders that are unreadable in black and white: crop, enlarge, brighten.

Reads latex/figures/, writes latex-sr/figures/print_*.png. No GPU: run from anywhere after the
renders change. Both halves of a pair get the same crop and gamma, so they stay comparable.
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageOps

TEZA = Path(__file__).resolve().parent.parent
SRC, DST = TEZA / "latex" / "figures", TEZA / "latex-sr" / "figures"

# names, crop box in source pixels, gamma (< 1 brightens), integer upscale, resampling
PAIRS = [
    (("shadow_map", "shadow_rt"), (1640, 520, 2160, 960), 0.8, 1, Image.LANCZOS),
    # NEAREST: the raw signal's per-pixel noise is the point of the figure
    (("dbg_shadow_raw", "dbg_shadow_denoised"), (0, 100, 320, 340), 1.0, 3, Image.NEAREST),
    (("ao_off", "ao_on"), (120, 20, 500, 342), 0.6, 2, Image.LANCZOS),
    (("refl_off", "refl_rt"), (300, 40, 540, 240), 0.55, 3, Image.LANCZOS),
]


def brighten(img, gamma):
    return img.point(lambda v: round(255 * (v / 255) ** gamma))


def main():
    for names, box, gamma, scale, resample in PAIRS:
        for name in names:
            img = Image.open(SRC / f"{name}.png").convert("RGB").crop(box)
            img = img.resize((img.width * scale, img.height * scale), resample)
            brighten(img, gamma).save(DST / f"print_{name}.png", optimize=True)
    # AO barely shows in grey, so a third panel: how much it darkens, dark = more (gain 6).
    off, on = (Image.open(DST / f"print_ao_{n}.png").convert("L") for n in ("off", "on"))
    diff = ImageChops.subtract(off, on).point(lambda v: min(255, v * 6))
    ImageOps.invert(diff).save(DST / "print_ao_diff.png", optimize=True)
    # Motion vectors are |x| in red and |y| in green, which print as two indistinct greys: split them.
    motion = Image.open(SRC / "dbg_motion.png").convert("RGB")
    for axis, channel in (("x", 0), ("y", 1)):
        brighten(motion.getchannel(channel), 0.6).save(DST / f"print_motion_{axis}.png", optimize=True)


if __name__ == "__main__":
    main()
