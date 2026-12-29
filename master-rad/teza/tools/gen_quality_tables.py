#!/usr/bin/env python3
"""Emit the ray-count and denoiser tables from the sweep's own result file.

These two tables were typed by hand from a sweep's console output and then drifted when the sweep was
re-run against a changed engine: the flicker figures moved from 0.3229/0.1949 to 0.2185/0.2038 after
the capture-reproducibility fix, which is a large enough change to alter what the section concludes.
Generating them from raycount_denoise_results.json means re-running the sweep updates the thesis.

The high-frequency energies are recomputed here from the committed figures rather than stored, so the
number in the text and the image a reader looks at cannot disagree.

    py gen_quality_tables.py [--check] [--motion-set DIR [--omit-jod]]

The motion tables and \\m... macros come from the engine's committed baseline unless a motion_run.py set is
named: by --motion-set, or by motion_set.txt next to this script (one line: the set's folder relative to teza/,
then "omit-jod" if it has no JOD), which is what keeps --check green once a set's numbers are committed. A set
adds the run-to-run floors (\\mFloor...), the adapter (\\mAdapter) and engine (\\mEngine) as macros and prints
the old-vs-new summary. See motion_set.py for which run is printed.
"""
import argparse
import functools
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import motion_set
from sr_terms import tr, with_serbian

HERE = Path(__file__).resolve().parent
THESIS = HERE.parent
ENGINE = THESIS.parent / "Snowstorm-Engine"
DATA = THESIS / "latex" / "data"
FIGS = THESIS / "latex" / "figures"
RESULTS = HERE / "raycount_denoise_results.json"
HALFRES = HERE / "halfres_results.json"
EXPOSURE = HERE / "exposure_results.json"
MOTION_SET = HERE / "motion_set.txt"

QUALITY = ENGINE / "Scripts" / "quality-baseline" / "amd-radeon-rx-9070-xt"
MOTION = ENGINE / "Scripts" / "quality-motion-baseline" / "amd-radeon-rx-9070-xt"

# Motion rows in ascending FLIP, so the table reads as a ranking. megalights* are the experimental
# stochastic shadow producer and are labelled as such rather than sitting unmarked beside shipping paths.
MOTION_LABELS = {
    "raster": "raster",
    "ssao": "SSAO",
    "rtao": "RT AO",
    "ssr": "SSR",
    "rtrefl": "RT reflections",
    "rtshadow": "RT shadows",
    "ssgi": "SSGI",
    "rtgi": "RT GI",
    "megalights": "stochastic shadows",
    "megalights-nospec": "stochastic shadows (no spec.)",
    "all-rt": "all RT (all-RT)",
}
PROBES = [("dolly", "dolly"), ("strafe", "strafe"),
          ("reversal", "reversal"), ("static", "parked")]

# thesis row order and label, keyed by the technique slug the gate writes
TECHNIQUES = [
    ("raster", "raster (no effects)"),
    ("ssao", "SSAO"),
    ("rtao", "RT AO"),
    ("ssr", "SSR"),
    ("rtrefl", "RT reflections"),
    # Both shadow producers, because Section 4.3 argues at length about which of them to pick and the
    # static table used to omit them entirely, leaving that a cost-only comparison by accident.
    ("rtshadow", "RT shadows (inline)"),
    ("megalights", "RT shadows (stochastic)"),
    ("ssgi", "SSGI"),
    ("rtgi", "RT GI"),
    ("all-rt", "all RT (all-RT)"),
]


def tabular(spec, header, rows):
    return ("\\begin{tabular}{" + spec + "}\n\\toprule\n" + header + " \\\\\n\\midrule\n"
            + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")


def high_freq(name):
    """Mean absolute vertical neighbour difference of the grayscale channel, as defined in the text."""
    a = np.asarray(Image.open(FIGS / name).convert("RGB")).astype(np.float64)
    g = a.mean(2)
    return float(np.abs(g[1:, :] - g[:-1, :]).mean())


def engine_motion():
    mot = {}
    for f in sorted(MOTION.glob("*.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        mot[m["technique"]] = m
    return mot


def pinned_set():
    """(folder, omit_jod) from motion_set.txt, or (None, False) without the file."""
    if not MOTION_SET.exists():
        return None, False
    words = MOTION_SET.read_text(encoding="utf-8").split()
    if len(words) not in (1, 2) or words[1:] not in ([], ["omit-jod"]):
        sys.exit(f'FAIL: {MOTION_SET.name} must hold the set folder, optionally followed by "omit-jod"')
    return THESIS / words[0], len(words) == 2


def build(lang, runs=None):
    t = lambda text: tr(lang, text)

    if not RESULTS.exists():
        sys.exit(f"FAIL: {RESULTS.name} not found; run raycount_denoise_sweep.py first")
    d = json.loads(RESULTS.read_text(encoding="utf-8"))

    rc = sorted(d["raycount"], key=lambda r: r["spp"])
    out = {
        "raycount.tex": tabular(
            "@{}rrrrr@{}",
            rf"{t('Rays/pixel')} & PSNR (dB) & SSIM & FLIP & {t('GPU total (ms)')}",
            [rf"{r['spp']} & {r['psnr']:.2f} & {r['ssim']:.4f} & {r['flip']:.4f} & {r['gpu_total_ms']:.2f} \\"
             for r in rc]),
    }

    # The technique comparison averages each metric over the three viewpoints, which is what the section
    # claims and what quality-tune.py optimises, so a tuned parameter cannot overfit one frame.
    means, flips, qmacros = {}, {}, []
    for slug, _label in TECHNIQUES:
        files = sorted(QUALITY.glob(f"*__{slug}.json"))
        if not files:
            sys.exit(f"FAIL: no committed quality baseline for technique '{slug}' in {QUALITY}")
        vals = [json.loads(f.read_text(encoding="utf-8")) for f in files]
        means[slug] = tuple(sum(v[k] for v in vals) / len(vals) for k in ("flip", "psnr", "ssim"))
        flips[slug] = [v["flip"] for v in vals]
    rows = []
    for slug, label in TECHNIQUES:
        f, p, s = means[slug]
        cell = (rf"\textbf{{{f:.3f}}} & \textbf{{{p:.2f}}} & \textbf{{{s:.3f}}}"
                if slug == "all-rt" else rf"{f:.3f} & {p:.2f} & {s:.3f}")
        rows.append(rf"{t(label):<20} & {cell} \\")
    out["quality.tex"] = tabular(
        "lrrr", rf"{t('Technique')} & FLIP $\downarrow$ & PSNR (dB) $\uparrow$ & SSIM $\uparrow$", rows)

    for slug, name in (("raster", "Raster"), ("rtgi", "RtGi"), ("all-rt", "AllRt")):
        f, p, s = means[slug]
        qmacros += [rf"\newcommand{{\q{name}Flip}}{{{f:.3f}}}",
                    rf"\newcommand{{\q{name}Psnr}}{{{p:.2f}}}",
                    rf"\newcommand{{\q{name}Ssim}}{{{s:.3f}}}"]

    # The raster-to-all-RT PSNR lift, which the text quotes as the headline quality number. Derived
    # here rather than typed: it was hand-written as 15.68 and a re-baseline moved it to 15.69 with
    # nothing to catch it, which is the drift this whole generator exists to prevent.
    qmacros.append(rf"\newcommand{{\qRtLiftPsnr}}{{{means['all-rt'][1] - means['raster'][1]:.2f}}}")
    # SSGI's mean FLIP and the per-viewpoint FLIP ranges Section 4.7 quotes. Same reason as the lift:
    # the re-baseline moved all of them and the hand-typed copies kept the old values.
    qmacros.append(rf"\newcommand{{\qSsgiFlip}}{{{means['ssgi'][0]:.3f}}}")
    qmacros.append(rf"\newcommand{{\qRtShadowFlip}}{{{means['rtshadow'][0]:.3f}}}")
    qmacros.append(rf"\newcommand{{\qMegalightsFlip}}{{{means['megalights'][0]:.3f}}}")
    for slug, name in (("raster", "Raster"), ("rtgi", "RtGi")):
        qmacros += [rf"\newcommand{{\q{name}FlipLo}}{{{min(flips[slug]):.3f}}}",
                    rf"\newcommand{{\q{name}FlipHi}}{{{max(flips[slug]):.3f}}}"]

    # Motion: the section had no table at all, so its eleven techniques lived only in prose.
    mot = runs["run1"] if runs else engine_motion()
    if not mot:
        sys.exit(f"FAIL: no committed motion baselines in {MOTION}")
    jod = not runs or "cvvdpJod" in runs["metrics"]
    order = sorted(mot, key=lambda k: mot[k]["flip"])
    out["motion.tex"] = tabular(
        "lrrrr" if jod else "lrrr",
        rf"{t('Technique')} & FLIP $\downarrow$ & tFLIP $\downarrow$ & {t('lag')} $\downarrow$"
        + (r" & JOD $\uparrow$" if jod else ""),
        [rf"{t(MOTION_LABELS.get(k, k)):<32} & {mot[k]['flip']:.3f} & {mot[k]['tflip']:.4f} & "
         rf"{mot[k]['motionPenalty']:.3f}" + (rf" & {mot[k]['cvvdpJod']:.2f}" if jod else "") + r" \\"
         for k in order])

    # Per-probe lag for the two endpoints of the ranking, which is where the probe ordering argument lives:
    # the costliest motion is the direction reversal, and it is not the fastest or the most angular.
    def probe_row(tech, key):
        pp = {p["probe"]: p for p in mot[tech]["perPair"]}
        return " & ".join(f"{pp[p][key]:.4f}" if key == "tflip" else f"{pp[p][key]:.3f}"
                          for p, _lab in PROBES)
    out["motion-probes.tex"] = tabular(
        "llrrrr",
        t("Technique") + " & " + t("metric") + " & " + " & ".join(t(lab) for _p, lab in PROBES),
        [rf"{t(MOTION_LABELS[k])} & tFLIP & {probe_row(k, 'tflip')} \\" + "\n"
         + rf"{t(MOTION_LABELS[k])} & {t('lag')} & {probe_row(k, 'motionPenalty')} \\"
         for k in ("raster", "all-rt")])

    # rtshadow and megalights carry the two shadow producers' temporal scores, which Section 3.4 needs
    # to say that the experimental path is off by default DESPITE measuring better here.
    for slug, name in (("all-rt", "AllRt"), ("rtgi", "RtGi"), ("raster", "Raster"),
                       ("rtshadow", "RtShadow"), ("megalights", "Megalights")):
        m = mot.get(slug)
        if m is None:
            continue
        qmacros += [rf"\newcommand{{\m{name}Tflip}}{{{m['tflip']:.4f}}}",
                    rf"\newcommand{{\m{name}Flip}}{{{m['flip']:.3f}}}",
                    *([rf"\newcommand{{\m{name}Jod}}{{{m['cvvdpJod']:.2f}}}"] if jod else []),
                    rf"\newcommand{{\m{name}Lag}}{{{m['motionPenalty']:.3f}}}"]

    # all-rt at the reversal and parked: the case against reading tFLIP on its own (sec:motion).
    ar = mot["all-rt"]
    tf = {p["probe"]: p["tflip"] for p in ar["perPair"]}
    rev = [p["flip"] for p in ar["perFrame"] if p["probe"] == "reversal"]
    qmacros += [rf"\newcommand{{\mAllRtRevTflip}}{{{tf['reversal']:.4f}}}",
                rf"\newcommand{{\mAllRtStillTflip}}{{{tf['static']:.4f}}}",
                rf"\newcommand{{\mAllRtRevFlip}}{{{sum(rev) / len(rev):.3f}}}"]
    if jod:
        qmacros.append(rf"\newcommand{{\mAllRtRevJod}}{{{ar['cvvdpPerProbe']['reversal']:.2f}}}")

    # A JOD macro left out stays undefined on purpose: a sentence still quoting it fails the LaTeX build.
    if runs:
        digits = {"flip": 4, "tflip": 4, "motionPenalty": 4, "cvvdpJod": 2, "psnr": 2, "ssim": 4}
        macro = {"flip": "Flip", "tflip": "Tflip", "motionPenalty": "Lag", "cvvdpJod": "Jod",
                 "psnr": "Psnr", "ssim": "Ssim"}
        for prefix, values in (("mFloor", motion_set.floors(runs)),
                               ("mFloorProbe", motion_set.probe_floors(runs))):
            qmacros += [rf"\newcommand{{\{prefix}{macro[k]}}}{{{v:.{digits[k]}f}}}" for k, v in values.items()]
        qmacros += [rf"\newcommand{{\mAdapter}}{{{runs['device']}}}",
                    rf"\newcommand{{\mEngine}}{{{runs['manifest']['engine'][:8]}}}"]

    # Half- versus full-resolution GI/AO tracing (sec:halfres). Previously hand-typed from an
    # uncommitted sweep, which is how its stated +54% came to disagree with its own cells.
    # Exposure sensitivity: how much of the raster-to-all-RT lift survives discarding dim pixels.
    # Typed by hand this would be four numbers nobody could recheck, and the point of the paragraph
    # is that the reader can.
    if not EXPOSURE.exists():
        sys.exit(f"FAIL: {EXPOSURE.name} not found; run exposure_check.py first")
    ex = json.loads(EXPOSURE.read_text(encoding="utf-8"))
    by_cut = {c["minLuma"]: c for c in ex["cuts"]}
    qmacros += [rf"\newcommand{{\exDarkShare}}{{{ex['darkShareBelow10Pct']:.0f}}}",
                rf"\newcommand{{\exMedianLuma}}{{{ex['medianLuma']:.3f}}}",
                rf"\newcommand{{\exLiftAll}}{{{by_cut[0.0]['liftDb']:.2f}}}",
                rf"\newcommand{{\exLiftLit}}{{{by_cut[0.25]['liftDb']:.2f}}}",
                rf"\newcommand{{\exLitShare}}{{{by_cut[0.25]['sharePct']:.0f}}}",
                rf"\newcommand{{\exRasterAll}}{{{by_cut[0.0]['rasterPsnr']:.2f}}}",
                rf"\newcommand{{\exRasterLit}}{{{by_cut[0.25]['rasterPsnr']:.2f}}}",
                rf"\newcommand{{\exAllRtAll}}{{{by_cut[0.0]['allRtPsnr']:.2f}}}",
                rf"\newcommand{{\exAllRtLit}}{{{by_cut[0.25]['allRtPsnr']:.2f}}}"]

    if not HALFRES.exists():
        sys.exit(f"FAIL: {HALFRES.name} not found; run halfres_sweep.py first")
    hr = json.loads(HALFRES.read_text(encoding="utf-8"))
    half, full = (next(x for x in hr["scales"] if x["scale"] == s) for s in (0.5, 1.0))

    def ratio(a, b):
        return rf"$\times {b / a:.1f}$" if a else "--"

    dtot = full["gpu_total_ms"] - half["gpu_total_ms"]
    out["halfres.tex"] = tabular(
        "lrrr",
        rf" & {t('half')} (0.5) & {t('full')} (1.0) & {t('difference')}",
        [rf"{t('Total GPU (ms)')} & {half['gpu_total_ms']:.2f} & {full['gpu_total_ms']:.2f} & "
         rf"$+{100 * dtot / half['gpu_total_ms']:.0f}\%$ \\",
         rf"\texttt{{GI}} {t('pass')} (ms) & {half['passes']['GI']:.2f} & {full['passes']['GI']:.2f} & "
         rf"{ratio(half['passes']['GI'], full['passes']['GI'])} \\",
         rf"\texttt{{AO}} {t('pass')} (ms) & {half['passes']['AO']:.2f} & {full['passes']['AO']:.2f} & "
         rf"{ratio(half['passes']['AO'], full['passes']['AO'])} \\",
         r"\midrule",
         rf"PSNR (dB) & {half['psnr']:.2f} & {full['psnr']:.2f} & ${full['psnr'] - half['psnr']:+.2f}$ \\",
         rf"SSIM & {half['ssim']:.4f} & {full['ssim']:.4f} & ${full['ssim'] - half['ssim']:+.4f}$ \\",
         rf"FLIP & {half['flip']:.4f} & {full['flip']:.4f} & ${full['flip'] - half['flip']:+.4f}$ \\"])

    qmacros += [rf"\newcommand{{\hrDeltaMs}}{{{dtot:.2f}}}",
                rf"\newcommand{{\hrDeltaPct}}{{{100 * dtot / half['gpu_total_ms']:.0f}}}",
                rf"\newcommand{{\hrHalfTotal}}{{{half['gpu_total_ms']:.2f}}}",
                rf"\newcommand{{\hrPsnrGain}}{{{full['psnr'] - half['psnr']:.2f}}}"]

    de = d["denoise_eval"]
    off, on = de["quality_off"], de["quality_on"]
    out["denoise-eval.tex"] = tabular(
        "@{}lrrr@{}", rf"{t('Denoiser')} & PSNR (dB) & SSIM & FLIP",
        [rf"{t('off')} & {off['psnr']:.2f} & {off['ssim']:.4f} & {off['flip']:.4f} \\",
         rf"{t('on')} & {on['psnr']:.2f} & {on['ssim']:.4f} & {on['flip']:.4f} \\"])

    for tag, q in (("Off", off), ("On", on)):
        qmacros += [rf"\newcommand{{\dePsnr{tag}}}{{{q['psnr']:.2f}}}",
                    rf"\newcommand{{\deSsim{tag}}}{{{q['ssim']:.4f}}}",
                    rf"\newcommand{{\deFlip{tag}}}{{{q['flip']:.4f}}}"]

    knee = rc[-1]["gpu_total_ms"] / rc[0]["gpu_total_ms"] - 1.0
    macros = [
        rf"\newcommand{{\rcGpuLow}}{{{rc[0]['gpu_total_ms']:.2f}}}",
        rf"\newcommand{{\rcGpuHigh}}{{{rc[-1]['gpu_total_ms']:.2f}}}",
        rf"\newcommand{{\rcGpuPct}}{{{knee * 100:.0f}}}",
        rf"\newcommand{{\rcPsnrGain}}{{{rc[-1]['psnr'] - rc[0]['psnr']:.2f}}}",
        rf"\newcommand{{\rcFlipLow}}{{{rc[0]['flip']:.4f}}}",
        rf"\newcommand{{\rcFlipHigh}}{{{rc[-1]['flip']:.4f}}}",
        rf"\newcommand{{\flickerOff}}{{{de['flicker_rms_off']:.4f}}}",
        rf"\newcommand{{\flickerOn}}{{{de['flicker_rms_on']:.4f}}}",
        rf"\newcommand{{\flickerPct}}{{{(1 - de['flicker_rms_on'] / de['flicker_rms_off']) * 100:.1f}}}",
    ]
    for spp in (1, 2, 4, 8):
        macros.append(rf"\newcommand{{\hfSpp{'One Two Four Eight'.split()[[1,2,4,8].index(spp)]}}}"
                      rf"{{{high_freq(f'spp_sweep_{spp}.png'):.1f}}}")
    macros += [
        rf"\newcommand{{\hfGiRaw}}{{{high_freq('dbg_gi_raw.png'):.1f}}}",
        rf"\newcommand{{\hfGiDenoised}}{{{high_freq('dbg_gi_denoised.png'):.1f}}}",
        rf"\newcommand{{\hfConeSharp}}{{{high_freq('cone_sharp.png'):.1f}}}",
        rf"\newcommand{{\hfConeGlossy}}{{{high_freq('cone_glossy.png'):.1f}}}",
    ]
    out["quality-macros.tex"] = "\n".join(macros + qmacros) + "\n"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="write nothing, exit 1 if a file would change")
    ap.add_argument("--motion-set", type=Path, help="folder of a finished motion_run.py set")
    ap.add_argument("--omit-jod", action="store_true", help="with --motion-set: no JOD column and macros")
    args = ap.parse_args()
    if args.omit_jod and not args.motion_set:
        ap.error("--omit-jod needs --motion-set")

    folder, omit_jod = (args.motion_set, args.omit_jod) if args.motion_set else pinned_set()
    runs = None
    if folder:
        try:
            runs = motion_set.load(folder, MOTION_LABELS, omit_jod)
        except motion_set.BadSet as e:
            sys.exit(f"FAIL: {e}")
        print(motion_set.summary(runs, engine_motion()) + "\n")

    out = with_serbian(functools.partial(build, runs=runs))
    DATA.mkdir(parents=True, exist_ok=True)
    stale = []
    for name, text in out.items():
        p = DATA / name
        p.parent.mkdir(parents=True, exist_ok=True)
        if (p.read_text(encoding="utf-8") if p.exists() else None) != text:
            stale.append(name)
            if not args.check:
                p.write_text(text, encoding="utf-8")
    if args.check:
        print(("STALE: " + ", ".join(stale)) if stale else "up to date")
        return 1 if stale else 0
    print(("rewrote " + ", ".join(stale)) if stale else "up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
