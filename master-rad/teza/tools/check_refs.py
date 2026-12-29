#!/usr/bin/env python3
"""Find unresolved references, diff citations and labels against git HEAD, find uncited bibliography entries.

`thebibliography` silently prints an entry nobody cites, so a trimming pass can orphan a reference
without any LaTeX warning. The undefined-reference check catches the opposite direction only, and needs
a LaTeX build, so the reference check here repeats it from the sources: every \\ref, \\eqref and
\\pageref must name a \\label (or a listing's label=) in the same edition, i.e. in main.tex or a file it
\\inputs.

    py check_refs.py [--sr] [--refs-only]

--sr checks latex-sr/ instead. Each edition stands alone against its own labels and bibliography.
--refs-only runs just the reference check, which does not depend on git (check_thesis.py uses it).
"""
import io
import re
import subprocess
import sys
from pathlib import Path

EN = Path(__file__).resolve().parent.parent / "latex"
SR_MODE = "--sr" in sys.argv
LATEX = EN.parent / "latex-sr" if SR_MODE else EN
REPO = Path(__file__).resolve().parents[3]
CITE = re.compile(r"\\cite\{([^}]*)\}")
LABEL = re.compile(r"\\label\{([^}]*)\}")
BIBITEM = re.compile(r"\\bibitem\{([^}]*)\}")
COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)%.*")
REF = re.compile(r"\\(?:ref|eqref|pageref)\*?\s*\{([^{}]*)\}")
INPUT = re.compile(r"\\(?:input|include)\s*\{([^{}]*)\}")
# The options of a listing; a caption in them may hold braces and brackets.
LISTING = re.compile(r"\\begin\{lstlisting\}\s*\[((?:[^\[\]{}]|\[[^\]]*\]|\{(?:[^{}]|\{[^{}]*\})*\})*)\]")
LISTING_LABEL = re.compile(r"(?<![a-zA-Z])label\s*=\s*\{?([^,{}]+)")
LISTING_BODY = re.compile(r"(\\begin\{lstlisting\}.*?$).*?(\\end\{lstlisting\})", re.M | re.S)


def keys(pattern, text):
    return {k.strip() for group in pattern.findall(text) for k in group.split(",") if k.strip()}


def sources(root, shared):
    """(path, text without comments) of main.tex and every file it \\inputs, recursively.

    A path not found under the edition is looked up in `shared`, as TEXINPUTS=.:../latex does for latex-sr/.
    A file found in neither (glyphtounicode) belongs to the TeX distribution.
    """
    queue, seen = [root / "main.tex"], set()
    while queue:
        f = queue.pop().resolve()
        if f in seen:
            continue
        seen.add(f)
        text = COMMENT.sub(r"\1", f.read_text(encoding="utf-8"))
        yield f, text
        for name in INPUT.findall(text):
            name = name.strip() if Path(name.strip()).suffix else name.strip() + ".tex"
            found = next((d / name for d in (root, shared) if (d / name).is_file()), None)
            if found:
                queue.append(found)


def resolve_refs(root, shared):
    """(referenced names, defined labels) of one edition. Names built from macro arguments are skipped."""
    refs, labels = set(), set()
    for _, text in sources(root, shared):
        for options in LISTING.findall(text):
            labels |= {m.strip() for m in LISTING_LABEL.findall(options)}
        text = LISTING_BODY.sub(r"\1\n\2", text)  # listed code is printed, not run
        labels |= {m.strip() for m in LABEL.findall(text)}
        refs |= {m.strip() for m in REF.findall(text) if "#" not in m and "\\" not in m}
    return refs, labels


def main():
    refs, defined = resolve_refs(LATEX, EN)
    unresolved = sorted(refs - defined)
    summary = f"{len(refs)} referenced names, {len(unresolved)} unresolved"
    if unresolved:
        summary += f" (no \\label in {LATEX.name}/): {', '.join(unresolved)}"
    if "--refs-only" in sys.argv:
        print(summary)
        return 1 if unresolved else 0
    print(summary)

    files = sorted(LATEX.glob("chapters/*.tex")) + [LATEX / "main.tex"]
    cur = "".join(io.open(f, encoding="utf-8").read() for f in files)

    old_parts = []
    for f in files:
        rel = f.relative_to(REPO).as_posix()
        r = subprocess.run(["git", "show", f"HEAD:{rel}"], capture_output=True, text=True, cwd=REPO)
        if r.returncode == 0:
            old_parts.append(r.stdout)
    old = "".join(old_parts)

    cc, oc = keys(CITE, cur), keys(CITE, old)
    cl, ol = keys(LABEL, cur), keys(LABEL, old)
    bib = keys(BIBITEM, io.open(LATEX / "chapters/99-literatura.tex", encoding="utf-8").read())
    problems = len(unresolved)
    for name, s in [("cites dropped since HEAD", oc - cc), ("labels dropped since HEAD", ol - cl),
                    ("UNCITED bibitems", bib - cc), ("cited with no bibitem", cc - bib)]:
        if s:
            print(f"{name}: {sorted(s)}")
            problems += len(s)
    print(f"cites added: {sorted(cc - oc)}") if cc - oc else None
    print(f"{len(cc)} cites, {len(cl)} labels, {len(bib)} bibitems, {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
