#!/usr/bin/env python3
"""Check rendered outputs before delivering them: SVG icons are embedded and Mermaid parses.

Usage: python3 -I scripts/verificar_salidas.py [folder or file ...]   (default: docs/arquitectura-por-capas/ here)
Exit code 1 if any check fails, a path does not exist or nothing could be checked (that is never an OK). The one
exception: a package (it has inventario.json) without any diagram passes, saying that nothing was checked. Mermaid needs `npm install` once in scripts/mermaid-check/; without it the run
fails (a silent skip must not pass), unless --sin-mermaid says on purpose to leave the Mermaid check to another job.
"""
import os, re, subprocess, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
desconocidas = [a for a in sys.argv[1:] if a.startswith("-") and a != "--sin-mermaid"]
if desconocidas:
    print(f"FAIL: opción desconocida {', '.join(desconocidas)}"); sys.exit(1)
SIN_MERMAID = "--sin-mermaid" in sys.argv
objetivos = [Path(a) for a in sys.argv[1:] if not a.startswith("--")] or [Path("docs/arquitectura-por-capas")]
faltan = [str(p) for p in objetivos if not p.exists()]
if faltan:
    print(f"FAIL: no existe {', '.join(faltan)}; indica la carpeta a revisar"); sys.exit(1)
fallos = 0

def rel(p):
    try:
        return p.relative_to(ROOT)
    except ValueError:  # installed elsewhere (for example tools/ inside a repository)
        return p

# Every file under the targets. A link is not followed, so it is reported: what it points to would go unreviewed.
todos = []
for base in objetivos:
    if base.is_symlink():
        fallos += 1; print(f"FAIL: {rel(base)} es un enlace simbólico; indica la carpeta real")
    elif base.is_file():
        todos.append(base)
    else:
        for raiz, carpetas, nombres in os.walk(base):
            for n in carpetas + nombres:
                q = Path(raiz) / n
                if q.is_symlink() and "node_modules" not in q.parts:
                    fallos += 1; print(f"FAIL: {rel(q)} es un enlace simbólico y no se revisa")
            todos += [Path(raiz) / n for n in nombres if not (Path(raiz) / n).is_symlink()]

def archivos(*extensiones):
    return [p for p in todos if p.suffix.lower() in extensiones and "node_modules" not in p.parts]

svgs = archivos(".svg")

# V01: an SVG must be well formed, carry no script and load nothing from outside itself.
AYUDA_DRAWIO = "https://www.drawio.com/doc/"  # help link draw.io adds to every export

def destino_externo(etiqueta, valor):
    v = re.sub(r"[\x00-\x20]", "", valor)  # browsers ignore blanks inside a scheme
    if v.startswith("#") or v.lower().startswith("data:image/"):
        return False
    if etiqueta != "a":
        return True  # anything a viewer loads by itself must be inside the file
    return not v.startswith(AYUDA_DRAWIO) and bool(re.match(r"(?:[A-Za-z][A-Za-z0-9+.-]*:|//|\\\\)", v))

def css_externo(css):
    return bool(re.search(r"""@import|\\|url\(\s*['"]?(?!\s|['"]|#|data:)""", css, re.I))

def problemas_svg(ruta):
    t = ruta.read_text(encoding="utf-8-sig", errors="replace")
    if "<!ENTITY" in t:
        return ["declara entidades"]
    try:
        raiz = ET.fromstring(ruta.read_bytes())
    except (ET.ParseError, ValueError, LookupError) as e:
        return [f"no es un SVG legible ({e})"]
    malos = ["hoja de estilo externa"] if "<?xml-stylesheet" in t else []
    for el in raiz.iter():
        etiqueta = str(el.tag).rsplit("}", 1)[-1].lower()
        if etiqueta == "script":
            malos.append("contiene <script>")
        if etiqueta == "style" and css_externo("".join(el.itertext())):
            malos.append("estilo que carga recursos de fuera")
        for nombre, valor in el.attrib.items():
            a = nombre.rsplit("}", 1)[-1].lower()
            if a.startswith("on"):
                malos.append(f"atributo {a}")
            elif a in ("href", "src") and destino_externo(etiqueta, valor):
                malos.append(f"referencia externa {valor[:60]}")
            elif a == "attributename" and re.search(r"href|^on", valor, re.I):
                malos.append(f"animación que cambia {valor}")
            elif (a == "style" or "url(" in valor.lower()) and css_externo(valor):
                malos.append("estilo que carga recursos de fuera")
    return malos

for svg in svgs:
    malos = problemas_svg(svg)
    if malos:
        fallos += 1
        print(f"FAIL V01 {rel(svg)}: {len(malos)} problema(s), por ejemplo: {malos[0]}")

# V03 (warning only: it depends on the layout engine): shape of the rendered C4 images (style guide E7),
# about square and not too wide, or the text is unreadable on screen.
for svg in (p for p in svgs if p.name.startswith("structurizr-")):
    m = re.search(r"width:(\d+)px;height:(\d+)px", svg.read_text(errors="ignore")[:600])
    if m:
        w, h = int(m.group(1)), int(m.group(2))
        if w > 2200 or not 0.6 <= w / h <= 2.0:
            print(f"WARN V03 {rel(svg)}: {w}x{h} (ancho/alto {w / h:.1f}); debe tener hasta 2200 px de ancho y una proporción entre 0,6 y 2")

# V02: every Mermaid block (.md fences or .mmd files) must parse.
mm = [str(p) for p in archivos(".md", ".mmd")]
# same two expressions as mermaid-check/chk.mjs, applied line by line
PREFIJO = re.compile(r"(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t])*", re.ASCII)
APERTURA = re.compile(r"(?:`{3,}(?=[^`]*$)|~{3,})[ \t]*\{?\.?mermaid(?![\w-])", re.I | re.ASCII)

def tiene_mermaid(p):
    lineas = Path(p).read_text(encoding="utf-8-sig", errors="replace").split("\n")  # \r\n and \r already become \n
    return any(APERTURA.match(l, PREFIJO.match(l).end()) for l in lineas)

mm = [p for p in mm if p.lower().endswith(".mmd") or tiene_mermaid(p)]
donde = ", ".join(map(str, objetivos))
if not svgs and not mm and not fallos:
    # the standard allows a package with no diagrams; an empty or mistyped folder is not one
    if all((p / "inventario.json").is_file() for p in objetivos):
        print(f"sin SVG ni Mermaid en {donde}: nada revisado"); sys.exit(0)
    print(f"FAIL: no hay SVG ni bloques Mermaid en {donde}; no se revisó nada"); sys.exit(1)
if not svgs and SIN_MERMAID:
    print(f"FAIL: en {donde} solo hay Mermaid y --sin-mermaid lo omite; no se revisó nada"); sys.exit(1)
revisado = f"{len(svgs)} SVG, {0 if SIN_MERMAID else len(mm)} archivos con Mermaid, en {donde}"
if mm:
    chk = ROOT / "scripts" / "mermaid-check"
    if SIN_MERMAID:
        print("SKIP V02: omitido a propósito (--sin-mermaid)"); mm = []
    elif not (chk / "node_modules").exists():
        print("SKIP V02: run `npm install` in scripts/mermaid-check/ first"); sys.exit(1)
if mm:
    r = subprocess.run(["node", str(chk / "chk.mjs"), *mm], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        fallos += 1

print(f"OK ({revisado})" if not fallos else f"{fallos} check(s) failed")
sys.exit(1 if fallos else 0)
