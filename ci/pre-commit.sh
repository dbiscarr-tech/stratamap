#!/usr/bin/env bash
# Git hook: install with   cp tools/stratamap/ci/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
# Runs the package checks only when something under docs/arquitectura-por-capas/ is staged.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
# no pipe here: with pipefail a long list, or a quoted name with an accent, made the hook skip in silence
git diff --cached --quiet -- docs/arquitectura-por-capas && exit 0
T=tools/stratamap/scripts
python3 -I "$T/verificar_paquete.py" docs/arquitectura-por-capas --fuente . || { echo "pre-commit: el paquete de documentación no pasa la verificación." >&2; exit 1; }
# without `npm install` in mermaid-check/ the SVG files are still checked, and a package with Mermaid fails saying so
python3 -I "$T/verificar_salidas.py" docs/arquitectura-por-capas || { echo "pre-commit: las salidas no pasan la verificación." >&2; exit 1; }
