#!/usr/bin/env python3
"""Print-brightened copies of dark renders for the Serbian edition (latex-sr/figures/ shadows latex/figures/).
Gamma only; scores are never computed from these. --check exits 1 if a copy is stale."""
import sys
from pathlib import Path

from PIL import Image, ImageChops

TEZA = Path(__file__).resolve().parents[1]
GAMMA = {"pt_ref.png": 0.5}


def variant(src: Path, gamma: float) -> Image.Image:
    lut = [round(255 * (v / 255) ** gamma) for v in range(256)]
    return Image.open(src).convert("RGB").point(lut * 3)


def main() -> int:
    stale = 0
    for name, gamma in GAMMA.items():
        img, out = variant(TEZA / "latex" / "figures" / name, gamma), TEZA / "latex-sr" / "figures" / name
        if "--check" in sys.argv:
            if not out.exists() or ImageChops.difference(Image.open(out).convert("RGB"), img).getbbox():
                print(f"STALE: {out}")
                stale = 1
        else:
            img.save(out, optimize=True)
            print(f"wrote {out}")
    return stale


if __name__ == "__main__":
    sys.exit(main())
