#!/usr/bin/env python3
"""Print variants of renders that are unreadable in black and white: crop, enlarge, brighten.

Reads latex/figures/, writes latex-sr/figures/print_*.png. No GPU: run from anywhere after the
renders change. Both halves of a pair get the same crop and gamma, so they stay comparable.
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageOps

TEZA = Path(__file__).resolve().parent.parent
SRC, DST = TEZA / "latex" / "figures", TEZA / "latex-sr" / "figures"

# names, source size the box was chosen on, crop box in its pixels, gamma (< 1 brightens), integer upscale,
# resampling
PAIRS = [
    (("shadow_map", "shadow_rt"), (2560, 1369), (1640, 520, 2160, 960), 0.8, 1, Image.LANCZOS),
    (("ao_off", "ao_on"), (640, 342), (120, 20, 500, 342), 0.6, 2, Image.LANCZOS),
    (("refl_off", "refl_rt"), (640, 342), (300, 0, 620, 342), 0.55, 2, Image.LANCZOS),
    # The point is the width of one edge: the same part of the sunlit strip's right border, enlarged.
    (("shadow_hard", "shadow_soft"), (1024, 576), (570, 270, 730, 390), 1.0, 4, Image.LANCZOS),
]


def source_box(box, ref, size):
    """The box in a capture of another size, framing the same content.

    The capture size follows the engine's window, not the thesis, and PIL pads a box that leaves the
    image with black instead of failing. Content scales with height and stays centred horizontally
    (the same rule as thesis_shots.crop_window).
    """
    s = size[1] / ref[1]
    x0, x1 = (round(size[0] / 2 + (x - ref[0] / 2) * s) for x in box[::2])
    y0, y1 = (round(y * s) for y in box[1::2])
    if x0 < 0 or y0 < 0 or x1 > size[0] or y1 > size[1]:
        raise ValueError(f"crop box {box} of a {ref[0]}x{ref[1]} capture does not fit {size[0]}x{size[1]}")
    return x0, y0, x1, y1


def brighten(img, gamma):
    return img.point(lambda v: round(255 * (v / 255) ** gamma))


def main():
    for names, ref, box, gamma, scale, resample in PAIRS:
        for name in names:
            img = Image.open(SRC / f"{name}.png").convert("RGB")
            x0, y0, x1, y1 = source_box(box, ref, img.size)
            if img.height < ref[1]:
                print(f"WARNING: {name}: {img.width}x{img.height} source, smaller than {ref[0]}x{ref[1]}: "
                      f"the print crop has only {x1 - x0}x{y1 - y0} px of detail")
            img = img.crop((x0, y0, x1, y1))
            img = img.resize((img.width * scale, img.height * scale), resample)
            brighten(img, gamma).save(DST / f"print_{name}.png", optimize=True)
    # AO and reflections barely show in grey, so a third panel: how much the effect changes the
    # pixel, dark = more. AO only darkens (gain 6); reflections change it either way (gain 3).
    for name, pair, change, gain in (("ao", ("off", "on"), ImageChops.subtract, 6),
                                     ("refl", ("off", "rt"), ImageChops.difference, 3)):
        off, on = (Image.open(DST / f"print_{name}_{n}.png").convert("L") for n in pair)
        diff = change(off, on).point(lambda v: min(255, v * gain))
        ImageOps.invert(diff).save(DST / f"print_{name}_diff.png", optimize=True)


if __name__ == "__main__":
    main()
