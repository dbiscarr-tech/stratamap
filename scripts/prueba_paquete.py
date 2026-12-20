#!/usr/bin/env python3
"""Self-test of the documentar-heredado package: offline, no Docker, standard library only.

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

    svgs = tmp / "svgs"; svgs.mkdir()
    (svgs / "a.svg").write_text('<svg><image xlink:href="file:///opt/drawio/icono.svg"/></svg>')
    r = correr(PY + [str(RAIZ / "scripts/verificar_salidas.py"), str(svgs)])
    caso("un SVG con referencia externa FALLA", r.returncode != 0)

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
    caso("instalar.sh --repo instala", r.returncode == 0 and (repo / "tools/documentar-heredado/.instalado").exists(), r.stderr[-200:])
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo)])
    caso("reinstalar la misma versión no falla", r.returncode == 0, r.stderr[-200:])
    marca = repo / "tools/documentar-heredado/.instalado"; marca.write_text("version=0.0.0\n")
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo)])
    caso("no pisa otra versión sin --forzar", r.returncode != 0)
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(repo), "--forzar"])
    caso("--forzar la reemplaza", r.returncode == 0, r.stderr[-200:])
    copia = repo / "tools/documentar-heredado"
    r = correr(PY + [str(copia / "scripts/verificar_paquete.py"), str(copia / "ejemplos/demo-biblioteca")], cwd=repo)
    caso("las herramientas instaladas en otra ruta funcionan", r.returncode == 0, r.stdout[-300:])
    ag = tmp / "agentes"; ag.mkdir(); (ag / "AGENTS.md").write_text("# Reglas del equipo\n\nUsar tabs.\n")
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(ag), "--agente", "todos"])
    esperados = [".claude/skills/documentar-heredado/SKILL.md", ".agents/skills/documentar-heredado/SKILL.md",
                 ".cursor/rules/documentar-heredado.mdc", ".github/instructions/documentar-heredado.instructions.md",
                 ".github/prompts/documentar-heredado.prompt.md", "GEMINI.md", ".gemini/commands/documentar-heredado.toml"]
    caso("--agente todos crea los adaptadores de cada agente", r.returncode == 0 and all((ag / e).exists() for e in esperados), r.stderr[-200:])
    caso("AGENTS.md del equipo conserva su texto y recibe un solo bloque",
         "Usar tabs." in (ag / "AGENTS.md").read_text() and (ag / "AGENTS.md").read_text().count("documentar-heredado:inicio") == 1)
    try:
        ok = tomllib is None or bool(tomllib.loads((ag / ".gemini/commands/documentar-heredado.toml").read_text()))
    except ValueError:
        ok = False
    caso("el comando de Gemini es TOML válido", ok)
    caso("cada adaptador apunta a SKILL.md", all("tools/documentar-heredado/SKILL.md" in (ag / e).read_text() for e in esperados))
    antes = {e: (ag / e).read_text() for e in esperados}; correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(ag), "--agente", "todos"])
    caso("repetir la instalación no cambia nada (idempotente)", all((ag / e).read_text() == antes[e] for e in esperados) and (ag / "AGENTS.md").read_text().count("documentar-heredado:inicio") == 1)
    (ag / ".cursor/rules/documentar-heredado.mdc").write_text("regla propia del equipo\n")
    correr(["bash", str(RAIZ / "instalar.sh"), "--repo", str(ag), "--agente", "cursor"])
    caso("un archivo del equipo sin marca no se pisa", (ag / ".cursor/rules/documentar-heredado.mdc").read_text() == "regla propia del equipo\n")
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--destino", str(tmp / "s2"), "--agente", "cursor"])
    caso("un agente que no es Claude exige --repo", r.returncode != 0)
    r = correr(["bash", str(RAIZ / "instalar.sh"), "--destino", str(tmp / "skills"), "--dry-run"])
    caso("--dry-run no copia nada", r.returncode == 0 and not (tmp / "skills").exists())

print("OK" if not fallos else f"{fallos} prueba(s) fallida(s)")
sys.exit(1 if fallos else 0)
