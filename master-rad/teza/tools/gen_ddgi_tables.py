#!/usr/bin/env python3
"""LaTeX tables and macros of the DDGI probe study, from the output of ddgi_run.py.

    py gen_ddgi_tables.py               # read gpu-runs/ddgi-<engine of ddgi_engine.txt>, write
    py gen_ddgi_tables.py --run DIR     # read another result folder
    py gen_ddgi_tables.py --check       # exit 1 if regenerating would change anything, writes nothing

Writes data/ddgi-{macros,cost,quality}.tex to both editions. The numbers are the study's own card and engine
commit (\\ddgiAdapter, \\ddgiEngine): they are never set beside the thesis tables.

The cost difference is the median of the per-pair differences, so it need not equal "with" minus "without",
which are medians of the runs of each arm; its spread is the smallest and largest pair. Two repeat spreads of
rtgi, each the worst viewpoint: the difference of the two captures' scores (\\ddgiRepeatScore*) and the FLIP
between the two images (\\ddgiRepeatImageFlip).

Exit 1 on a missing file or field, on inconsistent results and, with --check, on stale output.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

from sr_terms import tr, with_serbian

THESIS = Path(__file__).resolve().parents[1]
DATA = THESIS / "latex" / "data"
PIN_FILE = Path(__file__).resolve().with_name("ddgi_engine.txt")

METRICS = (("flip", "Flip", 4), ("psnr", "Psnr", 2), ("ssim", "Ssim", 4))
# (key in quality.json, macro name, row label)
ARMS = (("rtgi", "Rtgi", "RT GI"), ("rtgi+ddgi", "RtgiProbes", "RT GI + probes"),
        ("all-rt", "AllRt", "all RT"), ("all-rt+ddgi", "AllRtProbes", "all RT + probes"))


class Node:
    """A value of a result file that knows where it came from, so a missing field is named."""

    def __init__(self, value, where):
        self.value, self.where = value, where

    def __getitem__(self, key):
        if not isinstance(self.value, dict) or key not in self.value:
            raise ValueError(f"{self.where}: missing field '{key}'")
        return Node(self.value[key], f"{self.where}.{key}")

    def num(self):
        v = self.value
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            raise ValueError(f"{self.where}: not a number: {v!r}")
        return v

    def text(self):
        if not isinstance(self.value, str) or not self.value:
            raise ValueError(f"{self.where}: not a text: {self.value!r}")
        return self.value

    def filled(self, kind):
        if not isinstance(self.value, kind) or not self.value:
            raise ValueError(f"{self.where}: empty or not a {kind.__name__}")
        return self.value


def load(run: Path, name: str) -> Node:
    path = run / name
    if not path.is_file():
        raise ValueError(f"missing file {path}")
    return Node(json.loads(path.read_text(encoding="utf-8")), name)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text)


def fixed(value: float, digits: int) -> str:
    """A real minus sign, in text and in math."""
    return f"{value:.{digits}f}".replace("-", r"\ensuremath{-}")


def read(run: Path) -> dict:
    """The numbers of one result folder, checked."""
    manifest, cost, quality = (load(run, f"{n}.json") for n in ("manifest", "cost", "quality"))
    engine = manifest["engine"].text()
    if not re.fullmatch(r"[0-9a-f]{40}", engine):
        raise ValueError(f"manifest.json.engine: not a full commit id: {engine}")
    device = cost["device"].text()
    if quality["device"].text() != device:
        raise ValueError(f"cost ran on '{device}', quality on '{quality['device'].value}'")

    pairs = cost["totalDeltaMsPerPair"]
    deltas = [Node(v, pairs.where).num() for v in pairs.filled(list)]
    if len(deltas) < 2:
        raise ValueError(f"{pairs.where}: {len(deltas)} pair, no spread")
    passes = cost["on"]["passes"]
    ddgi = {n: passes[n]["avgMs"].num() for n in sorted(passes.filled(dict)) if n.startswith("DDGI")}
    if not ddgi:
        raise ValueError(f"{passes.where}: no DDGI pass")

    views = [quality["viewpoints"][v] for v in quality["viewpoints"].filled(dict)]
    mean = {arm: {m: quality["mean"][arm][m].num() for m, _, _ in METRICS} for arm, _, _ in ARMS}
    for view in views:          # a viewpoint without an arm would leave the mean over fewer of them
        for arm, _, _ in ARMS:
            for m, _, _ in METRICS:
                view[arm][m].num()
    return {
        "device": device, "engine": engine, "build": manifest["build"].text(),
        "width": cost["off"]["width"].num(), "height": cost["off"]["height"].num(),
        "frames": cost["frames"].num(), "off": cost["off"]["totalGpuMs"].num(),
        "on": cost["on"]["totalGpuMs"].num(), "delta": cost["totalDeltaMs"].num(), "deltas": deltas,
        "passes": ddgi, "captureFrames": quality["captureFrames"].num(),
        "refFrames": quality["refFrames"].num(), "views": len(views), "mean": mean,
        "repeatScore": {m: max(abs(v["rtgi-repeat"][m].num() - v["rtgi"][m].num()) for v in views)
                        for m, _, _ in METRICS},
        "repeatImageFlip": max(v["rtgi-repeat"]["flipAgainstFirst"].num() for v in views),
    }


def tabular(spec: str, header: str, rows: list) -> str:
    return "\n".join([rf"\begin{{tabular}}{{{spec}}}", r"\toprule", header + r" \\", r"\midrule", *rows,
                      r"\bottomrule", r"\end{tabular}", ""])


def build_from(d: dict, lang: str) -> dict:
    t = lambda text: tr(lang, text)
    macros = {
        "Adapter": tex(d["device"]), "Engine": d["engine"][:8], "Build": tex(d["build"]),
        "Width": f"{d['width']:.0f}", "Height": f"{d['height']:.0f}", "Frames": f"{d['frames']:.0f}",
        "Pairs": str(len(d["deltas"])), "MsOff": fixed(d["off"], 3), "MsOn": fixed(d["on"], 3),
        "MsDelta": fixed(d["delta"], 3), "MsDeltaMin": fixed(min(d["deltas"]), 3),
        "MsDeltaMax": fixed(max(d["deltas"]), 3), "MsPasses": fixed(sum(d["passes"].values()), 3),
        "Viewpoints": str(d["views"]), "CaptureFrames": f"{d['captureFrames']:.0f}",
        "RefFrames": f"{d['refFrames']:.0f}", "RepeatImageFlip": fixed(d["repeatImageFlip"], 4),
    }
    for m, name, digits in METRICS:
        for arm, arm_name, _ in ARMS:
            macros[name + arm_name] = fixed(d["mean"][arm][m], digits)
        macros["RepeatScore" + name] = fixed(d["repeatScore"][m], digits)

    low, high = fixed(min(d["deltas"]), 3), fixed(max(d["deltas"]), 3)
    cost = [rf"{t('whole frame without probes')} & {fixed(d['off'], 3)} \\",
            rf"{t('whole frame with probes')} & {fixed(d['on'], 3)} \\",
            rf"{t('difference, median of pairs')} & {fixed(d['delta'], 3)} \\",
            rf"{t('smallest pair difference')} & {low} \\",
            rf"{t('largest pair difference')} & {high} \\",
            r"\midrule",
            *[rf"\texttt{{{tex(n)}}} & {fixed(ms, 3)} \\" for n, ms in d["passes"].items()]]
    quality = [t(label) + " & " + " & ".join(fixed(d["mean"][arm][m], digits) for m, _, digits in METRICS)
               + r" \\" for arm, _, label in ARMS]
    return {
        "ddgi-macros.tex": "".join(rf"\newcommand{{\ddgi{k}}}{{{v}}}" + "\n" for k, v in macros.items()),
        "ddgi-cost.tex": tabular("lr", rf"{t('Quantity')} & ms", cost),
        "ddgi-quality.tex": tabular(
            "lrrr", rf"{t('Technique')} & FLIP $\downarrow$ & PSNR (dB) $\uparrow$ & SSIM $\uparrow$", quality),
    }


def default_run() -> Path:
    if not PIN_FILE.is_file():
        raise ValueError(f"missing file {PIN_FILE}")
    return THESIS / "gpu-runs" / f"ddgi-{PIN_FILE.read_text(encoding='utf-8').strip()[:12]}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", type=Path, help="result folder of ddgi_run.py (default: of the pinned engine)")
    ap.add_argument("--check", action="store_true", help="exit 1 if the files differ from what the run implies")
    args = ap.parse_args(argv)
    try:
        numbers = read(args.run or default_run())
    except (OSError, ValueError) as e:      # json.JSONDecodeError is a ValueError
        print(f"FAIL: {e}")
        return 1

    stale = []
    for name, text in with_serbian(lambda lang: build_from(numbers, lang)).items():
        path = DATA / name
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(name)
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
    if args.check:
        print("STALE (regenerate with gen_ddgi_tables.py): " + ", ".join(stale) if stale else "up to date")
        return 1 if stale else 0
    print("rewrote " + ", ".join(stale) if stale else "already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
