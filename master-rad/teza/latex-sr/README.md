# latex-sr: srpsko izdanje teze (glavno)

Glavno izdanje teze; strukturom i tekstom sme da se razlikuje od engleskog u `../latex/`. Termini: `../glossary.md`.

- Deli sa `../latex/`: `etf.cls`, `LogoETF.png`, `figures/` (osim slika sa tekstom), `data/` (makroi brojeva i tabele). Brojevi se ne kucaju u tekstu, uvek makro.
- `data/` ovde drži samo generisane fajlove koji sadrže reči (zaglavlja, nazivi redova, oznake na grafiku). Zbog `TEXINPUTS=.:../latex:` imaju prednost nad istoimenim u `../latex/data/`. Ne menjaju se ručno: `tools/gen_*.py` ih piše zajedno sa engleskim, a termini su u `tools/sr_terms.py`.
- `figures/` ovde drži samo slike sa tekstom (`omm_classify.png`, piše je `tools/gen_omm_figure.py`); ostale dolaze iz `../latex/figures/`.
- Poglavlja: uvod, pregled literature, metodologija, realizacija, rezultati i diskusija, zaključak (`01` do `06`), pa prilozi (`07` do `09`; `09` je tabela podešavanja iz glave 4).
- `chapters/99-literatura.tex` ima iste stavke kao u `../latex/`, redom prvog citiranja u ovom izdanju. Nova ili ispravljena stavka se unosi u oba; `check_thesis.py` to proverava.

## Build

```
cd master-rad/teza/latex-sr
TEXINPUTS=.:../latex: pdflatex -interaction=nonstopmode -halt-on-error main.tex   # 3x: tek treći prolaz daje tačne brojeve strana uvodnog dela u sadržaju
```

Potreban je TeX Live sa srpskim babel-om (Debian: `texlive-lang-cyrillic` i `texlive-lang-european`, uz `texlive-latex-extra`, `texlive-pictures`, `texlive-science`); bez toga `babel` javlja `Unknown option 'serbian'`. Lokalno nema pdflatex u WSL-u, pa je build proveren u Daytona sandboxu (Debian, TeX Live iz apt-a).

Putanja `../latex` je nerekurzivna namerno: `main.tex` i `chapters/` postoje u oba foldera, pa bi rekurzivna putanja učitala englesku verziju.

## Provere

Iz `master-rad/teza/`: `py tools/check_thesis.py` pokreće sve provere nad oba izdanja (`--fast` preskače pdflatex). Pojedinačno: `py tools/<alat> --sr` za `check_refs.py`, `check_float_refs.py`, `check_abbrev_order.py` i `scan_control_chars.py`. Svako izdanje se proverava samo za sebe: labela ili citat iz drugog se ne računa. `check_translation_parity.py` poredi EN i SR: pokreće se ručno, nije deo `check_thesis.py`, i razlika sama po sebi nije greška u srpskom izdanju.

## Poznata ograničenja

- Reči iz generisanih makroa (`\perfTopEffect*`, `\perfUnresolved*`) prevodi `main.tex` (`\srTrOne`, `\srTrPair`); engleski oblik ostaje u `\perf...En`. Nov naziv efekta u generatoru traži red u `\srTrOne`.
- Decimalni znak u generisanim brojevima je tačka; zarez bi zahtevao izmenu `tools/gen_*.py`.
- Tekst nije pregledao Vuk; kalkovi se ne mogu proveriti alatom.
