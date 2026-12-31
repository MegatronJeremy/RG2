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

Uses pdfinfo, pdftoppm and pdftotext (poppler; MiKTeX ships them). If any of the three is missing, it
uses Ghostscript (gs) for the page images and text and reads the destinations from the PDF itself
(pdfTeX output only). Exit 1 = a problem was found, or no check ran.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zlib
from pathlib import Path

DPI = 36
MIN_FILL = 1 / 3
MAX_GAP = 0.05  # of the page height
WHITE = 250
# (abstract heading, keywords label) as `squash` leaves them.
SERBIAN = ("sazetak", "kljucnereci:")
ENGLISH = ("abstract", "keywords:")
CONTENTS = ("sadrzaj", "contents")
POPPLER = ("pdfinfo", "pdftoppm", "pdftotext")


def ink_bands(pgm: Path) -> tuple[list[tuple[int, int]], int]:
    """Runs of rows holding ink as (first, last), and the page height in pixels."""
    data = pgm.read_bytes()
    head = re.match(rb"P5\s+(?:#[^\n]*\n\s*)*(\d+)\s+(\d+)\s+255\s", data)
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


def pdf_objects(data: bytes) -> dict[int, bytes]:
    """Object number to body, object streams unpacked. Enough for pdfTeX output, not for any PDF."""
    objects: dict[int, bytes] = {}
    for m in re.finditer(rb"(?m)^(\d+) 0 obj\b(.*?)\bendobj\b", data, re.S):
        body = m[2]
        objects[int(m[1])] = body
        if not re.search(rb"/Type\s*/ObjStm\b", body):
            continue
        head, stream = body.split(b"stream", 1)
        unpacked = zlib.decompressobj().decompress(stream.lstrip(b"\r\n"))
        count, first = (int(re.search(rb"/%s\s+(\d+)" % key, head)[1]) for key in (b"N", b"First"))
        index = [int(n) for n in unpacked[:first].split()[:2 * count]]
        ends = index[3::2] + [len(unpacked) - first]
        for number, start, end in zip(index[::2], index[1::2], ends):
            objects[number] = unpacked[first + start:first + end]
    return objects


def pdf_dests(data: bytes) -> dict[str, int]:
    """Named destination to page number (from 1), as `pdfinfo -dests` lists them."""
    objects = pdf_objects(data)

    def refs(text: bytes) -> list[int]:
        return [int(n) for n in re.findall(rb"(\d+) 0 R", text)]

    catalog = next((b for b in objects.values() if re.search(rb"/Type\s*/Catalog\b", b)), None)
    if catalog is None:
        raise ValueError("no document catalog")
    pages: dict[int, int] = {}
    todo = [int(re.search(rb"/Pages\s+(\d+) 0 R", catalog)[1])]
    while todo:
        number = todo.pop()
        kids = re.search(rb"/Kids\s*\[([^\]]*)\]", objects[number])
        if kids:
            todo.extend(reversed(refs(kids[1])))
        else:
            pages[number] = len(pages) + 1

    dests: dict[str, int] = {}
    for body in objects.values():
        names = re.search(rb"/Names\s*\[(.*)\]", body, re.S)
        for name, number in re.findall(rb"\(((?:chapter|appendix)\*?\.[^)]*)\)\s*(\d+) 0 R",
                                       names[1] if names else b""):
            # The destination is an array, or a dictionary with it under /D; the page comes first.
            target = re.search(rb"\[\s*(\d+) 0 R", objects[int(number)])
            dests[name.decode("latin-1")] = pages[int(target[1])]
    return dests


def read_pdf(pdf: Path, tmp: str) -> tuple[dict[int, str], int | None, list[Path], list[str]]:
    """Destinations by page, the page of chapter 1, images of the pages from it on, text before it."""
    poppler = all(shutil.which(tool) for tool in POPPLER)
    if poppler:
        # Lines look like:   12 [ XYZ   71  769 null ] "chapter.1"
        starts = {int(m[1]): m[2] for m in re.finditer(
            r'(?m)^\s*(\d+) \[.*\] "((?:chapter|appendix)\*?\.[^"]*)"', run("pdfinfo", "-dests", str(pdf)))}
    else:
        starts = {page: name for name, page in pdf_dests(pdf.read_bytes()).items()}
    first = next((page for page, name in sorted(starts.items()) if name == "chapter.1"), None)
    if first is None:
        return starts, None, [], []
    # The pages before chapter 1; the table of contents is the successor of the last abstract.
    if poppler:
        run("pdftoppm", "-gray", "-r", str(DPI), "-f", str(first), str(pdf), f"{tmp}/p")
        images = sorted(Path(tmp).glob("p-*.pgm"), key=lambda f: int(f.stem.split("-")[-1]))
        text = run("pdftotext", "-enc", "UTF-8", "-l", str(first - 1), str(pdf), "-")
        return starts, first, images, text.split("\f")[:first - 1]
    gs = ("gs", "-q", "-dBATCH", "-dNOPAUSE", "-dSAFER")
    # gs numbers its output files from 1 whatever the first page is.
    run(*gs, "-sDEVICE=pgmraw", f"-r{DPI}", "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4",
        f"-dFirstPage={first}", "-o", f"{tmp}/g-%d.pgm", str(pdf))
    images = []
    for f in sorted(Path(tmp).glob("g-*.pgm"), key=lambda f: int(f.stem.split("-")[-1])):
        images.append(f.rename(f.with_name(f"p-{int(f.stem.split('-')[-1]) + first - 1}.pgm")))
    run(*gs, "-sDEVICE=txtwrite", f"-dLastPage={first - 1}", "-o", f"{tmp}/t-%d.txt", str(pdf))
    # gs gives the capital Z with caron of these T1 fonts as U+009A, which would turn SADRZAJ into SADRAJ.
    sheets = [Path(f"{tmp}/t-{n}.txt").read_text(encoding="utf-8", errors="replace").replace("\x9a", "\u017d")
              for n in range(1, first)]
    return starts, first, images, sheets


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
        with tempfile.TemporaryDirectory() as tmp:
            starts, first, images, texts = read_pdf(pdf, tmp)
            if first is None:
                print(f"page fill: no chapter.1 destination in {pdf}")
                return 1
            pages = {int(f.stem.split("-")[-1]): ink_bands(f) for f in images}
        sheets = [[q for q in map(squash, sheet.splitlines()) if q] for sheet in texts]
    except (OSError, ValueError, KeyError, TypeError, zlib.error, subprocess.CalledProcessError) as error:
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
