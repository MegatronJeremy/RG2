#!/usr/bin/env python3
"""Run every mechanical check on the thesis and report one verdict.

These checks were eight separate commands run by hand, which meant "is the thesis clean" depended on
remembering all of them. Each one here is objective (a build result, a count, a diff against
generated data), so none of them churns: a green run today stays green unless something actually
changes. Judgement calls (is this paragraph clear, is this claim too strong) are deliberately NOT
here, since those cannot be automated and re-litigating them is what makes a review loop endless.

    py check_thesis.py            # everything
    py check_thesis.py --fast     # skip the pdflatex passes

Both run the tools' own tests (test_*.py). A test file that needs a Python package from
TEST_PACKAGES which is not installed is listed as SKIP; any other failure fails the run.

Exit 0 = all gates pass. Exit 1 = at least one failed.

Four of the generator gates read the engine's baselines, so they need the submodule:
git submodule update --init master-rad/Snowstorm-Engine
CI (thesis-pdf) runs --fast; its Python needs Pillow, numpy and flip_evaluator for gen_flip_compare
and the tests.
"""
from __future__ import annotations

import argparse
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
LATEX = TOOLS.parent / "latex"
CHAPTERS = LATEX / "chapters"
# Serbian is the main edition and may differ from latex/ in structure and text, so every text check
# runs on each edition by itself.
EDITIONS = ("latex", "latex-sr")
GENERATORS = ["gen_perf_tables", "gen_quality_tables", "gen_shader_tables", "gen_perf_plots",
              "gen_flip_compare"]
# gen_flip_compare reads only the committed figures; the others read the engine submodule.
ENGINE_SCRIPTS = TOOLS.parents[1] / "Snowstorm-Engine" / "Scripts"
NEEDS_ENGINE = set(GENERATORS) - {"gen_flip_compare"}

# Third-party packages whose absence skips a test file instead of failing it.
TEST_PACKAGES = {"PIL", "flip_evaluator", "matplotlib", "numpy"}

# ok is None for a skipped check.
results: list[tuple[str, bool | None, str]] = []


def record(name: str, ok: bool | None, detail: str = "") -> None:
    results.append((name, ok, detail))


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def check_build(edition: str) -> None:
    """Three pdflatex passes, then read the log, not the console.

    The second resolves cross-references and fills the contents list. A contents list longer than
    one page then shifts the front matter, so only the third prints the right page numbers.
    """
    root = TOOLS.parent / edition
    env = None
    if edition == "latex-sr":
        # etf.cls, figures/ and data/ are shared with latex/; the trailing separator keeps TeX's path.
        env = {**os.environ, "TEXINPUTS": os.pathsep.join([".", "../latex", ""])}
    lists = [root / f"main{ext}" for ext in (".toc", ".lof", ".lot")]

    def read_lists() -> list[bytes]:
        return [f.read_bytes() if f.exists() else b"" for f in lists]

    for i in (1, 2, 3):
        if i == 3:
            before_last = read_lists()
        code, out = run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], root, env)
        if code != 0:
            # A PDF viewer holding main.pdf open makes pdflatex fail to write it, which looks
            # identical to a broken document from the exit code alone. It is the normal case while
            # the thesis is being read, so name it rather than sending the reader after a LaTeX
            # error that is not there.
            if "can't write on file" in out or "cannot write on file" in out:
                # The aborted run also leaves a half-written main.aux, which makes the NEXT build
                # fail on a bogus undefined control sequence pointing into the aux rather than the
                # source. Clear it here so the lock costs one message instead of a second hunt.
                for ext in (".aux", ".toc", ".lof", ".lot", ".out"):
                    (root / f"main{ext}").unlink(missing_ok=True)
                record(f"pdflatex ({edition})", False,
                       "main.pdf is LOCKED (close your PDF viewer). The document is fine; "
                       "stale aux files cleared, so just re-run")
            else:
                record(f"pdflatex pass {i} ({edition})", False, f"exit {code}")
            return
    record(f"pdflatex 3 passes ({edition})", True, "exit 0")
    # The PDF prints the lists as the previous pass wrote them: a change here means stale numbers.
    moved = [f.name for f, old, new in zip(lists, before_last, read_lists()) if old != new]
    record(f"contents and lists settled ({edition})", not moved, ", ".join(moved) or "clean")

    log = io.open(root / "main.log", encoding="utf-8", errors="replace").read()
    errs = re.findall(r"(?m)^! .*", log)
    undef = re.findall(r"(?i)undefined (reference|citation)", log)
    over = re.findall(r"Overfull", log)
    record(f"no LaTeX errors ({edition})", not errs, f"{len(errs)} found")
    record(f"no undefined refs/cites ({edition})", not undef, f"{len(undef)} found")
    record(f"no overfull boxes ({edition})", not over, f"{len(over)} found")
    # A forced break leaves a nearly blank page that the log never mentions.
    check_subscript(f"no near-empty body pages ({edition})", "check_page_fill.py",
                    ["--sr"] if edition == "latex-sr" else [])


def bibliography(edition: str) -> list[str]:
    """latex-sr/ cites in its own chapter order, so it has its own list (same entries)."""
    f = TOOLS.parent / edition / "chapters" / "99-literatura.tex"
    return re.findall(r"\\bibitem\{([^}]+)\}", io.open(f, encoding="utf-8").read())


def check_citations(edition: str) -> None:
    """Every \\bibitem cited and every \\cite defined. LaTeX warns about the second, never the first."""
    root = TOOLS.parent / edition
    bib = set(bibliography(edition))
    cited: set[str] = set()
    for f in list((root / "chapters").glob("*.tex")) + [root / "main.tex"]:
        for group in re.findall(r"\\cite\{([^}]*)\}", io.open(f, encoding="utf-8").read()):
            cited |= {c.strip() for c in group.split(",") if c.strip()}
    record(f"no uncited bibitems ({edition})", not (bib - cited), ", ".join(sorted(bib - cited)) or "clean")
    record(f"no missing bibitems ({edition})", not (cited - bib), ", ".join(sorted(cited - bib)) or "clean")


def check_same_entries() -> None:
    """The two lists may differ in order only."""
    f = "chapters/99-literatura.tex"
    a, b = (sorted(x.strip() for x in re.split(r"(?=\\bibitem\{)|\\end\{thebibliography\}",
            io.open(TOOLS.parent / e / f, encoding="utf-8").read()) if x.startswith("\\bibitem"))
            for e in EDITIONS)
    record("both bibliographies have the same entries", a == b, "clean" if a == b else "entries differ")


def check_citation_order() -> None:
    """The ETF format numbers references by first citation. Nothing sorts the hand-written list, so
    LaTeX prints whatever order it is in. Each edition is checked against its own list."""
    for edition in ("latex", "latex-sr"):
        root = TOOLS.parent / edition
        bib = bibliography(edition)
        order: list[str] = []
        # Chapter files carry their number, so sorting by name is document order.
        for f in sorted((root / "chapters").glob("0*.tex")):
            text = re.sub(r"(?<!\\)%.*", "", io.open(f, encoding="utf-8").read())
            for group in re.findall(r"\\cite\{([^}]*)\}", text):
                order += [k for k in map(str.strip, group.split(",")) if k and k not in order]
        off = next((f"[{i}] is {b}, cited there: {c}"
                    for i, (b, c) in enumerate(zip(bib, order), 1) if b != c), "")
        record(f"bibliography in citation order ({edition})", bib == order, off or
               ("clean" if bib == order else f"{len(bib)} entries, {len(order)} cited"))


def check_captions(edition: str) -> None:
    """A float with no short caption puts its whole paragraph in the List of Figures."""
    bare = 0
    for f in (TOOLS.parent / edition / "chapters").glob("*.tex"):
        bare += len(re.findall(r"\\caption\{", io.open(f, encoding="utf-8").read()))
    record(f"all captions have a short form ({edition})", bare == 0, f"{bare} without")


def check_emdash(edition: str) -> None:
    root = TOOLS.parent / edition
    hits = []
    for f in list((root / "chapters").glob("*.tex")) + [root / "main.tex"]:
        n = io.open(f, encoding="utf-8").read().count("\u2014")
        if n:
            hits.append(f"{f.name}:{n}")
    record(f"no em-dashes ({edition})", not hits, ", ".join(hits) or "clean")


def check_conflict_markers(edition: str) -> None:
    """A marker left by a merge is ordinary text to the other gates. Listings are scanned too: a marker
    there would be printed, and none of them has a line that starts like one."""
    root = TOOLS.parent / edition
    hits = [f"{f.relative_to(TOOLS.parent).as_posix()}:{n}"
            for f in sorted(root.rglob("*.tex"))
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1)
            if line.startswith(("<<<<<<<", "=======", ">>>>>>>"))]
    record(f"no merge conflict markers ({edition})", not hits, ", ".join(hits) or "clean")


def check_subscript(name: str, script: str, args: list[str] | None = None) -> None:
    code, out = run([sys.executable, script, *(args or [])], TOOLS)
    record(name, code == 0, out.strip().splitlines()[-1] if out.strip() else f"exit {code}")


def modern_python() -> str:
    """The engine's rga-occupancy.py, which gen_shader_tables imports, needs Python 3.10+."""
    if sys.version_info >= (3, 10):
        return sys.executable
    for minor in (13, 12, 11, 10):
        found = shutil.which(f"python3.{minor}")
        if found:
            return found
    return sys.executable


def check_generators() -> None:
    for g in GENERATORS:
        if g in NEEDS_ENGINE and not ENGINE_SCRIPTS.is_dir():
            # A failure, not a skip: a run that compared nothing must not read as clean.
            record(f"{g} in sync", False, "NOT CHECKED: submodule master-rad/Snowstorm-Engine is not checked out")
            continue
        python = modern_python() if g == "gen_shader_tables" else sys.executable
        code, out = run([python, f"{g}.py", "--check"], TOOLS)
        # The generator's own last line tells stale output from a missing module or baseline.
        last = out.strip().splitlines()[-1] if out.strip() else f"exit {code}"
        record(f"{g} in sync", code == 0, "" if code == 0 else last)


def check_tool_tests() -> None:
    """A test of its own per file, so that one broken import cannot hide the others."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    for f in sorted(TOOLS.glob("test_*.py")):
        name = f"tool test {f.name}"
        code, out = run([sys.executable, f.name], TOOLS, env)
        ran = re.search(r"(?m)^Ran (\d+) tests?", out)
        if code == 0:
            skipped = re.search(r"(?m)^OK \(.*skipped=(\d+)", out)
            detail = f"{ran[1]} tests" if ran else "OK"
            record(name, True, detail + (f", {skipped[1]} skipped" if skipped else ""))
            continue
        missing = re.search(r"ModuleNotFoundError: No module named '(\w+)", out)
        # Only an import that stops the whole file: after "Ran N tests" some test has really failed.
        if (not ran and missing and missing[1] in TEST_PACKAGES
                and importlib.util.find_spec(missing[1]) is None):
            record(name, None, f"NOT RUN: {missing[1]} is not installed")
            continue
        print(f"--- {f.name} failed (exit {code}) ---\n{out.rstrip()}")
        record(name, False, f"exit {code}, output above")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="skip the pdflatex passes")
    args = ap.parse_args()

    check_citation_order()
    check_same_entries()
    for edition in EDITIONS:
        check_conflict_markers(edition)
        if not args.fast:
            check_build(edition)
        check_citations(edition)
        check_captions(edition)
        check_emdash(edition)
        flag = ["--sr"] if edition == "latex-sr" else []
        check_subscript(f"all refs have a label ({edition})", "check_refs.py", [*flag, "--refs-only"])
        check_subscript(f"float labels all referenced ({edition})", "check_float_refs.py", flag)
        check_subscript(f"no stray control chars ({edition})", "scan_control_chars.py", flag)
        check_subscript(f"abbreviations sorted ({edition})", "check_abbrev_order.py", flag)
    check_generators()
    check_tool_tests()

    width = max(len(n) for n, _, _ in results)
    for name, ok, detail in results:
        state = "SKIP" if ok is None else "PASS" if ok else "FAIL"
        print(f"  {state}  {name:<{width}}  {detail}")
    failed = [n for n, ok, _ in results if ok is False]
    skipped = [n for n, ok, _ in results if ok is None]
    print(f"\n{len(results) - len(failed) - len(skipped)}/{len(results)} gates pass")
    if skipped:
        print("SKIPPED: " + ", ".join(skipped))
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1

    # Advisory, never gated: legitimate serial-list semicolons exist, so a count is information
    # rather than a verdict, and gating it would force bad rewrites of correct lists.
    code, out = run([sys.executable, "scan_semicolons.py"], TOOLS)
    tail = out.strip().splitlines()[-1] if out.strip() else ""
    print(f"(advisory) {tail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
