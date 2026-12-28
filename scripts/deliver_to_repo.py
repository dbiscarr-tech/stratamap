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
import json, shutil, subprocess, sys, traceback
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ inside the repository that holds the tools
sys.path.insert(0, str(Path(__file__).resolve().parent))
from safe_print import one_line, say
from file_types import DEL_SISTEMA, motivo_no_admitido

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


def fallar(mensaje):
    """Exit with a message. Names and errors come from the package or the target repository: they are neutralized."""
    sys.exit(one_line(mensaje))


def informar(tipo, error, traza):
    """Errors that nobody catches also quote names (a copy that fails lists them): the trace is kept, neutralized."""
    print(one_line(f"FAIL: {tipo.__name__}: {error}"), file=sys.stderr)
    for linea in "".join(traceback.format_exception(tipo, error, traza)).split("\n"):
        if linea:
            print(f"trace: {one_line(linea)}", file=sys.stderr)


sys.excepthook = informar


def git(*a, check=True):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    if check and r.returncode:
        fallar(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.strip()


def inventario(carpeta):
    """inventory.json, or the Spanish name inventario.json."""
    for nombre in ("inventory.json", "inventario.json"):
        if (carpeta / nombre).exists():
            return carpeta / nombre
    return None


inv_archivo = inventario(paquete)
if inv_archivo is None:
    fallar(f"{paquete}: not a package (inventory.json is missing)")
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
    fallar(f"{repo}: not a git repository")
if git("status", "--porcelain"):
    sys.exit("The repository has unsaved changes: save them or use another copy.")
if (repo / destino).exists():
    fallar(f"{destino} already exists in the repository: it is not overwritten. Update it by hand or choose another --dest.")
if not (repo / destino).resolve().is_relative_to(repo.resolve()):
    fallar(f"{destino} leaves the repository (there is a symbolic link in the path): nothing is copied.")
enlaces = [p for p in paquete.rglob("*") if p.is_symlink()]
if enlaces:  # a link would copy the content of any file of this machine into the commit
    fallar(f"{enlaces[0]} is a symbolic link: the package may only carry files.")
# the same types verify_outputs.py allows, over what would be copied
rechazados = [(p, motivo) for p in sorted(paquete.rglob("*"))
              if p.is_file() and "__pycache__" not in p.relative_to(paquete).parts and (motivo := motivo_no_admitido(p))]
if rechazados:
    for p, motivo in rechazados:
        say(f"FAIL: {p.relative_to(paquete)} {motivo}")
    sys.exit("The package holds files that may not be delivered: nothing is copied.")
if ".." in Path(destino).parts:
    fallar(f"{destino}: «..» is not allowed in the destination")
rama_base = git("symbolic-ref", "-q", "HEAD", check=False).removeprefix("refs/heads/")  # empty when HEAD is detached
base = rama_base or git("rev-parse", "HEAD")
if git("rev-parse", "-q", "--verify", f"refs/heads/{rama}", check=False):
    fallar(f"The branch {rama} already exists in the repository: nothing is copied.")
creadas = [p for p in (repo / destino).parents if not p.exists()]  # the only folders an undo may remove
if dry:
    say(f"[dry-run] would copy {paquete.name} to {repo.name}/{destino}, create the branch {rama} from {base} and make a local commit.")
    sys.exit(0)
def deshacer():
    """Leave the repository as it was found: it had no changes, and neither the destination nor the branch existed."""
    git("reset", "-q", check=False)
    copia = repo / destino
    if copia.is_dir():
        for c in (copia, *(p for p in copia.rglob("*") if p.is_dir())):
            c.chmod(c.stat().st_mode | 0o700)  # a read-only folder in the package must not survive
        shutil.rmtree(copia, ignore_errors=True)
    git("checkout", "-q", *([] if rama_base else ["--detach"]), base, check=False)
    git("branch", "-q", "-D", rama, check=False)
    for padre in creadas:
        if not padre.is_dir() or any(padre.iterdir()):
            break
        padre.rmdir()
    ahora = git("symbolic-ref", "-q", "HEAD", check=False).removeprefix("refs/heads/") or git("rev-parse", "HEAD", check=False)
    if ahora != base or copia.exists() or git("status", "--porcelain", check=False):
        print(one_line(f"WARNING: the delivery could not be undone completely; check {repo} (it was on {base})."), file=sys.stderr)
        return False
    return True


def sin_copiar(carpeta, nombres):
    return [n for n in nombres if n.endswith(".png") or n == "__pycache__" or n.lower() in DEL_SISTEMA]


try:
    git("checkout", "-q", "-b", rama)
    shutil.copytree(paquete, repo / destino, ignore=sin_copiar)
    if ingles:
        (repo / destino / "PROVENANCE.md").write_text(f"""# Provenance of this documentation

- System: {sistema or repo.name} · Documented commit: `{commit}` · Reviewed: {revisado}.
- Status: **draft written by an AI agent with the `stratamap` method, not reviewed by the responsible team.** Every statement carries its status: `verified` (with `file:line`, or with a command and its date, which the check does not run), `inferred`, `unconfirmed` or `proposed`.
- What to review first: the system card and the matrix in `README.md` (fields marked «unconfirmed») and everything marked `inferred`.
- From the moment it enters this repository it is corrected here, next to the code; `inventory.json` must stay consistent with the layer documents.
- Security findings are not versioned here: they go separately to the responsible person.
""")
    else:
        (repo / destino / "PROCEDENCIA.md").write_text(f"""# Procedencia de esta documentación

- Sistema: {sistema or repo.name} · Commit documentado: `{commit}` · Revisado: {revisado}.
- Estado: **borrador escrito por un agente de IA con el método `stratamap`, sin revisión del equipo responsable.** Cada afirmación lleva su estado: `verificado` (con `archivo:línea`, o con un comando y su fecha, que la comprobación no ejecuta), `inferido`, `por confirmar` o `propuesto`.
- Qué revisar primero: la ficha del sistema y la matriz de `README.md` (campos «por confirmar») y todo lo marcado `inferido`.
- Desde que entra a este repositorio se corrige aquí, junto al código; debe mantener `inventario.json` coherente con los documentos de capa.
- Los hallazgos de seguridad no se versionan aquí: van por separado al responsable.
""")
    r = subprocess.run([sys.executable, "-I", str(AQUI / "verify_package.py"), str(repo / destino), "--source", str(repo)], capture_output=True, text=True)
    # its findings are already one line each; a traceback is not, so every line of it is prefixed
    errores = "\n".join(f"check: {one_line(x)}" for x in r.stderr.split("\n") if x)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else errores)
    if r.returncode or "WARN P06" in r.stdout:  # moved citations are not delivered: fix them first
        print(r.stdout + errores)
        sys.exit("The delivery does not pass the check as it would be installed. Fix the package and repeat.")
    git("add", destino)
    en_disco = {p.relative_to(repo).as_posix() for p in (repo / destino).rglob("*") if p.is_file()}
    faltan = sorted(en_disco - set(git("-c", "core.quotePath=false", "ls-files", "-z", "--", destino).split("\0")))
    if faltan:  # ignored by the target repository: the commit would be missing part of the package
        fallar(f"The repository ignores {len(faltan)} file(s) of the package, for example {faltan[0]}: nothing is delivered.")
    if ingles:
        git("commit", "-m", f"docs: architecture documentation by layers (draft, documented commit {commit})")
    else:
        git("commit", "-m", f"docs: documentación de arquitectura por capas (borrador, commit documentado {commit})")
except BaseException:  # any failure after this point, a failed commit included
    if deshacer():
        print("Nothing was delivered: the repository is as it was.", file=sys.stderr)
    raise
say(f"Done, local only: branch {rama} with one commit in {repo}.")
say(f"To publish it (needs the owner's approval): git -C {repo} push -u origin {rama}  and open the pull request.")
