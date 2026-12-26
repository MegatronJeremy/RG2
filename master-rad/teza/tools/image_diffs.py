#!/usr/bin/env python3
"""Image-difference numbers typed in the prose of chapters 3 and 4, computed from captured frames.

thesis_shots.py calls compute() after capturing and writes image_diff_results.json. Run directly
(no GPU), this prints what the committed figures alone can reproduce.

"Levels out of 255" is the mean absolute difference over the RGB channels of two 8-bit frames: it
reproduces the typed 6.2, 11.8, 43.7 and 35.4 from the committed figures, and 3.3 and 8.8 from the
figures of commits 0051466 and ce7d56c. "Near white" is an RGB mean above 200: 9.0% (SSR) and 0.0%
(RT) on the committed reflection buffers."""
import json
from pathlib import Path

import numpy as np

FIG_DIR = Path(__file__).resolve().parents[1] / "latex" / "figures"

# (json key, thesis location, function, frame, frame). "raw" frames are uncropped and untransformed
# at the metric resolution; "figure" frames are what the PNG shows.
METRICS = [
    ("ao_composited_whole_frame", "ch3 fig:ao-composited", "diff", "raw:ao_off", "raw:ao_on"),
    ("ao_composited_crop", "ch3 fig:ao-composited", "diff", "figure:ao_off", "figure:ao_on"),
    ("reflections_composited_whole_frame", "ch3 fig:refl-onoff", "diff", "raw:refl_off", "raw:refl_rt"),
    ("reflections_composited_crop", "ch3 fig:refl-onoff", "diff", "figure:refl_off", "figure:refl_rt"),
    ("cone_reflection_buffer", "ch3 cone_scale 0 vs 3", "diff", "raw:cone_sharp", "raw:cone_glossy"),
    ("gi_on_vs_off", "ch4 sec:cena", "diff", "raw:gi_off", "raw:gi_on"),
    ("halfres_vs_fullres_gi", "ch4 sec:halfres", "diff", "raw:gi_halfres", "raw:gi_fullres"),
    ("fullres_gi_run_to_run", "ch4 sec:halfres", "diff", "raw:gi_fullres", "raw:gi_fullres_repeat"),
    ("halfres_gi_high_freq", "ch4 sec:halfres", "high_freq", "raw:gi_halfres"),
    ("fullres_gi_high_freq", "ch4 sec:halfres", "high_freq", "raw:gi_fullres"),
    ("fullres_gi_repeat_high_freq", "ch4 sec:halfres", "high_freq", "raw:gi_fullres_repeat"),
    ("ssao_vs_rtao_buffer", "ch4 fig:ssvsrt-ao", "diff", "raw:ssvsrt_ssao", "raw:ssvsrt_rtao"),
    ("rtao_run_to_run", "ch4 fig:ssvsrt-ao", "diff", "raw:ssvsrt_rtao", "raw:ssvsrt_rtao_repeat"),
    ("ssao_median", "ch4 sec:poredjenje", "median", "raw:ssvsrt_ssao"),
    ("rtao_median", "ch4 sec:poredjenje", "median", "raw:ssvsrt_rtao"),
    ("ssao_pct_below_240", "ch4 sec:poredjenje", "pct_below_240", "raw:ssvsrt_ssao"),
    ("rtao_pct_below_240", "ch4 sec:poredjenje", "pct_below_240", "raw:ssvsrt_rtao"),
    ("ssr_buffer_mean", "ch4 fig:ssvsrt-refl", "mean", "raw:ssvsrt_ssr"),
    ("rtrefl_buffer_mean", "ch4 fig:ssvsrt-refl", "mean", "raw:ssvsrt_rtrefl"),
    ("ssr_pct_near_white", "ch4 fig:ssvsrt-refl", "pct_near_white", "raw:ssvsrt_ssr"),
    ("rtrefl_pct_near_white", "ch4 fig:ssvsrt-refl", "pct_near_white", "raw:ssvsrt_rtrefl"),
]


def rgb8(img: np.ndarray) -> np.ndarray:
    """The frame as save_png would store it, so file and capture give the same number."""
    return np.clip(img[..., :3], 0, 255).astype(np.uint8).astype(np.float64)


def _high_freq(a):
    g = a.mean(axis=2)  # same definition as gen_quality_tables.high_freq
    return np.abs(g[1:, :] - g[:-1, :]).mean()


FUNCTIONS = {
    "diff": lambda a, b: np.abs(a - b).mean(),
    "high_freq": _high_freq,
    "mean": lambda a: a.mean(),
    "median": lambda a: np.median(a[..., 0]),  # AO is grey, one channel carries it
    "pct_below_240": lambda a: 100.0 * (a[..., 0] < 240).mean(),
    "pct_near_white": lambda a: 100.0 * (a.mean(axis=2) > 200).mean(),  # near white: RGB mean above 200
}


def compute(frames: dict) -> dict:
    """frames maps "raw:<shot>" / "figure:<shot>" to images. A metric whose frame is absent (failed
    capture, or not recoverable from a committed figure) is listed under "missing"."""
    values, missing = {}, []
    for key, where, fn, *names in METRICS:
        if not all(n in frames for n in names):
            missing.append(key)
            continue
        value = FUNCTIONS[fn](*(rgb8(frames[n]) for n in names))
        values[key] = {"value": round(float(value), 3), "thesis": where}
    return {"values": values, "missing": missing}


def main() -> int:
    from PIL import Image

    def load(name):
        with Image.open(FIG_DIR / f"{name}.png") as im:
            return np.asarray(im.convert("RGB"))

    # Only figures saved without a post-transform can stand in for raw frames.
    frames = {f"raw:{n}": load(n) for n in ("cone_sharp", "cone_glossy", "gi_off", "gi_on", "gi_halfres",
                                            "gi_fullres", "ssvsrt_ssr", "ssvsrt_rtrefl")}
    frames.update({f"figure:{n}": load(n) for n in ("ao_off", "ao_on", "refl_off", "refl_rt")})
    print(json.dumps(compute(frames), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
