#!/usr/bin/env python3
"""Check rendered outputs before delivering them: SVG icons are embedded and Mermaid parses.

Usage: python3 -I scripts/verificar_salidas.py [folder or file ...]   (default: docs/arquitectura-por-capas/ here)
Exit code 1 if any check fails, a path does not exist or nothing could be checked (that is never an OK). The one
exception: a package (it has inventario.json) without any diagram passes, saying that nothing was checked. Mermaid needs `npm install` once in scripts/mermaid-check/; without it the run
fails (a silent skip must not pass), unless --sin-mermaid says on purpose to leave the Mermaid check to another job.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIN_MERMAID = "--sin-mermaid" in sys.argv
objetivos = [Path(a) for a in sys.argv[1:] if not a.startswith("--")] or [Path("docs/arquitectura-por-capas")]
faltan = [str(p) for p in objetivos if not p.exists()]
if faltan:
    print(f"FAIL: no existe {', '.join(faltan)}; indica la carpeta a revisar"); sys.exit(1)
fallos = 0

def rel(p):
    try:
        return p.relative_to(ROOT)
    except ValueError:  # installed elsewhere (for example tools/ inside a repository)
        return p

def archivos(patron):
    for base in objetivos:
        yield from (base.rglob(patron) if base.is_dir() else [base] if base.match(patron) else [])

svgs = list(archivos("*.svg"))

# V01: an SVG must not depend on files or hosts outside itself (icons that only exist in the export container).
for svg in svgs:
    t = svg.read_text(errors="ignore")
    ext = re.findall(r'(?:xlink:)?href="((?:file:|https?:|img/)[^"]*)"', t)
    ext = [u for u in ext if "drawio.com/doc" not in u]  # help link draw.io adds to every export
    if ext:
        fallos += 1
        print(f"FAIL V01 {rel(svg)}: {len(ext)} external refs, e.g. {ext[0][:70]}")

# V03 (warning only: it depends on the layout engine): shape of the rendered C4 images (style guide E7),
# about square and not too wide, or the text is unreadable on screen.
for svg in archivos("structurizr-*.svg"):
    m = re.search(r"width:(\d+)px;height:(\d+)px", svg.read_text(errors="ignore")[:600])
    if m:
        w, h = int(m.group(1)), int(m.group(2))
        if w > 2200 or not 0.6 <= w / h <= 2.0:
            print(f"WARN V03 {rel(svg)}: {w}x{h} (ancho/alto {w / h:.1f}); debe tener hasta 2200 px de ancho y una proporción entre 0,6 y 2")

# V02: every Mermaid block (.md fences or .mmd files) must parse.
mm = [str(p) for pat in ("*.md", "*.mmd") for p in archivos(pat) if "node_modules" not in p.parts]
# the fence has to end its line: a mention of it inside a sentence is not a diagram
mm = [p for p in mm if p.endswith(".mmd") or re.search(r"(?m)^[^`\n]*```mermaid[ \t]*$", Path(p).read_text(errors="ignore"))]
mm = [p for p in mm if "litho-piloto" not in p]  # raw output of the tool under evaluation: a measured defect, not ours
donde = ", ".join(map(str, objetivos))
if not svgs and not mm:
    # the standard allows a package with no diagrams; an empty or mistyped folder is not one
    if all((p / "inventario.json").is_file() for p in objetivos):
        print(f"sin diagramas en {donde}: nada revisado"); sys.exit(0)
    print(f"FAIL: no hay SVG ni bloques Mermaid en {donde}; no se revisó nada"); sys.exit(1)
if not svgs and SIN_MERMAID:
    print(f"FAIL: en {donde} solo hay Mermaid y --sin-mermaid lo omite; no se revisó nada"); sys.exit(1)
revisado = f"{len(svgs)} SVG, {0 if SIN_MERMAID else len(mm)} archivos con Mermaid"
if mm:
    chk = ROOT / "scripts" / "mermaid-check"
    if SIN_MERMAID:
        print("SKIP V02: omitido a propósito (--sin-mermaid)"); mm = []
    elif not (chk / "node_modules").exists():
        print("SKIP V02: run `npm install` in scripts/mermaid-check/ first"); sys.exit(1)
if mm:
    r = subprocess.run(["node", str(chk / "chk.mjs"), *mm], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        fallos += 1

print(f"OK ({revisado})" if not fallos else f"{fallos} check(s) failed")
sys.exit(1 if fallos else 0)
