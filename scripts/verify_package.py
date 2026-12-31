#!/usr/bin/env python3
"""Check a documentation package (docs/architecture-layers or docs/arquitectura-por-capas) against the documentation standard, section 6 (checks P01 to P13).

Usage: python3 -I scripts/verify_package.py <package folder> [--source <source repo folder>] [--repair]
(Spanish aliases: --fuente, --reparar.) Both languages are accepted, English or Spanish, also mixed within one package:
inventory.json or inventario.json, English or Spanish keys and values, and the document words of references/languages.md.
With --source, every `file:line` evidence in the inventory must point to an existing line of that file. If the line no
longer holds its «anchor» but exactly one other line of the same file does, that is a WARN (the code moved), not a FAIL;
--repair rewrites those line numbers in the inventory and the layer documents.
P05 reads every `.md` of the package (not inside linked folders) and the inventory, no other files; a `.md`, an
inventory or a `workspace.json` that is a link leaving the package fails and nothing is read; text that mixes
UTF-16 of another byte order or alignment into a file is not seen. P01 fails a `.md` in
the package folder named `L<digit>` that is not a layer file, unless a letter a-z follows the digit (`L2TP.md`,
`L1funcion.md`: no layer check reads those); one in a subfolder is only read by P05.
What this does not cover: an anchor that survives in another line (a comment, say) after the real code is gone only
warns, and after --repair it passes silently; evidence without an anchor is not checked for moves or content; ranges are
never relocated; the `file:line` citations written in the documents are not checked (only those in the inventory); in a
`verified` item one recognizable reference or `command, YYYY-MM-DD` entry is enough, other text in its evidence is ignored; the
command is not run, and any text of two words or more followed by a past date is taken as one; a `host:5432` inside a command is
read as a file citation and fails (write the port apart, `-p 5432`); --repair also rewrites a citation in a document that is not in
the inventory, so review its diff; only a leading `./` is ignored when comparing paths (`a/./app.py` and `a/app.py` are two
citations); new code that nobody documented, or a change of behavior that keeps the anchored text, is not detected.
P11 takes as diagrams the images in the package folder and in diagrams/: a diagram kept elsewhere, or with a source and
no image, is not missed; any image there counts, a diagram or not; the source is a `.drawio`, `.mmd` or `.puml` with the
name of the image or, without one, a `.dsl` in its folder (it is not checked that it draws that image), and an image
with none fails; images whose name ends in `-key` (a legend) are not asked for; any file with the same name and an image extension (a `.pdf` beside the `.svg`) counts as
another version, so a link is enough.
P13 asks for a table with a «Writes» and a «Reads» column, or for the line that says why there is none; it does not check
that every store has a row, that the cells are right or that the reason is good.
The legend warning of P11 only looks for a line that starts with «Legend:» or «Leyenda:» under each image shown in
section 5, not what it says; a Mermaid block is not asked for one.
P12 fails on an exported workspace.json with no elements and compares each one (not the .dsl, so a stale export passes; draw.io, Mermaid and deployment nodes
are not compared); an element is matched like the ends of an arrow and, if the inventory does not have it, not checked (elements that share
a name and not a state only get a warning); an arrow whose ends are not found
in the inventory (nor for what contains them) only warns (renaming an end is enough), `stratamap.id` is trusted even if it
names another element, an arrow matched through its system is only asked for a missing tag, at equal distance only the relation found from the
source end is read (the one on the target end is ignored),
and relations of the same pair are not told apart.
Exit code 1 if any check fails. Standard library only.
"""
import datetime, json, os, re, sys
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True  # no __pycache__ inside the repository that holds the tools
sys.path.insert(0, str(Path(__file__).resolve().parent))
from file_types import decodificar
from safe_print import one_line, report_crashes, say

report_crashes()  # a name in a traceback must not start a CI command

args = sys.argv[1:]
fuente = None
reparar = any(a in args for a in ("--repair", "--reparar"))
args = [a for a in args if a not in ("--repair", "--reparar")]
for nombre in ("--source", "--fuente"):
    if nombre in args:
        i = args.index(nombre)
        if i + 1 == len(args):
            sys.exit(f"FAIL: {nombre} needs a folder")
        fuente = Path(args[i + 1]).expanduser(); del args[i:i + 2]
        break
sobrantes = [a for a in args if a.startswith("-")]
if sobrantes or len(args) != 1:  # an option read as nothing would pass without checking what was asked
    sys.exit(one_line(f"FAIL: unknown option {', '.join(sobrantes)}" if sobrantes else "FAIL: give one package folder"))
d = Path(args[0]).resolve()

# Internal form: English keys and values. Spanish input is translated once, right after json.loads (references/languages.md).
CLAVES = {"sistema": "system", "revisado": "reviewed", "rama": "branch", "elementos": "elements",
          "relaciones": "relations", "evidencia": "evidence", "estado": "status", "tipo": "type",
          "nombre": "name", "donde": "runs_on", "desde": "from", "hacia": "to"}
VALORES = {"verificado": "verified", "inferido": "inferred", "por confirmar": "unconfirmed", "propuesto": "proposed",
           "contenedor": "container"}
CAMPOS_VALOR = {"estado", "status", "tipo", "type"}

def normalizar(inv):
    def item(x):
        return {CLAVES.get(k, k): (VALORES.get(v, v) if k in CAMPOS_VALOR and isinstance(v, str) else v)
                for k, v in x.items()}
    out = {CLAVES.get(k, k): v for k, v in inv.items()}
    out["elements"] = [item(x) for x in out["elements"]]
    out["relations"] = [item(x) for x in out["relations"]]
    return out

ESTADOS = {"verified", "inferred", "unconfirmed", "proposed"}
# each section: (English title, Spanish title); either one is accepted
SECCIONES = [("Purpose and scope", "Propósito y alcance"), ("Summary", "Resumen"), ("Inventory", "Inventario"),
             ("Relations and flows", "Relaciones y flujos"), ("Diagrams", "Diagramas"),
             ("Gaps and unconfirmed", "Brechas y por confirmar"), ("Risks", "Riesgos")]
# user:password@ (the user may be empty) where the password holds «/», which USUARIO_URL takes as the start of the path.
# A port (digits or a placeholder right before the first «/») is not a password. The password stops at «://» and «](»,
# so that two addresses are not read as one; its first part holds no «/», so a run of «/» is not searched again and again.
_CLAVE = r"(?:(?!://|\]\()[^\s`\"'@<>|\\?#/])"
CLAVE_CON_BARRA = re.compile(r"(?<!file)://[^/\s:@`\"'<>|\\\[\]()]*:(?!(?:\d+|\$\{[^}]*\}|\$\w+|\{[^}]*\}+|%\w+%|\*+)/)"
                             + _CLAVE + r"*/(?:(?!://|\]\()[^\s`\"'@<>|\\?#])*@(?=[\w\[${%<*])", re.I)

# A message may quote a link or an anchor: the user part of an address and the tokens of its query are not printed.
def oculta(texto):
    texto = CLAVE_CON_BARRA.sub("://***@", texto)
    texto = re.sub(r"://[^/\s]*@", "://***@", texto)
    return re.sub(r"(?i)([?&](?:sig|private_token|access_token|token|api_key|apikey)=)[^&\s)»\"'`]+", r"\1***", texto)

def decir(mensaje):
    say(oculta(str(mensaje)))

fallos = []

def fail(regla, msg):
    fallos.append(f"FAIL {regla} {msg}"); decir(fallos[-1])

# P1: README.md and the inventory exist; layers marked «yes»/«sí» as done have their file, «no» ones do not.
readme = d / "README.md"
inv_path = next((p for p in (d / "inventory.json", d / "inventario.json") if p.exists()), d / "inventory.json")
if not readme.exists(): fail("P01", "missing README.md")
if not inv_path.exists(): fail("P01", "missing inventory.json (or inventario.json)")
# every .md of the package, however deep: what no layer check reads is still delivered
documentos = sorted(p for p in d.rglob("*") if p.name.lower().endswith(".md") and (p.is_file() or p.is_symlink()))
# before anything is read: a link would bring the content of another file of this machine into the checks and the log
for p in [*documentos, d / "inventory.json", d / "inventario.json", *sorted(d.rglob("workspace.json"))]:
    # realpath, not resolve(): before Python 3.13 resolve() raises on a loop of links
    if p.is_symlink() and not Path(os.path.realpath(p)).is_relative_to(d):
        fail("P05", f"{p.relative_to(d).as_posix()}: a link that leaves the package: it is not read")
if fallos: sys.exit(1)
documentos = [p for p in documentos if p.is_file()]
inv = normalizar(json.loads(inv_path.read_text()))
capas_md = {}
for p in sorted(d.glob("L[1-6]-*.md")):
    if not p.is_file():  # a broken link, a loop or a folder: reading it would crash
        fail("P01", f"{p.name} cannot be read: it is not a file")
        continue
    primero = capas_md.setdefault(p.name[:2], p)
    if primero != p:  # only one of the two would be read by the other checks
        fail("P01", f"{p.name[:2]} has two files ({primero.name}, {p.name}): keep one")
for p in documentos:
    if p.parent == d and re.match(r"(?i)l\d(?![a-z])", p.name) and p not in capas_md.values() and not re.match(r"L[1-6]-.*\.md$", p.name):
        fail("P01", f"{p.name} is not read as a layer file: name it L<1-6>-<name>.md, or do not start it with a layer number")
for fila in re.findall(r"^\| (L[1-6]) [^|]*\| (sí[^|]*|yes[^|]*|no)\s*\|[^|]*\| ([^|]*)\|", readme.read_text(), re.M):
    capa, aplica, estado = fila[0], fila[1].strip(), fila[2].strip()
    if aplica.startswith("no") and capa in capas_md: fail("P01", f"{capa} marked «no» but has a file")
    if aplica.startswith(("sí", "yes")) and estado in ("hecha", "done") and capa not in capas_md: fail("P01", f"{capa} done but has no file")

# P2: each layer file has header, the 7 sections in order and a traceability footer with commit.
for capa, f in sorted(capas_md.items()):
    t = f.read_text()
    if not t.startswith(f"# {capa} ·"): fail("P02", f"{f.name}: title must start with «# {capa} ·»")
    if not re.search(r"^(?:Sistema|System): .+ · (?:Capa|Layer): L\d · (?:Ambiente|Environment): .+$", t, re.M): fail("P02", f"{f.name}: missing the System/Layer/Environment line")
    if not re.search(r"^(?:Estado del documento|Document status): .+ · (?:Revisado|Reviewed): \d{4}-\d\d-\d\d .+ · Commit: `[0-9a-f]{7,}`", t, re.M): fail("P02", f"{f.name}: missing the status, reviewed and commit line")
    titulos = re.findall(r"^## (?:\d+\. )?(.+)$", t, re.M)
    pos = [min((titulos.index(s) for s in par if s in titulos), default=-1) for par in SECCIONES]
    if -1 in pos or pos != sorted(pos): fail("P02", f"{f.name}: missing or out-of-order sections ({[par[0] for par, p in zip(SECCIONES, pos) if p < 0]})")
    if not re.search(r"^## (?:Pie de trazabilidad|Traceability footer)\s+- (?:Escrito contra el commit|Written against commit) `[0-9a-f]{7,}`", t, re.M): fail("P02", f"{f.name}: missing the traceability footer with commit")

# P3: inventory: unique ids, valid statuses, «verified» has evidence, relation ends exist.
ids = [e["id"] for e in inv["elements"]]
for x in set(i for i in ids if ids.count(i) > 1): fail("P03", f"duplicate id: {x}")
for e in inv["elements"]:
    if e.get("status") not in ESTADOS: fail("P03", f"{e['id']}: invalid status {e.get('status')!r}")
    if e.get("status") == "verified" and not e.get("evidence"): fail("P03", f"{e['id']}: verified without evidence")
for r in inv["relations"]:
    for k in ("from", "to"):
        if r[k] not in ids and not r[k].startswith("L"): fail("P03", f"relation with a missing id: {r[k]}")
    if r.get("status") not in ESTADOS: fail("P03", f"relation {r['from']}→{r['to']}: invalid status {r.get('status')!r}")
    if r.get("status") == "verified" and not r.get("evidence"): fail("P03", f"relation {r['from']}→{r['to']}: verified without evidence")

# P4: every id cited in a document exists in the inventory; every inventory element appears in some document.
texto = "\n".join(f.read_text() for f in capas_md.values())
propios = {i for i in re.findall(r"\bL[1-6]-[a-z0-9-]+\b", texto)}
for i in sorted(propios - set(ids)): fail("P04", f"cited id that does not exist in the inventory: {i}")
for i in ids:
    if i not in texto: fail("P04", f"inventory element that appears in no document: {i}")

# «az vm show, 2026-12-20»: evidence that comes from a command; it is not run, only its form is read
COMANDO = re.compile(r"\s*\S+\s.*?\S\s*, (\d{4}-\d\d-\d\d)\s*")

def es_comando(texto):
    m = COMANDO.fullmatch(texto)
    if not m:
        return False
    try:
        fecha = datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return False
    # one day of slack: the machine that checks may be in an earlier time zone than whoever wrote the date
    return fecha <= datetime.date.today() + datetime.timedelta(days=1)

# A value that only stands for a secret: a placeholder (${VAR}, $VAR, {name}, {{name}}, <name>, %VAR%, ***) or the name
# of a type, as in the example of an API. It must be the whole value: a quoted one closes its quote right after it, and
# what follows may not be text stuck to it, nor an assignment of a quoted text later on the line («: string = "…"»).
# Every repetition is bounded or cannot give characters back, so a long line stays cheap.
_TIPO = r"(?:string|number|boolean|integer|object|array)"
_MARCA = (r"""(?:\$\{\{\s*[\w.-]+\s*\}\}|\$\{[\w.]+\}|(?-i:\$[A-Z_][A-Z0-9_]*)|\{\{?\s*[\w.-]+\s*\}?\}|<[A-Za-z_][\w .-]{0,80}>|%\w+%|\*+(?!\*)"""
          + r"""|""" + _TIPO + r"""(?:\[\])?(?:\|(?:null|undefined|""" + _TIPO + r"""))?|\{\s*"type"\s*:\s*\x22""" + _TIPO + r"""\x22\s*\})""")
_FIN = (r"""(?:["'`)\]}>*_.:?!]{0,8})(?:</?[\w-]+/?>)?(?:[,;]?(?:(?m:$)|\s(?![^\n]{0,200}?(?:=|\?\?|\|\|)\s*\[?\s*["'`]))"""
        r"""|[,;&|](?=\s*["']?[\w.-]+["']?\s*[:=]))""")
_EJEMPLO = r"""(?:(?P<comilla>["'])""" + _MARCA + r"""(?P=comilla)|(?!["'])[*_]{0,3}""" + _MARCA + r""")""" + _FIN
# The keyword may be a quoted key («"password": …»). «pwd» only as a key or before «=», not in OLDPWD, and not for the
# working folder: a value that is a path, $(…) or a variable followed by «/».
SECRETO = re.compile(r"""(?i)(password|passwd|secret|token|(?<!(?-i:OLD))pwd(?=["']\s*[:=]|\s*=)(?!["']?\s*[:=]\s*["']?(?:/|\$\(|\$\{?\w+\}?/)))["']?\s*[:=]\s*"""
                     + f"(?!{_EJEMPLO})" + r"""[^\s`]{6,}|postgres://[^ ]*:[^ ]*@""")
def tapa(citado):
    """A quoted link or path without what P05 takes for a credential. Only the quoted value: the tool's own words and
    the ids of the inventory may end in «token» or «password»."""
    return SECRETO.sub(lambda m: f"{m.group(1)}=***" if m.group(1) else "postgres://***@", citado)

# A user or token written inside an address: any user in http(s), user:password in another scheme (ssh://git@host is
# not one), or a token in the query. A placeholder (${VAR}, $VAR, {name}, %VAR%, ***) is not a credential.
USUARIO_URL = re.compile(r"://([^/\s`\"'@<>|\\]+)@")
CONSULTA_URL = re.compile(r"(?i)[?&](?:sig|private_token|access_token|token|api_key|apikey)=([^&\s`\"'<>|\\]{6,})")
MARCADOR = re.compile(r"\$\{[^}]*\}|\$[A-Z_][A-Z0-9_]*|\{[^}]*\}|%\w+%|\*+")

def direccion_con_clave(texto):
    if CLAVE_CON_BARRA.search(texto): return True
    for m in USUARIO_URL.finditer(texto):
        usuario, dos_puntos, clave = m.group(1).partition(":")
        if re.search(r"[?#]", usuario): continue  # the «@» is in a query or a fragment, not before a host
        if dos_puntos:
            puerto = re.match(r"\d+[?#]", clave) and ("." in usuario or usuario.lower() == "localhost")  # «host.tld:8080?x=a@b»
            if not puerto and not MARCADOR.fullmatch(clave): return True
        elif texto[max(0, m.start() - 5):m.start()].lower().endswith(("http", "https")) and not MARCADOR.fullmatch(usuario):
            return True
    return any(not MARCADOR.fullmatch(m.group(1)) for m in CONSULTA_URL.finditer(texto))

def existe(ruta):
    try:
        return ruta.exists()
    except (OSError, ValueError):  # a name too long or with a NUL byte
        return False

# P5: relative links resolve; no paths outside the repository; no credential patterns.
for f in documentos:
    datos = f.read_bytes()
    t, nombre = decodificar(datos), f.relative_to(d).as_posix()
    # text appended in ASCII or UTF-8 to a UTF-16 file is garbled when read as UTF-16: it is checked as UTF-8 too
    vistas = [t, datos.decode("utf-8", errors="replace")] if datos[:2] in (b"\xff\xfe", b"\xfe\xff") else [t]
    if "\x00" in t:  # UTF-16 without its mark, UTF-32 or binary: no pattern would match, so it is not taken as read
        fail("P05", f"{nombre}: cannot be read as UTF-8 or UTF-16 with a byte order mark")
    rotos, ausentes, fuera, credencial = {}, {}, False, False  # dicts: each name once, in order
    for vista_ in vistas:
        for m in re.findall(r"\]\(([^)#]+)\)", vista_):
            if not m.startswith("http") and not existe(f.parent / m): rotos[m] = None
        for m in re.findall(r"`((?:diagrams|diagramas|puml|\.\./)[^`\s]+\.(?:dsl|svg|md|json|drawio))`", vista_):
            # from the folder of the document or of the package (a document in a subfolder may write either); with «..»
            # anywhere, only from the document: from the package folder it would leave the package
            bases = (f.parent,) if ".." in Path(m).parts else (f.parent, d)
            if not any(existe(base / c / m) for base in bases for c in ("", "diagrams", "diagramas")): ausentes[m] = None
        # the ficha's «Repositorio» / «Repository» field may give the local path (a system without remote has no other locator)
        sin_repo = "\n".join(l for l in vista_.splitlines() if not l.startswith(("| Repositorio", "| Repository")))
        fuera = fuera or bool(re.search(r"(?:~/|/Users/|/home/)", sin_repo))
        credencial = credencial or bool(SECRETO.search(vista_)) or direccion_con_clave(vista_)
    for m in rotos: fail("P05", f"{nombre}: broken link {tapa(m)}")
    for m in ausentes: fail("P05", f"{nombre}: cited file does not exist {tapa(m)}")
    if fuera: fail("P05", f"{nombre}: path outside the repository")
    if credencial: fail("P05", f"{nombre}: possible credential")
# the inventory is delivered whole: both names, as written (a repeated key is dropped on reading) and decoded («\\/»)
for f in (d / "inventory.json", d / "inventario.json"):
    if not existe(f): continue
    crudo = f.read_text()
    try:
        leido = json.dumps(json.loads(crudo), ensure_ascii=False)
    except ValueError:
        leido = ""
    if direccion_con_clave(crudo) or direccion_con_clave(leido): fail("P05", f"{f.name}: possible credential in an address")
# commands are where a password gets pasted; anchors quote code, so the other entries are not searched. The value is not printed.
for x in inv["elements"] + inv["relations"]:
    evidencia = x.get("evidence")
    if isinstance(evidencia, list) and any(isinstance(e, str) and COMANDO.fullmatch(e) and SECRETO.search(e) for e in evidencia):
        fail("P05", f"{x.get('id') or str(x.get('from')) + '→' + str(x.get('to'))}: possible credential in a command of its evidence")

# P6 (needs --source): each `file:line` evidence points to an existing line, and that line holds its «anchor».
if reparar and not fuente:
    sys.exit("--repair needs --source")
if fuente:
    # brackets and parentheses are part of real paths (Next.js: app/(admin)/items/[id]/route.ts)
    REF = re.compile(r"((?:[\w./@+()\[\]-])*\.[A-Za-z][A-Za-z0-9]*|(?:[\w./@+()\[\]-])*(?:Dockerfile|Makefile|Jenkinsfile|Procfile|Gemfile|Rakefile|Vagrantfile)):(\d+)(?:[-–—](\d+))?")
    n = 0
    reemplazos = {}  # evidence string as written -> repaired
    movidas = {}  # "file:line" as written -> set of "file:line" where the anchor is now
    quietas = set()  # citations used somewhere without having moved: never rewritten in the documents
    solo_comando = []  # verified items that rest on nothing this script can check
    raiz = fuente.resolve()
    for x in inv["elements"] + inv["relations"]:
        evidencia = x.get("evidence", [])
        quien = x.get("id") or f"{x.get('from')}→{x.get('to')}"
        if not isinstance(evidencia, list) or not all(isinstance(e, str) for e in evidencia):
            fail("P06", f"{quien}: «evidence» must be a list of texts"); continue
        if x.get("status") == "verified" and evidencia and not any(REF.search(e) or es_comando(e) for e in evidencia):
            fail("P06", f"{quien}: verified without any file:line citation or «command, YYYY-MM-DD» in its evidence")
        elif x.get("status") == "verified" and evidencia and not any(REF.search(e) for e in evidencia):
            solo_comando.append(quien)
        for k, ev in enumerate(evidencia):
            cambios = []
            for m in REF.finditer(ev):
                escrita = m.group(1).split("](")[-1]  # a markdown link «[text](path» is not part of the path
                for abre, cierra in ("()", "[]"):
                    while escrita.count(abre) > escrita.count(cierra):
                        escrita = escrita.split(abre, 1)[1]
                cita = escrita + m.group(0)[len(m.group(1)):]
                sin_punto = re.sub(r"^(?:\./)+(?!/)", "", escrita)  # «./a.py:1» and «a.py:1» are one citation
                clave = sin_punto + m.group(0)[len(m.group(1)):]
                n += 1; ruta = fuente / escrita
                if not ruta.resolve().is_relative_to(raiz): quietas.add(clave); fail("P06", f"{cita}: the evidence is outside --source"); continue
                if not ruta.is_file(): quietas.add(clave); fail("P06", f"evidence points to a missing file: {cita}"); continue
                lineas = ruta.read_text(errors="ignore").splitlines()
                ini, fin = int(m.group(2)), int(m.group(3) or m.group(2))
                if ini < 1 or fin < ini: quietas.add(clave); fail("P06", f"{cita}: invalid line number or range"); continue
                # optional anchor «text»: it must appear in the cited lines, so a shifted line number is caught
                siguiente = REF.search(ev, m.end())
                ancla = re.match(r"\s*(?:[^«]*?)«([^»]+)»", ev[m.end():siguiente.start() if siguiente else len(ev)])
                if fin <= len(lineas) and (not ancla or ancla.group(1) in "\n".join(lineas[ini - 1:fin])):
                    quietas.add(clave); continue
                donde = [i for i, l in enumerate(lineas, 1) if ancla and not m.group(3) and ancla.group(1) in l]
                if len(donde) == 1 and re.match(r"\s*[-–—]\s*\d", ev[m.end():]):
                    # «file:8 – 9»: rewriting the first number would corrupt what reads as a range
                    quietas.add(clave)
                    decir(f"WARN P06 {cita}: «{ancla.group(1)}» is now on line {donde[0]}; not relocated because a dash and a number follow, review by hand")
                elif len(donde) == 1:
                    nueva = f"{escrita}:{donde[0]}"
                    movidas.setdefault(clave, set()).add(f"{sin_punto}:{donde[0]}")
                    cambios.append((m.end() - len(cita), m.end(), nueva))
                    decir(f"WARN P06 {cita}: «{ancla.group(1)}» is now on line {donde[0]}")
                elif fin > len(lineas):
                    quietas.add(clave)
                    fail("P06", f"{cita}: the file has only {len(lineas)} lines")
                else:
                    quietas.add(clave)
                    fail("P06", f"{cita}: the line does not contain «{ancla.group(1)}»" + (f" and the text is on {len(donde)} lines" if donde else ""))
            if reparar and cambios:
                for a, b, nueva in reversed(cambios):
                    ev = ev[:a] + nueva + ev[b:]
                reemplazos[evidencia[k]] = ev
    decir(f"P06: {n} file:line reference(s) checked")
    if solo_comando:
        decir(f"NOTE P06: {len(solo_comando)} verified item(s) rest only on commands, which are not run: {', '.join(solo_comando)}")
    if reparar and movidas:
        destinos = [inv_path, readme, *capas_md.values()]
        fuera = [f.name for f in destinos if not f.resolve().is_relative_to(d)]
        if fuera:
            sys.exit(one_line(f"--repair does not write through links that leave the package: {', '.join(fuera)}"))

        def escribir(f, cambiar):
            with f.open(newline="") as h:  # newline="" keeps CRLF files as they are
                antes = h.read()
            despues = cambiar(antes)
            if despues != antes:
                with f.open("w", newline="") as h:
                    h.write(despues)

        def en_inventario(crudo):
            # rewrites the raw text, so the file keeps its own key names («evidence» or «evidencia») and language
            for antes, despues in reemplazos.items():
                for ascii_ in (False, True):  # the file may escape non-ASCII characters
                    crudo = crudo.replace(json.dumps(antes, ensure_ascii=ascii_), json.dumps(despues, ensure_ascii=ascii_))
            return crudo

        escribir(inv_path, en_inventario)
        unicas = {a: next(iter(b)) for a, b in movidas.items() if len(b) == 1 and a not in quietas}
        def patron(citas):
            # a document may write the path with «./» in front; not a longer path, a longer line number or a range
            alternativas = "|".join(map(re.escape, sorted(citas, key=len, reverse=True)))
            return re.compile(r"(?<![\w./@+-])((?:\./)*)(" + alternativas + r")(?!\d|,\d|[ \t]*[-–—][ \t]*\d)")

        for a, b in movidas.items():
            if a not in unicas:
                donde_queda = [f"{f.name}:{i}" for f in [readme, *capas_md.values()]
                               for i, linea in enumerate(f.read_text().splitlines(), 1) if patron([a]).search(linea)]
                en = f" (in {', '.join(donde_queda)})" if donde_queda else ""
                decir(f"WARN P06 {a}: not changed in the documents{en} because it has other uses ({', '.join(sorted(b))}); "
                      "review by hand now: a later run does not repeat this")
        if unicas:
            # one pass, so that 8→10 and 10→12 do not chain
            for f in [readme, *capas_md.values()]:
                escribir(f, lambda texto: patron(unicas).sub(lambda m: m.group(1) + unicas[m.group(2)], texto))
        decir(f"P06: {len(movidas)} citation(s) relocated; review the diff before keeping it")

# P11: section 5 shows its diagrams. An image that Markdown renders is embedded; a format it cannot render, or a view
# with several images, stays as a link. A diagram path written without a link is never enough.
MOSTRABLES = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
IMAGENES = MOSTRABLES | {".pdf", ".vsdx"}
EXPORTADAS = {"puml", "png", "svg", "drawio"}  # subfolders that hold exports of the model in their parent folder
RUTA = r"\(\s*(<[^<>\n]*>|[^)\s]+)(?:\s+\"[^\"\n]*\")?\s*\)"
TEXTO = r"\[(?:[^\[\]]|\[[^\]]*\])*\]"
IMAGEN = re.compile("!" + TEXTO + RUTA)
ENLACE = re.compile(TEXTO + RUTA)
ENLACE_HTML = re.compile(r"<a\b[^>]*?\bhref\s*=\s*[\"']([^\"']+)[\"'][^>]*>", re.I)
IMG_HTML = re.compile(r"<img\b[^>]*?\bsrc\s*=\s*[\"']([^\"']+)[\"'][^>]*>", re.I)
DEFINICION = re.compile(r"^ {0,3}\[([^\]]+)\]:[ \t]*(<[^<>\n]*>|\S+)", re.M)
POR_REFERENCIA = re.compile(r"(!?)\[([^\[\]]*)\]\[([^\[\]]*)\]")

ABREVIADA = re.compile(r"(!?)\[([^\[\]]+)\](?![\[(:])")

def extension(ruta):
    """From the last dot of the name: a file called only «.svg» has one too, which Path.suffix does not see."""
    nombre = ruta.name.lower()
    return nombre[nombre.rfind("."):] if "." in nombre else ""

def vista(ruta):
    carpeta = ruta.parent.parent if ruta.parent.name in EXPORTADAS else ruta.parent
    return carpeta.resolve(), ruta.stem.lower().removeprefix("structurizr-")

def resolver(ruta, aviso):
    try:
        real = ruta.resolve()
        real.stat()
    except FileNotFoundError:
        pass
    except (OSError, ValueError, RuntimeError):  # name too long, NUL byte, loop of links
        if f"FAIL P11 {aviso}" not in fallos:
            fail("P11", aviso)
        return None
    return real

def destino(f, ruta):
    limpia = unquote(re.split(r"[#?]", ruta.strip("<>"))[0])
    if not limpia or re.match(r"[a-z][a-z0-9+.-]+:", limpia, re.I):
        return None
    return resolver(f.parent / limpia, f"{f.name}: link that cannot be read: {limpia[:80]}")

CARPETAS = [c for c in (d / "diagrams", d / "diagramas") if c.is_dir()]
versiones = {}
for g in [*d.glob("*"), *(x for c in CARPETAS for x in c.rglob("*"))]:
    if extension(g) in IMAGENES and not g.stem.endswith("-key"):
        real = resolver(g, f"file that cannot be read: {g.name[:80]}")
        if real:
            versiones.setdefault(vista(g), set()).add(real)
def clave_fuente(ruta):
    return ruta.relative_to(d).as_posix() if ruta.is_relative_to(d) else ruta.name

FUENTES = {".dsl", ".drawio", ".mmd", ".puml"}
fuentes = [r for g in [*d.glob("*"), *(x for c in CARPETAS for x in c.rglob("*"))] if extension(g) in FUENTES
           if (r := resolver(g, f"file that cannot be read: {g.name[:80]}"))]

def fuentes_de(clave):
    propias = {g for g in fuentes if vista(g) == clave}
    escritas = {g for g in propias if not (extension(g) == ".puml" and g.parent.name in EXPORTADAS)}
    return escritas or {g for g in fuentes if extension(g) == ".dsl" and g.parent == clave[0]} or propias

en_seccion_5 = set()  # views (folder, name) that some section 5 links or shows
# «Legend: …» or «Leyenda: …» as a line of its own, maybe in a list, a quote or with emphasis; its text may be on that
# line or in a list right below (one blank line at most)
LEYENDA = re.compile(r"^[ \t]*(?:>[ \t]*)*(?:[-*][ \t]+)?[*_]*(?:Legend|Leyenda)[*_ \t]*:(?:[*_ \t]*[^*_ \t\n]|"
                     r"[*_ \t]*\n(?:[ \t>]*\n)?[ \t]*(?:>[ \t]*)*(?:[-*+]|\d{1,9}[.)])[ \t]+\S)", re.M | re.I)
for f in capas_md.values():
    completo = f.read_text()
    m = re.search(r"^## (?:\d+\. )?(?:Diagrams|Diagramas)[ \t]*$(.*?)(?=^## |\Z)", completo, re.M | re.S)
    if not m:
        continue
    # comments and code blocks (Mermaid included) are not text a reader follows
    seccion = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S)
    seccion = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1", "", seccion, flags=re.M | re.S)
    definiciones = {k.lower(): v for k, v in DEFINICION.findall(completo)}
    def en_linea(x):
        ruta = definiciones.get((x.group(3) or x.group(2)).lower())
        return f"{x.group(1)}[{x.group(2)}]({ruta})" if ruta else x.group(0)
    def abreviada(x):
        ruta = definiciones.get(x.group(2).lower())
        return f"{x.group(1)}[{x.group(2)}]({ruta})" if ruta else x.group(0)
    seccion = POR_REFERENCIA.sub(en_linea, DEFINICION.sub("", seccion))
    seccion = ABREVIADA.sub(abreviada, seccion)
    prosa = re.sub(r"`[^`\n]*`", "", seccion)  # an example written as code shows nothing
    mostradas = {destino(f, r) for r in IMAGEN.findall(prosa) + IMG_HTML.findall(prosa)}
    # images go first, so that a clickable image «[![…](x)](x)» is an image and then a link
    enlaces = ENLACE.findall(IMG_HTML.sub("", IMAGEN.sub("image", prosa))) + ENLACE_HTML.findall(prosa)
    enlazados = {destino(f, r) for r in enlaces} - {None}
    for a_donde in sorted((mostradas | enlazados) - {None}):
        clave = vista(a_donde)
        if a_donde not in versiones.get(clave, ()):
            continue
        en_seccion_5.add(clave)
        if not enlazados & versiones[clave]:
            fail("P11", f"{f.name}: image shown without a link to its file: {clave_fuente(a_donde)}")
        posibles = fuentes_de(clave)
        if not posibles:
            fail("P11", f"{f.name}: no source file in the package for {clave_fuente(a_donde)}")
        elif not enlazados & posibles:
            fail("P11", f"{f.name}: no link to the source of {clave_fuente(a_donde)} ({', '.join(sorted(map(clave_fuente, posibles)))})")
    # the legend is a line of text under each diagram: between its image and the next one (warning only)
    dibujos = sorted((x.start(), x.end(), a) for patron_ in (IMAGEN, IMG_HTML) for x in patron_.finditer(prosa)
                     if (a := destino(f, x.group(1))) and a in versiones.get(vista(a), ()))
    for k, (_, fin, a_donde) in enumerate(dibujos):
        hasta = dibujos[k + 1][0] if k + 1 < len(dibujos) else len(prosa)
        if not LEYENDA.search(prosa, fin, hasta):
            decir(f"WARN P11 {f.name}: no «Legend:» line under the diagram {clave_fuente(a_donde)}")
    sueltas = ENLACE.sub("", IMAGEN.sub("", seccion))
    for ruta in re.findall(r"`([^`\s*?<>{}]+\.(?:dsl|svg|png|jpe?g|gif|webp|drawio|mmd|puml|pdf|vsdx))`", sueltas, re.I):
        fail("P11", f"{f.name}: diagram cited without a link: {ruta}")
    enlazada = any(extension(destino(f, r) or Path()) in IMAGENES | {".drawio"} for r in enlaces)
    nombra = re.search(r"(?:diagrams|diagramas)/|\.dsl\b", seccion)
    hay_imagen = any(extension(g) in MOSTRABLES for rutas in versiones.values() for g in rutas)
    if nombra and hay_imagen and not mostradas and not enlazada and not re.search(r"^[ \t]*(?:```|~~~)[ \t]*mermaid", m.group(1), re.M):
        fail("P11", f"{f.name}: section 5 names the diagrams and shows none")
    for ruta in enlaces:
        a_donde = destino(f, ruta)
        if a_donde is None or extension(a_donde) not in MOSTRABLES or not a_donde.is_file():
            continue
        if a_donde not in mostradas and len(versiones.get(vista(a_donde), ())) <= 1:
            fail("P11", f"{f.name}: image linked but not shown: {ruta}")

for clave in sorted(set(versiones) - en_seccion_5):
    fail("P11", f"diagram that no section 5 links: {clave_fuente(sorted(versiones[clave])[0])}")

# P13: L4 says who reads and who writes each store, or why it does not.
ESCRIBE = {"writes", "who writes", "writers", "escribe", "escriben", "quién escribe", "escritores"}
LEE = {"reads", "who reads", "readers", "lee", "leen", "quién lee", "lectores"}
SIN_MATRIZ = re.compile(r"^(?:[-*] )?[*_]*(?:No reader/writer matrix|Sin matriz de lectores y escritores)[*_]*:"
                        r"(?![*_ \t]*<(?:reason|motivo)>)[*_ \t]*[^*_ \t\n]", re.M)
if "L4" in capas_md:
    t = re.sub(r"<!--.*?-->", "", capas_md["L4"].read_text(), flags=re.S)
    t = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1", "", t, flags=re.M | re.S)
    hay_matriz = False
    lineas = t.split("\n")
    for i in range(len(lineas) - 2):
        cabecera = {c.strip(" *_").lower() for c in lineas[i].strip("|").split("|")}
        if lineas[i].startswith("|") and cabecera & ESCRIBE and cabecera & LEE and lineas[i + 2].startswith("|"):
            hay_matriz = True
    if not hay_matriz and not SIN_MATRIZ.search(t):
        fail("P13", f"{capas_md['L4'].name}: no table with «Writes» and «Reads» columns and no line "
             "«No reader/writer matrix: <reason>»")

# P12: a diagram says the same as the inventory: «unconfirmed» and «proposed» elements and relations carry that tag.
# A diagram element is matched by the property «stratamap.id», or else by having the inventory name.
MARCAS = {"unconfirmed": {"Unconfirmed", "Por confirmar"}, "proposed": {"Proposed", "Propuesto"}}
por_nombre = {}
for e in inv["elements"]:
    por_nombre.setdefault(e.get("name"), []).append(e["id"])
estado_de = {}
for e in inv["elements"]:
    estado_de.setdefault(e["id"], set()).add(e.get("status"))
estados_par = {}
for r in inv["relations"]:
    estados_par.setdefault((r["from"], r["to"]), set()).add(r.get("status"))
def leer_modelo(w):
    modelo = json.loads(w.read_text()).get("model", {})
    nodos, flechas, elementos = {}, [], []
    pendientes = [(e, []) for k in ("people", "softwareSystems", "customElements") for e in modelo.get(k, [])]
    while pendientes:
        e, padres = pendientes.pop()
        propio = (e.get("properties") or {}).get("stratamap.id")
        if propio and not isinstance(propio, str):
            raise TypeError("stratamap.id is not a text")
        cadena = [[propio] if propio else por_nombre.get(e.get("name"), []), *padres]  # itself, then what contains it
        nodos[e["id"]] = (e.get("name"), cadena)
        elementos.append((e.get("name"), cadena[0], set((e.get("tags") or "").split(","))))
        flechas += e.get("relationships", [])
        pendientes += [(h, cadena) for h in e.get("containers", []) + e.get("components", [])]
    salida = []
    for r in flechas:
        if r.get("linkedRelationshipId") or r["sourceId"] not in nodos or r["destinationId"] not in nodos:
            continue  # implied by another arrow, or an end that is not a software element
        salida.append((nodos[r["sourceId"]], nodos[r["destinationId"]], set((r.get("tags") or "").split(","))))
    return elementos, salida

def marca_mal(estados, puestas, heredada=False):
    tienen = {s for s, marcas in MARCAS.items() if marcas & puestas}
    esperadas = estados if estados <= set(MARCAS) else set()
    # more doubt than the inventory is only cautious for an inferred fact, or when the state is the system's, not this arrow's
    de_mas = set() if heredada or "inferred" in estados else tienen - estados
    return bool((esperadas and not tienen & esperadas) or de_mas)

modelos = sorted(d.rglob("workspace.json"))  # wherever it is kept, as the export step does
if not modelos and any(d.rglob("workspace.dsl")):
    decir("WARN P12 there is a workspace.dsl and no exported workspace.json: element and arrow states were not checked")
for w in modelos:
    try:
        elementos, flechas = leer_modelo(w)
    except (ValueError, KeyError, TypeError, AttributeError):
        fail("P12", f"{w.parent.name}/{w.name}: not a readable Structurizr model; export it again")
        continue
    if not elementos:  # nothing would be compared, and the check would pass
        fail("P12", f"{w.parent.name}/{w.name}: the model has no elements; export it again")
    dudosos = set()  # names that several elements of the inventory share with different states
    for nombre, propios_, puestas in elementos:
        if len({frozenset(estado_de.get(x, ())) for x in propios_}) > 1:
            dudosos.add(str(nombre))
        estados = set().union(*(estado_de.get(x, set()) for x in propios_))
        if estados and marca_mal(estados, puestas):  # an element that is not in the inventory is left alone
            fail("P12", f"{w.parent.name}/{w.name}: the element {nombre} does not show the state of the inventory ({', '.join(sorted(map(str, estados)))})")
    if dudosos:
        decir(f"WARN P12 {len(dudosos)} name(s) shared by inventory elements with different states, so their tags may not be checked in full; "
              f"give each diagram element its «stratamap.id»: {'; '.join(sorted(dudosos))}")
    sin_par = []
    for (a, cadena_a), (b, cadena_b), puestas in flechas:
        # the nearest relation wins: an arrow of a container may be recorded in the inventory for its system
        niveles = sorted(((i, j) for i in range(len(cadena_a)) for j in range(len(cadena_b))), key=lambda n: (sum(n), n))
        estados, heredada = set(), False
        for i, j in niveles:
            estados = set().union(*(estados_par.get((x, y), set()) for x in cadena_a[i] for y in cadena_b[j]))
            if estados:
                heredada = i + j > 0
                break
        if not estados:
            sin_par.append(f"{a} → {b}")
            continue
        if marca_mal(estados, puestas, heredada):
            fail("P12", f"{w.parent.name}/{w.name}: the arrow {a} → {b} does not show the state of the inventory ({', '.join(sorted(map(str, estados)))})")
    if sin_par:
        decir(f"WARN P12 {len(sin_par)} arrow(s) with no relation in the inventory, state not checked: {'; '.join(sorted(map(str, sin_par)))}")

# P07 (warning only): readable tables. More than 6 columns or a cell over 260 characters means the table
# should be split or the detail moved to a paragraph (style guide, "Tablas").
avisos = 0
for f in [readme, *capas_md.values()]:
    bloque = []
    for n, linea in enumerate(f.read_text().split("\n") + [""], 1):
        if linea.startswith("|"):
            bloque.append((n, linea))
            continue
        if bloque:
            cols = bloque[0][1].count("|") - 1
            if cols > 6:
                avisos += 1; decir(f"WARN P07 {f.name}:{bloque[0][0]}: table of {cols} columns (maximum 6)")
            for m, l in bloque:
                celdas = [c for c in l.strip("|").split("|")]
                if any(len(c) > 260 for c in celdas):
                    avisos += 1; decir(f"WARN P07 {f.name}:{m}: cell over 260 characters; move the detail to a paragraph"); break
            bloque = []
decir(f"P07: {avisos} table warning(s)")

# P08: the counts stated in the text match the inventory (README totals; rows of each layer's inventory section).
m = re.search(r"\((\d+) (?:elementos|elements), (\d+) (?:relaciones|relations)\)", readme.read_text())
if m and (int(m.group(1)), int(m.group(2))) != (len(ids), len(inv["relations"])):
    fail("P08", f"README says {m.group(1)} elements and {m.group(2)} relations; the inventory has {len(ids)} and {len(inv['relations'])}")
for capa, f in sorted(capas_md.items()):
    t = f.read_text()
    sec = re.search(r"^## 3\. (?:Inventario|Inventory)\n(.*?)^## 4\.", t, re.M | re.S)
    if sec:
        filas = len(re.findall(rf"^\| {capa}-", sec.group(1), re.M))
        reales = len([i for i in ids if i.startswith(capa + "-")])
        if filas != reales: decir(f"WARN P08 {f.name}: the document's inventory has {filas} rows and the JSON {reales} elements of {capa} (the missing ones must appear in another section)")

# P09: a platform must explain how an outside application plugs into it (what matters most to the people who will use it).
tipo = re.search(r"^(?:Tipo de sistema|System type): (.+)$", readme.read_text(), re.M)
if tipo and any(p in tipo.group(1).lower() for p in ("plataforma", "platform")):
    if "L1" in capas_md and "L2" not in capas_md:
        fail("P09", "it is a platform: L1 is not delivered without L2 (the platform as a single box says nothing)")
    if "L3" in capas_md and not re.search(r"^#{2,4} (?:\d+(?:\.\d+)* )?(?:Cómo integrar una aplicación externa|How to integrate an external application)", capas_md["L3"].read_text(), re.M):
        fail("P09", "it is a platform and L3 has no section «How to integrate an external application»")

# P10 (warning only): every container says where it runs, both in the inventory (`runs_on`) and in the L2 table.
sin_donde = [e["id"] for e in inv["elements"] if e.get("type") == "container" and not e.get("runs_on")]
if sin_donde and "L2" in capas_md:
    decir(f"WARN P10: containers without «runs on» in the inventory: {', '.join(sin_donde)}")
elif "L2" in capas_md and any(e.get("type") == "container" for e in inv["elements"]) and not any(c in capas_md["L2"].read_text() for c in ("Dónde corre", "Runs on")):
    decir("WARN P10: the L2 container table has no «Runs on» column (or «Dónde corre»)")

decir(f"Package {d.name}: {len(ids)} elements, {len(inv['relations'])} relations, {len(capas_md)} layers")
decir("NOT CHECKED: coverage (code that nobody documented) and the review by the system owner")
decir("OK" if not fallos else f"{len(fallos)} check(s) failed")
sys.exit(1 if fallos else 0)
