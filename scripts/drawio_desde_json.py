#!/usr/bin/env python3
"""Build an editable draw.io diagram (official Azure icons) from a JSON description.

Usage: python3 -I scripts/drawio_desde_json.py datos.json salida.drawio

The icon whitelist below was checked against draw.io's `img/lib/azure2` catalog
(jgraph/drawio, src/main/webapp/img/lib/azure2). An icon that is not in the whitelist is
an error: icon names must never be invented.
"""
import json
import sys
from xml.sax.saxutils import quoteattr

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
        self.cells.append(
            f'<mxCell id="e{self.n}" value={quoteattr(label)} style="{style}" parent="1" source="{src}" target="{dst}" edge="1">'
            f'<mxGeometry relative="1"{f" x=\'{pos}\'" if pos is not None else ""} as="geometry">{arr}</mxGeometry></mxCell>'
        )


def main(entrada, salida):
    d = json.load(open(entrada, encoding="utf-8"))
    m = d["meta"]
    doc = Doc()
    ids = {}

    # Metadata box (purpose, scope, source, date): required on every diagram.
    meta = (
        f"<b>{m['titulo']}</b><br>Propósito: {m['proposito']}<br>Nivel: {m['nivel']} · "
        f"Fuente: {m['fuente']} · Fecha: {m['fecha']} · Estado: {m['estado']}"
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
                sys.exit(f"Ícono no verificado: {g['icono']}")
            doc.add("", f"image;aspect=fixed;html=1;image=img/lib/azure2/{g['icono']}.svg;", g["x"] + 8, g["y"] + 6, 28, 28)

    for n in d.get("nodos", []):
        if n["icono"] not in ICONOS:
            sys.exit(f"Ícono no verificado: {n['icono']}")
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
    doc.add("<b>Leyenda</b><br>Borde rojo: hallazgo · borde verde: sin hallazgo · gris punteado: externo o por confirmar · "
            "flecha roja punteada: exposición riesgosa · flecha gris punteada: relación inferida de la configuración"
            + (f"<br><b>Claves:</b> {claves}" if claves else ""),
            "rounded=0;whiteSpace=wrap;html=1;align=left;spacingLeft=8;fillColor=#FFFFFF;strokeColor=#CDD6DF;fontSize=11;", lx, ly, m["ancho"] - 40, 76)

    xml = (f'<mxfile host="documentar-heredado"><diagram name="{m["titulo"]}"><mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" '
           f'page="1" pageScale="1" pageWidth="{m["ancho"]}" pageHeight="{m["alto"]}" math="0" shadow="0"><root>'
           f'<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(doc.cells) + "</root></mxGraphModel></diagram></mxfile>")
    open(salida, "w", encoding="utf-8").write(xml)
    print(f"{salida}: {len(d.get('nodos', []))} nodos, {len(d.get('enlaces', []))} enlaces")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
