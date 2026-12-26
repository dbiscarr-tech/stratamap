#!/usr/bin/env python3
"""Official export step for a Structurizr model: validate, export json/mermaid/plantuml, render SVG, lint.

Usage: python3 -I scripts/export_structurizr.py <folder with workspace.dsl>
Output goes next to the model: json/, mermaid/, puml/ (+ .svg). Docker only, no network, nothing leaves the machine.
Stops at the first failure. Hand-editing generated files is not allowed: fix the model or this script.
"""
import atexit, base64, json, re, shutil, stat, subprocess, sys, tempfile, uuid
from pathlib import Path

import os

sys.dont_write_bytecode = True  # no __pycache__ inside the repository that holds the tools
sys.path.insert(0, str(Path(__file__).resolve().parent))
from safe_print import one_line

def fallar(mensaje, salida=""):
    """Exit with a message. Names, errors and the output of a container come from the model: every line is neutralized,
    and the lines of an output are prefixed so that none can start a CI command."""
    sys.exit("\n".join([one_line(mensaje), *(f"out: {one_line(x)}" for x in salida.split("\n") if x)]))

# Images are configurable so a team can pin the version it tested (see doctor.py for the tested ones).
CLI = os.environ.get("STRATAMAP_IMG_STRUCTURIZR") or os.environ.get("DOCUMENTAR_IMG_STRUCTURIZR", "structurizr/structurizr")
PUML = os.environ.get("STRATAMAP_IMG_PLANTUML") or os.environ.get("DOCUMENTAR_IMG_PLANTUML", "plantuml/plantuml")
d = Path(sys.argv[1]).resolve()
if not (d / "workspace.dsl").exists():
    fallar(f"No workspace.dsl in {d}")

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 or newer is required")
try:
    LIMITE = int(os.environ.get("STRATAMAP_LIMITE_SEGUNDOS", "600"))  # a model can loop forever inside the container
except ValueError:
    sys.exit("STRATAMAP_LIMITE_SEGUNDOS must be a whole number of seconds")
MAXIMO = 50 * 1024 * 1024  # per output file: a model can create a huge one instantly, as a sparse file

# An exception nobody caught carries file names, which the model chooses: its report is neutralized too, also for what
# runs at exit.
def informar(tipo, error, *_):
    print(one_line(f"FAIL: {tipo.__name__}: {error}"), file=sys.stderr)

sys.excepthook = informar
sys.unraisablehook = lambda u: informar(u.exc_type, u.exc_value)

def run(*cmd):
    nombre = None
    if cmd[:2] == ("docker", "run"):  # named, so that it can be removed if it does not finish
        nombre = f"stratamap-{uuid.uuid4().hex[:12]}"
        cmd = (*cmd[:2], "--name", nombre, *cmd[2:])
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=LIMITE)
    except subprocess.TimeoutExpired:
        if nombre:
            subprocess.run(["docker", "rm", "-f", nombre], capture_output=True)
        sys.exit(f"FAIL: the container did not finish within {LIMITE} s")
    if r.returncode:
        fallar(f"FAIL: {' '.join(cmd[-4:])}", f"{r.stdout}\n{r.stderr}")
    return r.stdout

# The model may come from a third party and can run code in the container (`!script`): the containers never see the
# folder itself. They work on a throwaway copy, and only plain files are copied back once each one has finished.
SALIDAS = {"json": (".json",), "mermaid": (".mmd",), "puml": (".puml", ".svg")}
for sub in SALIDAS:
    carpeta = d / sub
    enlaces = [carpeta] if carpeta.is_symlink() else [p for p in carpeta.rglob("*") if p.is_symlink()]
    if enlaces:
        fallar(f"FAIL: {enlaces[0].relative_to(d)} is a symbolic link; delete it and export again")
temporal = tempfile.TemporaryDirectory(prefix="stratamap-", ignore_cleanup_errors=True)
w = Path(temporal.name).resolve() / "modelo"

def limpiar_enlaces():  # runs before the temporary folder is removed, so that its removal never follows one
    for raiz, carpetas, nombres in os.walk(temporal.name):
        for n in carpetas + nombres:
            p = Path(raiz) / n
            if p.is_symlink():
                p.unlink()
            elif p.is_dir() and p.stat().st_uid == os.getuid():
                p.chmod(p.stat().st_mode | stat.S_IRWXU)

atexit.register(limpiar_enlaces)
try:
    shutil.copytree(d, w, symlinks=True, ignore=lambda carpeta, nombres: [
        n for n in nombres if n in (".git", "node_modules") or (Path(carpeta) == d and n in SALIDAS)])
except (shutil.Error, OSError) as error:
    fallar(f"FAIL: the model could not be copied (a special file or no read permission?): {str(error)[:300]}")
w.chmod(0o755)

for p in (w, *w.rglob("*")):  # the containers run as other users: readable whatever the umask; the parent is private
    if not p.is_symlink():
        p.chmod(p.stat().st_mode | (0o755 if p.is_dir() else 0o644))
# The containers run as their own users, not as the person exporting. The output folders are created here, so they
# belong to that person, and are open to the container; nothing else in the copy is. The parent folder is private.
for sub in SALIDAS:
    (w / sub).mkdir()
    (w / sub).chmod(0o777)

def reescribir(f, texto):
    """A file written by a container belongs to another user on Linux: replace it instead of writing into it."""
    f.unlink()
    f.write_text(texto, encoding="utf-8")
    f.chmod(0o644)

def solo_archivos():
    """The container may leave anything behind: links, pipes or folders that cannot be listed. Accept plain files and
    folders only, and check that everything could be listed, before this script reads a single one."""
    def rechazar(motivo):
        fallar(f"FAIL: the model left {motivo} in the export: none of it is used")
    pendientes = [w / sub for sub in SALIDAS]
    while pendientes:
        ruta = pendientes.pop()
        try:
            modo = os.lstat(ruta).st_mode
            if stat.S_ISDIR(modo):
                if ruta.parent != w and ruta.suffix in (".json", ".mmd", ".puml", ".svg"):
                    rechazar(f"a folder named like an output file ({ruta.relative_to(w)})")
                pendientes += [ruta / n for n in os.listdir(ruta)]
            elif stat.S_ISLNK(modo):
                rechazar(f"a symbolic link ({ruta.relative_to(w)})")
            elif not stat.S_ISREG(modo) or not modo & stat.S_IRUSR:
                rechazar(f"a special or unreadable file ({ruta.relative_to(w)})")
            elif stat.S_ISREG(modo) and os.lstat(ruta).st_size > MAXIMO:
                rechazar(f"a file larger than {MAXIMO // (1024 * 1024)} MB ({ruta.relative_to(w)})")
        except FileNotFoundError:
            continue
        except OSError:
            rechazar(f"a folder or file that cannot be checked ({ruta.relative_to(w)})")

base = ["docker", "run", "--rm", "--network", "none", "-v", f"{w}:/usr/local/structurizr", CLI]
run(*base, "validate", "-workspace", "workspace.dsl")
solo_archivos()
for fmt, out in (("json", "json"), ("mermaid", "mermaid"), ("plantuml", "puml")):
    run(*base, "export", "-workspace", "workspace.dsl", "-format", fmt, "-output", out)
    solo_archivos()
# The PlantUML exporter writes a `LineStyle: N-N` dash pattern for the base relationship style even when the model says
# `dashed false`, so every arrow comes out dashed. Fix it here (once) so dashed lines keep meaning «por confirmar».
estilos = json.load(open(w / "json" / "workspace.json", encoding="utf-8"))["views"]["configuration"]["styles"].get("relationships", [])
if any(x.get("tag") == "Relationship" and x.get("dashed") is False for x in estilos):
    for f in (w / "puml").glob("*.puml"):
        t = f.read_text(encoding="utf-8")
        t2 = re.sub(r"(  // Relationship\n  \.[^ ]+ \{\n(?:    [^\n]*\n)*?)    LineStyle: \d+-\d+;\n", r"\1", t)
        reescribir(f, t2)
# The exporter derives very tight spacing from `autolayout` (about 6 to 44 px): boxes and arrow labels crowd each other.
# Raise it to a minimum here, so no model has to be edited; a larger value set by the model is kept.
for f in (w / "puml").glob("*.puml"):
    t = f.read_text(encoding="utf-8")
    # nodesep separates siblings and ranksep separates levels, so which one is vertical depends on the direction.
    # Minimum on screen: 55 px (levels) or 35 px (siblings) horizontally, 40 px (levels) or 25 px (siblings) vertically.
    horizontal = re.search(r"(?m)^left to right direction$", t)
    for clave, minimo in (("nodesep", 25), ("ranksep", 55)) if horizontal else (("nodesep", 35), ("ranksep", 40)):
        t = re.sub(rf"(?m)^skinparam {clave} (\d{{1,6}})$", lambda m: f"skinparam {clave} {max(int(m[1]), minimo)}", t)
    reescribir(f, t)
# A dashed border alone does not say why: add the state in words (the tags travel inside each stereotype), and put
# level, source, review date and state inside the image, so a copy of it does not lose them.
modelo = json.load(open(w / "json" / "workspace.json", encoding="utf-8"))
props = modelo.get("properties", {})
# The words written into the image follow the model's `language` property ("en"; anything else is "es").
# The tags and properties are recognised in both languages, so a model may use either one.
IDIOMA = "en" if props.get("language") == "en" else "es"
PALABRAS = {
    "es": {"nivel": "Nivel", "fuente": "Fuente", "revisado": "Revisado", "estado": "Estado", "borrador": "borrador",
           "por confirmar": "por confirmar", "propuesto": "propuesto",
           "niveles": {"systemLandscapeViews": "Panorama", "systemContextViews": "Contexto",
                       "containerViews": "Contenedores", "componentViews": "Componentes",
                       "deploymentViews": "Despliegue", "dynamicViews": "Secuencia"}},
    "en": {"nivel": "Level", "fuente": "Source", "revisado": "Reviewed", "estado": "Status", "borrador": "draft",
           "por confirmar": "unconfirmed", "propuesto": "proposed",
           "niveles": {"systemLandscapeViews": "Landscape", "systemContextViews": "Context",
                       "containerViews": "Containers", "componentViews": "Components",
                       "deploymentViews": "Deployment", "dynamicViews": "Sequence"}},
}[IDIOMA]
# Tag (in either language) -> the word written for it in the declared language.
ETIQUETAS = {"unconfirmed": "por confirmar", "por confirmar": "por confirmar",
             "proposed": "propuesto", "propuesto": "propuesto"}
niveles = {v.get("key"): PALABRAS["niveles"][clave] for clave in PALABRAS["niveles"]
           for v in modelo.get("views", {}).get(clave, [])}

def limpio(valor):  # model text ends up in PlantUML source: keep it to one plain line
    return re.sub(r"[^\w .,:/()-]", "", str(valor))[:80].strip()

# Only the stereotype the exporter wrote counts, never one typed inside a name or a description: for a box it is the
# one that closes the line, for an arrow the one between the two aliases and the label.
ESTEREOTIPO = (re.compile(r'"(?= <<[A-Za-z]+-([A-Za-z0-9+/]+={0,2})>> as [^\s"]+(?: \{)?\s*$)'),
               re.compile(r'^\s*[^\s"]+ [^\s"]+ [^\s"]+ <<Relationship-([A-Za-z0-9+/]+={0,2})>> : ".*(?="\s*$)'))

def estado_en_palabras(linea):
    for indice, patron in enumerate(ESTEREOTIPO):
        m = patron.search(linea)
        if not m:
            continue
        try:
            etiquetas = base64.b64decode(m[1]).decode("utf-8", errors="replace").split(",")
        except ValueError:
            return linea
        palabras = {ETIQUETAS[e.strip().lower()] for e in etiquetas if e.strip().lower() in ETIQUETAS}
        agregado = "".join(f"\\n«{PALABRAS[p]}»" for p in ("por confirmar", "propuesto") if p in palabras)
        donde = m.start() if indice == 0 else m.end()  # just before the closing quote of the label
        return linea[:donde] + agregado + linea[donde:]
    return linea

def propiedad(*claves):
    return next((props[c] for c in claves if props.get(c)), "")

fuente = " ".join(limpio(v) for v in (propiedad("branch", "rama"), propiedad("commit")) if v)
for f in (w / "puml").glob("*.puml"):
    original = f.read_text(encoding="utf-8")
    if f.stem.endswith("-key") or re.search(r"(?m)^footer ", original):  # left over from an earlier export
        continue
    t = "\n".join(estado_en_palabras(l) for l in original.split("\n"))
    nivel = niveles.get(f.stem.removeprefix("structurizr-"))
    revisado = limpio(propiedad("reviewed", "revisado"))
    pie = [f"{PALABRAS['nivel']}: {nivel}" if nivel else "", f"{PALABRAS['fuente']}: {fuente}" if fuente else "",
           f"{PALABRAS['revisado']}: {revisado}" if revisado else "",
           f"{PALABRAS['estado']}: {limpio(propiedad('status', 'estado') or PALABRAS['borrador'])}"]
    t = re.sub(r"(?m)^@enduml", lambda _: f"skinparam footerFontSize 14\nfooter {' · '.join(p for p in pie if p)}\n@enduml", t, count=1)
    reescribir(f, t)
# The legend image Structurizr generates is as big as the diagram and repeats what a line of text says: not kept.
for f in (w / "puml").glob("*-key.*"):
    f.unlink()
run("docker", "run", "--rm", "--network", "none", "-v", f"{w}/puml:/data", PUML, "-tsvg", "/data")
solo_archivos()
for sub, extensiones in SALIDAS.items():
    for f in (w / sub).glob("*"):
        if not f.is_file() or f.suffix not in extensiones or f.stem.endswith("-key"):
            continue
        if (d / sub).exists() and not (d / sub).is_dir():
            fallar(f"FAIL: {sub} exists and is not a folder")
        try:
            (d / sub).mkdir(exist_ok=True)
        except OSError as error:
            fallar(f"FAIL: could not create {sub}/ (does a folder exist with different capitals?): {error}")
        destino = d / sub / f.name
        if destino.is_symlink():
            fallar(f"FAIL: {sub}/{f.name} is a symbolic link; delete it and export again")
        destino.unlink(missing_ok=True)
        shutil.copyfile(f, destino)
limpiar_enlaces()  # before the removal, never after
temporal.cleanup()
lint = Path(__file__).resolve().parent / "lint_diagrams.py"
print(run(sys.executable, "-I", str(lint), "structurizr", str(d / "json" / "workspace.json")))
print("OK", one_line(d.name))
