#!/usr/bin/env python3
"""Build an editable draw.io diagram (official Azure icons) from a JSON description.

Usage: python3 -I scripts/drawio_from_json.py datos.json salida.drawio

The input accepts the English keys and values (title, nodes, risk...) as aliases of the Spanish ones, and an optional
top-level "language": "en" to write the header and legend in English (anything else, or no key, means "es").

The icon whitelist below was checked against draw.io's `img/lib/azure2` catalog
(jgraph/drawio, src/main/webapp/img/lib/azure2). An icon that is not in the whitelist is
an error: icon names must never be invented.
"""
import json
import sys
from pathlib import Path
from xml.sax.saxutils import quoteattr

sys.dont_write_bytecode = True  # no __pycache__ inside the repository that holds the tools
sys.path.insert(0, str(Path(__file__).resolve().parent))
from safe_print import one_line, report_crashes, say

ICONOS = {
    "app_services/API_Management_Services", "app_services/App_Services", "app_services/App_Service_Plans",
    "app_services/Notification_Hubs", "databases/Azure_Database_MySQL_Server", "databases/Cache_Redis",
    "databases/Azure_Managed_Redis", "containers/Container_Registries", "devops/Application_Insights",
    "networking/Virtual_Networks", "networking/Network_Security_Groups", "networking/Public_IP_Addresses",
    "compute/Virtual_Machine", "general/Resource_Groups", "general/Subscriptions",
    "management_governance/Log_Analytics_Workspaces",
}
COLOR = {  # stroke, fill
    "riesgo": ("#B4412D", "#FBE9E5"), "ok": ("#1D7F4E", "#E3F4EA"),
    "externo": ("#6B7785", "#ECEFF3"), "neutro": ("#0B6E8A", "#FFFFFF"),
}
ICON = 56
HALO_W, HALO_H = 140, 140

# English key -> the Spanish key the code reads. The Spanish key wins when both are present.
ALIAS = {
    "title": "titulo", "purpose": "proposito", "level": "nivel", "source": "fuente", "date": "fecha",
    "status": "estado", "nodes": "nodos", "groups": "grupos", "links": "enlaces", "externals": "externos",
    "keys": "claves", "width": "ancho", "height": "alto", "label": "etiqueta", "dashed": "punteado",
    "fill": "relleno", "border": "borde", "icon": "icono", "service": "servicio", "name": "nombre",
    "detail": "detalle", "from": "de", "to": "a", "points": "puntos", "shape": "forma",
}
# English value -> the Spanish value of the `estado` key (only where it is a state, not a text such as the meta status).
VALORES = {"risk": "riesgo", "neutral": "neutro", "external": "externo", "inferred": "inferido"}
LISTAS = ("grupos", "nodos", "externos", "enlaces")

# Words written into the diagram, by declared language.
PALABRAS = {
    "es": {"proposito": "Propósito", "nivel": "Nivel", "fuente": "Fuente", "fecha": "Fecha", "estado": "Estado",
           "leyenda": "<b>Leyenda</b><br>Borde rojo: hallazgo · borde verde: sin hallazgo · gris punteado: externo o "
                      "por confirmar · flecha roja punteada: exposición riesgosa · flecha gris punteada: relación "
                      "inferida de la configuración",
           "claves": "Claves"},
    "en": {"proposito": "Purpose", "nivel": "Level", "fuente": "Source", "fecha": "Date", "estado": "Status",
           "leyenda": "<b>Legend</b><br>Red border: finding · green border: no finding · grey dashed: external or "
                      "unconfirmed · red dashed arrow: risky exposure · grey dashed arrow: relation inferred from the "
                      "configuration",
           "claves": "Keys"},
}


class Doc:
    def __init__(self):
        self.cells, self.n = [], 1

    def add(self, value, style, x, y, w, h, parent="1", vertex=True, extra="", geom_extra=""):
        self.n += 1
        cid = f"c{self.n}"
        v = quoteattr(value)
        self.cells.append(
            f'<mxCell id="{cid}" value={v} style="{style}" parent="{parent}" vertex="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        return cid

    def edge(self, src, dst, label, style, puntos, pos=None):
        self.n += 1
        pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in puntos)
        arr = f'<Array as="points">{pts}</Array>' if pts else ""
        x = f" x='{pos}'" if pos is not None else ""  # no backslash inside an f-string before Python 3.12
        self.cells.append(
            f'<mxCell id="e{self.n}" value={quoteattr(label)} style="{style}" parent="1" source="{src}" target="{dst}" edge="1">'
            f'<mxGeometry relative="1"{x} as="geometry">{arr}</mxGeometry></mxCell>'
        )


def traducir(item, con_estado):
    """Returns a copy of one JSON object with the English keys renamed (and the state values, if the object has one)."""
    salida = {}
    for clave, valor in item.items():
        espanola = ALIAS.get(clave, clave)
        if espanola != clave and espanola in item:  # both given: the Spanish key wins
            continue
        salida[espanola] = valor
    if con_estado and isinstance(salida.get("estado"), str):
        salida["estado"] = VALORES.get(salida["estado"], salida["estado"])
    return salida


def normalizar(d):
    """Renames the English keys and values to the Spanish ones the drawing code reads. The input is not changed."""
    salida = {}
    for clave, valor in d.items():
        espanola = ALIAS.get(clave, clave)
        if espanola != clave and espanola in d:
            continue
        if espanola in LISTAS:
            valor = [traducir(x, con_estado=True) for x in valor]
        elif espanola == "meta":
            valor = traducir(valor, con_estado=False)
        salida[espanola] = valor
    return salida


def refuse_links(path):
    """Exit if a write to `path` would follow a symbolic link: the file or any folder on the way to it. A folder link
    that sits right under the root (/tmp and /var on macOS) belongs to the system and is allowed."""
    full = Path.cwd() / path
    for p in (*reversed(full.parents), full):
        if p.is_symlink() and (p == full or p.parent != Path(full.anchor)):
            sys.exit(one_line(f"FAIL: {p} is a symbolic link; delete it, or give the real path, and try again"))


def main(entrada, salida):
    d = normalizar(json.load(open(entrada, encoding="utf-8")))
    m = d["meta"]
    t = PALABRAS["en" if d.get("language") == "en" else "es"]  # unknown languages are written in Spanish
    doc = Doc()
    ids = {}

    # Metadata box (purpose, scope, source, date): required on every diagram.
    meta = (
        f"<b>{m['titulo']}</b><br>{t['proposito']}: {m['proposito']}<br>{t['nivel']}: {m['nivel']} · "
        f"{t['fuente']}: {m['fuente']} · {t['fecha']}: {m['fecha']} · {t['estado']}: {m['estado']}"
    )
    doc.add(meta, "rounded=0;whiteSpace=wrap;html=1;align=left;spacingLeft=8;fillColor=#EEF4F7;strokeColor=#CDD6DF;fontSize=12;",
            20, 20, m["ancho"] - 40, 70)

    for g in d.get("grupos", []):
        stroke, fill = COLOR.get(g.get("estado", "neutro"))
        dash = "dashed=1;dashPattern=6 4;" if g.get("punteado", True) else ""
        style = (f"rounded=1;arcSize=2;whiteSpace=wrap;html=1;verticalAlign=top;align=left;spacingLeft={44 if g.get('icono') else 10};"
                 f"spacingTop=6;fontSize=12;fontStyle=1;fillColor={g.get('relleno', 'none')};strokeColor={g.get('borde', stroke)};{dash}")
        ids[g["id"]] = doc.add(g["etiqueta"], style, g["x"], g["y"], g["w"], g["h"])
        if g.get("icono"):
            if g["icono"] not in ICONOS:
                sys.exit(one_line(f"Icon not verified: {g['icono']}"))
            doc.add("", f"image;aspect=fixed;html=1;image=img/lib/azure2/{g['icono']}.svg;", g["x"] + 8, g["y"] + 6, 28, 28)

    for n in d.get("nodos", []):
        if n["icono"] not in ICONOS:
            sys.exit(one_line(f"Icon not verified: {n['icono']}"))
        stroke, fill = COLOR[n.get("estado", "neutro")]
        dash = "dashed=1;" if n.get("estado") == "externo" else ""
        hx, hy = n["x"] - (HALO_W - ICON) // 2, n["y"] - 10
        halo = doc.add("", f"rounded=1;arcSize=8;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;{dash}", hx, hy, HALO_W, HALO_H)
        label = f"<b>{n['servicio']}</b><br>{n['nombre']}" + (f"<br><font style='font-size:10px'>{n['detalle']}</font>" if n.get("detalle") else "")
        doc.add("", f"image;aspect=fixed;html=1;points=[];image=img/lib/azure2/{n['icono']}.svg;", n["x"], n["y"], ICON, ICON)
        doc.add(label, "text;html=1;whiteSpace=wrap;align=center;verticalAlign=top;fontSize=11;spacing=2;", hx + 4, n["y"] + ICON + 2, HALO_W - 8, HALO_H - ICON - 12)
        ids[n["id"]] = halo
        if n.get("badge"):
            doc.add(n["badge"], "ellipse;whiteSpace=wrap;html=1;fillColor=#B4412D;strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize=10;",
                    hx + HALO_W - (14 + 9 * len(n["badge"])) + 6, hy - 8, 14 + 9 * len(n["badge"]), 22)

    for e in d.get("externos", []):
        stroke, fill = COLOR.get(e.get("estado", "externo"))
        forma = "shape=cloud;" if e.get("forma") == "cloud" else "rounded=1;"
        ids[e["id"]] = doc.add(e["etiqueta"], f"{forma}whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};dashed=1;fontSize=11;",
                               e["x"], e["y"], e["w"], e["h"])

    base = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;fontSize=10;labelBackgroundColor=#FFFFFF;"
    estilos = {"normal": base + "strokeColor=#5A6876;", "riesgo": base + "strokeColor=#B4412D;strokeWidth=2;dashed=1;",
               "inferido": base + "strokeColor=#6B7785;dashed=1;dashPattern=2 3;"}
    for l in d.get("enlaces", []):
        doc.edge(ids[l["de"]], ids[l["a"]], l.get("etiqueta", ""), estilos[l.get("estado", "normal")], l.get("puntos", []), l.get("pos"))

    # Legend
    lx, ly = 20, m["alto"] - 96
    claves = d.get("claves", "")
    doc.add(t["leyenda"] + (f"<br><b>{t['claves']}:</b> {claves}" if claves else ""),
            "rounded=0;whiteSpace=wrap;html=1;align=left;spacingLeft=8;fillColor=#FFFFFF;strokeColor=#CDD6DF;fontSize=11;", lx, ly, m["ancho"] - 40, 76)

    xml = (f'<mxfile host="stratamap"><diagram name="{m["titulo"]}"><mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" '
           f'page="1" pageScale="1" pageWidth="{m["ancho"]}" pageHeight="{m["alto"]}" math="0" shadow="0"><root>'
           f'<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(doc.cells) + "</root></mxGraphModel></diagram></mxfile>")
    refuse_links(salida)
    open(salida, "w", encoding="utf-8").write(xml)
    say(f"OK: {salida}: {len(d.get('nodos', []))} nodes, {len(d.get('enlaces', []))} links")


if __name__ == "__main__":
    report_crashes()  # a name in a traceback must not start a CI command
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
