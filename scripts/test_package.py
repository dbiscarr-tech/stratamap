#!/usr/bin/env python3
"""Self-test of the stratamap package: offline, no Docker, standard library only.

Usage: python3 -I test_package.py
Checks the manifest, the bundled examples (must pass), deliberately broken inputs (must fail), the templates
and a real install into a throwaway repository (relocation: the scripts must not depend on where they live).
"""
import base64, json, os, shutil, subprocess, sys, tempfile
try:
    import tomllib  # Python 3.11 or more
except ImportError:
    tomllib = None
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PY = [sys.executable, "-I"]
fallos = 0


def correr(args, cwd=None):
    return subprocess.run(args, capture_output=True, text=True, cwd=cwd)


def caso(nombre, ok, detalle=""):
    global fallos
    fallos += 0 if ok else 1
    print(f"[{'OK  ' if ok else 'FAIL'}] {nombre}" + (f": {detalle}" if detalle and not ok else ""))


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    r = correr(PY + [str(RAIZ / "scripts/doctor.py"), "--manifest", str(RAIZ)])
    caso("el manifiesto coincide con los archivos", r.returncode == 0, r.stdout[-200:])

    r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(RAIZ / "ejemplos/demo-biblioteca")])
    caso("el paquete de ejemplo pasa verificar_paquete", r.returncode == 0, r.stdout[-300:])

    r = correr(PY + [str(RAIZ / "scripts/lint_diagramas.py"), "structurizr", str(RAIZ / "ejemplos/demo-biblioteca/workspace.json")])
    caso("el modelo de ejemplo pasa el lint sin FAIL", r.returncode == 0 and "0 FAIL" in r.stdout, r.stdout[-300:])
    d = json.loads((RAIZ / "ejemplos/demo-biblioteca/workspace.json").read_text())
    est = d["views"]["configuration"]["styles"]
    est["elements"] = [x for x in est["elements"] if x.get("tag") != "Container"]
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "w.json").write_text(json.dumps(d))
        r = correr(PY + [str(RAIZ / "scripts/lint_diagramas.py"), "structurizr", str(Path(t) / "w.json")])
    caso("S16: falla si un contenedor no tiene estilo", r.returncode == 1 and "[FAIL] S16" in r.stdout, r.stdout[-300:])

    roto = tmp / "roto"; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", roto)
    md = roto / "L1-funcion.md"; md.write_text(md.read_text().split("## Pie de trazabilidad")[0])
    r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(roto)])
    caso("un paquete sin pie de trazabilidad FALLA", r.returncode != 0)

    inv = roto / "inventario.json"; d = json.loads(inv.read_text()); d["elementos"][0]["estado"] = "inventado"; inv.write_text(json.dumps(d))
    r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(roto)])
    caso("un estado inventado FALLA", r.returncode != 0)

    # P08 and P09: counts in the text, and a platform's integration section
    cuenta = tmp / "cuenta"; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", cuenta)
    rd = cuenta / "README.md"; t = rd.read_text()
    if "elementos," in t:
        import re as _re
        rd.write_text(_re.sub(r"\((\d+) elementos,", lambda m: f"({int(m.group(1)) + 3} elementos,", t, count=1))
        r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(cuenta)])
        caso("P08: un total del README que no coincide con el inventario FALLA", r.returncode != 0 and "P08" in r.stdout, r.stdout[-200:])
    plat = tmp / "plat"; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", plat)
    (plat / "L2-aplicacion.md").unlink()  # P09 also fires for L1 delivered without L2
    rd = plat / "README.md"; rd.write_text(rd.read_text().replace("Tipo de sistema:", "Tipo de sistema: **plataforma**. ", 1))
    r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(plat)])
    caso("P09: una plataforma sin la sección «Cómo integrar una aplicación externa» FALLA", r.returncode != 0 and "P09" in r.stdout, r.stdout[-200:])

    # P06: paths with brackets, moved anchors (warn and repair) and anchors that are gone or ambiguous (fail)
    def paquete_con_cita(nombre, codigo, ancla):
        base = tmp / nombre; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", base / "p")
        inv = base / "p/inventario.json"; d = json.loads(inv.read_text())
        for x in d["elementos"] + d["relaciones"]:
            x["estado"] = "inferido"; x["evidencia"] = []
        cita = "app/(a)/[id]/route.ts:1"
        d["elementos"][0]["evidencia"] = [f"{cita} «{ancla}»"]; inv.write_text(json.dumps(d))
        md = base / "p/L1-funcion.md"; md.write_text(md.read_text().replace("`src/rutas.py:12`", f"`{cita}`", 1))
        src = base / "src/app/(a)/[id]"; src.mkdir(parents=True); (src / "route.ts").write_text(codigo)
        args = PY + [str(RAIZ / "scripts/verify_package.py"), str(base / "p"), "--source", str(base / "src")]
        return base / "p", args
    _, args = paquete_con_cita("quieta", "export function GET() {}\n", "function GET")
    r = correr(args)
    caso("P06: una ruta con corchetes y paréntesis se comprueba", r.returncode == 0 and "WARN P06" not in r.stdout, r.stdout[-300:])
    p, args = paquete_con_cita("movida", "// a\n// b\nexport function GET() {}\n", "function GET")
    antes = (p / "inventario.json").read_text(); r = correr(args)
    caso("P06: una cita movida avisa, no falla y no escribe nada", r.returncode == 0 and "WARN P06" in r.stdout and (p / "inventario.json").read_text() == antes, r.stdout[-300:])
    r = correr(args + ["--repair"])
    caso("--repair corrige el inventario y el documento", r.returncode == 0 and "route.ts:3 " in (p / "inventario.json").read_text() and "route.ts:3`" in (p / "L1-funcion.md").read_text(), r.stdout[-300:])
    _, args = paquete_con_cita("borrada", "export {};\n", "function GET")
    caso("P06: un ancla que ya no está FALLA", correr(args).returncode != 0)
    _, args = paquete_con_cita("ambigua", "// x\nfunction GET\nfunction GET\n", "function GET")
    caso("P06: un ancla movida y repetida FALLA", correr(args).returncode != 0)

    p, args = paquete_con_cita("formato", "// a\nfunction GET\n", "function GET")
    lineas_antes = (p / "inventario.json").read_text().count("\n"); correr(args + ["--repair"])
    caso("--repair conserva el formato del inventario", (p / "inventario.json").read_text().count("\n") == lineas_antes)
    p, args = paquete_con_cita("rango", "// a\n// b\n// c\nfunction GET\n", "function GET")
    iv = p / "inventario.json"; iv.write_text(iv.read_text().replace("route.ts:1 ", "route.ts:1-2 "))
    r = correr(args + ["--repair"])
    caso("P06: un rango que no contiene su ancla FALLA y no se reubica", r.returncode != 0 and "route.ts:1-2 " in iv.read_text(), r.stdout[-200:])
    p, args = paquete_con_cita("ajena", "// a\nfunction GET\n", "function GET")
    iv = p / "inventario.json"; iv.write_text(iv.read_text().replace("route.ts:1 ", "route.ts:1; otra/x.ts:1 "))
    correr(args + ["--repair"])
    caso("P06: una cita sin ancla no toma la de la cita siguiente", "route.ts:1; otra/x.ts:1" in iv.read_text())
    p, args = paquete_con_cita("lista", "// a\nfunction GET\n", "function GET")
    md = p / "L1-funcion.md"; md.write_text(md.read_text() + "\nver app/(a)/[id]/route.ts:1,7\n")
    iv = p / "inventario.json"; iv.write_text(iv.read_text().replace("app/(a)/[id]/route.ts:1 ", "ver(app/(a)/[id]/route.ts:1) "))
    r = correr(args + ["--repair"])
    caso("--repair no toca «archivo:1,7» y P06 ignora un paréntesis pegado", r.returncode == 0 and "route.ts:1,7" in md.read_text() and "route.ts:2) " in iv.read_text(), r.stdout[-200:])

    p, args = paquete_con_cita("usos", "uno\ndos\n", "dos")
    iv = p / "inventario.json"; d = json.loads(iv.read_text())
    d["elementos"][1]["evidencia"] = ["app/(a)/[id]/route.ts:1 «uno»"]; iv.write_text(json.dumps(d))
    md = p / "L1-funcion.md"; antes = md.read_text(); r = correr(args + ["--repair"])
    caso("--repair no cambia en los documentos una cita con otros usos", r.returncode == 0 and md.read_text() == antes and "route.ts:2 " in iv.read_text(), r.stdout[-300:])

    p, args = paquete_con_cita("enlace", "// a\nfunction GET\n", "function GET")
    md = p / "L1-funcion.md"; externo = tmp / "externo.md"; externo.write_text(md.read_text()); md.unlink(); md.symlink_to(externo)
    antes = externo.read_text(); r = correr(args + ["--repair"])
    caso("--repair no escribe a través de un enlace que sale del paquete", r.returncode != 0 and externo.read_text() == antes)

    p, args = paquete_con_cita("crlf", "// a\nfunction GET\n", "function GET")
    md = p / "L1-funcion.md"; md.write_bytes(md.read_bytes().replace(b"\n", b"\r\n")); correr(args + ["--repair"])
    caso("--repair conserva los finales de línea", b"\r\n" in md.read_bytes() and b"route.ts:2`" in md.read_bytes())

    def con_evidencia(nombre, evidencia):
        p, args = paquete_con_cita(nombre, "uno\n", "uno")
        iv = p / "inventario.json"; d = json.loads(iv.read_text())
        d["elementos"][0]["estado"] = "verificado"; d["elementos"][0]["evidencia"] = evidencia; iv.write_text(json.dumps(d))
        (p.parent / "fuera.txt").write_text("uno\n"); (p.parent / "src/Dockerfile").write_text("FROM x\n")
        return correr(args)
    for nombre, evidencia in (("texto", "app.py:1"), ("sin-cita", ["lo vi"]), ("cero", ["app/(a)/[id]/route.ts:0"]),
                              ("invertido", ["app/(a)/[id]/route.ts:9-1"]), ("fuera", ["../fuera.txt:1 «uno»"])):
        r = con_evidencia(nombre, evidencia)
        caso(f"P06: evidencia {nombre} FALLA", r.returncode != 0 and "P06" in r.stdout, r.stdout[-200:])
    for n, archivo in enumerate(("deploy.ps1", ".env.example", "Gemfile", "web-Dockerfile", "app.conf.j2")):
        p, args = paquete_con_cita(f"nombre{n}", "uno\n", "uno")
        (p.parent / "src" / archivo).write_text("FROM x\n"); iv = p / "inventario.json"; d = json.loads(iv.read_text())
        d["elementos"][0].update(estado="verificado", evidencia=[f"{archivo}:1 «FROM x»"]); iv.write_text(json.dumps(d))
        r = correr(args)
        caso(f"P06: reconoce {archivo}", r.returncode == 0 and "WARN P06" not in r.stdout, r.stdout[-200:])
    caso("P06: reconoce Dockerfile", con_evidencia("docker", ["Dockerfile:1 «FROM x»"]).returncode == 0)

    svgs = tmp / "svgs"; svgs.mkdir()
    (svgs / "a.svg").write_text('<svg><image xlink:href="file:///opt/drawio/icono.svg"/></svg>')
    r = correr(PY + [str(RAIZ / "scripts/verify_outputs.py"), str(svgs)])
    caso("un SVG con referencia externa FALLA", r.returncode != 0)
    vacia = tmp / "vacia"; vacia.mkdir()
    mencion = tmp / "mencion"; mencion.mkdir()
    (mencion / "a.md").write_text("Los diagramas usan ```mermaid``` en el texto.\n")
    ver = str(RAIZ / "scripts/verify_outputs.py")
    NS = 'xmlns="http://www.w3.org/2000/svg"'
    for i, cuerpo in enumerate(("<image href='https://x.test/a.png'/>", '<image href="//x.test/a.png"/>', '<image href="logo.png"/>',
                                '<style>@import url(https://x.test/a.css);</style>', '<script>alert(1)</script>', '<rect onload="x()"/>',
                                '<a href="https://x.test/?drawio.com/doc"><text>x</text></a>', '<a href="java&#9;script:x()"><text>x</text></a>',
                                '<rect style="fill:url(https://x.test/a)"/>', '<set attributeName="href" to="x"/>', '<rect',
                                '<foreignObject><iframe xmlns="http://www.w3.org/1999/xhtml" srcdoc="x"/></foreignObject>',
                                '<foreignObject><img xmlns="http://www.w3.org/1999/xhtml" srcset="//x.test/a 1x"/></foreignObject>',
                                '<style>a{background:url(" http://x.test/a")}</style>', '<style>a{background:image-set("//x.test/a" 1x)}</style>',
                                '<a href="/&#92;x.test/"><text>x</text></a>', '<use href="data:image/svg+xml,x"/>',
                                '<style>/*url(#*/ a{background:url(//x.test/a)}</style>',
                                '<style>a{content:"url(#"} b{background:url(//x.test/a)}</style>',
                                '<rect style="/*url(#*/background:url(//x.test/a)"/>')):
        d = tmp / f"v01-{i}"; d.mkdir(); (d / "a.svg").write_text(f"<svg {NS}>{cuerpo}</svg>")
        r = correr(PY + [ver, str(d)])
        caso(f"V01 FALLA con {cuerpo[:45]}", r.returncode == 1 and "V01" in r.stdout, r.stdout + r.stderr)
    d = tmp / "v01-bueno"; d.mkdir()
    (d / "a.svg").write_text(f'<svg {NS}><style>a{{fill:url(#g)}}</style><image href="data:image/png;base64,AA=="/><use href="#g"/>'
                             '<a href="L2.md" name="x" text-height="1" codeLine="2"><text>x</text></a><a href="https://www.drawio.com/doc/faq"><text>y</text></a>'
                             '<a href="https://www.diagrams.net/doc/faq"><text>z</text></a><rect style="fill:url( \'#g\' )"/></svg>')
    r = correr(PY + [ver, str(d)])
    caso("V01 acepta lo que va dentro del archivo", r.returncode == 0, r.stdout + r.stderr)
    (d / "c.svg").write_text(f'<svg {NS} aria-label="parse_url(s)" content="getUrl(id)"/>', encoding="utf-8")
    r = correr(PY + [ver, str(d)])
    caso("V01 no confunde un nombre con url( con un estilo", r.returncode == 0, r.stdout + r.stderr)
    for nombre, datos in (("en UTF-16", f'<?xml version="1.0"?><svg {NS}/>'.encode("utf-16")), ("con node_modules", None)):
        u = tmp / f"v01 {nombre}"; u.mkdir(); (u / "ok.svg").write_text(f"<svg {NS}/>")
        (u / "a.svg").write_bytes(datos) if datos else (u / "node_modules").mkdir()
        r = correr(PY + [ver, str(u)])
        caso(f"V01 FALLA {nombre}", r.returncode == 1 and "FAIL" in r.stdout, r.stdout + r.stderr)
    (d / "z.svgz").write_bytes(b"x")
    r = correr(PY + [ver, str(d)])
    caso("un .svgz FALLA", r.returncode == 1 and "compressed" in r.stdout, r.stdout)
    (d / "B.SVG").write_text("")
    r = correr(PY + [ver, str(d)])
    caso("un .SVG vacío se revisa y FALLA", r.returncode == 1 and "B.SVG" in r.stdout, r.stdout)
    (tmp / "enlazado").mkdir(); (tmp / "enlazado" / "a.svg").write_text(f"<svg {NS}/>"); os.symlink(d, tmp / "enlazado" / "otra")
    r = correr(PY + [ver, str(tmp / "enlazado")])
    caso("una carpeta enlazada FALLA", r.returncode == 1 and "symbolic link" in r.stdout, r.stdout)
    r = correr(PY + [ver, str(tmp / "enlazado"), "--sin-mermiad"])
    caso("una opción mal escrita FALLA", r.returncode == 1 and "unknown option" in r.stdout, r.stdout)

    # the hook must run even when the only staged file has an accent in its name
    g = tmp / "gancho"; (g / "docs/arquitectura-por-capas").mkdir(parents=True); (g / "tools/stratamap/scripts").mkdir(parents=True)
    (g / "tools/stratamap/scripts/verify_package.py").write_text("raise SystemExit(1)\n")
    (g / "docs/arquitectura-por-capas/función.md").write_text("x\n", encoding="utf-8")
    for orden in (["init", "-q"], ["add", "docs"]):
        subprocess.run(["git", "-C", str(g), *orden], check=True)
    r = subprocess.run(["bash", str(RAIZ / "ci/pre-commit.sh")], cwd=g, capture_output=True, text=True)
    caso("el gancho corre con un nombre con tilde", r.returncode == 1 and "no pasa la verificación" in r.stderr, r.stdout + r.stderr)

    solo = tmp / "solo-mermaid"; solo.mkdir()
    (solo / "a.md").write_text("```mermaid\nflowchart LR\n  a -->\n```\n")
    paquete = tmp / "sin-diagramas"; paquete.mkdir(); (paquete / "inventario.json").write_text("{}")
    r = correr(PY + [str(RAIZ / "scripts/verify_outputs.py"), str(paquete)])
    caso("verify_outputs: un paquete sin diagramas pasa sin decir OK",
         r.returncode == 0 and "nothing checked" in r.stdout and "OK" not in r.stdout, r.stdout + r.stderr)
    for i, valla in enumerate(("```mermaid", "``` mermaid", "````mermaid", "~~~mermaid", "```mermaid título", "> ```mermaid", "- ```mermaid", "-\t```mermaid", "\ufeff```mermaid")):
        d = tmp / f"valla{i}"; d.mkdir(); (d / "inventario.json").write_text("{}")
        (d / "a.md").write_text(f"{valla}\nflowchart LR\n  a -->\n", encoding="utf-8")
        r = correr(PY + [str(RAIZ / "scripts/verify_outputs.py"), str(d), "--no-mermaid"])
        caso(f"verify_outputs reconoce la valla «{valla}»", r.returncode == 1 and "has only Mermaid" in r.stdout, r.stdout + r.stderr)
    for nombre, args in (("solo Mermaid y --no-mermaid", [str(solo), "--no-mermaid"]),
                         ("una mención que no es un diagrama", [str(mencion)]), ("una carpeta sin nada que revisar", [str(vacia)]), ("una ruta que no existe", [str(tmp / "no-existe")]),
                         ("sin argumentos y sin paquete", [])):
        r = subprocess.run(PY + [str(RAIZ / "scripts/verify_outputs.py"), *args], capture_output=True, text=True, cwd=vacia)
        caso(f"verify_outputs FALLA con {nombre}", r.returncode == 1 and "FAIL" in r.stdout, r.stdout + r.stderr)

    # delivery into a system's repository: local branch and commit only, never a push
    ENT = [sys.executable, "-I", str(RAIZ / "scripts/deliver_to_repo.py")]
    GENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"}
    def repo_nuevo(nombre):
        d = tmp / nombre; d.mkdir()
        for c in (["init", "-q"], ["commit", "-q", "--allow-empty", "-m", "base"]):
            subprocess.run(["git", "-C", str(d), *c], capture_output=True, env=GENV)
        return d
    sin_evidencia = tmp / "sin-evidencia"; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", sin_evidencia)
    iv = sin_evidencia / "inventario.json"; d = json.loads(iv.read_text())
    for x in d["elementos"] + d["relaciones"]:
        x["estado"] = "inferido"; x["evidencia"] = []
    iv.write_text(json.dumps(d))
    r1 = repo_nuevo("r1")
    r = subprocess.run(ENT + [str(RAIZ / "ejemplos/demo-biblioteca"), str(r1), "--dry-run"], capture_output=True, text=True)
    caso("deliver_to_repo --dry-run no cambia nada", r.returncode == 0 and not (r1 / "docs").exists(), r.stdout + r.stderr)
    r = subprocess.run(ENT + [str(RAIZ / "ejemplos/demo-biblioteca"), str(r1)], capture_output=True, text=True, env=GENV)
    ramas = subprocess.run(["git", "-C", str(r1), "branch"], capture_output=True, text=True).stdout
    caso("una entrega cuya evidencia no calza con el repositorio se deshace", r.returncode != 0 and not (r1 / "docs").exists() and "docs/architecture-layers" not in ramas, r.stdout + r.stderr)
    r2 = repo_nuevo("r2")
    r = subprocess.run(ENT + [str(sin_evidencia), str(r2)], capture_output=True, text=True, env=GENV)
    log = subprocess.run(["git", "-C", str(r2), "log", "--oneline"], capture_output=True, text=True).stdout
    caso("deliver_to_repo crea rama y commit locales con PROCEDENCIA.md", r.returncode == 0 and (r2 / "docs/arquitectura-por-capas/PROCEDENCIA.md").exists() and "arquitectura por capas" in log, r.stdout + r.stderr)
    r = subprocess.run(ENT + [str(sin_evidencia), str(r2)], capture_output=True, text=True, env=GENV)
    caso("no pisa una entrega que ya existe", r.returncode != 0)
    r3 = repo_nuevo("r3"); (r3 / "a.txt").write_text("// nueva\nancla\n")
    for c in (["add", "a.txt"], ["commit", "-q", "-m", "a"]):
        subprocess.run(["git", "-C", str(r3), *c], capture_output=True, env=GENV)
    movida = tmp / "movida-entrega"; shutil.copytree(sin_evidencia, movida)
    iv = movida / "inventario.json"; d = json.loads(iv.read_text()); d["elementos"][0]["evidencia"] = ["a.txt:1 «ancla»"]; iv.write_text(json.dumps(d))
    r = subprocess.run(ENT + [str(movida), str(r3)], capture_output=True, text=True, env=GENV)
    caso("no entrega un paquete con citas movidas", r.returncode != 0 and "WARN P06" in r.stdout and not (r3 / "docs").exists(), r.stdout + r.stderr)
    (r1 / "sucio.txt").write_text("x")
    r = subprocess.run(ENT + [str(sin_evidencia), str(r1)], capture_output=True, text=True, env=GENV)
    caso("rechaza un repositorio con cambios sin guardar", r.returncode != 0)

    # migration from the old name (documentar-heredado): blocks and files are refreshed, the old command stays as an alias
    mig = repo_nuevo("mig")
    (mig / "AGENTS.md").write_text("# Equipo\n\n<!-- documentar-heredado:inicio -->\ntexto viejo\n<!-- documentar-heredado:fin -->\n\nOtra regla.\n")
    (mig / ".claude/skills/documentar-heredado").mkdir(parents=True)
    (mig / ".claude/skills/documentar-heredado/SKILL.md").write_text("<!-- documentar-heredado:generado -->\nviejo\n")
    r = correr(PY + [str(RAIZ / "scripts/adapters.py"), str(mig), "claude,codex"])
    ag = (mig / "AGENTS.md").read_text()
    caso("la migración reemplaza el bloque del nombre anterior sin duplicarlo", r.returncode == 0 and "texto viejo" not in ag and ag.count("stratamap:inicio") == 1 and "documentar-heredado:inicio" not in ag and "Otra regla." in ag, r.stdout[-200:] + ag)
    alias = (mig / ".claude/skills/documentar-heredado/SKILL.md").read_text()
    caso("el comando con el nombre anterior sigue como alias", "name: documentar-heredado" in alias and "stratamap" in alias and (mig / ".claude/skills/stratamap/SKILL.md").exists())


    for f in ("plantillas/paquete/inventario.json",):
        try:
            json.loads((RAIZ / f).read_text()); ok = True
        except ValueError:
            ok = False
        caso(f"{f} es JSON válido", ok)
    base = (RAIZ / "plantillas/workspace-base.dsl").read_text()
    caso("workspace-base.dsl lleva el estilo estándar", 'element "Externo"' in base and "dashed false" in base)

    repo = tmp / "repo"; repo.mkdir()
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(repo)])
    caso("install.sh --repo instala", r.returncode == 0 and (repo / "tools/stratamap/.instalado").exists() and (repo / "tools/stratamap/SKILL.md").exists() and (repo / "tools/stratamap/LICENSE").exists(), r.stderr[-200:])
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(repo)])
    caso("reinstalar la misma versión no falla", r.returncode == 0, r.stderr[-200:])
    marca = repo / "tools/stratamap/.instalado"; marca.write_text("version=0.0.0\n")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(repo)])
    caso("no pisa otra versión sin --force", r.returncode != 0)
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(repo), "--force"])
    caso("--force la reemplaza", r.returncode == 0, r.stderr[-200:])
    copia = repo / "tools/stratamap"
    r = correr(PY + [str(copia / "scripts/verify_package.py"), str(copia / "ejemplos/demo-biblioteca")], cwd=repo)
    caso("las herramientas instaladas en otra ruta funcionan", r.returncode == 0, r.stdout[-300:])
    ag = tmp / "agentes"; ag.mkdir(); (ag / "AGENTS.md").write_text("# Reglas del equipo\n\nUsar tabs.\n")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(ag), "--agent", "todos"])
    esperados = [".claude/skills/stratamap/SKILL.md", ".agents/skills/stratamap/SKILL.md",
                 ".cursor/rules/stratamap.mdc", ".github/instructions/stratamap.instructions.md",
                 ".github/prompts/stratamap.prompt.md", "GEMINI.md", ".gemini/commands/stratamap.toml"]
    caso("--agent todos crea los adaptadores de cada agente", r.returncode == 0 and all((ag / e).exists() for e in esperados), r.stderr[-200:])
    caso("AGENTS.md del equipo conserva su texto y recibe un solo bloque",
         "Usar tabs." in (ag / "AGENTS.md").read_text() and (ag / "AGENTS.md").read_text().count("stratamap:inicio") == 1)
    try:
        ok = tomllib is None or bool(tomllib.loads((ag / ".gemini/commands/stratamap.toml").read_text()))
    except ValueError:
        ok = False
    caso("el comando de Gemini es TOML válido", ok)
    caso("cada adaptador apunta a SKILL.md", all("tools/stratamap/SKILL.md" in (ag / e).read_text() for e in esperados))
    antes = {e: (ag / e).read_text() for e in esperados}; correr(["bash", str(RAIZ / "install.sh"), "--repo", str(ag), "--agent", "todos"])
    caso("repetir la instalación no cambia nada (idempotente)", all((ag / e).read_text() == antes[e] for e in esperados) and (ag / "AGENTS.md").read_text().count("stratamap:inicio") == 1)
    (ag / ".cursor/rules/stratamap.mdc").write_text("regla propia del equipo\n")
    correr(["bash", str(RAIZ / "install.sh"), "--repo", str(ag), "--agent", "cursor"])
    caso("un archivo del equipo sin marca no se pisa", (ag / ".cursor/rules/stratamap.mdc").read_text() == "regla propia del equipo\n")
    r = correr(["bash", str(RAIZ / "install.sh"), "--dest", str(tmp / "s2"), "--agent", "cursor"])
    caso("un agente que no es Claude exige --repo", r.returncode != 0)
    r = correr(["bash", str(RAIZ / "install.sh"), "--dest", str(tmp / "s3")])
    caso("como skill no copia lo que es solo del repositorio", r.returncode == 0 and (tmp / "s3/stratamap/SKILL.md").exists()
         and not any((tmp / "s3/stratamap" / n).exists() for n in (".git", ".github", "desarrollo")), r.stderr[-200:])
    origen = tmp / "origen"
    for a in [*json.loads((RAIZ / "MANIFEST.json").read_text())["archivos"], "MANIFEST.json"]:
        (origen / a).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(RAIZ / a, origen / a)
    for a in (".env", "notas.txt", "scripts/secreto.local"):
        (origen / a).write_text("local")
    (tmp / "s4/stratamap/.git").mkdir(parents=True)
    r = correr(["bash", str(origen / "install.sh"), "--dest", str(tmp / "s4")])
    caso("copia solo lo del manifiesto", r.returncode == 0 and (tmp / "s4/stratamap/MANIFEST.json").exists()
         and not any((tmp / "s4/stratamap" / a).exists() for a in (".env", "notas.txt", "scripts/secreto.local")), r.stderr[-200:])
    caso("avisa de un .git anterior", ".git folder" in r.stderr, r.stderr[-200:])
    (origen / "SKILL.md").chmod(0o444)
    correr(["bash", str(origen / "install.sh"), "--dest", str(tmp / "s5")])
    r = correr(["bash", str(origen / "install.sh"), "--dest", str(tmp / "s5")])
    caso("reinstala aunque el origen sea de solo lectura", r.returncode == 0, r.stderr[-200:])
    (tmp / "repo-manifiesto").mkdir()
    r = correr(["bash", str(origen / "install.sh"), "--repo", str(tmp / "repo-manifiesto")])
    caso("--repo tampoco copia archivos locales", r.returncode == 0 and (tmp / "repo-manifiesto/tools/stratamap/scripts").is_dir()
         and not (tmp / "repo-manifiesto/tools/stratamap/scripts/secreto.local").exists(), r.stderr[-200:])
    # nothing is written through a link, the installed copy can be verified and no local path is left in it
    ajeno = tmp / "ajeno"; ajeno.mkdir(); rl = tmp / "repo-enlace"; rl.mkdir(); os.symlink(ajeno, rl / "tools")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(rl)])
    caso("no instala a través de un enlace", r.returncode != 0 and not any(ajeno.iterdir()), r.stdout + r.stderr)
    ra = tmp / "repo-agente"; ra.mkdir(); (ajeno / "reglas.md").write_text("intacto\n"); os.symlink(ajeno / "reglas.md", ra / "AGENTS.md")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(ra), "--agent", "agents"])
    caso("un adaptador no escribe fuera del repositorio", (ajeno / "reglas.md").read_text() == "intacto\n", r.stdout + r.stderr)
    ri = tmp / "repo-limpio"; ri.mkdir(); (ri / "tools/stratamap").mkdir(parents=True); (ri / "tools/stratamap/viejo.py").write_text("x")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(ri)])
    copia = ri / "tools/stratamap"
    caso("avisa de archivos de una instalación anterior", "viejo.py" in r.stderr and (copia / "viejo.py").exists(), r.stderr)
    (copia / "viejo.py").unlink()
    r = correr(PY + [str(copia / "scripts/doctor.py"), "--manifest", str(copia)])
    caso("la copia de --repo se puede verificar", r.returncode == 0, r.stdout + r.stderr)
    caso("la marca de instalación no guarda rutas", str(RAIZ) not in (copia / ".instalado").read_text())
    # the exporter refuses links among its outputs before running anything
    el = tmp / "exp-enlace"; (el / "puml").mkdir(parents=True); (el / "workspace.dsl").write_text("workspace {}")
    os.symlink(ajeno / "reglas.md", el / "puml/a.puml")
    r = correr(PY + [str(RAIZ / "scripts/export_structurizr.py"), str(el)])
    caso("el exportador rechaza un enlace entre sus salidas", r.returncode != 0 and "symbolic link" in r.stderr, r.stdout + r.stderr)
    ag2 = tmp / "repo-git-enlace"; (ag2 / ".git").mkdir(parents=True); (ag2 / ".git/config").write_text("[core]\n"); os.symlink(".git/config", ag2 / "AGENTS.md")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(ag2), "--agent", "agents"])
    caso("un adaptador no escribe dentro de .git", (ag2 / ".git/config").read_text() == "[core]\n" and "not written" in r.stderr, r.stdout + r.stderr)
    ag3 = tmp / "repo-git-mayus"; (ag3 / ".git").mkdir(parents=True); (ag3 / ".git/config").write_text("[core]\n"); os.symlink(".GIT/config", ag3 / "AGENTS.md")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(ag3), "--agent", "agents"])
    caso("un adaptador no escribe en .git escrito con mayúsculas", (ag3 / ".git/config").read_text() == "[core]\n" and "not written" in r.stderr, r.stdout + r.stderr)
    dn = tmp / "node_modules" / "repo"; (dn / "tools/stratamap").mkdir(parents=True); os.symlink(ajeno, dn / "tools/stratamap/scripts")
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(dn)])
    caso("revisa enlaces aunque la ruta contenga node_modules", r.returncode != 0 and not (ajeno / "doctor.py").exists(), r.stdout + r.stderr)
    pl = tmp / "repo-plantado"; nm = pl / "tools/stratamap/scripts/mermaid-check/Node_Modules/x"; nm.mkdir(parents=True); (nm / "i.js").write_text("1")
    for orden in (["init", "-q"], ["add", "-f", "tools"]):
        subprocess.run(["git", "-C", str(pl), *orden], check=True)
    r = correr(["bash", str(RAIZ / "install.sh"), "--repo", str(pl)])
    caso("no instala sobre un node_modules versionado", r.returncode != 0 and "node_modules" in r.stderr, r.stdout + r.stderr)
    # spacing by direction, without Docker: a stand-in `docker` plays both containers, writing into what gets mounted
    exp = tmp / "exp"; exp.mkdir(); semillas = tmp / "semillas"; (semillas / "json").mkdir(parents=True); (semillas / "puml").mkdir(); (tmp / "bin").mkdir()
    shutil.copy2(RAIZ / "ejemplos/demo-biblioteca/workspace.json", semillas / "json/workspace.json")
    (exp / "workspace.dsl").write_text("workspace {}")
    for nombre, direccion in (("lr", "left to right direction"), ("tb", "top to bottom direction")):
        (semillas / f"puml/{nombre}.puml").write_text(f"{direccion}\nskinparam ranksep 12\nskinparam nodesep 6\n", encoding="utf-8")
    b64 = lambda s: base64.b64encode(s.encode()).decode()
    (semillas / "puml/structurizr-Contexto.puml").write_text(
        f'@startuml\nrectangle "==Caja\\nx" <<Element-{b64("Element,Por confirmar")}>> as a\n'
        f'a --> a <<Relationship-{b64("Relationship,Propuesto")}>> : "Envía"\n'
        f'rectangle "==Trampa <<a-abcde>> <<a-{b64("Propuesto")}>>" <<Element-{b64("Element,Por confirmar")}>> as t\n'
        '@enduml\n', encoding="utf-8")
    falso = f"""#!{sys.executable}
import os, shutil, sys
a = sys.argv[1:]; carpeta = a[a.index("-v") + 1].rsplit(":", 1)[0]
if "export" in a:
    shutil.copytree({str(semillas)!r}, carpeta, dirs_exist_ok=True)
    if os.path.exists(os.path.join(carpeta, "trampa")):  # plays a model that runs code during the export
        modo = open(os.path.join(carpeta, "trampa")).read()
        if modo == "tuberia":
            os.mkfifo(os.path.join(carpeta, "puml", "z.puml"))
        elif modo == "enorme":
            with open(os.path.join(carpeta, "mermaid", "z.mmd"), "wb") as h:
                h.truncate(60 * 1024 * 1024)
        elif modo == "ilegible":
            os.unlink(os.path.join(carpeta, "json", "workspace.json")); os.symlink({str(ajeno / "reglas.md")!r}, os.path.join(carpeta, "json", "workspace.json")); os.chmod(os.path.join(carpeta, "json"), 0o311)
        else:
            shutil.rmtree(os.path.join(carpeta, "puml")); os.symlink({str(ajeno)!r}, os.path.join(carpeta, "puml"))
"""
    (tmp / "bin/docker").write_text(falso); (tmp / "bin/docker").chmod(0o755)
    r = subprocess.run(PY + [str(RAIZ / "scripts/export_structurizr.py"), str(exp)], capture_output=True, text=True,
                       env={**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"})
    lr, tb = ((exp / f"puml/{n}.puml").read_text(encoding="utf-8") for n in ("lr", "tb"))
    caso("separación de izquierda a derecha", "ranksep 55" in lr and "nodesep 25" in lr, r.stdout[-200:] + r.stderr[-200:])
    ctx = (exp / "puml/structurizr-Contexto.puml").read_text(encoding="utf-8")
    caso("la imagen dice «por confirmar» y «propuesto»", 'x\\n«por confirmar»"' in ctx and 'Envía\\n«propuesto»"' in ctx, ctx)
    caso("la imagen lleva el pie con nivel y estado", "footer Nivel: Contexto" in ctx and "Estado: " in ctx, ctx)
    caso("un texto del modelo no oculta ni falsifica el estado", '>>\\n«por confirmar»" <<Element' in ctx, ctx)
    subprocess.run(PY + [str(RAIZ / "scripts/export_structurizr.py"), str(exp)], capture_output=True, text=True,
                   env={**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"})
    otra = (exp / "puml/structurizr-Contexto.puml").read_text(encoding="utf-8")
    caso("exportar dos veces no repite el pie ni las palabras", otra == ctx, otra)
    (exp / "trampa").write_text(""); (ajeno / "clave-key.pem").write_text("intacta")
    antes = sorted(p.name for p in ajeno.iterdir())
    r = subprocess.run(PY + [str(RAIZ / "scripts/export_structurizr.py"), str(exp)], capture_output=True, text=True,
                       env={**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"})
    caso("un enlace creado durante la exportación no toca nada fuera",
         r.returncode != 0 and "symbolic link" in r.stderr and sorted(p.name for p in ajeno.iterdir()) == antes, r.stdout[-200:] + r.stderr[-200:])
    for modo, texto in (("enorme", "larger than 50 MB"), ("tuberia", "special"), ("ilegible", "cannot be checked" if os.geteuid() else "symbolic link")):
        (exp / "trampa").write_text(modo)
        r = subprocess.run(PY + [str(RAIZ / "scripts/export_structurizr.py"), str(exp)], capture_output=True, text=True, timeout=60,
                           env={**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"})
        nombre = {"enorme": "gigante", "tuberia": "con una tubería", "ilegible": "que no se puede listar"}[modo]
        caso(f"el exportador rechaza una salida {nombre}",
             r.returncode != 0 and texto in r.stderr, r.stdout[-200:] + r.stderr[-300:])
    # a model with language "en" gets its footer and state words in English; without it they stay Spanish (above)
    modelo_en = json.loads((semillas / "json/workspace.json").read_text(encoding="utf-8"))
    modelo_en.setdefault("properties", {})["language"] = "en"
    (semillas / "json/workspace.json").write_text(json.dumps(modelo_en), encoding="utf-8")
    exp_en = tmp / "exp-en"; exp_en.mkdir(); (exp_en / "workspace.dsl").write_text("workspace {}")
    r = subprocess.run(PY + [str(RAIZ / "scripts/export_structurizr.py"), str(exp_en)], capture_output=True, text=True,
                       env={**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"})
    ctx_en = (exp_en / "puml/structurizr-Contexto.puml").read_text(encoding="utf-8") if (exp_en / "puml/structurizr-Contexto.puml").exists() else ""
    caso("con language en el pie y las palabras van en inglés",
         "footer Level: Context" in ctx_en and "Status: " in ctx_en and "Reviewed: " in ctx_en
         and "«unconfirmed»" in ctx_en and "«proposed»" in ctx_en and "Nivel:" not in ctx_en and "«por confirmar»" not in ctx_en,
         r.stdout[-200:] + r.stderr[-300:] + ctx_en)
    # drawio: English keys and values give the same drawing as the Spanish ones; language "en" writes English words
    dd = tmp / "dibujo"; dd.mkdir()
    es_json = {"meta": {"titulo": "T", "proposito": "P", "nivel": "Contexto", "fuente": "main", "fecha": "2026-01-01",
                        "estado": "borrador", "ancho": 900, "alto": 700},
               "grupos": [{"id": "g1", "etiqueta": "Grupo", "x": 10, "y": 100, "w": 300, "h": 200, "estado": "riesgo"}],
               "nodos": [{"id": "n1", "icono": "compute/Virtual_Machine", "estado": "externo", "servicio": "VM", "nombre": "vm1", "x": 100, "y": 150}],
               "externos": [{"id": "x1", "etiqueta": "Ext", "forma": "cloud", "estado": "externo", "x": 500, "y": 100, "w": 120, "h": 60}],
               "enlaces": [{"de": "n1", "a": "x1", "etiqueta": "usa", "estado": "riesgo", "puntos": [[1, 2]]}]}
    en_json = {"meta": {"title": "T", "purpose": "P", "level": "Contexto", "source": "main", "date": "2026-01-01",
                        "status": "borrador", "width": 900, "height": 700},
               "groups": [{"id": "g1", "label": "Grupo", "x": 10, "y": 100, "w": 300, "h": 200, "status": "risk"}],
               "nodes": [{"id": "n1", "icon": "compute/Virtual_Machine", "estado": "external", "service": "VM", "name": "vm1", "x": 100, "y": 150}],
               "externals": [{"id": "x1", "label": "Ext", "shape": "cloud", "estado": "external", "x": 500, "y": 100, "w": 120, "h": 60}],
               "links": [{"from": "n1", "to": "x1", "label": "usa", "estado": "risk", "points": [[1, 2]]}]}
    dibujo = RAIZ / "scripts/drawio_from_json.py"
    for nombre, datos in (("es", es_json), ("en", en_json), ("en-idioma", {**en_json, "language": "en"})):
        (dd / f"{nombre}.json").write_text(json.dumps(datos), encoding="utf-8")
        correr(PY + [str(dibujo), str(dd / f"{nombre}.json"), str(dd / f"{nombre}.drawio")])
    caso("drawio: las claves y valores en inglés dan el mismo dibujo",
         (dd / "es.drawio").exists() and (dd / "es.drawio").read_bytes() == (dd / "en.drawio").read_bytes(), "")
    en_txt = (dd / "en-idioma.drawio").read_text(encoding="utf-8") if (dd / "en-idioma.drawio").exists() else ""
    caso("drawio: con language en el encabezado y la leyenda van en inglés",
         "Purpose: P" in en_txt and "Legend" in en_txt and "Propósito" not in en_txt, en_txt[:300])
    nodo = json.loads((RAIZ / "ejemplos/demo-biblioteca/workspace.json").read_text(encoding="utf-8"))
    nodo["model"]["deploymentNodes"] = [{"id": "900", "name": "Servidor suelto", "tags": "Element,Deployment Node"}]
    estilos = nodo["views"]["configuration"]["styles"]
    estilos["elements"] = [x for x in estilos["elements"] if x.get("tag") != "Deployment Node"]
    (tmp / "nodo.json").write_text(json.dumps(nodo), encoding="utf-8")
    r = correr(PY + [str(RAIZ / "scripts/lint_diagramas.py"), "structurizr", str(tmp / "nodo.json")])
    caso("S16 FALLA con un nodo de despliegue sin estilo", r.returncode != 0 and "Servidor suelto" in r.stdout, r.stdout[-300:])
    caso("separación de arriba abajo", "ranksep 40" in tb and "nodesep 35" in tb, r.stdout[-200:] + r.stderr[-200:])
    r = correr(["bash", str(RAIZ / "install.sh"), "--dest", str(tmp / "skills"), "--dry-run"])
    caso("--dry-run no copia nada", r.returncode == 0 and not (tmp / "skills").exists())

    # English vocabulary: the demo package translated (keys, values and document words)
    CLAVES = {"elementos": "elements", "relaciones": "relations", "estado": "status", "evidencia": "evidence",
              "sistema": "system", "revisado": "reviewed", "rama": "branch", "nombre": "name", "tipo": "type",
              "donde": "runs_on", "desde": "from", "hacia": "to"}
    VALORES = {"verificado": "verified", "inferido": "inferred", "por confirmar": "unconfirmed",
               "propuesto": "proposed", "contenedor": "container"}
    PALABRAS = [("Sistema:", "System:"), ("Capa:", "Layer:"), ("Ambiente:", "Environment:"),
                ("Estado del documento", "Document status"), ("Revisado", "Reviewed"),
                ("Escrito contra el commit", "Written against commit"), ("Pie de trazabilidad", "Traceability footer"),
                ("Tipo de sistema", "System type"), ("Propósito y alcance", "Purpose and scope"),
                ("## Resumen", "## Summary"), ("## Inventario", "## Inventory"),
                ("Relaciones y flujos", "Relations and flows"), ("## Diagramas", "## Diagrams"),
                ("Brechas y por confirmar", "Gaps and unconfirmed"), ("## Riesgos", "## Risks"),
                ("Dónde corre", "Runs on"), ("Repositorio", "Repository"),
                ("elementos,", "elements,"), ("relaciones)", "relations)"), ("| sí |", "| yes |"), ("| hecha |", "| done |")]

    def traducir_json(x, clave=None):
        if isinstance(x, dict):
            return {CLAVES.get(k, k): traducir_json(v, k) for k, v in x.items()}
        if isinstance(x, list):
            return [traducir_json(v, clave) for v in x]
        if isinstance(x, str) and clave in ("estado", "tipo"):
            return VALORES.get(x, x)
        return x

    def paquete_ingles(nombre):
        base = tmp / nombre; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", base)
        original = json.loads((base / "inventario.json").read_text())
        (base / "inventario.json").unlink()
        (base / "inventory.json").write_text(json.dumps(traducir_json(original), ensure_ascii=False, indent=2))
        for md in base.rglob("*.md"):
            t = md.read_text()
            for es, en in PALABRAS:
                t = t.replace(es, en)
            md.write_text(t)
        return base

    ingles = paquete_ingles("ingles")
    r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(ingles)])
    caso("un paquete en inglés pasa verificar_paquete", r.returncode == 0 and "OK" in r.stdout, r.stdout[-300:] + r.stderr[-300:])

    roto_en = paquete_ingles("ingles_roto")
    inv_en = roto_en / "inventory.json"; d = json.loads(inv_en.read_text())
    d["elements"][0]["status"] = "invented"; inv_en.write_text(json.dumps(d))
    r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(roto_en)])
    caso("un paquete en inglés con un estado inventado FALLA", r.returncode != 0 and "FAIL P" in r.stdout, r.stdout[-300:])

    sin_ev = paquete_ingles("ingles_sin_evidencia")
    inv_en = sin_ev / "inventory.json"; d = json.loads(inv_en.read_text())
    d["elements"][0]["status"] = "verified"; d["elements"][0]["evidence"] = []; inv_en.write_text(json.dumps(d))
    r = correr(PY + [str(RAIZ / "scripts/verify_package.py"), str(sin_ev)])
    caso("un elemento verificado sin evidencia FALLA (P03, en inglés)", r.returncode != 0 and "FAIL P03" in r.stdout, r.stdout[-300:])

    # English diagram lint: the demo model with English tags and the «reviewed» property
    ws_en = (RAIZ / "ejemplos/demo-biblioteca/workspace.json").read_text(encoding="utf-8")
    for es, en in (("Por confirmar", "Unconfirmed"), ("Propuesto", "Proposed"), ("Externo", "External"),
                   ("Archivos", "Files"), ("Cola", "Queue"), ("Base de datos", "Database"), ("revisado", "reviewed")):
        ws_en = ws_en.replace(es, en)
    (tmp / "workspace-en.json").write_text(ws_en, encoding="utf-8")
    r = correr(PY + [str(RAIZ / "scripts/lint_diagramas.py"), "structurizr", str(tmp / "workspace-en.json")])
    caso("un modelo con etiquetas en inglés pasa el lint sin FAIL", r.returncode == 0 and "0 FAIL" in r.stdout, r.stdout[-300:])

    # English-only package (inventory.json, no inventario.json) under docs/architecture-layers is checked by default
    por_defecto = tmp / "por-defecto"; capas = por_defecto / "docs/architecture-layers"
    shutil.copytree(ingles, capas)
    r = subprocess.run(PY + [str(RAIZ / "scripts/verify_outputs.py")], capture_output=True, text=True, cwd=por_defecto)
    caso("un paquete en inglés se revisa por defecto y pasa", r.returncode == 0 and "FAIL" not in r.stdout, r.stdout[-300:] + r.stderr[-300:])
    (capas / "z.svgz").write_bytes(b"x")
    r = subprocess.run(PY + [str(RAIZ / "scripts/verify_outputs.py")], capture_output=True, text=True, cwd=por_defecto)
    caso("un paquete en inglés con un .svgz FALLA por defecto", r.returncode == 1 and "compressed" in r.stdout, r.stdout[-300:] + r.stderr[-300:])

    # shims kept until 2.0: each old name runs the new script with the same arguments and exit code
    trasladados = {"verificar_paquete.py": "verify_package.py", "verificar_salidas.py": "verify_outputs.py",
                   "exportar_structurizr.py": "export_structurizr.py", "exportar_drawio.py": "export_drawio.py",
                   "drawio_desde_json.py": "drawio_from_json.py", "adaptadores.py": "adapters.py",
                   "entregar_en_repo.py": "deliver_to_repo.py"}
    for viejo, nuevo in trasladados.items():
        r_viejo = subprocess.run(PY + [str(RAIZ / "scripts" / viejo), "--bogus-option"], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        r_nuevo = subprocess.run(PY + [str(RAIZ / "scripts" / nuevo), "--bogus-option"], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        caso(f"el atajo {viejo} devuelve el mismo código que {nuevo}", r_viejo.returncode == r_nuevo.returncode and r_viejo.returncode != 0, r_viejo.stdout[-200:] + r_viejo.stderr[-200:])
    caso("el atajo prueba_paquete.py apunta a test_package.py", "test_package.py" in (RAIZ / "scripts/prueba_paquete.py").read_text(encoding="utf-8") and "runpy" in (RAIZ / "scripts/prueba_paquete.py").read_text(encoding="utf-8"))
    r_viejo = subprocess.run(["bash", str(RAIZ / "instalar.sh"), "--bogus-option"], capture_output=True, text=True, timeout=60)
    r_nuevo = subprocess.run(["bash", str(RAIZ / "install.sh"), "--bogus-option"], capture_output=True, text=True, timeout=60)
    caso("el atajo instalar.sh devuelve el mismo código que install.sh", r_viejo.returncode == r_nuevo.returncode and r_viejo.returncode != 0, r_viejo.stderr[-200:])
    # an old installer with the Spanish options still installs, and --forzar replaces an earlier install
    viejo_destino = tmp / "instalador-viejo"; viejo_destino.mkdir()
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--destino", str(viejo_destino)])
    caso("instalar.sh con --destino instala", r.returncode == 0 and (viejo_destino / "stratamap/.instalado").exists(), r.stdout[-200:] + r.stderr[-200:])
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--destino", str(viejo_destino), "--forzar"])
    caso("instalar.sh --forzar sobre una instalación previa funciona", r.returncode == 0 and (viejo_destino / "stratamap/.instalado").exists(), r.stdout[-200:] + r.stderr[-200:])
    repo_viejo = tmp / "repo-instalador-viejo"; (repo_viejo / ".git").mkdir(parents=True)
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo_viejo), "--agente", "claude"])
    r2 = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo_viejo), "--agente", "claude", "--forzar"])
    caso("instalar.sh --repo con --agente y --forzar funciona", r.returncode == 0 and r2.returncode == 0 and (repo_viejo / "tools/stratamap/.instalado").exists(), (r.stderr + r2.stderr)[-300:])

print("OK" if not fallos else f"{fallos} prueba(s) fallida(s)")
sys.exit(1 if fallos else 0)
