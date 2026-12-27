#!/usr/bin/env bash
# Git hook: install with   cp tools/stratamap/ci/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
# Runs the package checks only when something under the documentation package is staged.
# The package folder is docs/architecture-layers (or docs/arquitectura-por-capas, the name used before 1.0.0).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
# no pipe here: with pipefail a long list, or a quoted name with an accent, made the hook skip in silence
git diff --cached --quiet -- docs/architecture-layers docs/arquitectura-por-capas && exit 0
# what is checked is what is about to be committed, not the working folder: a copy of the index, sources included
tools="${TOOLS:-tools/stratamap/scripts}"
case "$tools" in /*) ;; *) tools="$PWD/$tools" ;; esac
C="$PWD/tools/stratamap/ci/check-package.sh"
copia="$(mktemp -d)"
trap 'rm -rf "$copia"' EXIT
git checkout-index --all --prefix="$copia/"
cd "$copia"
# every package folder that exists is checked; if none does (the whole package was staged for deletion), this fails
TOOLS="$tools" bash "$C" verify || { echo "pre-commit: the documentation package does not pass verification." >&2; exit 1; }
# without `npm ci` in mermaid-check/ the SVG files are still checked, and a package with Mermaid fails saying so
TOOLS="$tools" bash "$C" outputs || { echo "pre-commit: the exported outputs do not pass verification." >&2; exit 1; }
