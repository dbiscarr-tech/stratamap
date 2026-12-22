#!/usr/bin/env python3
"""Check a docs/arquitectura-por-capas package against estandar-documentacion.md, section 6 (checks P01 to P10).

Usage: python3 -I scripts/verificar_paquete.py <package folder> [--fuente <source repo folder>] [--reparar]
With --fuente, every `file:line` evidence in inventario.json must point to an existing line of that file. If the line no
longer holds its «anchor» but exactly one other line of the same file does, that is a WARN (the code moved), not a FAIL;
--reparar rewrites those line numbers in inventario.json and the layer documents.
What this does not cover: an anchor that survives in another line (a comment, say) after the real code is gone only
warns, and after --reparar it passes silently; evidence without an anchor is not checked for moves or content; ranges are
never relocated; the `file:line` citations written in the documents are not checked (only those in inventario.json); in a
`verificado` item one recognizable reference is enough, other text in its evidence is ignored; new code that nobody
documented, or a change of behavior that keeps the anchored text, is not detected.
Exit code 1 if any check fails. Standard library only.
"""
import json, re, sys
from pathlib import Path

args = sys.argv[1:]
fuente = None
reparar = "--reparar" in args
if reparar:
    args.remove("--reparar")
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

# P6 (needs --fuente): each `file:line` evidence points to an existing line, and that line holds its «anchor».
if reparar and not fuente:
    sys.exit("--reparar necesita --fuente")
if fuente:
    # brackets and parentheses are part of real paths (Next.js: app/(admin)/items/[id]/route.ts)
    REF = re.compile(r"((?:[\w./@+()\[\]-])*\.[A-Za-z][A-Za-z0-9]*|(?:[\w./@+()\[\]-])*(?:Dockerfile|Makefile|Jenkinsfile|Procfile|Gemfile|Rakefile|Vagrantfile)):(\d+)(?:-(\d+))?")
    n = 0
    reemplazos = {}  # evidence string as written -> repaired
    movidas = {}  # "file:line" as written -> set of "file:line" where the anchor is now
    quietas = set()  # citations used somewhere without having moved: never rewritten in the documents
    raiz = fuente.resolve()
    for x in inv["elementos"] + inv["relaciones"]:
        evidencia = x.get("evidencia", [])
        quien = x.get("id") or f"{x.get('desde')}→{x.get('hacia')}"
        if not isinstance(evidencia, list) or not all(isinstance(e, str) for e in evidencia):
            fail("P06", f"{quien}: «evidencia» debe ser una lista de textos"); continue
        if x.get("estado") == "verificado" and evidencia and not any(REF.search(e) for e in evidencia):
            fail("P06", f"{quien}: verificado sin ninguna cita archivo:línea en su evidencia")
        for k, ev in enumerate(evidencia):
            cambios = []
            for m in REF.finditer(ev):
                escrita = m.group(1).split("](")[-1]  # a markdown link «[text](path» is not part of the path
                for abre, cierra in ("()", "[]"):
                    while escrita.count(abre) > escrita.count(cierra):
                        escrita = escrita.split(abre, 1)[1]
                cita = escrita + m.group(0)[len(m.group(1)):]
                n += 1; ruta = fuente / escrita
                if not ruta.resolve().is_relative_to(raiz): quietas.add(cita); fail("P06", f"{cita}: la evidencia está fuera de --fuente"); continue
                if not ruta.is_file(): quietas.add(cita); fail("P06", f"evidencia a un archivo inexistente: {cita}"); continue
                lineas = ruta.read_text(errors="ignore").splitlines()
                ini, fin = int(m.group(2)), int(m.group(3) or m.group(2))
                if ini < 1 or fin < ini: quietas.add(cita); fail("P06", f"{cita}: número de línea o rango inválido"); continue
                # optional anchor «text»: it must appear in the cited lines, so a shifted line number is caught
                siguiente = REF.search(ev, m.end())
                ancla = re.match(r"\s*(?:[^«]*?)«([^»]+)»", ev[m.end():siguiente.start() if siguiente else len(ev)])
                if fin <= len(lineas) and (not ancla or ancla.group(1) in "\n".join(lineas[ini - 1:fin])):
                    quietas.add(cita); continue
                donde = [i for i, l in enumerate(lineas, 1) if ancla and not m.group(3) and ancla.group(1) in l]
                if len(donde) == 1:
                    nueva = f"{escrita}:{donde[0]}"
                    movidas.setdefault(cita, set()).add(nueva)
                    cambios.append((m.end() - len(cita), m.end(), nueva))
                    print(f"WARN P06 {cita}: «{ancla.group(1)}» ahora está en la línea {donde[0]}")
                elif fin > len(lineas):
                    quietas.add(cita)
                    fail("P06", f"{cita}: el archivo solo tiene {len(lineas)} líneas")
                else:
                    quietas.add(cita)
                    fail("P06", f"{cita}: la línea no contiene «{ancla.group(1)}»" + (f" y el texto está en {len(donde)} líneas" if donde else ""))
            if reparar and cambios:
                for a, b, nueva in reversed(cambios):
                    ev = ev[:a] + nueva + ev[b:]
                reemplazos[x["evidencia"][k]] = ev
    print(f"P06: {n} referencias archivo:línea comprobadas")
    if reparar and movidas:
        destinos = [inv_path, readme, *capas_md.values()]
        fuera = [f.name for f in destinos if not f.resolve().is_relative_to(d)]
        if fuera:
            sys.exit(f"--reparar no escribe a través de enlaces que salen del paquete: {', '.join(fuera)}")

        def escribir(f, cambiar):
            with f.open(newline="") as h:  # newline="" keeps CRLF files as they are
                antes = h.read()
            despues = cambiar(antes)
            if despues != antes:
                with f.open("w", newline="") as h:
                    h.write(despues)

        def en_inventario(crudo):
            for antes, despues in reemplazos.items():
                for ascii_ in (False, True):  # the file may escape non-ASCII characters
                    crudo = crudo.replace(json.dumps(antes, ensure_ascii=ascii_), json.dumps(despues, ensure_ascii=ascii_))
            return crudo

        escribir(inv_path, en_inventario)
        unicas = {a: next(iter(b)) for a, b in movidas.items() if len(b) == 1 and a not in quietas}
        for a, b in movidas.items():
            if a not in unicas:
                print(f"WARN P06 {a}: en los documentos no se cambia porque tiene otros usos ({', '.join(sorted(b))}); revisar a mano")
        if unicas:
            # one pass, so that 8→10 and 10→12 do not chain
            patron = re.compile(r"(?<![\w./@+-])(" + "|".join(map(re.escape, sorted(unicas, key=len, reverse=True))) + r")(?!\d|[,\-–—]\d)")
            for f in [readme, *capas_md.values()]:
                escribir(f, lambda texto: patron.sub(lambda m: unicas[m.group(1)], texto))
        print(f"P06: {len(movidas)} cita(s) reubicada(s); revisar el diff antes de guardarlo")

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
