#!/usr/bin/env python3
"""Report body pages of a built PDF that are less than a third full, and keywords off their abstract's page.

A forced page break (or an unbreakable block that does not fit) leaves a nearly blank page that
pdflatex never warns about. Checked: every page from the first chapter on, except the last page of a
chapter or appendix (the next page opens a new one) and the last page of the document.

"Full" is the height covered by ink, page number excluded, relative to the tallest text block in the
document. Gaps up to MAX_GAP (paragraph, heading and float spacing) count as covered.

Each of the two abstracts before chapter 1 (both editions have an English and a Serbian one) must hold
its heading and its keywords on one page: the keywords line is on the heading's page, and the next page
opens another abstract or the table of contents, so no wrapped keywords line is left over.

    py check_page_fill.py            # latex/main.pdf
    py check_page_fill.py --sr       # latex-sr/main.pdf

Needs pdfinfo, pdftoppm and pdftotext (poppler; MiKTeX ships them). Exit 1 = a problem was found, or no
check ran.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

DPI = 36
MIN_FILL = 1 / 3
MAX_GAP = 0.05  # of the page height
WHITE = 250
# (abstract heading, keywords label) as `squash` leaves them.
SERBIAN = ("sazetak", "kljucnereci:")
ENGLISH = ("abstract", "keywords:")
CONTENTS = ("sadrzaj", "contents")


def ink_bands(pgm: Path) -> tuple[list[tuple[int, int]], int]:
    """Runs of rows holding ink as (first, last), and the page height in pixels."""
    data = pgm.read_bytes()
    head = re.match(rb"P5\s+(\d+)\s+(\d+)\s+255\s", data)
    if not head:
        raise ValueError(f"not an 8-bit PGM: {pgm.name}")
    width, height = int(head[1]), int(head[2])
    pixels = data[head.end():]
    bands: list[tuple[int, int]] = []
    for y in range(height):
        if min(pixels[y * width:(y + 1) * width]) >= WHITE:
            continue
        if bands and bands[-1][1] == y - 1:
            bands[-1] = (bands[-1][0], y)
        else:
            bands.append((y, y))
    return bands, height


def covered(bands: list[tuple[int, int]], height: int) -> int:
    total, end = 0, None
    for first, last in bands:
        gap = first - end - 1 if end is not None else 0
        total += last - first + 1 + (gap if gap <= MAX_GAP * height else 0)
        end = last
    return total


def run(*cmd: str) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace", check=True).stdout


def squash(line: str) -> str:
    """Lower case without spaces or accents: pdftotext may split an accent from its letter."""
    decomposed = unicodedata.normalize("NFKD", line.lower())
    return "".join(c for c in decomposed if c.isalpha() and c.isascii() or c == ":")


def keyword_problems(sheets: list[list[str]], abstracts: list[tuple[str, str]]) -> list[str]:
    """`sheets` are the squashed, non-empty lines of each page before chapter 1."""
    problems = []
    openers = {heading for heading, _ in abstracts} | set(CONTENTS)
    for heading, label in abstracts:
        head = next((i for i, lines in enumerate(sheets) if heading in lines), None)
        keys = next((i for i, lines in enumerate(sheets)
                     if any(line.startswith(label) for line in lines)), None)
        if head is None or keys is None:
            problems.append(f"no '{heading if head is None else label}' line before chapter 1")
        elif head != keys:
            problems.append(f"'{label}' on sheet {keys + 1}, '{heading}' on sheet {head + 1}")
        elif keys + 1 >= len(sheets) or not openers & set(sheets[keys + 1][:1]):
            problems.append(f"keywords of '{heading}' (sheet {keys + 1}) run onto the next sheet")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sr", action="store_true", help="check the Serbian edition")
    ap.add_argument("pdf", nargs="?", type=Path, help="another PDF to check")
    args = ap.parse_args()
    edition = "latex-sr" if args.sr else "latex"
    pdf = args.pdf or Path(__file__).resolve().parent.parent / edition / "main.pdf"

    try:
        # Lines look like:   12 [ XYZ   71  769 null ] "chapter.1"
        starts = {int(m[1]): m[2] for m in re.finditer(
            r'(?m)^\s*(\d+) \[.*\] "((?:chapter|appendix)\*?\.[^"]*)"', run("pdfinfo", "-dests", str(pdf)))}
        first = next((page for page, name in sorted(starts.items()) if name == "chapter.1"), None)
        if first is None:
            print(f"page fill: no chapter.1 destination in {pdf}")
            return 1
        with tempfile.TemporaryDirectory() as tmp:
            run("pdftoppm", "-gray", "-r", str(DPI), "-f", str(first), str(pdf), f"{tmp}/p")
            images = sorted(Path(tmp).glob("p-*.pgm"), key=lambda f: int(f.stem.split("-")[-1]))
            pages = {int(f.stem.split("-")[-1]): ink_bands(f) for f in images}
        # The pages before chapter 1; the table of contents is the successor of the last abstract.
        text = run("pdftotext", "-enc", "UTF-8", "-l", str(first - 1), str(pdf), "-")
        sheets = [[q for q in map(squash, sheet.splitlines()) if q] for sheet in text.split("\f")[:first - 1]]
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"page fill: could not read {pdf}: {error}")
        return 1
    if not pages:
        print(f"page fill: no pages rendered from {pdf}")
        return 1

    # The lowest band is the page number.
    body = {page: (bands[:-1], height) for page, (bands, height) in pages.items()}
    full = max((b[-1][1] for b, _ in body.values() if b), default=0) - min(
        (b[0][0] for b, _ in body.values() if b), default=0) + 1
    last = max(body)
    thin = []
    for page, (bands, height) in sorted(body.items()):
        if page == last or page + 1 in starts:
            continue
        fill = covered(bands, height) / full
        if fill < MIN_FILL:
            thin.append(f"sheet {page} ({fill:.0%})")
    print(f"page fill: {len(body)} body pages, under a third full: {', '.join(thin) or 'none'}")
    abstracts = [SERBIAN, ENGLISH]  # both editions carry both
    split = keyword_problems(sheets, abstracts)
    print(f"keywords: {len(abstracts)} abstract(s), {'; '.join(split) or 'each on one sheet with its keywords'}")
    return 1 if thin or split else 0


if __name__ == "__main__":
    sys.exit(main())
