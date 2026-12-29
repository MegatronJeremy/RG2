#!/usr/bin/env python3
"""Check check_refs.py over two tiny temporary editions; exits non-zero on failure.

    py test_check_refs.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parent / "check_refs.py"

MAIN = r"""\input{glyphtounicode}
\input{chapters/01-a}
% \input{chapters/02-unused}
\input{chapters/99-literatura}
"""
CHAPTER = r"""\label{sec:both} \label{eq:e}
\ref{sec:both} \eqref{eq:e} \pageref{lst:code}
\input{data/shared.tex}
\ref{tab:shared}
100\% done \ref{sec:both} % \ref{sec:commented}
\newcommand{\see}[1]{\ref{#1}}
\begin{lstlisting}[float=htbp, caption={Code [x] \`a.}, label={lst:code}]
\ref{sec:listed-code}
\end{lstlisting}
"""


def run(tools: Path, *args: str) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(tools / "check_refs.py"), "--refs-only", *args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        teza = Path(tmp) / "master-rad" / "teza"
        tools = teza / "tools"
        tools.mkdir(parents=True)
        shutil.copy(TOOL, tools)
        for edition in ("latex", "latex-sr"):
            (teza / edition / "chapters").mkdir(parents=True)
            (teza / edition / "main.tex").write_text(MAIN, encoding="utf-8")
            (teza / edition / "chapters" / "01-a.tex").write_text(CHAPTER, encoding="utf-8")
            (teza / edition / "chapters" / "02-unused.tex").write_text(r"\label{sec:unused}", encoding="utf-8")
            (teza / edition / "chapters" / "99-literatura.tex").write_text("", encoding="utf-8")
        # Only latex/ holds the data file; latex-sr/ finds it there, as it does through TEXINPUTS.
        (teza / "latex" / "data").mkdir()
        (teza / "latex" / "data" / "shared.tex").write_text(r"\label{tab:shared}", encoding="utf-8")

        for args in ((), ("--sr",)):
            code, out = run(tools, *args)
            assert code == 0 and "0 unresolved" in out, out

        sr = teza / "latex-sr" / "chapters" / "01-a.tex"
        sr.write_text(CHAPTER + r"\label{sec:ponovljivost}", encoding="utf-8")
        en = teza / "latex" / "chapters" / "01-a.tex"
        en.write_text(CHAPTER + r"\ref{sec:ponovljivost} \ref{sec:unused}", encoding="utf-8")
        code, out = run(tools)
        assert code == 1 and "2 unresolved" in out and "sec:ponovljivost, sec:unused" in out, out
        code, out = run(tools, "--sr")
        assert code == 0, out

    print("test_check_refs: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
