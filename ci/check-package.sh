#!/usr/bin/env bash
# The checks of the CI templates and the git hook. Run from the root of the repository:
#   bash tools/stratamap/ci/check-package.sh verify | export | lint | outputs [--no-mermaid]
# It checks every package folder that exists (docs/architecture-layers, and docs/arquitectura-por-capas, the name used
# before 1.0.0) and fails when there is none, or when there is something it would skip.
set -euo pipefail
TOOLS="${TOOLS:-tools/stratamap/scripts}"
paso="${1:-}"; [ $# -gt 0 ] && shift
fallar() { echo "FAIL: $1" >&2; exit 1; }
case "$paso" in verify|export|lint|outputs) ;; *) fallar "use: check-package.sh verify|export|lint|outputs" ;; esac

hay=0
for P in docs/architecture-layers docs/arquitectura-por-capas; do
  [ -e "$P" ] || [ -L "$P" ] || continue
  hay=1
  # find does not follow links: a linked folder would be skipped, and the check would pass without looking at it
  [ ! -L "$P" ] && [ -z "$(find "$P" -type l)" ] || fallar "$P has symbolic links: nothing behind them is checked"
  case "$paso" in
    verify) python3 -I "$TOOLS/verify_package.py" "$P" --source . ;;
    outputs) python3 -I "$TOOLS/verify_outputs.py" "$P" "$@" ;;
    export|lint)
      # a model is wherever there is a workspace.dsl, whatever the folder is called (diagrams/, diagramas/)
      while IFS= read -r -d '' j; do
        m="$(dirname "$j")"; [ "$(basename "$m")" != json ] || m="$(dirname "$m")"
        [ -f "$m/workspace.dsl" ] || fallar "$j has no workspace.dsl: it cannot be checked against its model"
      done < <(find "$P" -name workspace.json -print0)
      while IFS= read -r -d '' dsl; do
        m="$(dirname "$dsl")"
        if [ "$paso" = export ]; then
          python3 -I "$TOOLS/export_structurizr.py" "$m" </dev/null
        else
          j="$m/json/workspace.json"; [ -f "$j" ] || j="$m/workspace.json"
          [ -f "$j" ] || fallar "$m has a model that was never exported"
          python3 -I "$TOOLS/lint_diagrams.py" structurizr "$j" </dev/null
        fi
      done < <(find "$P" -name workspace.dsl -print0)
      if [ "$paso" = export ]; then
        git add --intent-to-add -- "$P"   # so that new, uncommitted exports also count
        git diff --exit-code -- "$P"
      fi ;;
  esac
done
[ "$hay" = 1 ] || fallar "there is no documentation package (docs/architecture-layers or docs/arquitectura-por-capas)"
