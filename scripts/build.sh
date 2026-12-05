#!/usr/bin/env bash
# Build PDFs with XeLaTeX (the .tex files locate the bundled fonts/ themselves).
#
#   scripts/build.sh                         # base/resume.tex + base/cv.tex
#   scripts/build.sh applications/<slug>     # resume.tex + cv.tex in that folder (any folder works)
#
# Usually run through `scripts/resume build [APP | base | DIR]`.
#
# Needs: xelatex (TeX Live / MacTeX). The Inter fonts are bundled in ./fonts/.
set -euo pipefail
cd "$(dirname "$0")/.."

command -v xelatex >/dev/null || { echo "xelatex not found. Install TeX Live/MacTeX, or upload to Overleaf (XeLaTeX)."; exit 1; }
[ -f fonts/Inter-Regular.otf ] || echo "warning: fonts/Inter-*.otf missing; falling back to a system-installed Inter" >&2

target="${1:-base}"
files=()
for f in "$target"/resume.tex "$target"/cv.tex; do [ -f "$f" ] && files+=("$f"); done
[ ${#files[@]} -gt 0 ] || { echo "no resume.tex/cv.tex in $target"; exit 1; }

for tex in "${files[@]}"; do
  echo "== $tex"
  for _ in 1 2; do  # second pass resolves "page X of Y"
    # \resumefontdir tells templates where the bundled fonts are, even for a workspace outside this repo
    xelatex -interaction=nonstopmode -halt-on-error -output-directory="$target" \
      "\\def\\resumefontdir{$PWD/fonts/}\\input{$tex}" >/dev/null \
      || { echo "build failed; see ${tex%.tex}.log"; exit 1; }
  done
done
rm -f "$target"/*.{aux,log,out}
echo "done."
