#!/usr/bin/env python3
"""Automatic quality checklist for architecture diagrams.

Usage:
  python3 -I scripts/lint_diagramas.py drawio <file.drawio> [--max-dias 180]
  python3 -I scripts/lint_diagramas.py structurizr <workspace.json> [--max-dias 180]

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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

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
            print(f"[{nivel:4}] {regla}  {msg}")
        f = sum(1 for x in self.filas if x[0] == "FAIL")
        w = sum(1 for x in self.filas if x[0] == "WARN")
        print(f"\nResultado: {f} FAIL, {w} WARN, {sum(1 for x in self.filas if x[0]=='OK')} OK")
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
    from drawio_desde_json import ICONOS
    r = Informe()
    root = ET.parse(ruta).getroot()
    cells = list(root.iter("mxCell"))
    textos = [limpio(c.get("value")) for c in cells if c.get("value")]

    meta = next((t for t in textos if sum(k in t for k in ("Propósito:", "Nivel:", "Fuente:", "Fecha:", "Estado:")) >= 2), "")
    faltan = [k for k in ("Propósito:", "Nivel:", "Fuente:", "Fecha:", "Estado:") if k not in meta]
    (r.add("FAIL", "D01", f"metadatos incompletos, faltan: {', '.join(faltan)}") if faltan
     else r.ok("D01", "metadatos presentes (propósito, nivel, fuente, fecha, estado)"))

    v = fecha_vieja(meta, max_dias)
    if v is None:
        r.add("FAIL", "D02", "sin fecha en los metadatos")
    elif v:
        r.add("WARN", "D02", f"el diagrama tiene más de {max_dias} días sin revisión")
    else:
        r.ok("D02", "fecha de revisión reciente")

    (r.ok("D03", "leyenda presente") if any(t.startswith("Leyenda") for t in textos)
     else r.add("FAIL", "D03", "falta la leyenda"))

    nodos = [c for c in cells if "image=img/lib/azure2" in (c.get("style") or "") and (c.find("mxGeometry").get("width") == "56")]
    n = len(nodos)
    (r.ok("D04", f"{n} elementos (máximo {MAX_ELEMENTOS})") if n <= MAX_ELEMENTOS
     else r.add("WARN", "D04", f"{n} elementos: sobre {MAX_ELEMENTOS}, considerar dividir el diagrama"))

    malos = []
    for c in cells:
        st = c.get("style") or ""
        m = re.search(r"image=img/lib/azure2/([^;]+)\.svg", st)
        if m and m.group(1) not in ICONOS:
            malos.append(m.group(1))
    (r.add("FAIL", "D05", f"íconos no verificados: {sorted(set(malos))}") if malos
     else r.ok("D05", "todos los íconos están en el catálogo verificado"))

    aristas = [c for c in cells if c.get("edge") == "1"]
    sin = [c for c in aristas if not limpio(c.get("value"))]
    (r.add("FAIL", "D06", f"{len(sin)} de {len(aristas)} flechas sin etiqueta") if sin
     else r.ok("D06", f"las {len(aristas)} flechas tienen etiqueta"))
    vag = [limpio(c.get("value")) for c in aristas if vaga(c.get("value"))]
    (r.add("WARN", "D07", f"etiquetas vagas: {vag}") if vag else r.ok("D07", "sin etiquetas vagas"))

    sin_det = [limpio(c.get("value"))[:40] for c in cells
               if c.get("vertex") == "1" and "whiteSpace=wrap" in (c.get("style") or "") and (c.get("style") or "").startswith("text;")
               and "<br>" not in (c.get("value") or "")]
    (r.add("WARN", "D08", f"elementos sin nombre de instancia además del servicio: {sin_det}") if sin_det
     else r.ok("D08", "cada elemento muestra servicio e instancia"))
    return r.imprimir()


def lint_structurizr(ruta, max_dias):
    d = json.load(open(ruta, encoding="utf-8"))
    r = Informe()
    (r.ok("S01", "el modelo tiene nombre y descripción") if d.get("name") and d.get("description")
     else r.add("FAIL", "S01", "el modelo no tiene nombre o descripción"))

    props = d.get("properties") or {}
    rev = props.get("revisado")
    if not rev:
        r.add("WARN", "S02", "falta la propiedad «revisado» (fecha de última revisión) en el modelo")
    else:
        v = fecha_vieja(rev, max_dias)
        (r.add("WARN", "S02", f"revisado hace más de {max_dias} días") if v else r.ok("S02", f"revisado {rev}"))
    (r.ok("S03", f"commit de origen registrado: {props['commit']}") if props.get("commit")
     else r.add("WARN", "S03", "falta la propiedad «commit» (trazabilidad al código)"))

    vistas = []
    for k, lst in (d.get("views") or {}).items():
        if isinstance(lst, list):
            vistas += lst
    sin_desc = [v.get("key") for v in vistas if not v.get("description")]
    (r.add("FAIL", "S04", f"vistas sin descripción: {sin_desc}") if sin_desc else r.ok("S04", f"las {len(vistas)} vistas tienen descripción"))
    grandes = [(v.get("key"), len(v.get("elements", []))) for v in vistas if len(v.get("elements", [])) > MAX_ELEMENTOS]
    (r.add("WARN", "S05", f"vistas con más de {MAX_ELEMENTOS} elementos: {grandes}") if grandes
     else r.ok("S05", f"ninguna vista supera {MAX_ELEMENTOS} elementos"))

    # S10: a view with too few elements says nothing (e.g. a component view of 3 boxes): merge it or drop it.
    MIN_ELEMENTOS = 4
    vacias = [(v.get("key"), len(v.get("elements", []))) for v in vistas
              if v.get("key") and not str(v.get("key")).startswith("Despliegue") and len(v.get("elements", [])) < MIN_ELEMENTOS]
    (r.add("WARN", "S10", f"vistas con menos de {MIN_ELEMENTOS} elementos (no aportan): {vacias}") if vacias
     else r.ok("S10", f"ninguna vista tiene menos de {MIN_ELEMENTOS} elementos"))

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
    (r.add("FAIL", "S11", f"elementos del modelo que no aparecen en ninguna vista: {fuera}") if fuera
     else r.ok("S11", "todos los elementos del modelo aparecen en alguna vista"))

    # S15: the context view is the one a reader opens first: every person and system of the model must be in it
    # (a person who only talks to an external system is dropped by `include *`; add `include <id>`).
    contextos = (d.get("views") or {}).get("systemContextViews") or []
    if contextos:
        en_ctx = {x.get("id") for v in contextos for x in v.get("elements", [])}
        sin_ctx = [e.get("name") for e in (modelo.get("people") or []) + (modelo.get("softwareSystems") or []) if e.get("id") not in en_ctx]
        (r.add("WARN", "S15", f"personas o sistemas que no aparecen en la vista de contexto: {sin_ctx}") if sin_ctx
         else r.ok("S15", "todas las personas y sistemas aparecen en el contexto"))

    # S12: long descriptions overflow the boxes; the detail belongs in the document tables.
    MAX_DESC = 80
    largas = [(e.get("name"), len(e.get("description", ""))) for e in elementos if len(e.get("description", "")) > MAX_DESC]
    (r.add("WARN", "S12", f"descripciones de más de {MAX_DESC} caracteres (cajas con texto largo): {largas}") if largas
     else r.ok("S12", f"ninguna descripción supera {MAX_DESC} caracteres"))

    # S14: short names and relation labels (style guide E3): the detail belongs in the document tables.
    MAX_NOMBRE, MAX_REL = 30, 40
    nombres = [(e.get("name"), len(e.get("name", ""))) for e in elementos if len(e.get("name", "")) > MAX_NOMBRE]
    rels_largas = []
    for e in elementos:
        for x in e.get("relationships", []) or []:
            if len(x.get("description", "")) > MAX_REL:
                rels_largas.append((x.get("description")[:30] + "…", len(x.get("description", ""))))
    if nombres or rels_largas:
        r.add("WARN", "S14", f"nombres de más de {MAX_NOMBRE} caracteres: {nombres}; rótulos de relación de más de {MAX_REL}: {rels_largas}")
    else:
        r.ok("S14", f"nombres de hasta {MAX_NOMBRE} y rótulos de hasta {MAX_REL} caracteres")

    # S13: if the model uses dashed lines for «por confirmar» or «propuesto», the default relationship style must be solid.
    etiquetas_rel = " ".join(str(x.get("tags", "")) for x in (modelo.get("people") or []) for x in x.get("relationships", []) or [])
    for e in elementos:
        etiquetas_rel += " " + " ".join(str(x.get("tags", "")) for x in e.get("relationships", []) or [])
    estilos = ((d.get("views") or {}).get("configuration") or {}).get("styles", {}).get("relationships", []) or []
    usa_punteado = any(t in etiquetas_rel for t in ("Por confirmar", "Propuesto"))
    base_continua = any(x.get("tag") == "Relationship" and x.get("dashed") is False for x in estilos)
    if usa_punteado and not base_continua:
        r.add("FAIL", "S13", "hay relaciones «por confirmar» o «propuesto» pero el estilo base de relación es punteado: todas las flechas salen punteadas")
    else:
        r.ok("S13", "el estilo base de relación es continuo o no se usa el punteado como estado")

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
    (r.add("FAIL", "S16", f"elementos sin estilo de la plantilla (cajas negras): {sin_estilo}") if sin_estilo
     else r.ok("S16", "todos los elementos tienen el estilo de su tipo"))

    sin_d = [x for x in rels if not x[1].get("description")]
    (r.add("FAIL", "S06", f"{len(sin_d)} relaciones sin descripción") if sin_d else r.ok("S06", f"las {len(rels)} relaciones tienen descripción"))
    vag = sorted({rel.get("description") for _, rel in rels if vaga(rel.get("description"))})
    (r.add("WARN", "S07", f"descripciones de relación vagas: {vag}") if vag else r.ok("S07", "sin descripciones de relación vagas"))
    sin_t = [x for x in rels if x[0] in ("containers", "components") and not x[1].get("technology")]
    (r.add("WARN", "S08", f"{len(sin_t)} relaciones entre contenedores o componentes sin tecnología o protocolo") if sin_t
     else r.ok("S08", "las relaciones entre contenedores y componentes indican tecnología o protocolo"))
    sin_te = [e.get("name") for nivel, e in elems if nivel in ("containers", "components") and not e.get("technology")]
    (r.add("WARN", "S09", f"contenedores o componentes sin tecnología: {sin_te}") if sin_te
     else r.ok("S09", "todos los contenedores y componentes indican tecnología"))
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
