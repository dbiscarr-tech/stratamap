#!/usr/bin/env bash
# What the action runs (action.yml). The scripts come from the action's own folder, so the repository being checked
# cannot change the checker; the documentation package and the code it cites come from the current folder.
#   STRATAMAP_CHECKS   space-separated: verify outputs lint export (default: verify outputs lint)
#   STRATAMAP_MERMAID  true also parses the Mermaid blocks (needs Node and npm)
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export TOOLS="$AQUI/scripts"  # always overwritten: a TOOLS variable of the caller is ignored
fallar() { echo "FAIL: $1" >&2; exit 1; }
mermaid="${STRATAMAP_MERMAID:-false}"
case "$mermaid" in true|false) ;; *) fallar "mermaid must be true or false" ;; esac
pasos=()
read -r -d '' -a pasos <<<"${STRATAMAP_CHECKS-verify outputs lint}" || true
[ "${#pasos[@]}" -gt 0 ] || fallar "no checks asked for: use verify, outputs, lint or export"
# all of them are validated before the first one runs
for p in "${pasos[@]}"; do
  case "$p" in verify|outputs|lint|export) ;; *) fallar "unknown check '$p': use verify, outputs, lint or export" ;; esac
done
# an option that would be ignored would let the caller believe that something was checked
if [ "$mermaid" = true ]; then
  case " ${pasos[*]} " in *" outputs "*) ;; *) fallar "mermaid is true but checks has no 'outputs', which is what parses Mermaid" ;; esac
fi
for p in "${pasos[@]}"; do
  echo "== stratamap $(cat "$AQUI/VERSION"): $p"
  if [ "$p" = outputs ] && [ "$mermaid" = true ]; then
    (cd "$TOOLS/mermaid-check" && npm ci --ignore-scripts --no-audit --no-fund)
    bash "$AQUI/ci/check-package.sh" outputs
  elif [ "$p" = outputs ]; then
    bash "$AQUI/ci/check-package.sh" outputs --no-mermaid
  else
    bash "$AQUI/ci/check-package.sh" "$p"
  fi
done
