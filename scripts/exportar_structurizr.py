#!/usr/bin/env python3
"""Official export step for a Structurizr model: validate, export json/mermaid/plantuml, render SVG, lint.

Usage: python3 -I scripts/exportar_structurizr.py <folder with workspace.dsl>
Output goes next to the model: json/, mermaid/, puml/ (+ .svg). Docker only, no network, nothing leaves the machine.
Stops at the first failure. Hand-editing generated files is not allowed: fix the model or this script.
"""
import atexit, base64, json, re, shutil, stat, subprocess, sys, tempfile, uuid
from pathlib import Path

import os
# Images are configurable so a team can pin the version it tested (see doctor.py for the tested ones).
CLI = os.environ.get("STRATAMAP_IMG_STRUCTURIZR") or os.environ.get("DOCUMENTAR_IMG_STRUCTURIZR", "structurizr/structurizr")
PUML = os.environ.get("STRATAMAP_IMG_PLANTUML") or os.environ.get("DOCUMENTAR_IMG_PLANTUML", "plantuml/plantuml")
d = Path(sys.argv[1]).resolve()
if not (d / "workspace.dsl").exists():
    sys.exit(f"No workspace.dsl in {d}")

if sys.version_info < (3, 10):
    sys.exit("Se necesita Python 3.10 o más")
try:
    LIMITE = int(os.environ.get("STRATAMAP_LIMITE_SEGUNDOS", "600"))  # a model can loop forever inside the container
except ValueError:
    sys.exit("STRATAMAP_LIMITE_SEGUNDOS debe ser un número entero de segundos")
MAXIMO = 50 * 1024 * 1024  # per output file: a model can create a huge one instantly, as a sparse file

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
        sys.exit(f"FAIL: el contenedor no terminó en {LIMITE} s")
    if r.returncode:
        sys.exit(f"FAIL: {' '.join(cmd[-4:])}\n{r.stdout}{r.stderr}")
    return r.stdout

# The model may come from a third party and can run code in the container (`!script`): the containers never see the
# folder itself. They work on a throwaway copy, and only plain files are copied back once each one has finished.
SALIDAS = {"json": (".json",), "mermaid": (".mmd",), "puml": (".puml", ".svg")}
for sub in SALIDAS:
    carpeta = d / sub
    enlaces = [carpeta] if carpeta.is_symlink() else [p for p in carpeta.rglob("*") if p.is_symlink()]
    if enlaces:
        sys.exit(f"FAIL: {enlaces[0].relative_to(d)} es un enlace simbólico; bórralo y vuelve a exportar")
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
    sys.exit(f"FAIL: no se pudo copiar el modelo (¿un archivo especial o sin permiso de lectura?): {str(error)[:300]}")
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
        sys.exit(f"FAIL: el modelo dejó en la exportación {motivo}: no se usa nada de ella")
    pendientes = [w / sub for sub in SALIDAS]
    while pendientes:
        ruta = pendientes.pop()
        try:
            modo = os.lstat(ruta).st_mode
            if stat.S_ISDIR(modo):
                pendientes += [ruta / n for n in os.listdir(ruta)]
            elif stat.S_ISLNK(modo):
                rechazar(f"un enlace simbólico ({ruta.relative_to(w)})")
            elif not stat.S_ISREG(modo) or not modo & stat.S_IRUSR:
                rechazar(f"un archivo especial o ilegible ({ruta.relative_to(w)})")
            elif stat.S_ISREG(modo) and os.lstat(ruta).st_size > MAXIMO:
                rechazar(f"un archivo de más de {MAXIMO // (1024 * 1024)} MB ({ruta.relative_to(w)})")
        except FileNotFoundError:
            continue
        except OSError:
            rechazar(f"una carpeta o archivo que no se puede revisar ({ruta.relative_to(w)})")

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
NIVELES = {"systemLandscapeViews": "Panorama", "systemContextViews": "Contexto", "containerViews": "Contenedores",
           "componentViews": "Componentes", "deploymentViews": "Despliegue", "dynamicViews": "Secuencia"}
niveles = {v.get("key"): nivel for clave, nivel in NIVELES.items() for v in modelo.get("views", {}).get(clave, [])}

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
        agregado = "".join(f"\\n«{p.lower()}»" for p in ("Por confirmar", "Propuesto") if p in etiquetas)
        donde = m.start() if indice == 0 else m.end()  # just before the closing quote of the label
        return linea[:donde] + agregado + linea[donde:]
    return linea

props = modelo.get("properties", {})
fuente = " ".join(limpio(props[k]) for k in ("rama", "commit") if props.get(k))
for f in (w / "puml").glob("*.puml"):
    original = f.read_text(encoding="utf-8")
    if f.stem.endswith("-key") or re.search(r"(?m)^footer ", original):  # left over from an earlier export
        continue
    t = "\n".join(estado_en_palabras(l) for l in original.split("\n"))
    nivel = niveles.get(f.stem.removeprefix("structurizr-"))
    pie = [f"Nivel: {nivel}" if nivel else "", f"Fuente: {fuente}" if fuente else "",
           f"Revisado: {limpio(props['revisado'])}" if props.get("revisado") else "",
           f"Estado: {limpio(props.get('estado') or 'borrador')}"]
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
            sys.exit(f"FAIL: {sub} existe y no es una carpeta")
        try:
            (d / sub).mkdir(exist_ok=True)
        except OSError as error:
            sys.exit(f"FAIL: no se pudo crear {sub}/ (¿existe con otras mayúsculas?): {error}")
        destino = d / sub / f.name
        if destino.is_symlink():
            sys.exit(f"FAIL: {sub}/{f.name} es un enlace simbólico; bórralo y vuelve a exportar")
        destino.unlink(missing_ok=True)
        shutil.copyfile(f, destino)
limpiar_enlaces()  # before the removal, never after
temporal.cleanup()
lint = Path(__file__).resolve().parent / "lint_diagramas.py"
print(run(sys.executable, "-I", str(lint), "structurizr", str(d / "json" / "workspace.json")))
print("OK", d.name)
