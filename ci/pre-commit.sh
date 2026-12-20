#!/usr/bin/env bash
# Git hook: install with   cp tools/documentar-heredado/ci/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
# Runs the package checks only when something under docs/arquitectura/ is staged.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git diff --cached --name-only | grep -q '^docs/arquitectura/' || exit 0
T=tools/documentar-heredado/scripts
python3 -I "$T/verificar_paquete.py" docs/arquitectura --fuente . || { echo "pre-commit: el paquete de documentación no pasa la verificación." >&2; exit 1; }
if [ -d "$T/mermaid-check/node_modules" ]; then
  python3 -I "$T/verificar_salidas.py" docs/arquitectura || { echo "pre-commit: las salidas no pasan la verificación." >&2; exit 1; }
fi
