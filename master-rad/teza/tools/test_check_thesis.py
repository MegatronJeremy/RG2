#!/usr/bin/env python3
"""Check the merge conflict marker gate of check_thesis.py; exits non-zero on failure.

    py test_check_thesis.py
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import check_thesis

CLEAN = "text\n% =======\n  <<<<<<< indented\na ======= b\n"
CONFLICT = "text\n<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> branch\n"


def gate(edition: str) -> tuple[bool, str]:
    check_thesis.results.clear()
    check_thesis.check_conflict_markers(edition)
    [(_, ok, detail)] = check_thesis.results
    return ok, detail


def main() -> int:
    for edition in check_thesis.EDITIONS:  # the committed sources
        ok, detail = gate(edition)
        assert ok, detail

    real_tools = check_thesis.TOOLS
    with tempfile.TemporaryDirectory() as tmp:
        check_thesis.TOOLS = Path(tmp) / "tools"
        try:
            for edition in check_thesis.EDITIONS:
                chapters = Path(tmp) / edition / "chapters"
                chapters.mkdir(parents=True)
                (chapters / "01-a.tex").write_text(CLEAN, encoding="utf-8")
                assert gate(edition) == (True, "clean"), check_thesis.results

                # CRLF, as a checkout on Windows has; main.tex and data/ are .tex files too.
                for name in ("main.tex", "chapters/01-a.tex", "data/t.tex"):
                    f = Path(tmp) / edition / name
                    f.parent.mkdir(exist_ok=True)
                    f.write_bytes(CONFLICT.replace("\n", "\r\n").encode())
                    ok, detail = gate(edition)
                    assert not ok and detail == ", ".join(f"{edition}/{name}:{n}" for n in (2, 4, 6)), detail
                    f.write_text(CLEAN, encoding="utf-8")
        finally:
            check_thesis.TOOLS = real_tools

    print("test_check_thesis: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
