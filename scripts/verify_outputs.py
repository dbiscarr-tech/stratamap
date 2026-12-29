#!/usr/bin/env python3
"""Check rendered outputs before delivering them: SVG icons are embedded and Mermaid parses.

Usage: python3 -I scripts/verify_outputs.py [folder or file ...]   (default: docs/architecture-layers/ or docs/arquitectura-por-capas/, whichever exists)
Options: --no-mermaid (alias: --sin-mermaid) skips the Mermaid check on purpose.
Exit code 1 if any check fails, a path does not exist or nothing could be checked (that is never an OK). The one
exception: a package (it has inventory.json or inventario.json) without any diagram passes, saying that nothing was checked. Mermaid needs `npm ci --ignore-scripts` in scripts/mermaid-check/; without it the run
fails (a silent skip must not pass), unless --no-mermaid says on purpose to leave the Mermaid check to another job.
"""
import html, json, os, re, subprocess, sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ inside the repository that holds the tools
sys.path.insert(0, str(Path(__file__).resolve().parent))
from safe_print import report_crashes, say
from file_types import motivo_no_admitido

report_crashes()  # a name in a traceback must not start a CI command

ROOT = Path(__file__).resolve().parent.parent
OPCIONES_SIN_MERMAID = ("--no-mermaid", "--sin-mermaid")
desconocidas = [a for a in sys.argv[1:] if a.startswith("-") and a not in OPCIONES_SIN_MERMAID]
if desconocidas:
    say(f"FAIL: unknown option {', '.join(desconocidas)}"); sys.exit(1)
SIN_MERMAID = any(a in sys.argv for a in OPCIONES_SIN_MERMAID)
# English folder first; the Spanish one is accepted when only it exists
PREDETERMINADA = next((p for p in (Path("docs/architecture-layers"), Path("docs/arquitectura-por-capas")) if p.exists()),
                      Path("docs/architecture-layers"))
objetivos = [Path(a) for a in sys.argv[1:] if not a.startswith("--")] or [PREDETERMINADA]
faltan = [str(p) for p in objetivos if not p.exists()]
if faltan:
    say(f"FAIL: {', '.join(faltan)} does not exist; give the folder to check"); sys.exit(1)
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
        fallos += 1; say(f"FAIL: {rel(base)} is a symbolic link; give the real folder")
    elif base.is_file():
        todos.append(base)
    else:
        def ilegible(error):
            global fallos
            fallos += 1; say(f"FAIL: cannot read {error.filename}")
        for raiz, carpetas, nombres in os.walk(base, onerror=ilegible):
            if "node_modules" in carpetas:  # dependencies do not belong in documentation, and nothing there is reviewed
                carpetas.remove("node_modules"); fallos += 1
                say(f"FAIL: {rel(Path(raiz) / 'node_modules')} must not be in the documentation")
            for n in carpetas + nombres:
                q = Path(raiz) / n
                if q.is_symlink():
                    fallos += 1; say(f"FAIL: {rel(q)} is a symbolic link and is not checked")
            todos += [Path(raiz) / n for n in nombres if not (Path(raiz) / n).is_symlink()]

def archivos(*extensiones):
    # by the end of the name: «.svg» alone has no suffix for Python, and a server still serves it as an SVG
    return [p for p in todos if p.name.lower().endswith(extensiones)]

svgs = archivos(".svg")
for pagina in archivos(".html", ".htm", ".xhtml"):  # a page can run code and load anything, and none of it is checked
    fallos += 1; say(f"FAIL: {rel(pagina)} is an HTML page and is not checked; take it out of the documentation")
for comprimido in archivos(".svgz"):
    fallos += 1; say(f"FAIL: {rel(comprimido)} is a compressed SVG and is not checked; export it as .svg")

# An allow list of types: a script hides under many extensions (.xml, .xht, .js…), so what is not documentation fails.
# Only the SVG and Mermaid content is checked; of a diagram source only how it starts, the other types by name alone.
APARTE = (".html", ".htm", ".xhtml", ".svgz")  # reported above with their own message
def interno_de_git(p):
    # a folder checked from the root of a clone holds git's own files, which have no documentation type. Only a .git
    # inside what was asked counts: a target that itself lives under a .git is checked like any other
    return all(".git" in p.relative_to(base).parts for base in objetivos if p.is_relative_to(base))

for p in todos:
    motivo = None if interno_de_git(p) or p.name.lower().endswith(APARTE) else motivo_no_admitido(p)
    if motivo:
        fallos += 1; say(f"FAIL: {rel(p)} {motivo}")

# V01: an SVG must be well formed UTF-8, carry no script and load nothing from outside itself. It is an allow list
# (what PlantUML, draw.io and Mermaid write): anything else fails, so a new trick does not need a new rule.
ELEMENTOS = set("""svg g defs symbol use a path rect ellipse circle line polyline polygon text tspan textpath title desc
    metadata style switch foreignobject image lineargradient radialgradient stop marker clippath mask pattern filter
    fegaussianblur feoffset femerge femergenode feflood fecomposite fecolormatrix feblend fedropshadow
    div span br b i u s strike em strong font p ul ol li table tbody thead tfoot tr td th hr sub sup h1 h2 h3 h4 h5 h6
    blockquote pre code small big center img""".split())
ATRIBUTOS = set("""class id style transform transform-origin x y x1 y1 x2 y2 cx cy r rx ry dx dy width height d points
    viewbox preserveaspectratio version zoomandpan contentstyletype content type lang space role target rel title alt
    href src fill fill-opacity fill-rule stroke stroke-width stroke-dasharray stroke-dashoffset stroke-linecap
    stroke-linejoin stroke-miterlimit stroke-opacity opacity color font-family font-size font-weight font-style
    font-variant font-stretch text-anchor text-decoration dominant-baseline alignment-baseline baseline-shift
    letter-spacing word-spacing textlength lengthadjust pointer-events requiredfeatures requiredextensions visibility
    display overflow clip-path clip-rule mask filter marker marker-start marker-mid marker-end markerwidth
    markerheight markerunits refx refy orient offset stop-color stop-opacity gradientunits gradienttransform
    spreadmethod fx fy patternunits patterncontentunits patterntransform clippathunits maskunits maskcontentunits
    filterunits primitiveunits in in2 result stddeviation flood-color flood-opacity mode operator values k1 k2 k3 k4
    shape-rendering text-rendering image-rendering vector-effect paint-order cursor startoffset method spacing rotate
    align valign face size bgcolor border cellpadding cellspacing colspan rowspan start nowrap
    name text-height actuate show codeline""".split())
CON_CSS = {"style", "fill", "stroke", "filter", "mask", "clip-path", "marker", "marker-start", "marker-mid",
           "marker-end", "cursor", "color", "bgcolor"}
AYUDA_DRAWIO = ("https://www.drawio.com/doc/", "https://www.diagrams.net/doc/")  # help link draw.io adds to every export

def destino_externo(etiqueta, valor):
    v = re.sub(r"[\x00-\x20]", "", valor).replace("\\", "/")  # browsers ignore blanks and read \ as /
    if v.startswith("#"):
        return False
    if etiqueta in ("image", "img"):
        return not v.lower().startswith("data:image/")
    if etiqueta != "a":
        return True
    return not v.startswith(AYUDA_DRAWIO) and bool(re.match(r"(?:[A-Za-z][A-Za-z0-9+.-]*:|//)", v))

# what may follow url( : matched in place, since copying the rest of the text at each url( takes quadratic time
DENTRO = re.compile(r"""[ \t\r\n\f]*(?:['"][ \t\r\n\f]*)?(?:#|data:)""", re.I)

def css_externo(css):
    if "\\" in css or re.search(r"@import|image-set\(|image\(|cross-fade\(|src\(", css, re.I):
        return True
    # every url( is checked on its own, wherever it is: a comment or a string cannot swallow the one that follows
    for m in re.finditer(r"url\(", css, re.I):
        if not DENTRO.match(css, m.end()):
            return True
    return False

def problemas_svg(ruta):
    crudo = ruta.read_bytes()
    try:
        t = crudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ["is not UTF-8"]
    declarada = re.match(r"""<\?xml[^>]*?encoding\s*=\s*["']([^"']+)""", t)
    if "\x00" in t or (declarada and declarada[1].lower() != "utf-8"):
        return ["is not UTF-8"]
    if "<!ENTITY" in t:
        return ["declares entities"]
    try:
        raiz = ET.fromstring(crudo)
    except (ET.ParseError, ValueError, LookupError) as e:
        return [f"is not a readable SVG ({e})"]
    malos = ["external style sheet"] if "<?xml-stylesheet" in t else []
    for el in raiz.iter():
        etiqueta = str(el.tag).rsplit("}", 1)[-1].lower()
        if etiqueta not in ELEMENTOS:
            malos.append(f"element not allowed <{etiqueta}>")
        if etiqueta == "style" and (len(el) or css_externo(el.text or "")):
            malos.append("style that loads outside resources")
        for nombre, valor in el.attrib.items():
            a = nombre.rsplit("}", 1)[-1].lower()
            if a not in ATRIBUTOS and not a.startswith(("data-", "aria-")):
                malos.append(f"attribute not allowed {a}")
            elif a in ("href", "src") and destino_externo(etiqueta, valor):
                malos.append(f"external reference {valor[:60]}")
            elif a in CON_CSS and css_externo(valor):
                malos.append("style that loads outside resources")
    return malos

rechazados = set()
for svg in svgs:
    malos = problemas_svg(svg)
    if malos:
        rechazados.add(svg); fallos += 1
        say(f"FAIL V01 {rel(svg)}: {len(malos)} problem(s), for example: {malos[0]}")

# V03 (warning only: it depends on the layout engine): shape of the SVG and PNG images (style guide E7),
# about square and not too wide, or the text is unreadable on screen. A legend (`*-key`) is not a diagram.
MEDIDA = re.compile(r"\s*(\d+(?:\.\d+)?)(?:px)?\s*")

def tamano(imagen):
    if imagen.name.lower().endswith(".png"):
        with imagen.open("rb") as h:
            cab = h.read(24)
        if cab[:8] != b"\x89PNG\r\n\x1a\n" or cab[12:16] != b"IHDR":
            return None
        return int.from_bytes(cab[16:20], "big"), int.from_bytes(cab[20:24], "big")
    raiz = ET.fromstring(imagen.read_bytes())  # V01 already read it
    estilo = dict(re.findall(r"(?<![\w-])(width|height)\s*:\s*([^;]+)", raiz.get("style", "")))
    for de in (estilo, raiz.attrib):
        ms = [MEDIDA.fullmatch(de.get(k, "")) for k in ("width", "height")]
        if all(ms):
            return tuple(float(m[1]) for m in ms)
    caja = re.split(r"[\s,]+", raiz.get("viewBox", "").strip())  # «width="100%"», as Mermaid writes it
    try:
        return (float(caja[2]), float(caja[3])) if len(caja) == 4 else None
    except ValueError:
        return None

# a PNG with an SVG of the same name is an export of it, maybe scaled (export_drawio.py writes it at 2x): the SVG is measured
con_svg = {str(p)[:-4] for p in svgs}  # both extensions have four characters; a name may be only its extension
for imagen in [p for p in svgs if p not in rechazados] + [p for p in archivos(".png") if str(p)[:-4] not in con_svg]:
    medida = None if imagen.stem.endswith("-key") else tamano(imagen)
    if medida and min(medida) > 0:
        w, h = medida
        if w > 2200 or not 0.6 <= w / h <= 2.0:
            say(f"WARN V03 {rel(imagen)}: {w:.0f}x{h:.0f} (width/height {w / h:.1f}); should be up to 2200 px wide and a ratio between 0.6 and 2")

# V02: every Mermaid block (.md fences or .mmd files) must parse.
def es_utf8(p):
    try:
        return "\x00" not in p.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return False

mm = []
for p in archivos(".md", ".mmd"):
    if es_utf8(p):
        mm.append(str(p))
    else:  # in another encoding the diagrams would not be found
        fallos += 1; say(f"FAIL: {rel(p)} is not UTF-8 and is not checked")
# a loose line by line look: which files to send to mermaid-check/chk.mjs, which reads them as Markdown
PREFIJOS = [re.compile(r"(?:[ \t>]|[-*+][ \t]|\d{1,9}[.)][ \t]|" + nota + r")*", re.ASCII)
            for nota in (r"\[\^[^\]]*\]:", r"\[\^(?:\\.|[^\]\\])*\]:")]  # the label ends at the first `]`, or takes `\]`
VALLA = re.compile(r"(?:`{3,}(?=[^`]*$)|~{3,})[ \t]*", re.ASCII)
APERTURA = re.compile(r"(?:\{[ \t]*)?\.?mermaid(?![\w-])", re.I | re.ASCII)
# diagrams that some viewers draw without a code fence: `::: mermaid` (Azure DevOps wiki) and an HTML block
DOS_PUNTOS = re.compile(r":{3,}[ \t]*")
ETIQUETA = re.compile(r"<(?:pre|div)(?![\w-])([^>]*)", re.I | re.ASCII)
CLASE = re.compile(r"""(?<![\w-])class[ \t]*=[ \t]*(?:"([^"]*)"|'([^']*)'|([^ \t"'>]+))""", re.I | re.ASCII)

def abre_diagrama(resto):
    m = VALLA.match(resto) or DOS_PUNTOS.match(resto)
    if m:  # what JavaScript trims includes the byte order mark, so it is skipped here too
        return bool(APERTURA.match(re.sub(r"^[\s\ufeff]+", "", html.unescape(resto[m.end():]))))
    m = ETIQUETA.match(resto)
    return bool(m) and any("mermaid" in html.unescape("".join(v)).lower().split() for v in CLASE.findall(m[1]))

def tiene_mermaid(p):
    lineas = Path(p).read_text(encoding="utf-8-sig", errors="replace").split("\n")  # \r\n and \r already become \n
    return any(abre_diagrama(l[p.match(l).end():]) for l in lineas for p in PREFIJOS)

def elegido(p):
    global fallos
    try:
        return p.lower().endswith(".mmd") or tiene_mermaid(p)
    except ValueError:  # Python refuses a numeric reference of thousands of digits
        fallos += 1; say(f"FAIL: {rel(Path(p))} has a character reference too long to read; it is not checked")
        return False

mm = [p for p in mm if elegido(p)]
donde = ", ".join(map(str, objetivos))
if not svgs and not mm and not fallos:
    # the standard allows a package with no diagrams; an empty or mistyped folder is not one
    if all(any((p / n).is_file() for n in ("inventory.json", "inventario.json")) for p in objetivos):
        say(f"no SVG or Mermaid in {donde}: nothing checked"); sys.exit(0)
    say(f"FAIL: no SVG or Mermaid blocks in {donde}; nothing was checked"); sys.exit(1)
if not svgs and mm and SIN_MERMAID:
    say(f"FAIL: {donde} has only Mermaid and --no-mermaid skips it; nothing was checked"); sys.exit(1)
checked = f"{len(svgs)} SVG, {0 if SIN_MERMAID else len(mm)} files with Mermaid, in {donde}"
if mm:
    chk = ROOT / "scripts" / "mermaid-check"
    if SIN_MERMAID:
        say("SKIP V02: skipped on purpose (--no-mermaid)"); mm = []
    elif not all((chk / "node_modules" / lib).is_dir() for lib in ("commonmark", "mermaid")):
        say("SKIP V02: run `npm ci --ignore-scripts` in scripts/mermaid-check/ first (dependencies missing)"); sys.exit(1)
if mm:
    try:
        limite = int(os.environ.get("STRATAMAP_LIMITE_SEGUNDOS", "600"))
    except ValueError:
        limite = 0
    if not 0 < limite <= 86400:
        say("FAIL: STRATAMAP_LIMITE_SEGUNDOS must be a whole number of seconds, from 1 to 86400"); sys.exit(1)
    try:  # some Markdown takes the reader quadratic time: a check that does not finish is a failure
        r = subprocess.run(["node", str(chk / "chk.mjs"), *mm], capture_output=True, encoding="utf-8", errors="replace", timeout=limite)
    except subprocess.TimeoutExpired:
        say(f"FAIL: the Mermaid check did not finish within {limite} s"); sys.exit(1)
    for linea in r.stdout.split("\n"):
        try:
            x = json.loads(linea)
            linea = f"ERROR {x['file']} {x['text']}" if "file" in x else x["text"]
        except (ValueError, KeyError, TypeError):
            linea = f"mermaid: {linea}" if linea.strip() else ""  # not a result of chk.mjs
        if linea:
            say(linea)
    if r.returncode and r.stderr.strip():
        say(f"node: {r.stderr.strip()[-600:]}")
    if r.returncode:
        fallos += 1

say(f"OK ({checked})" if not fallos else f"{fallos} check(s) failed")
sys.exit(1 if fallos else 0)
