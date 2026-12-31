#!/usr/bin/env python3
"""Print variants of the dark renders for the English edition: latex/figures/print_*.png.

Readable in black and white on paper. No new rendering, so rerun after thesis_shots.py and after the
two Serbian generators (sr_print_figures.py, gen_sr_print_figures.py): the variants both editions
share are copied from latex-sr/figures, so they are the same pictures and git stores them once.
Figure 1.1 uses gen_teaser_print.py. The captions in latex/chapters state each gamma and crop.
"""
import shutil
from pathlib import Path

from PIL import Image

TEZA = Path(__file__).resolve().parent.parent
FIGURES, SR = TEZA / "latex" / "figures", TEZA / "latex-sr" / "figures"

# Serbian variant -> English file name
SHARED = {
    **{f"print_{n}": f"print_{n}" for n in ("ao_off", "ao_on", "ao_diff", "refl_off", "refl_rt", "refl_diff",
                                   "shadow_hard", "shadow_soft",
                                   "shadow_map", "shadow_rt")},
    **{n: f"print_{n}" for n in ("gi_off", "gi_on", "dbg_gi_raw", "dbg_gi_denoised")},
}
# gamma (< 1 brightens), names
BRIGHTEN = [
    (0.4, ("dbg_gi",)),
    (0.5, ("pt_ref", "ss_all", "rt_all", "sponza_motion")),
]
# Noise does not survive print at full-frame size: crop box, enlarged 2x without smoothing.
CROPS = [
    (("spp_sweep_1", "spp_sweep_8"), (512, 96, 1024, 384)),
    (("gi_halfres", "gi_fullres"), (0, 160, 512, 448)),
    # Shadowed floor, raw / reconstructed / path traced (both editions).
    (("denoise_compare_noisy", "denoise_compare_denoised", "denoise_compare_reference"), (500, 320, 756, 576)),
]
CROP_GAMMA = 0.5


def brighten(img: Image.Image, gamma: float) -> Image.Image:
    return img.point([round(255 * (i / 255) ** gamma) for i in range(256)] * 3)


def load(name: str) -> Image.Image:
    return Image.open(FIGURES / f"{name}.png").convert("RGB")


def save(img: Image.Image, name: str) -> None:
    img.save(FIGURES / f"print_{name}.png", optimize=True)


def main() -> None:
    for source, target in SHARED.items():
        shutil.copyfile(SR / f"{source}.png", FIGURES / f"{target}.png")
    for gamma, names in BRIGHTEN:
        for name in names:
            save(brighten(load(name), gamma), name)
    for names, box in CROPS:
        for name in names:
            img = load(name).crop(box)
            img = img.resize((img.width * 2, img.height * 2), Image.NEAREST)
            save(brighten(img, CROP_GAMMA), name)


if __name__ == "__main__":
    main()
