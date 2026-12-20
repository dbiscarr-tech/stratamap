#!/usr/bin/env bash
# Git hook: install with   cp tools/stratamap/ci/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
# Runs the package checks only when something under docs/arquitectura-por-capas/ is staged.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git diff --cached --name-only | grep -q '^docs/arquitectura-por-capas/' || exit 0
T=tools/stratamap/scripts
python3 -I "$T/verificar_paquete.py" docs/arquitectura-por-capas --fuente . || { echo "pre-commit: el paquete de documentación no pasa la verificación." >&2; exit 1; }
if [ -d "$T/mermaid-check/node_modules" ]; then
  python3 -I "$T/verificar_salidas.py" docs/arquitectura-por-capas || { echo "pre-commit: las salidas no pasan la verificación." >&2; exit 1; }
fi
