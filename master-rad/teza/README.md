# Master rad: outline and working notes

**Title (EN):** Real-Time Hybrid Lighting Using Ray Tracing

**Naslov (SR):** Hibridno osvetljenje u realnom vremenu primenom praćenja zraka

(both from `\title` in [latex/main.tex](latex/main.tex), matching the topic-application form)

**Candidate:** Vuk Đorđević, 2024/3102 · Master, ETF, Univerzitet u Beogradu
**Mentor:** prof. dr Dražen Drašković
**Advisor (RG2):** doc. dr Jovan Đukić

> Topic is settled: **hybrid ray tracing** (the Aug 2 email Đukić approved). The neural
> super-resolution idea in [`../predlog_teme.md`](../predlog_teme.md) is an **earlier proposal and
> is now stale** as the thesis topic; the neural work survives as *future work* (Ch5).

Šta revidirano izdanje menja u odnosu na odbranjeno: [CHANGES.md](CHANGES.md).

## Drafting conventions

- **The Serbian edition (`latex-sr/`) is the main one** and may differ from the English one
  (`latex/`) in structure and text. Keep terminology consistent via [glossary.md](glossary.md).
- **The LaTeX sources are the only source of truth.** The per-chapter markdown drafts this file once
  described are gone: they went stale against the LaTeX and gave a second place to edit by mistake.
  What remains here is working notes with no counterpart in the thesis itself.
- **Figures and measured numbers are generated, never hand-made.** `tools/` produces every rendered
  figure in `latex/figures/` and the raycount and denoiser tables; see
  [tools/README.md](tools/README.md). `gpu-runs/` holds the numbers (no pictures) of whole GPU runs on other adapters as sets of their own;
  no generator reads them.
- **Writing rules (global AGENTS.md):** maximal info / minimal text; no em-dashes anywhere; no
  "not just X but Y"; no rule-of-three padding; keep Vuk's voice. Every measured number must be
  produced, never estimated and stated as fact (mark assumptions).
- One chapter per file. Tracking mirrors chapters as GitHub issues on `MegatronJeremy/RG2`.

## Mandated frame (Đukić) ← Vuk's 7-section skeleton

Đukić requires 5 chapters. Vuk's proposed 7 sections fold in as subsections:

| # | Chapter (mandated) | Absorbs (Vuk's sections) | File |
|---|---|---|---|
| 1 | **Uvod** (problem + why it matters) | §1 Uvod i motivacija | [01-uvod.tex](latex/chapters/01-uvod.tex) |
| 2 | **Pregled postojećih rešenja/tehnologija** | §2 Teorijska osnova + related work | [02-pregled.tex](latex/chapters/02-pregled.tex) |
| 3 | **Opis implementacije** | §3 Arhitektura + §4 Četiri efekta + §5 Denoising | [03-implementacija.tex](latex/chapters/03-implementacija.tex) |
| 4 | **Analiza** (compare vs existing) | §6 Evaluacija | [04-analiza.tex](latex/chapters/04-analiza.tex) |
| 5 | **Zaključak** (done + future) | §7 Zaključak i budući rad | [05-zakljucak.tex](latex/chapters/05-zakljucak.tex) |

The table and the order below describe `latex/`. `latex-sr/` has six chapters and three appendices ([latex-sr/README.md](latex-sr/README.md)).

References: [99-literatura.tex](latex/chapters/99-literatura.tex); working notes in [literatura.md](literatura.md).

## PPK vodič (applied, from `PPK_kako_napisati_diplomski_rad`)

Thesis type: **evaluacioni rad** (PPK slide 23); the contribution is the measured evaluation.
Đukić's 5 chapters line up with PPK's central-part structure (Pregled postojećih rešenja / detalja
rešenja / dobijenih rezultata), so the frame is compliant as-is.

Full document order (PPK slide 8), front + back matter around the 5 chapters:

1. Naslovna strana ([main.tex](latex/main.tex), [etf.cls](latex/etf.cls)), sans-serif, prescribed sizes
2. Izjava zahvalnosti (optional, 1 page)
3. Sažetak + ključne reči ([main.tex](latex/main.tex))
4. Sadržaj (auto-generated, heading depth ≤ 3)
5. Spiskovi: slika / tabela / skraćenica
6. Ch1-5
7. Literatura ([99-literatura.tex](latex/chapters/99-literatura.tex))
8. Prilozi (optional)

**Length targets (PPK):** Uvod 1-1.5 str; centralni deo (Ch2-4) 30-50 str; Zaključak 1-1.5 str.
Uvod ends with the chapter-roadmap paragraph; Zaključak opens with a recap of the zadatak goals.

**Final-document formatting** (applies to the LaTeX output): A4; margins
20 mm (or 30 mm top/bottom); body serif (antikva) 12 pt, justified, 1.0 spacing; chapter titles and
subtitles bold; every chapter starts on a new page and opens with a paragraph describing it;
paragraphs 3+ sentences; pages numbered arabic bottom-right from Uvod (front matter roman or
unnumbered); title page is the sole sans-serif page.

**Figures/tables:** numbered + captioned; **table caption above, figure caption below**; each one
referenced and explained in text; literature-sourced ones carry a reference. Keep the Spiskovi lists
in sync.

**References:** [99-literatura.tex](latex/chapters/99-literatura.tex) is the only bibliography
(hand-formatted `thebibliography`, no BibTeX), in the ETF style (Prezime Ime, "Naslov: podnaslov,"
izdanje, izdavač, mesto, godina; journals add vol/issue/pp; web adds URL + access date), ordered by
citation order.

## Status

Source of truth is the LaTeX projects: `latex-sr/` (Serbian, main) and `latex/` (English). Both are
the revised edition; `defended/` is the frozen defended text.

| Part | Written (EN) | Translated (SR) |
|---|---|---|
| Naslovna, sažetak | ☑ | ☑ |
| Skraćenice | ☑ | ☑ |
| 1 Uvod | ☑ | ☑ |
| 2 Pregled | ☑ | ☑ |
| 3 Implementacija | ☑ | ☑ |
| 4 Analiza | ◐ | ◐ |
| 5 Zaključak | ☑ | ☑ |

(◐ Ch4: perf and register numbers come from the baselines present in the pinned engine
revision, captured earlier (revisions listed in the chapter); quality scores, sweeps and figures are
those of the defended edition until a GPU run. The Serbian text awaits the author's
reading.)

## Open logistics (from Đukić's email)

- Pick a formal mentor (professor with a PhD).
- Find the prodekan's email with the master-rad deadlines (prijava teme, predaja, ...).
- Meeting with Đukić 21.08. or later for open questions.
- RG2: defend both domaći; no seminarski needed since the master covers it.
