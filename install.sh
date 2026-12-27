#!/usr/bin/env bash
# Installs the stratamap package. Never overwrites another version without --force.
# Usage: install.sh [--dest DIR] [--repo DIR] [--agent LIST] [--dry-run] [--force]
#   --agent: claude (default without --repo), codex, cursor, copilot, gemini, agents, all; with --repo it writes their adapters
#   Spanish aliases: --destino, --agente, --forzar. instalar.sh is a shim that runs this file (kept until 2.0).
set -euo pipefail
ORIGEN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION="$(cat "$ORIGEN/VERSION")"
DESTINO="${HOME}/.claude/skills"
REPO=""; DRY=0; FORZAR=0; AGENTE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dest|--destino) DESTINO="$2"; shift 2 ;;
    --repo) REPO="$2"; shift 2 ;;
    --agent|--agente) AGENTE="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    --force|--forzar) FORZAR=1; shift ;;
    -h|--help) sed -n 2,4p "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done
command -v python3 >/dev/null || { echo "python3 is missing" >&2; exit 1; }
python3 -I "$ORIGEN/scripts/doctor.py" --manifest "$ORIGEN" || { echo "The package does not match its MANIFEST.json: not installed." >&2; exit 1; }

if [ -n "$REPO" ]; then
  RAIZ="$REPO/tools/stratamap"; QUE="SKILL.md scripts plantillas ci ejemplos references VERSION CHANGELOG.md README.md LICENSE"
else
  RAIZ="$DESTINO/stratamap"; QUE="."
  [ -z "$AGENTE" ] || [ "$AGENTE" = "claude" ] || { echo "Without --repo it is installed only as a Claude skill (folder --dest); for another agent use --repo." >&2; exit 2; }
fi
# A link inside the target would make the installer write somewhere else: refuse before touching anything.
if [ -n "$REPO" ]; then ENLACES=("$REPO/tools" "$RAIZ"); else ENLACES=("$RAIZ"); fi
for c in "${ENLACES[@]}"; do
  [ ! -L "$c" ] || { echo "$c is a symbolic link: nothing is installed through it. Give the real folder." >&2; exit 1; }
done
# relative to $RAIZ, so that a folder above with that name does not switch the check off
if [ -d "$RAIZ" ] && [ -n "$(cd "$RAIZ" && find . -type d -name node_modules -prune -o -type l -print -quit)" ]; then
  echo "$RAIZ contains symbolic links: not installed. Review them and delete them." >&2; exit 1
fi
# dependencies that arrive committed with a repository would run as code: they are only ever installed with npm
if [ -d "$RAIZ" ]; then
  # only stdout is the list of files: git may warn on stderr and still succeed
  if ! VERSIONADO="$(git -C "$RAIZ" ls-files -- ':(icase)*node_modules/*' 2>/dev/null)"; then
    case "$(LC_ALL=C git -C "$RAIZ" rev-parse --git-dir 2>&1)" in
      *"not a git repository"*) ;;
      *) echo "Warning: git could not check whether there is a committed node_modules in $RAIZ." >&2 ;;
    esac
  elif [ -n "$VERSIONADO" ]; then
    echo "$RAIZ has a node_modules committed to git: not installed. Remove it from the repository and delete it." >&2; exit 1
  fi
  if [ -n "$(find "$RAIZ" -iname node_modules -print -quit)" ]; then
    echo "Warning: there is already a node_modules in $RAIZ. If you did not install it yourself with npm, delete it: it would run as code." >&2
  fi
fi
if [ -f "$RAIZ/.instalado" ]; then
  ACTUAL="$(sed -n 's/^version=//p' "$RAIZ/.instalado")"
  if [ "$ACTUAL" != "$VERSION" ] && [ "$FORZAR" -ne 1 ]; then
    echo "There is already an installation $ACTUAL in $RAIZ; this one is $VERSION. Use --force to replace it." >&2; exit 1
  fi
fi
echo "Installing stratamap $VERSION in $RAIZ"
if [ -n "$REPO" ] && [ -f "$REPO/docs/arquitectura/inventario.json" ]; then
  echo "Warning: the documentation package is in $REPO/docs/arquitectura/; since 0.4.2 the checks look in docs/arquitectura-por-capas/. Move it (git mv) and copy the CI templates and the hook again: otherwise the hook ends without checking anything." >&2
fi
if [ -n "$REPO" ] && [ -f "$REPO/tools/documentar-heredado/.instalado" ]; then
  echo "Warning: there is an installation under the old name in $REPO/tools/documentar-heredado. The adapters migrate on their own; that folder is not deleted: remove it when you confirm that everything works." >&2
fi
# a hook copied from an earlier version keeps running as it was: it is reported, never written
if [ -n "$REPO" ] && [ -d "$REPO" ]; then
  if GANCHO="$(git -C "$REPO" rev-parse --git-path hooks/pre-commit 2>/dev/null)"; then
    case "$GANCHO" in /*) ;; *) GANCHO="$REPO/$GANCHO" ;; esac
    # documentar-heredado is the name up to 0.2
    if [ -f "$GANCHO" ] && grep -qE 'stratamap|documentar-heredado' "$GANCHO" && ! cmp -s "$ORIGEN/ci/pre-commit.sh" "$GANCHO"; then
      # the repository chooses this path (core.hooksPath): escaped, so that it cannot write to the terminal
      printf -v VISIBLE '%q' "$GANCHO"
      echo "Warning: $VISIBLE is not the hook of this version, and the installer does not change it. If it is a copy of ci/pre-commit.sh, copy it again from $RAIZ/ci/pre-commit.sh." >&2
      [ ! -L "$GANCHO" ] || echo "Warning: that hook is a symbolic link: copying over it writes to the file it points to. Look at it first." >&2
    fi
  else
    case "$(LC_ALL=C git -C "$REPO" rev-parse --git-dir 2>&1)" in
      *"not a git repository"*) ;;
      *) echo "Warning: git could not say where the hooks of $REPO are: if you copied ci/pre-commit.sh there, copy it again." >&2 ;;
    esac
  fi
fi
if [ "$DRY" -eq 1 ]; then
  [ -z "$REPO" ] || [ -z "$AGENTE" ] || python3 -I "$ORIGEN/scripts/adapters.py" "$REPO" --agent "$AGENTE" --dry-run
  echo "(dry-run: nothing was copied)"; exit 0
fi
mkdir -p "$RAIZ"
# Only the files listed in MANIFEST.json are copied: local files in a clone (.env, notes, .git) never travel.
python3 -I - "$ORIGEN" "$RAIZ" "$QUE" <<'PY'
import json, shutil, sys
from pathlib import Path
origen, raiz, que = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].split()
archivos = list(json.loads((origen / "MANIFEST.json").read_text())["archivos"]) + ["MANIFEST.json"]
if que != ["."]:  # --repo installs a subset: it gets a manifest of exactly that subset, so it can be verified too
    archivos = [a for a in archivos if a.split("/")[0] in que]
for a in archivos:
    s, d = origen / a, raiz / a
    d.parent.mkdir(parents=True, exist_ok=True)
    if d.exists() and s.samefile(d) and not d.is_symlink():
        continue
    d.unlink(missing_ok=True)  # a read-only or symlinked file is replaced, not written through
    shutil.copy2(s, d)
if que != ["."] and not origen.samefile(raiz):  # never rewrite the manifest of the clone itself
    todo = json.loads((origen / "MANIFEST.json").read_text())
    todo["archivos"] = {a: h for a, h in todo["archivos"].items() if a.split("/")[0] in que}
    (raiz / "MANIFEST.json").write_text(json.dumps(todo, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
# leftovers of an earlier install are reported, never deleted
propios = set(archivos) | {"MANIFEST.json", ".instalado"}
sobran = sorted(str(p.relative_to(raiz)) for p in raiz.rglob("*") if p.is_file() and str(p.relative_to(raiz)) not in propios
                and not {".git", ".github", ".gitignore", ".betterleaksignore", "desarrollo", ".DS_Store", "node_modules", "__pycache__"} & set(p.relative_to(raiz).parts))
if sobran:
    print(f"Warning: {len(sobran)} file(s) in {raiz} are not from this version and are not deleted: {', '.join(sobran[:5])}", file=sys.stderr)
PY
if [ -e "$RAIZ/.git" ]; then
  echo "Warning: $RAIZ has a .git folder (left by an earlier install from a clone, or the clone is there). If you do not use it, delete it yourself: it may hold the history and the remote address." >&2
fi
printf 'version=%s\nfecha=%s\n' "$VERSION" "$(date +%Y-%m-%d)" > "$RAIZ/.instalado"  # no local paths: it gets committed
if [ -n "$REPO" ] && [ -n "$AGENTE" ]; then
  python3 -I "$ORIGEN/scripts/adapters.py" "$REPO" --agent "$AGENTE"
fi
echo "Done. Check the requirements with: python3 -I $RAIZ/scripts/doctor.py"
