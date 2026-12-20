#!/usr/bin/env python3
"""Self-test of the stratamap package: offline, no Docker, standard library only.

Usage: python3 -I prueba_paquete.py
Checks the manifest, the bundled examples (must pass), deliberately broken inputs (must fail), the templates
and a real install into a throwaway repository (relocation: the scripts must not depend on where they live).
"""
import json, shutil, subprocess, sys, tempfile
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
    r = correr(PY + [str(RAIZ / "scripts/doctor.py"), "--manifiesto", str(RAIZ)])
    caso("el manifiesto coincide con los archivos", r.returncode == 0, r.stdout[-200:])

    r = correr(PY + [str(RAIZ / "scripts/verificar_paquete.py"), str(RAIZ / "ejemplos/demo-biblioteca")])
    caso("el paquete de ejemplo pasa verificar_paquete", r.returncode == 0, r.stdout[-300:])

    r = correr(PY + [str(RAIZ / "scripts/lint_diagramas.py"), "structurizr", str(RAIZ / "ejemplos/demo-biblioteca/workspace.json")])
    caso("el modelo de ejemplo pasa el lint sin FAIL", r.returncode == 0 and "0 FAIL" in r.stdout, r.stdout[-300:])

    roto = tmp / "roto"; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", roto)
    md = roto / "L1-funcion.md"; md.write_text(md.read_text().split("## Pie de trazabilidad")[0])
    r = correr(PY + [str(RAIZ / "scripts/verificar_paquete.py"), str(roto)])
    caso("un paquete sin pie de trazabilidad FALLA", r.returncode != 0)

    inv = roto / "inventario.json"; d = json.loads(inv.read_text()); d["elementos"][0]["estado"] = "inventado"; inv.write_text(json.dumps(d))
    r = correr(PY + [str(RAIZ / "scripts/verificar_paquete.py"), str(roto)])
    caso("un estado inventado FALLA", r.returncode != 0)

    # P08 and P09: counts in the text, and a platform's integration section
    cuenta = tmp / "cuenta"; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", cuenta)
    rd = cuenta / "README.md"; t = rd.read_text()
    if "elementos," in t:
        import re as _re
        rd.write_text(_re.sub(r"\((\d+) elementos,", lambda m: f"({int(m.group(1)) + 3} elementos,", t, count=1))
        r = correr(PY + [str(RAIZ / "scripts/verificar_paquete.py"), str(cuenta)])
        caso("P08: un total del README que no coincide con el inventario FALLA", r.returncode != 0 and "P08" in r.stdout, r.stdout[-200:])
    plat = tmp / "plat"; shutil.copytree(RAIZ / "ejemplos/demo-biblioteca", plat)
    rd = plat / "README.md"; rd.write_text(rd.read_text().replace("Tipo de sistema:", "Tipo de sistema: **plataforma**. ", 1))
    r = correr(PY + [str(RAIZ / "scripts/verificar_paquete.py"), str(plat)])
    caso("P09: una plataforma sin la sección «Cómo integrar una aplicación externa» FALLA", r.returncode != 0 and "P09" in r.stdout, r.stdout[-200:])

    svgs = tmp / "svgs"; svgs.mkdir()
    (svgs / "a.svg").write_text('<svg><image xlink:href="file:///opt/drawio/icono.svg"/></svg>')
    r = correr(PY + [str(RAIZ / "scripts/verificar_salidas.py"), str(svgs)])
    caso("un SVG con referencia externa FALLA", r.returncode != 0)

    # delivery into a system's repository: local branch and commit only, never a push
    ENT = [sys.executable, "-I", str(RAIZ / "scripts/entregar_en_repo.py")]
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
    caso("entregar_en_repo --dry-run no cambia nada", r.returncode == 0 and not (r1 / "docs").exists(), r.stdout + r.stderr)
    r = subprocess.run(ENT + [str(RAIZ / "ejemplos/demo-biblioteca"), str(r1)], capture_output=True, text=True, env=GENV)
    ramas = subprocess.run(["git", "-C", str(r1), "branch"], capture_output=True, text=True).stdout
    caso("una entrega cuya evidencia no calza con el repositorio se deshace", r.returncode != 0 and not (r1 / "docs").exists() and "arquitectura-por-capas" not in ramas, r.stdout + r.stderr)
    r2 = repo_nuevo("r2")
    r = subprocess.run(ENT + [str(sin_evidencia), str(r2)], capture_output=True, text=True, env=GENV)
    log = subprocess.run(["git", "-C", str(r2), "log", "--oneline"], capture_output=True, text=True).stdout
    caso("entregar_en_repo crea rama y commit locales con PROCEDENCIA.md", r.returncode == 0 and (r2 / "docs/arquitectura-por-capas/PROCEDENCIA.md").exists() and "arquitectura por capas" in log, r.stdout + r.stderr)
    r = subprocess.run(ENT + [str(sin_evidencia), str(r2)], capture_output=True, text=True, env=GENV)
    caso("no pisa una entrega que ya existe", r.returncode != 0)
    (r1 / "sucio.txt").write_text("x")
    r = subprocess.run(ENT + [str(sin_evidencia), str(r1)], capture_output=True, text=True, env=GENV)
    caso("rechaza un repositorio con cambios sin guardar", r.returncode != 0)

    # migration from the old name (documentar-heredado): blocks and files are refreshed, the old command stays as an alias
    mig = repo_nuevo("mig")
    (mig / "AGENTS.md").write_text("# Equipo\n\n<!-- documentar-heredado:inicio -->\ntexto viejo\n<!-- documentar-heredado:fin -->\n\nOtra regla.\n")
    (mig / ".claude/skills/documentar-heredado").mkdir(parents=True)
    (mig / ".claude/skills/documentar-heredado/SKILL.md").write_text("<!-- documentar-heredado:generado -->\nviejo\n")
    r = correr(PY + [str(RAIZ / "scripts/adaptadores.py"), str(mig), "claude,codex"])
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
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo)])
    caso("instalar.sh --repo instala", r.returncode == 0 and (repo / "tools/stratamap/.instalado").exists(), r.stderr[-200:])
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo)])
    caso("reinstalar la misma versión no falla", r.returncode == 0, r.stderr[-200:])
    marca = repo / "tools/stratamap/.instalado"; marca.write_text("version=0.0.0\n")
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo)])
    caso("no pisa otra versión sin --forzar", r.returncode != 0)
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo), "--forzar"])
    caso("--forzar la reemplaza", r.returncode == 0, r.stderr[-200:])
    copia = repo / "tools/stratamap"
    r = correr(PY + [str(copia / "scripts/verificar_paquete.py"), str(copia / "ejemplos/demo-biblioteca")], cwd=repo)
    caso("las herramientas instaladas en otra ruta funcionan", r.returncode == 0, r.stdout[-300:])
    ag = tmp / "agentes"; ag.mkdir(); (ag / "AGENTS.md").write_text("# Reglas del equipo\n\nUsar tabs.\n")
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(ag), "--agente", "todos"])
    esperados = [".claude/skills/stratamap/SKILL.md", ".agents/skills/stratamap/SKILL.md",
                 ".cursor/rules/stratamap.mdc", ".github/instructions/stratamap.instructions.md",
                 ".github/prompts/stratamap.prompt.md", "GEMINI.md", ".gemini/commands/stratamap.toml"]
    caso("--agente todos crea los adaptadores de cada agente", r.returncode == 0 and all((ag / e).exists() for e in esperados), r.stderr[-200:])
    caso("AGENTS.md del equipo conserva su texto y recibe un solo bloque",
         "Usar tabs." in (ag / "AGENTS.md").read_text() and (ag / "AGENTS.md").read_text().count("stratamap:inicio") == 1)
    try:
        ok = tomllib is None or bool(tomllib.loads((ag / ".gemini/commands/stratamap.toml").read_text()))
    except ValueError:
        ok = False
    caso("el comando de Gemini es TOML válido", ok)
    caso("cada adaptador apunta a SKILL.md", all("tools/stratamap/SKILL.md" in (ag / e).read_text() for e in esperados))
    antes = {e: (ag / e).read_text() for e in esperados}; correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(ag), "--agente", "todos"])
    caso("repetir la instalación no cambia nada (idempotente)", all((ag / e).read_text() == antes[e] for e in esperados) and (ag / "AGENTS.md").read_text().count("stratamap:inicio") == 1)
    (ag / ".cursor/rules/stratamap.mdc").write_text("regla propia del equipo\n")
    correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(ag), "--agente", "cursor"])
    caso("un archivo del equipo sin marca no se pisa", (ag / ".cursor/rules/stratamap.mdc").read_text() == "regla propia del equipo\n")
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--destino", str(tmp / "s2"), "--agente", "cursor"])
    caso("un agente que no es Claude exige --repo", r.returncode != 0)
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--destino", str(tmp / "skills"), "--dry-run"])
    caso("--dry-run no copia nada", r.returncode == 0 and not (tmp / "skills").exists())

print("OK" if not fallos else f"{fallos} prueba(s) fallida(s)")
sys.exit(1 if fallos else 0)
