#!/usr/bin/env python3
"""Automatic quality checklist for architecture diagrams.

Usage:
  python3 -I scripts/lint_diagrams.py drawio <file.drawio> [--max-dias 180]
  python3 -I scripts/lint_diagrams.py structurizr <workspace.json> [--max-dias 180]

The Structurizr input is the JSON export of the workspace
(`structurizr export -workspace workspace.dsl -format json`).

Exit code 1 if any FAIL. WARN does not fail. Rules come from the Azure Well-Architected
diagram guidance (metadata, official icons) and common C4 review checklists (one level,
about 15 elements, specific relationship labels, technology, legend, review date).
"""
import datetime
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True  # no __pycache__ inside the repository that holds the tools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from safe_print import report_crashes, say

report_crashes()  # a name in a traceback must not start a CI command

VAGAS = {"usa", "uses", "use", "llama", "llamar", "calls", "call", "conecta", "connects", "accede", "invoca",
         "interactúa", "interacts", "utiliza", "se conecta", "depende de", "depends on", "relaciona"}
MAX_ELEMENTOS = 15


class Informe:
    def __init__(self):
        self.filas = []

    def add(self, nivel, regla, msg):
        self.filas.append((nivel, regla, msg))

    def ok(self, regla, msg):
        self.add("OK", regla, msg)

    def imprimir(self):
        for nivel, regla, msg in self.filas:
            say(f"[{nivel:4}] {regla}  {msg}")
        f = sum(1 for x in self.filas if x[0] == "FAIL")
        w = sum(1 for x in self.filas if x[0] == "WARN")
        print()
        say(f"Result: {f} FAIL, {w} WARN, {sum(1 for x in self.filas if x[0]=='OK')} OK")
        return 1 if f else 0


def limpio(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def vaga(etiqueta):
    return limpio(etiqueta).lower().rstrip(".") in VAGAS


def fecha_vieja(txt, max_dias):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", txt or "")
    if not m:
        return None
    return (datetime.date.today() - datetime.date.fromisoformat(m.group(1))).days > max_dias


def lint_drawio(ruta, max_dias):
    from drawio_from_json import ICONOS
    r = Informe()
    root = ET.parse(ruta).getroot()
    cells = list(root.iter("mxCell"))
    textos = [limpio(c.get("value")) for c in cells if c.get("value")]

    # each metadata key is accepted in English or Spanish (see references/languages.md)
    CLAVES_META = {"Purpose:": "Propósito:", "Level:": "Nivel:", "Source:": "Fuente:", "Date:": "Fecha:", "Status:": "Estado:"}
    def tiene_clave(t, k):
        return k in t or CLAVES_META[k] in t
    meta = next((t for t in textos if sum(tiene_clave(t, k) for k in CLAVES_META) >= 2), "")
    faltan = [k for k in CLAVES_META if not tiene_clave(meta, k)]
    (r.add("FAIL", "D01", f"incomplete metadata, missing: {', '.join(faltan)}") if faltan
     else r.ok("D01", "metadata present (purpose, level, source, date, status)"))

    v = fecha_vieja(meta, max_dias)
    if v is None:
        r.add("FAIL", "D02", "no date in the metadata")
    elif v:
        r.add("WARN", "D02", f"the diagram is more than {max_dias} days old without review")
    else:
        r.ok("D02", "recent review date")

    (r.ok("D03", "legend present") if any(t.startswith(("Legend", "Leyenda")) for t in textos)
     else r.add("FAIL", "D03", "missing legend"))

    nodos = [c for c in cells if "image=img/lib/azure2" in (c.get("style") or "") and (c.find("mxGeometry").get("width") == "56")]
    n = len(nodos)
    (r.ok("D04", f"{n} elements (maximum {MAX_ELEMENTOS})") if n <= MAX_ELEMENTOS
     else r.add("WARN", "D04", f"{n} elements: over {MAX_ELEMENTOS}, consider splitting the diagram"))

    malos = []
    for c in cells:
        st = c.get("style") or ""
        m = re.search(r"image=img/lib/azure2/([^;]+)\.svg", st)
        if m and m.group(1) not in ICONOS:
            malos.append(m.group(1))
    (r.add("FAIL", "D05", f"icons not verified: {sorted(set(malos))}") if malos
     else r.ok("D05", "all icons are in the verified catalog"))

    aristas = [c for c in cells if c.get("edge") == "1"]
    sin = [c for c in aristas if not limpio(c.get("value"))]
    (r.add("FAIL", "D06", f"{len(sin)} of {len(aristas)} arrows without a label") if sin
     else r.ok("D06", f"all {len(aristas)} arrows have a label"))
    vag = [limpio(c.get("value")) for c in aristas if vaga(c.get("value"))]
    (r.add("WARN", "D07", f"vague labels: {vag}") if vag else r.ok("D07", "no vague labels"))

    sin_det = [limpio(c.get("value"))[:40] for c in cells
               if c.get("vertex") == "1" and "whiteSpace=wrap" in (c.get("style") or "") and (c.get("style") or "").startswith("text;")
               and "<br>" not in (c.get("value") or "")]
    (r.add("WARN", "D08", f"elements without an instance name besides the service: {sin_det}") if sin_det
     else r.ok("D08", "each element shows service and instance"))
    return r.imprimir()


def lint_structurizr(ruta, max_dias):
    d = json.load(open(ruta, encoding="utf-8"))
    r = Informe()
    (r.ok("S01", "the model has a name and a description") if d.get("name") and d.get("description")
     else r.add("FAIL", "S01", "the model has no name or description"))

    props = d.get("properties") or {}
    # the model property is «reviewed» or «revisado» (both accepted)
    rev = props.get("reviewed") or props.get("revisado")
    if not rev:
        r.add("WARN", "S02", "missing the «reviewed» property (date of the last review) in the model")
    else:
        v = fecha_vieja(rev, max_dias)
        (r.add("WARN", "S02", f"reviewed more than {max_dias} days ago") if v else r.ok("S02", f"reviewed {rev}"))
    (r.ok("S03", f"source commit recorded: {props['commit']}") if props.get("commit")
     else r.add("WARN", "S03", "missing the «commit» property (traceability to the code)"))

    vistas = []
    for k, lst in (d.get("views") or {}).items():
        if isinstance(lst, list):
            vistas += lst
    sin_desc = [v.get("key") for v in vistas if not v.get("description")]
    (r.add("FAIL", "S04", f"views without a description: {sin_desc}") if sin_desc else r.ok("S04", f"all {len(vistas)} views have a description"))
    grandes = [(v.get("key"), len(v.get("elements", []))) for v in vistas if len(v.get("elements", [])) > MAX_ELEMENTOS]
    (r.add("WARN", "S05", f"views with more than {MAX_ELEMENTOS} elements: {grandes}") if grandes
     else r.ok("S05", f"no view exceeds {MAX_ELEMENTOS} elements"))

    # S10: a view with too few elements says nothing (e.g. a component view of 3 boxes): merge it or drop it.
    MIN_ELEMENTOS = 4
    vacias = [(v.get("key"), len(v.get("elements", []))) for v in vistas
              if v.get("key") and not str(v.get("key")).startswith(("Deployment", "Despliegue")) and len(v.get("elements", [])) < MIN_ELEMENTOS]
    (r.add("WARN", "S10", f"views with fewer than {MIN_ELEMENTOS} elements (they add nothing): {vacias}") if vacias
     else r.ok("S10", f"no view has fewer than {MIN_ELEMENTOS} elements"))

    # S11: every element of the model must appear in at least one view (an `include *` silently drops unconnected ones).
    def todos(e, acc):
        acc.append(e)
        for k in ("containers", "components"):
            for h in e.get(k, []) or []:
                todos(h, acc)
        return acc
    modelo = d.get("model") or {}
    elementos = []
    for e in (modelo.get("people") or []) + (modelo.get("softwareSystems") or []):
        todos(e, elementos)
    en_vistas = {x.get("id") for v in vistas for x in v.get("elements", [])}
    for v in vistas:  # views of containers/components show the parent system as a boundary
        for x in v.get("elements", []):
            en_vistas.add(x.get("id"))
    fuera = [e.get("name") for e in elementos if e.get("id") not in en_vistas]
    (r.add("FAIL", "S11", f"model elements that appear in no view: {fuera}") if fuera
     else r.ok("S11", "all model elements appear in at least one view"))

    # S15: the context view is the one a reader opens first: every person and system of the model must be in it
    # (a person who only talks to an external system is dropped by `include *`; add `include <id>`).
    contextos = (d.get("views") or {}).get("systemContextViews") or []
    if contextos:
        en_ctx = {x.get("id") for v in contextos for x in v.get("elements", [])}
        sin_ctx = [e.get("name") for e in (modelo.get("people") or []) + (modelo.get("softwareSystems") or []) if e.get("id") not in en_ctx]
        (r.add("WARN", "S15", f"people or systems missing from the context view: {sin_ctx}") if sin_ctx
         else r.ok("S15", "all people and systems appear in the context view"))

    # S12: long descriptions overflow the boxes; the detail belongs in the document tables.
    MAX_DESC = 80
    largas = [(e.get("name"), len(e.get("description", ""))) for e in elementos if len(e.get("description", "")) > MAX_DESC]
    (r.add("WARN", "S12", f"descriptions longer than {MAX_DESC} characters (long text in boxes): {largas}") if largas
     else r.ok("S12", f"no description exceeds {MAX_DESC} characters"))

    # S14: short names and relation labels (style guide E3): the detail belongs in the document tables.
    MAX_NOMBRE, MAX_REL = 30, 40
    nombres = [(e.get("name"), len(e.get("name", ""))) for e in elementos if len(e.get("name", "")) > MAX_NOMBRE]
    rels_largas = []
    for e in elementos:
        for x in e.get("relationships", []) or []:
            if len(x.get("description", "")) > MAX_REL:
                rels_largas.append((x.get("description")[:30] + "…", len(x.get("description", ""))))
    if nombres or rels_largas:
        r.add("WARN", "S14", f"names longer than {MAX_NOMBRE} characters: {nombres}; relation labels longer than {MAX_REL}: {rels_largas}")
    else:
        r.ok("S14", f"names up to {MAX_NOMBRE} and relation labels up to {MAX_REL} characters")

    # S13: if the model uses dashed lines for «unconfirmed» or «proposed» (or their Spanish tags), the default relationship style must be solid.
    etiquetas_rel = " ".join(str(x.get("tags", "")) for x in (modelo.get("people") or []) for x in x.get("relationships", []) or [])
    for e in elementos:
        etiquetas_rel += " " + " ".join(str(x.get("tags", "")) for x in e.get("relationships", []) or [])
    estilos = ((d.get("views") or {}).get("configuration") or {}).get("styles", {}).get("relationships", []) or []
    usa_punteado = any(t in etiquetas_rel for t in ("Unconfirmed", "Por confirmar", "Proposed", "Propuesto"))
    base_continua = any(x.get("tag") == "Relationship" and x.get("dashed") is False for x in estilos)
    if usa_punteado and not base_continua:
        r.add("FAIL", "S13", "there are «unconfirmed» or «proposed» relations but the base relationship style is dashed: every arrow comes out dashed")
    else:
        r.ok("S13", "the base relationship style is solid, or dashed is not used as a state")

    rels, elems = [], []

    def recorrer(e, nivel):
        elems.append((nivel, e))
        for rel in e.get("relationships", []) or []:
            rels.append((nivel, rel))
        for hijo_tipo in ("containers", "components"):
            for h in e.get(hijo_tipo, []) or []:
                recorrer(h, hijo_tipo)

    m = d.get("model", {})
    for p in m.get("people", []):
        recorrer(p, "people")
    for s in m.get("softwareSystems", []):
        recorrer(s, "systems")

    # S16: every element needs an outline color from the template; without it Structurizr draws a thin black box.
    con_borde = {x.get("tag") for x in (((d.get("views") or {}).get("configuration") or {}).get("styles", {}).get("elements", []) or []) if x.get("stroke")}
    nodos = []
    def nodos_de(lista):
        for n in lista or []:
            nodos.append(n); nodos.extend(n.get("infrastructureNodes") or []); nodos_de(n.get("children"))
    nodos_de((d.get("model") or {}).get("deploymentNodes"))
    sin_estilo = sorted({e.get("name", "?") for e in [x for _, x in elems] + nodos
                         if not con_borde & set(str(e.get("tags", "")).split(","))})
    (r.add("FAIL", "S16", f"elements without the template style (black boxes): {sin_estilo}") if sin_estilo
     else r.ok("S16", "all elements have the style of their type"))

    sin_d = [x for x in rels if not x[1].get("description")]
    (r.add("FAIL", "S06", f"{len(sin_d)} relations without a description") if sin_d else r.ok("S06", f"all {len(rels)} relations have a description"))
    vag = sorted({rel.get("description") for _, rel in rels if vaga(rel.get("description"))})
    (r.add("WARN", "S07", f"vague relation descriptions: {vag}") if vag else r.ok("S07", "no vague relation descriptions"))
    sin_t = [x for x in rels if x[0] in ("containers", "components") and not x[1].get("technology")]
    (r.add("WARN", "S08", f"{len(sin_t)} relations between containers or components without technology or protocol") if sin_t
     else r.ok("S08", "relations between containers and components state a technology or protocol"))
    sin_te = [e.get("name") for nivel, e in elems if nivel in ("containers", "components") and not e.get("technology")]
    (r.add("WARN", "S09", f"containers or components without technology: {sin_te}") if sin_te
     else r.ok("S09", "all containers and components state a technology"))
    return r.imprimir()


if __name__ == "__main__":
    args = sys.argv[1:]
    max_dias = 180
    if "--max-dias" in args:
        i = args.index("--max-dias")
        max_dias = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 2 or args[0] not in ("drawio", "structurizr"):
        sys.exit(__doc__)
    sys.exit((lint_drawio if args[0] == "drawio" else lint_structurizr)(args[1], max_dias))
