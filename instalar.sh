#!/usr/bin/env bash
# Installs the stratamap package. Never overwrites another version without --forzar.
# Usage: instalar.sh [--destino DIR] [--repo DIR] [--agente LISTA] [--dry-run] [--forzar]
#   --agente: claude (default sin --repo), codex, cursor, copilot, gemini, agents, todos; con --repo escribe sus adaptadores
set -euo pipefail
ORIGEN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION="$(cat "$ORIGEN/VERSION")"
DESTINO="${HOME}/.claude/skills"
REPO=""; DRY=0; FORZAR=0; AGENTE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --destino) DESTINO="$2"; shift 2 ;;
    --repo) REPO="$2"; shift 2 ;;
    --agente) AGENTE="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    --forzar) FORZAR=1; shift ;;
    -h|--help) sed -n 2,4p "$0"; exit 0 ;;
    *) echo "Opción desconocida: $1" >&2; exit 2 ;;
  esac
done
command -v python3 >/dev/null || { echo "Falta python3" >&2; exit 1; }
python3 -I "$ORIGEN/scripts/doctor.py" --manifiesto "$ORIGEN" || { echo "El paquete no coincide con su MANIFEST.json: no se instala." >&2; exit 1; }

if [ -n "$REPO" ]; then
  RAIZ="$REPO/tools/stratamap"; QUE="SKILL.md scripts plantillas ci ejemplos references VERSION CHANGELOG.md README.md LICENSE"
else
  RAIZ="$DESTINO/stratamap"; QUE="."
  [ -z "$AGENTE" ] || [ "$AGENTE" = "claude" ] || { echo "Sin --repo solo se instala como skill de Claude (carpeta --destino); para otro agente usa --repo." >&2; exit 2; }
fi
# A link inside the target would make the installer write somewhere else: refuse before touching anything.
if [ -n "$REPO" ]; then ENLACES=("$REPO/tools" "$RAIZ"); else ENLACES=("$RAIZ"); fi
for c in "${ENLACES[@]}"; do
  [ ! -L "$c" ] || { echo "$c es un enlace simbólico: no se instala a través de él. Indica la carpeta real." >&2; exit 1; }
done
# relative to $RAIZ, so that a folder above with that name does not switch the check off
if [ -d "$RAIZ" ] && [ -n "$(cd "$RAIZ" && find . -type d -name node_modules -prune -o -type l -print -quit)" ]; then
  echo "$RAIZ contiene enlaces simbólicos: no se instala. Revísalos y bórralos." >&2; exit 1
fi
# dependencies that arrive committed with a repository would run as code: they are only ever installed with npm
if [ -d "$RAIZ" ]; then
  # only stdout is the list of files: git may warn on stderr and still succeed
  if ! VERSIONADO="$(git -C "$RAIZ" ls-files -- ':(icase)*node_modules/*' 2>/dev/null)"; then
    case "$(LC_ALL=C git -C "$RAIZ" rev-parse --git-dir 2>&1)" in
      *"not a git repository"*) ;;
      *) echo "Aviso: git no pudo revisar si hay un node_modules versionado en $RAIZ." >&2 ;;
    esac
  elif [ -n "$VERSIONADO" ]; then
    echo "$RAIZ trae un node_modules versionado en git: no se instala. Sácalo del repositorio y bórralo." >&2; exit 1
  fi
  if [ -n "$(find "$RAIZ" -iname node_modules -print -quit)" ]; then
    echo "Aviso: ya hay un node_modules en $RAIZ. Si no lo instalaste tú con npm, bórralo: se ejecutaría como código." >&2
  fi
fi
if [ -f "$RAIZ/.instalado" ]; then
  ACTUAL="$(sed -n 's/^version=//p' "$RAIZ/.instalado")"
  if [ "$ACTUAL" != "$VERSION" ] && [ "$FORZAR" -ne 1 ]; then
    echo "Ya hay una instalación $ACTUAL en $RAIZ; esta es la $VERSION. Usa --forzar para reemplazarla." >&2; exit 1
  fi
fi
echo "Instalando stratamap $VERSION en $RAIZ"
if [ -n "$REPO" ] && [ -f "$REPO/docs/arquitectura/inventario.json" ]; then
  echo "Aviso: el paquete de documentación está en $REPO/docs/arquitectura/; desde la 0.4.2 las comprobaciones miran docs/arquitectura-por-capas/. Muévelo (git mv) y vuelve a copiar las plantillas de CI y el gancho: si no, el gancho termina sin verificar nada." >&2
fi
if [ -n "$REPO" ] && [ -f "$REPO/tools/documentar-heredado/.instalado" ]; then
  echo "Aviso: hay una instalación con el nombre anterior en $REPO/tools/documentar-heredado. Los adaptadores se migran solos; esa carpeta no se borra: elimínala cuando confirmes que todo funciona." >&2
fi
if [ "$DRY" -eq 1 ]; then
  [ -z "$REPO" ] || [ -z "$AGENTE" ] || python3 -I "$ORIGEN/scripts/adaptadores.py" "$REPO" "$AGENTE" --dry-run
  echo "(dry-run: no se copió nada)"; exit 0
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
                and not {".git", ".github", ".gitignore", "desarrollo", ".DS_Store", "node_modules", "__pycache__"} & set(p.relative_to(raiz).parts))
if sobran:
    print(f"Aviso: {len(sobran)} archivo(s) en {raiz} no son de esta versión y no se borran: {', '.join(sobran[:5])}", file=sys.stderr)
PY
if [ -e "$RAIZ/.git" ]; then
  echo "Aviso: $RAIZ tiene una carpeta .git (la dejó una instalación anterior desde un clon, o el clon está ahí). Si no la usas, bórrala tú: puede guardar el historial y la dirección del remoto." >&2
fi
printf 'version=%s\nfecha=%s\n' "$VERSION" "$(date +%Y-%m-%d)" > "$RAIZ/.instalado"  # no local paths: it gets committed
if [ -n "$REPO" ] && [ -n "$AGENTE" ]; then
  python3 -I "$ORIGEN/scripts/adaptadores.py" "$REPO" "$AGENTE"
fi
echo "Listo. Revisa los requisitos con: python3 -I $RAIZ/scripts/doctor.py"
