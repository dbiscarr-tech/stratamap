#!/usr/bin/env python3
"""Check a docs/arquitectura package against estandar-documentacion.md, section 6 (checks P01 to P10).

Usage: python3 -I scripts/verificar_paquete.py <package folder> [--fuente <source repo folder>]
With --fuente, every `file:line` evidence in inventario.json must point to an existing line of that file.
Exit code 1 if any check fails. Standard library only.
"""
import json, re, sys
from pathlib import Path

args = sys.argv[1:]
fuente = None
if "--fuente" in args:
    i = args.index("--fuente"); fuente = Path(args[i + 1]).expanduser(); del args[i:i + 2]
d = Path(args[0]).resolve()
ESTADOS = {"verificado", "inferido", "por confirmar", "propuesto"}
SECCIONES = ["Propósito y alcance", "Resumen", "Inventario", "Relaciones y flujos", "Diagramas",
             "Brechas y por confirmar", "Riesgos"]
fallos = []

def fail(regla, msg):
    fallos.append(f"FAIL {regla} {msg}"); print(fallos[-1])

# P1: README.md and inventario.json exist; layers marked «sí» as done have their file, «no» ones do not.
readme, inv_path = d / "README.md", d / "inventario.json"
if not readme.exists(): fail("P01", "falta README.md")
if not inv_path.exists(): fail("P01", "falta inventario.json")
if fallos: sys.exit(1)
inv = json.loads(inv_path.read_text())
capas_md = {p.name[:2]: p for p in d.glob("L[1-6]-*.md")}
for fila in re.findall(r"^\| (L[1-6]) [^|]*\| (sí[^|]*|no)\s*\|[^|]*\| ([^|]*)\|", readme.read_text(), re.M):
    capa, aplica, estado = fila[0], fila[1].strip(), fila[2].strip()
    if aplica.startswith("no") and capa in capas_md: fail("P01", f"{capa} marcada «no» pero tiene archivo")
    if aplica.startswith("sí") and estado == "hecha" and capa not in capas_md: fail("P01", f"{capa} hecha sin archivo")

# P2: each layer file has header, the 7 sections in order and a traceability footer with commit.
for capa, f in sorted(capas_md.items()):
    t = f.read_text()
    if not t.startswith(f"# {capa} ·"): fail("P02", f"{f.name}: título debe empezar con «# {capa} ·»")
    if not re.search(r"^Sistema: .+ · Capa: L\d · Ambiente: .+$", t, re.M): fail("P02", f"{f.name}: falta la línea Sistema/Capa/Ambiente")
    if not re.search(r"^Estado del documento: .+ · Revisado: \d{4}-\d\d-\d\d .+ · Commit: `[0-9a-f]{7,}`", t, re.M): fail("P02", f"{f.name}: falta la línea de estado, revisado y commit")
    titulos = re.findall(r"^## (?:\d+\. )?(.+)$", t, re.M)
    pos = [titulos.index(s) if s in titulos else -1 for s in SECCIONES]
    if -1 in pos or pos != sorted(pos): fail("P02", f"{f.name}: secciones faltantes o desordenadas ({[s for s, p in zip(SECCIONES, pos) if p < 0]})")
    if not re.search(r"^## Pie de trazabilidad\s+- Escrito contra el commit `[0-9a-f]{7,}`", t, re.M): fail("P02", f"{f.name}: falta el pie de trazabilidad con commit")

# P3: inventory: unique ids, valid states, «verificado» has evidence, relation ends exist.
ids = [e["id"] for e in inv["elementos"]]
for x in set(i for i in ids if ids.count(i) > 1): fail("P03", f"id repetido: {x}")
for e in inv["elementos"]:
    if e.get("estado") not in ESTADOS: fail("P03", f"{e['id']}: estado inválido {e.get('estado')!r}")
    if e.get("estado") == "verificado" and not e.get("evidencia"): fail("P03", f"{e['id']}: verificado sin evidencia")
for r in inv["relaciones"]:
    for k in ("desde", "hacia"):
        if r[k] not in ids and not r[k].startswith("L"): fail("P03", f"relación con id inexistente: {r[k]}")
    if r.get("estado") not in ESTADOS: fail("P03", f"relación {r['desde']}→{r['hacia']}: estado inválido {r.get('estado')!r}")
    if r.get("estado") == "verificado" and not r.get("evidencia"): fail("P03", f"relación {r['desde']}→{r['hacia']}: verificado sin evidencia")

# P4: every id cited in a document exists in the inventory; every inventory element appears in some document.
texto = "\n".join(f.read_text() for f in capas_md.values())
propios = {i for i in re.findall(r"\bL[1-6]-[a-z0-9-]+\b", texto)}
for i in sorted(propios - set(ids)): fail("P04", f"id citado que no existe en el inventario: {i}")
for i in ids:
    if i not in texto: fail("P04", f"elemento del inventario que no aparece en ningún documento: {i}")

# P5: relative links resolve; no paths outside the repository; no credential patterns.
for f in [readme, *capas_md.values()]:
    t = f.read_text()
    for m in re.findall(r"\]\(([^)#]+)\)", t):
        if not m.startswith("http") and not (f.parent / m).exists(): fail("P05", f"{f.name}: enlace roto {m}")
    for m in re.findall(r"`((?:diagramas|puml|\.\./)[^`\s]+\.(?:dsl|svg|md|json|drawio))`", t):
        if not (f.parent / m).exists() and not (f.parent / "diagramas" / m).exists(): fail("P05", f"{f.name}: archivo citado inexistente {m}")
    # the ficha's «Repositorio» field may give the local path (a system without remote has no other locator)
    sin_repo = "\n".join(l for l in t.splitlines() if not l.startswith("| Repositorio"))
    if re.search(r"(?:~/|/Users/|/home/)", sin_repo): fail("P05", f"{f.name}: ruta fuera del repositorio")
    if re.search(r"(?i)(password|passwd|secret|token)\s*[:=]\s*[^\s`]{6,}|postgres://[^ ]*:[^ ]*@", t): fail("P05", f"{f.name}: posible credencial")

# P6 (needs --fuente): each `file:line` evidence points to an existing line.
if fuente:
    evid = [ev for x in inv["elementos"] + inv["relaciones"] for ev in x.get("evidencia", [])]
    n = 0
    for ev in evid:
        for m in re.finditer(r"([\w./-]+\.[a-z]+):(\d+)(?:-(\d+))?", ev):
            n += 1; ruta = fuente / m.group(1)
            if not ruta.exists(): fail("P06", f"evidencia a un archivo inexistente: {m.group(0)}"); continue
            lineas = ruta.read_text(errors="ignore").splitlines()
            ini, fin = int(m.group(2)), int(m.group(3) or m.group(2))
            if fin > len(lineas): fail("P06", f"{m.group(0)}: el archivo solo tiene {len(lineas)} líneas"); continue
            # optional anchor «text»: it must appear in the cited lines, so a shifted line number is caught
            ancla = re.match(r"\s*(?:[^«]*?)«([^»]+)»", ev[m.end():])
            if ancla and ancla.group(1) not in "\n".join(lineas[ini - 1:fin]):
                fail("P06", f"{m.group(0)}: la línea no contiene «{ancla.group(1)}»")
    print(f"P06: {n} referencias archivo:línea comprobadas")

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
                avisos += 1; print(f"WARN P07 {f.name}:{bloque[0][0]}: tabla de {cols} columnas (máximo 6)")
            for m, l in bloque:
                celdas = [c for c in l.strip("|").split("|")]
                if any(len(c) > 260 for c in celdas):
                    avisos += 1; print(f"WARN P07 {f.name}:{m}: celda de más de 260 caracteres; pasar el detalle a un párrafo"); break
            bloque = []
print(f"P07: {avisos} aviso(s) de tablas")

# P08: the counts stated in the text match the inventory (README totals; rows of each layer's inventory section).
m = re.search(r"\((\d+) elementos, (\d+) relaciones\)", readme.read_text())
if m and (int(m.group(1)), int(m.group(2))) != (len(ids), len(inv["relaciones"])):
    fail("P08", f"README dice {m.group(1)} elementos y {m.group(2)} relaciones; el inventario tiene {len(ids)} y {len(inv['relaciones'])}")
for capa, f in sorted(capas_md.items()):
    t = f.read_text()
    sec = re.search(r"^## 3\. Inventario\n(.*?)^## 4\.", t, re.M | re.S)
    if sec:
        filas = len(re.findall(rf"^\| {capa}-", sec.group(1), re.M))
        reales = len([i for i in ids if i.startswith(capa + "-")])
        if filas != reales: print(f"WARN P08 {f.name}: el inventario del documento tiene {filas} filas y el JSON {reales} elementos de {capa} (los que faltan deben aparecer en otra sección)")

# P09: a platform must explain how an outside application plugs into it (what matters most to the people who will use it).
tipo = re.search(r"^Tipo de sistema: (.+)$", readme.read_text(), re.M)
if tipo and "plataforma" in tipo.group(1).lower():
    if "L1" in capas_md and "L2" not in capas_md:
        fail("P09", "es una plataforma: L1 no se entrega sin L2 (la plataforma como una sola caja no dice nada)")
    if "L3" in capas_md and not re.search(r"^#{2,4} (?:\d+(?:\.\d+)* )?Cómo integrar una aplicación externa", capas_md["L3"].read_text(), re.M):
        fail("P09", "es una plataforma y L3 no tiene la sección «Cómo integrar una aplicación externa»")

# P10 (warning only): every container says where it runs, both in the inventory (`donde`) and in the L2 table.
sin_donde = [e["id"] for e in inv["elementos"] if e.get("tipo") == "contenedor" and not e.get("donde")]
if sin_donde and "L2" in capas_md:
    print(f"WARN P10: contenedores sin «dónde corre» en el inventario: {', '.join(sin_donde)}")
elif "L2" in capas_md and any(e.get("tipo") == "contenedor" for e in inv["elementos"]) and "Dónde corre" not in capas_md["L2"].read_text():
    print("WARN P10: la tabla de contenedores de L2 no tiene la columna «Dónde corre»")

print(f"{d.name}: {len(ids)} elementos, {len(inv['relaciones'])} relaciones, {len(capas_md)} capas")
print("OK" if not fallos else f"{len(fallos)} comprobación(es) fallida(s)")
sys.exit(1 if fallos else 0)
