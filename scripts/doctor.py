#!/usr/bin/env python3
"""Checks the requirements of documentar-heredado and the integrity of an installation.

Usage: python3 -I doctor.py                 requirements (Python, Docker and its images, Node)
       python3 -I doctor.py --manifiesto DIR   verify every file against DIR/MANIFEST.json
Exit code 1 only for a failed manifest or a missing required tool (Python); the rest are warnings.
"""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

PROBADAS = {  # versions the package was tested with (2026-12-19)
    "structurizr/structurizr": "2026.10.26",
    "plantuml/plantuml": "1.2026.10",
    "mermaid (npm)": "11.17.2",
}
IMAGENES = ["structurizr/structurizr", "plantuml/plantuml", "rlespinasse/drawio-desktop-headless"]


def manifiesto(raiz):
    raiz = Path(raiz)
    m = json.loads((raiz / "MANIFEST.json").read_text())
    malos = []
    for rel, h in m["archivos"].items():
        f = raiz / rel
        if not f.exists():
            malos.append(f"falta {rel}")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != h:
            malos.append(f"distinto {rel}")
    if malos:
        print(f"MANIFEST: {len(malos)} diferencia(s) en la versión {m['version']}")
        print(*malos[:15], sep="\n  ")
        return 1
    print(f"MANIFEST: {len(m['archivos'])} archivos coinciden (versión {m['version']})")
    return 0


def requisitos():
    fallo = 0
    v = sys.version_info
    ok = v >= (3, 10)
    print(f"[{'OK  ' if ok else 'FAIL'}] Python {v.major}.{v.minor}.{v.micro} (se pide 3.10 o más)")
    fallo += 0 if ok else 1
    if shutil.which("docker"):
        up = subprocess.run(["docker", "info"], capture_output=True).returncode == 0
        print(f"[{'OK  ' if up else 'WARN'}] Docker {'responde' if up else 'instalado pero no responde'}")
        if up:
            for img in IMAGENES:
                r = subprocess.run(["docker", "image", "inspect", img], capture_output=True)
                print(f"[{'OK  ' if r.returncode == 0 else 'WARN'}] imagen {img} {'presente' if r.returncode == 0 else 'ausente (se descarga al primer uso, con red)'}"
                      + (f"; probada con {PROBADAS[img]}" if img in PROBADAS else ""))
    else:
        print("[WARN] Docker no está instalado: no se podrá exportar ni renderizar diagramas")
    if shutil.which("node"):
        raiz = Path(__file__).resolve().parent / "mermaid-check"
        nm = (raiz / "node_modules").exists()
        print(f"[{'OK  ' if nm else 'WARN'}] Node presente; mermaid-check {'instalado' if nm else 'sin instalar: npm install en scripts/mermaid-check/'}; probado con mermaid {PROBADAS['mermaid (npm)']}")
    else:
        print("[WARN] Node no está instalado: no se comprobará la sintaxis de Mermaid (V02)")
    return fallo


if __name__ == "__main__":
    if "--manifiesto" in sys.argv:
        sys.exit(manifiesto(sys.argv[sys.argv.index("--manifiesto") + 1]))
    sys.exit(1 if requisitos() else 0)
