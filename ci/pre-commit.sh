#!/usr/bin/env bash
# Git hook: install with   cp tools/stratamap/ci/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
# Runs the package checks only when something under the documentation package is staged.
# The package folder is docs/architecture-layers (or docs/arquitectura-por-capas, the name used before 1.0.0).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
# no pipe here: with pipefail a long list, or a quoted name with an accent, made the hook skip in silence
# the options keep a submodule set to `ignore = all`, or a sparse index, from hiding a staged change
git -c index.sparse=false diff --cached --quiet --ignore-submodules=none -- docs/architecture-layers docs/arquitectura-por-capas && exit 0
# a submodule would be an empty folder in the copy below, so a package with one cannot be checked (no pipe: see above)
entradas="$(git ls-files --stage -- docs/architecture-layers docs/arquitectura-por-capas)"
salto=$'\n'
case "$salto$entradas" in
  *"${salto}160000 "*) echo "pre-commit: the documentation package holds a submodule, which is not checked." >&2; exit 1 ;;
esac
# with working-tree-encoding the copy would not hold what is committed; attributes of the folder and of the index count
for origen in "" --cached; do
  atributos="$(git ls-files -- docs/architecture-layers docs/arquitectura-por-capas | git check-attr $origen --stdin working-tree-encoding)"
  while IFS= read -r linea; do
    case "$linea" in
      ''|*": unspecified"|*": unset") ;;
      *) echo "pre-commit: a file of the documentation package has working-tree-encoding, which is not checked." >&2; exit 1 ;;
    esac
  done <<<"$atributos"
done
# what is checked is what is about to be committed, not the working folder: a copy of the index, sources included
tools="${TOOLS:-tools/stratamap/scripts}"
case "$tools" in /*) ;; *) tools="$PWD/$tools" ;; esac
C="$PWD/tools/stratamap/ci/check-package.sh"
copia="$(mktemp -d)"
trap 'rm -rf "$copia"' EXIT
git checkout-index --all --ignore-skip-worktree-bits --prefix="$copia/"
cd "$copia"
# every package folder that exists is checked; if none does (the whole package was staged for deletion), this fails
TOOLS="$tools" bash "$C" verify || { echo "pre-commit: the documentation package does not pass verification." >&2; exit 1; }
# without `npm ci` in mermaid-check/ the SVG files are still checked, and a package with Mermaid fails saying so
TOOLS="$tools" bash "$C" outputs || { echo "pre-commit: the exported outputs do not pass verification." >&2; exit 1; }
