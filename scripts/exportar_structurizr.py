#!/usr/bin/env python3
"""Official export step for a Structurizr model: validate, export json/mermaid/plantuml, render SVG, lint.

Usage: python3 -I scripts/exportar_structurizr.py <folder with workspace.dsl>
Output goes next to the model: json/, mermaid/, puml/ (+ .svg). Docker only, no network, nothing leaves the machine.
Stops at the first failure. Hand-editing generated files is not allowed: fix the model or this script.
"""
import base64, json, re, subprocess, sys
from pathlib import Path

import os
# Images are configurable so a team can pin the version it tested (see doctor.py for the tested ones).
CLI = os.environ.get("STRATAMAP_IMG_STRUCTURIZR") or os.environ.get("DOCUMENTAR_IMG_STRUCTURIZR", "structurizr/structurizr")
PUML = os.environ.get("STRATAMAP_IMG_PLANTUML") or os.environ.get("DOCUMENTAR_IMG_PLANTUML", "plantuml/plantuml")
d = Path(sys.argv[1]).resolve()
if not (d / "workspace.dsl").exists():
    sys.exit(f"No workspace.dsl in {d}")

def run(*cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAIL: {' '.join(cmd[-4:])}\n{r.stdout}{r.stderr}")
    return r.stdout

# The model may come from a third party: a link among the outputs would make this script, or the container, write
# outside the folder.
for sub in ("json", "mermaid", "puml"):
    carpeta = d / sub
    enlaces = [carpeta] if carpeta.is_symlink() else [p for p in carpeta.rglob("*") if p.is_symlink()]
    if enlaces:
        sys.exit(f"FAIL: {enlaces[0].relative_to(d)} es un enlace simbólico; bórralo y vuelve a exportar")
base = ["docker", "run", "--rm", "--network", "none", "-v", f"{d}:/usr/local/structurizr", CLI]
run(*base, "validate", "-workspace", "workspace.dsl")
for fmt, out in (("json", "json"), ("mermaid", "mermaid"), ("plantuml", "puml")):
    run(*base, "export", "-workspace", "workspace.dsl", "-format", fmt, "-output", out)
# The PlantUML exporter writes a `LineStyle: N-N` dash pattern for the base relationship style even when the model says
# `dashed false`, so every arrow comes out dashed. Fix it here (once) so dashed lines keep meaning «por confirmar».
estilos = json.load(open(d / "json" / "workspace.json"))["views"]["configuration"]["styles"].get("relationships", [])
if any(x.get("tag") == "Relationship" and x.get("dashed") is False for x in estilos):
    for f in (d / "puml").glob("*.puml"):
        t = f.read_text(encoding="utf-8")
        t2 = re.sub(r"(  // Relationship\n  \.[^ ]+ \{\n(?:    [^\n]*\n)*?)    LineStyle: \d+-\d+;\n", r"\1", t)
        f.write_text(t2, encoding="utf-8")
# The exporter derives very tight spacing from `autolayout` (about 6 to 44 px): boxes and arrow labels crowd each other.
# Raise it to a minimum here, so no model has to be edited; a larger value set by the model is kept.
for f in (d / "puml").glob("*.puml"):
    t = f.read_text(encoding="utf-8")
    # nodesep separates siblings and ranksep separates levels, so which one is vertical depends on the direction.
    # Minimum on screen: 55 px (levels) or 35 px (siblings) horizontally, 40 px (levels) or 25 px (siblings) vertically.
    horizontal = re.search(r"(?m)^left to right direction$", t)
    for clave, minimo in (("nodesep", 25), ("ranksep", 55)) if horizontal else (("nodesep", 35), ("ranksep", 40)):
        t = re.sub(rf"(?m)^skinparam {clave} (\d{{1,6}})$", lambda m: f"skinparam {clave} {max(int(m[1]), minimo)}", t)
    f.write_text(t, encoding="utf-8")
# A dashed border alone does not say why: add the state in words (the tags travel inside each stereotype), and put
# level, source, review date and state inside the image, so a copy of it does not lose them.
modelo = json.load(open(d / "json" / "workspace.json", encoding="utf-8"))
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
for f in (d / "puml").glob("*.puml"):
    original = f.read_text(encoding="utf-8")
    if f.stem.endswith("-key") or re.search(r"(?m)^footer ", original):  # left over from an earlier export
        continue
    t = "\n".join(estado_en_palabras(l) for l in original.split("\n"))
    nivel = niveles.get(f.stem.removeprefix("structurizr-"))
    pie = [f"Nivel: {nivel}" if nivel else "", f"Fuente: {fuente}" if fuente else "",
           f"Revisado: {limpio(props['revisado'])}" if props.get("revisado") else "",
           f"Estado: {limpio(props.get('estado') or 'borrador')}"]
    t = re.sub(r"(?m)^@enduml", lambda _: f"skinparam footerFontSize 14\nfooter {' · '.join(p for p in pie if p)}\n@enduml", t, count=1)
    f.write_text(t, encoding="utf-8")
# The legend image Structurizr generates is as big as the diagram and repeats what a line of text says: not kept.
for f in (d / "puml").glob("*-key.*"):
    f.unlink()
run("docker", "run", "--rm", "--network", "none", "-v", f"{d}/puml:/data", PUML, "-tsvg", "/data")
lint = Path(__file__).resolve().parent / "lint_diagramas.py"
print(run(sys.executable, "-I", str(lint), "structurizr", str(d / "json" / "workspace.json")))
print("OK", d.name)
