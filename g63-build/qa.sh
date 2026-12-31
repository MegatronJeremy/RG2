set -u
sudo -n true 2>/dev/null && SUDO=sudo || SUDO=
$SUDO apt-get update -qq >/dev/null 2>&1
DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq --no-install-recommends texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended texlive-pictures texlive-lang-cyrillic texlive-lang-other lmodern cm-super poppler-utils >/tmp/apt.log 2>&1; echo "apt exit $?"
pip install -q pillow numpy flip-evaluator==1.7 2>&1 | tail -2
git clone -q https://github.com/MegatronJeremy/RG2 r || exit 9
cd r && git checkout -q 666d813 && git submodule update --init -q || exit 9
build() { for e in latex latex-sr; do (cd master-rad/teza/$e; for p in 1 2 3; do TEXINPUTS=.:../latex: pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null || { echo "BUILD FAIL $e"; tail -30 main.log; exit 1; }; done; grep -E "LaTeX Warning: (Reference|Citation) |There were undefined|multiply.defined" main.log; grep "Output written" main.log; pdftotext -layout main.pdf ../$e.$1.txt); done; }
build base; git apply ../g63.patch; git diff --stat; build new
python3 - <<'P'
for n in ('latex','latex-sr'):
    a,b=[open(f'master-rad/teza/{n}.{k}.txt').read().split('\f') for k in ('base','new')]
    d=[i+1 for i in range(max(len(a),len(b))) if i>=len(a) or i>=len(b) or a[i]!=b[i]]
    print(n,'pages',len(a),len(b),'changed pdf pages',d)
    import difflib
    for i in d: print('\n'.join(difflib.unified_diff(a[i-1].splitlines(),b[i-1].splitlines(),lineterm='',n=0)))
P
python3 master-rad/teza/tools/check_thesis.py --fast | tail -8
python3 master-rad/teza/tools/check_page_fill.py | tail -3; python3 master-rad/teza/tools/check_page_fill.py --sr | tail -3
