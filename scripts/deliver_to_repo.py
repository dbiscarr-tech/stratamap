#!/usr/bin/env python3
"""Deliver a documentation package into the repository of the system it documents (local branch and commit only).

Usage: python3 -I deliver_to_repo.py <package folder> <repository folder> [--dest DIR] [--dry-run]
       (--destino is the Spanish alias of --dest)
Default destination: docs/architecture-layers, or docs/arquitectura-por-capas when the package inventory
(inventory.json or inventario.json) does not declare "language": "en".
Copies the package under the destination, adds PROVENANCE.md (PROCEDENCIA.md in a Spanish package), checks it as
installed (verify_package.py against the repository itself), creates a branch and commits. It never pushes and never
opens a pull request: that needs the owner's approval, and the script prints the commands for it.
"""
import json, shutil, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
dry = "--dry-run" in args
if dry:
    args.remove("--dry-run")
destino = None
for opcion in ("--dest", "--destino"):
    if opcion in args:
        i = args.index(opcion)
        if i + 1 >= len(args):
            sys.exit(f"{opcion} needs a folder\n{__doc__}")
        destino = args[i + 1]
        del args[i:i + 2]
        break
if len(args) != 2:
    sys.exit(__doc__)
paquete, repo = Path(args[0]).resolve(), Path(args[1]).resolve()
AQUI = Path(__file__).resolve().parent


def git(*a, check=True):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.strip()


def inventario(carpeta):
    """inventory.json, or the Spanish name inventario.json."""
    for nombre in ("inventory.json", "inventario.json"):
        if (carpeta / nombre).exists():
            return carpeta / nombre
    return None


inv_archivo = inventario(paquete)
if inv_archivo is None:
    sys.exit(f"{paquete}: not a package (inventory.json is missing)")
inv = json.loads(inv_archivo.read_text())
ingles = inv.get("language") == "en"
# read everything that is needed before touching the repository; either vocabulary, whatever the declared language
commit = inv.get("commit")
revisado = inv.get("reviewed") or inv.get("revisado")
sistema = inv.get("system") or inv.get("sistema")
if not commit or not revisado:
    sys.exit(f"{inv_archivo.name} needs «commit» and «reviewed» (or «revisado»): nothing is copied.")
if destino is None:
    destino = "docs/architecture-layers" if ingles else "docs/arquitectura-por-capas"
rama = "docs/architecture-layers" if ingles else "docs/arquitectura-por-capas"
if not (repo / ".git").exists():
    sys.exit(f"{repo}: not a git repository")
if git("status", "--porcelain"):
    sys.exit("The repository has unsaved changes: save them or use another copy.")
if (repo / destino).exists():
    sys.exit(f"{destino} already exists in the repository: it is not overwritten. Update it by hand or choose another --dest.")
if not (repo / destino).resolve().is_relative_to(repo.resolve()):
    sys.exit(f"{destino} leaves the repository (there is a symbolic link in the path): nothing is copied.")
enlaces = [p for p in paquete.rglob("*") if p.is_symlink()]
if enlaces:  # a link would copy the content of any file of this machine into the commit
    sys.exit(f"{enlaces[0]} is a symbolic link: the package may only carry files.")
base = git("rev-parse", "--abbrev-ref", "HEAD")
if dry:
    print(f"[dry-run] would copy {paquete.name} to {repo.name}/{destino}, create the branch {rama} from {base} and make a local commit.")
    sys.exit(0)
def deshacer():
    """Leave the repository as it was found: it had no changes and the destination did not exist."""
    git("reset", "-q", check=False)
    shutil.rmtree(repo / destino, ignore_errors=True)
    git("checkout", base, check=False)
    git("branch", "-D", rama, check=False)
    for padre in (repo / destino).parents:  # leave no empty folders behind
        if padre == repo or not padre.is_dir() or any(padre.iterdir()):
            break
        padre.rmdir()


git("checkout", "-b", rama)
try:
    shutil.copytree(paquete, repo / destino, ignore=shutil.ignore_patterns("*.png", "__pycache__"))
    if ingles:
        (repo / destino / "PROVENANCE.md").write_text(f"""# Provenance of this documentation

- System: {sistema or repo.name} · Documented commit: `{commit}` · Reviewed: {revisado}.
- Status: **draft written by an AI agent with the `stratamap` method, not reviewed by the responsible team.** Every statement carries its status: `verified` (with `file:line`), `inferred`, `unconfirmed` or `proposed`.
- What to review first: the system card and the matrix in `README.md` (fields marked «unconfirmed») and everything marked `inferred`.
- From the moment it enters this repository it is corrected here, next to the code; `inventory.json` must stay consistent with the layer documents.
- Security findings are not versioned here: they go separately to the responsible person.
""")
    else:
        (repo / destino / "PROCEDENCIA.md").write_text(f"""# Procedencia de esta documentación

- Sistema: {sistema or repo.name} · Commit documentado: `{commit}` · Revisado: {revisado}.
- Estado: **borrador escrito por un agente de IA con el método `stratamap`, sin revisión del equipo responsable.** Cada afirmación lleva su estado: `verificado` (con `archivo:línea`), `inferido`, `por confirmar` o `propuesto`.
- Qué revisar primero: la ficha del sistema y la matriz de `README.md` (campos «por confirmar») y todo lo marcado `inferido`.
- Desde que entra a este repositorio se corrige aquí, junto al código; debe mantener `inventario.json` coherente con los documentos de capa.
- Los hallazgos de seguridad no se versionan aquí: van por separado al responsable.
""")
    r = subprocess.run([sys.executable, "-I", str(AQUI / "verify_package.py"), str(repo / destino), "--source", str(repo)], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())
    if r.returncode or "WARN P06" in r.stdout:  # moved citations are not delivered: fix them first
        print(r.stdout + r.stderr)
        deshacer()
        sys.exit("The delivery does not pass the check as it would be installed; everything was undone. Fix the package and repeat.")
    git("add", destino)
    if ingles:
        git("commit", "-m", f"docs: architecture documentation by layers (draft, documented commit {commit})")
    else:
        git("commit", "-m", f"docs: documentación de arquitectura por capas (borrador, commit documentado {commit})")
except BaseException:  # any failure after this point, a failed commit included
    deshacer()
    raise
print(f"Done, local only: branch {rama} with one commit in {repo}.")
print(f"To publish it (needs the owner's approval): git -C {repo} push -u origin {rama}  and open the pull request.")
