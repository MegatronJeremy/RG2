"""Serbian headers, row names and figure labels for the generated tables and figures (terms: ../glossary.md).

A generator builds its output once per language. Only the files whose text differs go to
latex-sr/data/, where they shadow latex/data/ because latex-sr builds with TEXINPUTS=.:../latex:.
Numbers come from the same code path, so the editions cannot disagree.
"""
import re

SR = {
    # DDGI probe study
    "all RT": r"sve RT",
    "RT GI + probes": r"RT GI + probe",
    "all RT + probes": r"sve RT + probe",
    "Quantity": r"Veli\v{c}ina",
    "whole frame without probes": r"cela slika bez proba",
    "whole frame with probes": r"cela slika sa probama",
    "difference, median of pairs": r"razlika, medijana parova",
    "smallest pair difference": r"najmanja razlika u paru",
    "largest pair difference": r"najve\'{c}a razlika u paru",
    # performance
    "spread": "rasip.",
    "Configuration": r"Konfiguracija",
    "Effect": r"Efekat",
    "baseline (total)": r"osnova (ukupno)",
    "shadows": r"senke",
    "ambient occlusion": r"ambijentalna okluzija",
    "reflections": r"refleksije",
    "global illumination": r"globalno osvetljenje",
    "global illumination (RT)": r"globalno osvetljenje (RT)",
    "whole frame at": r"cela slika za",
    "RT": r"zraci",
    "screen": r"ekran",
    "FLIP gain": r"Dobitak FLIP",
    "ambient occlusion (SSAO)": r"ambijentalna okluzija (SSAO)",
    "reflections (SSR)": r"refleksije (SSR)",
    "global illumination (SSGI)": r"globalno osvetljenje (SSGI)",
    "Pass": r"Prolaz",
    "includes inline shadows": r"sa senkama inline",
    "Strategy": r"Strategija",
    "inline, per light (default traced variant)": r"inline, po svetlu (podrazumevano)",
    "stochastic, RIS + denoiser": r"stohasti\v{c}ke, RIS + filter",
    # quality and motion
    "Technique": r"Tehnika",
    "raster": r"raster",
    "raster (no effects)": r"raster (bez efekata)",
    "SSAO": "SSAO",
    "SSR": "SSR",
    "SSGI": "SSGI",
    "RT AO": "RT AO",
    "RT GI": "RT GI",
    "RT reflections": r"RT refleksije",
    "RT shadows": r"RT senke (inline)",
    "RT shadows (inline)": r"RT senke (inline)",
    "RT shadows (stochastic)": r"RT senke (stohasti\v{c}ke)",
    "stochastic shadows": r"stohasti\v{c}ke senke",
    "stochastic shadows (no spec.)": r"stohasti\v{c}ke senke (bez spek.)",
    "all RT (all-RT)": r"sve RT",
    "metric": r"metrika",
    "lag": r"zaostajanje slike",
    "dolly": r"primicanje",
    "strafe": r"bo\v{c}no",
    "reversal": r"obrtanje",
    "parked": r"mirovanje",
    "Rays/pixel": r"Zraka/piksel",
    "GPU total (ms)": r"GPU ukupno (ms)",
    "Denoiser": "Filter",
    "off": r"isklju\v{c}en",
    "on": r"uklju\v{c}en",
    "half": r"polovina",
    "full": r"puna",
    "difference": r"razlika",
    "Total GPU (ms)": r"GPU ukupno (ms)",
    "pass": r"prolaz",
    # opacity micromap figure (plain text: matplotlib, not TeX)
    "opaque: hardware": "neprozirno",
    "transparent: hardware": "prozirno",
    "unknown: any-hit test": "nepoznato: alfa test",
    # shader occupancy
    "Shader": "Program",
    "waves/SIMD": r"talasa/SIMD",
    "registers": r"registri",
    "warps/SM": r"grupa niti/SM",
    "inline shadows": r"senke inline",
    "no inline shadows": r"bez senki inline",
}


def tr(lang, text):
    """The term in `lang`. A term without a Serbian entry is an error, never silent English."""
    return text if lang == "en" else SR[text]


def decimal_comma(text):
    """Decimal points become Serbian decimal commas; {,} adds no spacing in text or math mode."""
    return re.sub(r"(?<=\d)\.(?=\d)", "{,}", text)


def _serbian(build):
    return [(n, decimal_comma(t) if n.endswith(".tex") else t) for n, t in build("sr").items()]


def with_serbian(build):
    """build("en") plus the Serbian files that differ, keyed relative to latex/data/.

    Serbian .tex files get decimal commas. .dat files keep points because pgfplots parses them; latex-sr
    sets the comma for printing in its preamble.
    """
    out = build("en")
    out.update({f"../../latex-sr/data/{name}": text
                for name, text in _serbian(build) if text != out[name]})
    return out
