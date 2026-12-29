#!/usr/bin/env bash
# The checks of the CI templates and the git hook. Run from the root of the repository:
#   bash tools/stratamap/ci/check-package.sh verify | export | lint | outputs [--no-mermaid]
# It checks every package folder that exists (docs/architecture-layers, and docs/arquitectura-por-capas, the name used
# before 1.0.0) and fails when there is none, or when there is something it cannot check.
set -euo pipefail
TOOLS="${TOOLS:-tools/stratamap/scripts}"
paso="${1:-}"; [ $# -gt 0 ] && shift
# names come from the repository being checked: they must not start a CI logging command
fallar() {
  local m="${1//[[:cntrl:]]/?}" dos='##'
  while [[ $m == *"$dos"* ]]; do m="${m//"$dos"/# #}"; done
  printf 'FAIL: %s\n' "$m" >&2; exit 1
}
# the same for the output of git, which keeps its lines; the prefix keeps «::» from ever starting one
neutralizar() { LC_ALL=C tr '\r' '?' | LC_ALL=C sed -e ':a' -e 's/##/# #/' -e 'ta' -e 's/^/diff: /'; }
case "$paso" in verify|export|lint|outputs) ;; *) fallar "use: check-package.sh verify|export|lint|outputs" ;; esac
for c in find git python3 mktemp; do command -v "$c" >/dev/null || fallar "$c is missing"; done
# every list goes through a file, so that a failing find stops the check instead of shortening the list
lista="$(mktemp)" || fallar "no temporary file"
trap 'rm -f "$lista"' EXIT
buscar() { find "$@" >"$lista" || fallar "the package could not be read completely"; }

hay=0
for P in docs/architecture-layers docs/arquitectura-por-capas; do
  [ -e "$P" ] || [ -L "$P" ] || continue
  hay=1
  [ ! -L "$P" ] || fallar "$P has symbolic links: nothing behind them is checked"
  # find does not follow links: a linked folder would be skipped, and the check would pass without looking at it
  buscar "$P" -type l
  [ ! -s "$lista" ] || fallar "$P has symbolic links: nothing behind them is checked"
  # with working-tree-encoding the files read here are not the ones git keeps. The hook runs this on a copy of the
  # index, without .git, after making the same check itself.
  if [ -e .git ]; then
    git ls-files -z -- "$P" | git check-attr -z --stdin working-tree-encoding >"$lista" || fallar "git could not read the attributes of $P"
    while IFS= read -r -d '' ruta && IFS= read -r -d '' _ && IFS= read -r -d '' valor; do
      case "$valor" in unspecified|unset) ;; *) fallar "$ruta has working-tree-encoding: what is checked would not be what is committed" ;; esac
    done <"$lista"
  fi
  case "$paso" in
    verify) python3 -I "$TOOLS/verify_package.py" "$P" --source . ;;
    outputs) python3 -I "$TOOLS/verify_outputs.py" "$P" "$@" ;;
    export|lint)
      # what was exported must still have its model, or nothing would be compared with it
      buscar "$P" '(' -name workspace.json -o -name 'structurizr-*.svg' -o -name 'structurizr-*.puml' -o -name 'structurizr-*.mmd' ')' -print0
      while IFS= read -r -d '' s; do
        m="${s%/*}"; case "${m##*/}" in json|puml|mermaid) m="${m%/*}" ;; esac
        [ -f "$m/workspace.dsl" ] || fallar "$s has no workspace.dsl: it cannot be checked against its model"
      done <"$lista"
      # a .dsl that no workspace.dsl covers would be read by no step: a renamed model would pass. Partial: a fragment
      # for !include cannot be told from a renamed model by its name, so one under the folder of a workspace.dsl passes,
      # and a model renamed to another extension is not seen when no file with an exported name is left
      buscar "$P" -iname '*.dsl' -print0
      while IFS= read -r -d '' dsl; do
        m="${dsl%/*}"
        # find compares the real names, also on a file system that ignores case
        until [ -n "$(find "$m" -maxdepth 1 -type f -name workspace.dsl)" ]; do
          [ "$m" != "$P" ] || fallar "$dsl has no workspace.dsl in its folder or above: no step would check it"
          m="${m%/*}"
        done
      done <"$lista"
      # a model is wherever there is a workspace.dsl, whatever the folder is called (diagrams/, diagramas/)
      buscar "$P" -name workspace.dsl -print0
      [ -s "$lista" ] || echo "No diagram model in $P: nothing to $paso."
      while IFS= read -r -d '' dsl; do
        m="${dsl%/*}"
        if [ "$paso" = export ]; then
          python3 -I "$TOOLS/export_structurizr.py" "$m" </dev/null
        else
          j="$m/json/workspace.json"; [ -f "$j" ] || j="$m/workspace.json"
          [ -f "$j" ] || fallar "$m has a model that was never exported"
          python3 -I "$TOOLS/lint_diagrams.py" structurizr "$j" </dev/null
        fi
      done <"$lista"
      if [ "$paso" = export ]; then
        # an ignored output would be neither committed nor compared
        ignorados="$(git ls-files --others --ignored --exclude-standard -- ":(glob)$P/**/*.svg" ":(glob)$P/**/*.puml" \
          ":(glob)$P/**/*.mmd" ":(glob)$P/**/workspace.json")" || fallar "git could not list the ignored files"
        [ -z "$ignorados" ] || fallar "git ignores exported files, so they are not committed: ${ignorados%%$'\n'*}"
        git add --intent-to-add -- "$P" 2>&1 | neutralizar   # so that new, uncommitted exports also count
        git diff --no-color --exit-code -- "$P" 2>&1 | neutralizar  # pipefail keeps the exit code of git
      fi ;;
  esac
done
[ "$hay" = 1 ] || fallar "there is no documentation package (docs/architecture-layers or docs/arquitectura-por-capas)"
