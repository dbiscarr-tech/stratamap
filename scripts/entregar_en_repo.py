#!/usr/bin/env python3
"""Deliver a documentation package into the repository of the system it documents (local branch and commit only).

Usage: python3 -I entregar_en_repo.py <package folder> <repository folder> [--destino docs/arquitectura-por-capas] [--dry-run]
Copies the package under the destination, adds PROCEDENCIA.md, checks it as installed (verificar_paquete.py against the
repository itself), creates a branch and commits. It never pushes and never opens a pull request: that needs the owner's
approval, and the script prints the commands for it.
"""
import json, shutil, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
dry = "--dry-run" in args
if dry:
    args.remove("--dry-run")
destino = "docs/arquitectura-por-capas"
if "--destino" in args:
    i = args.index("--destino")
    destino = args[i + 1]
    del args[i:i + 2]
if len(args) != 2:
    sys.exit(__doc__)
paquete, repo = Path(args[0]).resolve(), Path(args[1]).resolve()
AQUI = Path(__file__).resolve().parent


def git(*a, check=True):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.strip()


if not (paquete / "inventario.json").exists():
    sys.exit(f"{paquete}: no es un paquete (falta inventario.json)")
if not (repo / ".git").exists():
    sys.exit(f"{repo}: no es un repositorio git")
if git("status", "--porcelain"):
    sys.exit("El repositorio tiene cambios sin guardar: guárdalos o usa otra copia.")
if (repo / destino).exists():
    sys.exit(f"Ya existe {destino} en el repositorio: no se pisa. Actualízalo a mano o elige otro --destino.")
if not (repo / destino).resolve().is_relative_to(repo.resolve()):
    sys.exit(f"{destino} sale del repositorio (hay un enlace simbólico en la ruta): no se copia nada.")
enlaces = [p for p in paquete.rglob("*") if p.is_symlink()]
if enlaces:  # a link would copy the content of any file of this machine into the commit
    sys.exit(f"{enlaces[0]} es un enlace simbólico: el paquete solo puede llevar archivos.")
inv = json.loads((paquete / "inventario.json").read_text())
rama = "docs/arquitectura-por-capas"
base = git("rev-parse", "--abbrev-ref", "HEAD")
if dry:
    print(f"[dry-run] copiaría {paquete.name} a {repo.name}/{destino}, crearía la rama {rama} desde {base} y haría un commit local.")
    sys.exit(0)
git("checkout", "-b", rama)
shutil.copytree(paquete, repo / destino, ignore=shutil.ignore_patterns("*.png", "__pycache__"))
(repo / destino / "PROCEDENCIA.md").write_text(f"""# Procedencia de esta documentación

- Sistema: {inv.get('sistema', repo.name)} · Commit documentado: `{inv['commit']}` · Revisado: {inv['revisado']}.
- Estado: **borrador escrito por un agente de IA con el método `stratamap`, sin revisión del equipo responsable.** Cada afirmación lleva su estado: `verificado` (con `archivo:línea`), `inferido`, `por confirmar` o `propuesto`.
- Qué revisar primero: la ficha del sistema y la matriz de `README.md` (campos «por confirmar») y todo lo marcado `inferido`.
- Desde que entra a este repositorio se corrige aquí, junto al código; debe mantener `inventario.json` coherente con los documentos de capa.
- Los hallazgos de seguridad no se versionan aquí: van por separado al responsable.
""")
r = subprocess.run([sys.executable, "-I", str(AQUI / "verificar_paquete.py"), str(repo / destino), "--fuente", str(repo)], capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())
if r.returncode or "WARN P06" in r.stdout:  # moved citations are not delivered: fix them first
    print(r.stdout + r.stderr)
    git("checkout", base)
    git("branch", "-D", rama)
    shutil.rmtree(repo / destino)
    for padre in (repo / destino).parents:  # leave no empty folders behind
        if padre == repo or any(padre.iterdir()):
            break
        padre.rmdir()
    sys.exit("La entrega no pasa la verificación como quedaría instalada; se deshizo todo. Corrige el paquete y repite.")
git("add", destino)
git("commit", "-m", f"docs: documentación de arquitectura por capas (borrador, commit documentado {inv['commit']})")
print(f"Listo, solo local: rama {rama} con un commit en {repo}.")
print(f"Para publicarla (requiere la aprobación del dueño): git -C {repo} push -u origin {rama}  y abrir el pull request.")
