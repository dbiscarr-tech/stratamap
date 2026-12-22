#!/usr/bin/env python3
"""Checks the requirements of stratamap and the integrity of an installation.

Usage: python3 -I doctor.py                    requirements (Python, Docker and its images, Node)
       python3 -I doctor.py --manifest DIR     verify every file against DIR/MANIFEST.json
       (--manifiesto is the Spanish alias of --manifest)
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
            malos.append(f"missing {rel}")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != h:
            malos.append(f"different {rel}")
    if malos:
        print(f"MANIFEST: {len(malos)} difference(s) in version {m['version']}")
        print(*malos[:15], sep="\n  ")
        return 1
    print(f"MANIFEST: {len(m['archivos'])} files match (version {m['version']})")
    return 0


def requisitos():
    fallo = 0
    v = sys.version_info
    ok = v >= (3, 10)
    print(f"[{'OK  ' if ok else 'FAIL'}] Python {v.major}.{v.minor}.{v.micro} (3.10 or later is required)")
    fallo += 0 if ok else 1
    if shutil.which("docker"):
        up = subprocess.run(["docker", "info"], capture_output=True).returncode == 0
        print(f"[{'OK  ' if up else 'WARN'}] Docker {'responds' if up else 'installed but does not respond'}")
        if up:
            for img in IMAGENES:
                r = subprocess.run(["docker", "image", "inspect", img], capture_output=True)
                print(f"[{'OK  ' if r.returncode == 0 else 'WARN'}] image {img} {'present' if r.returncode == 0 else 'missing (downloaded on first use, with network)'}"
                      + (f"; tested with {PROBADAS[img]}" if img in PROBADAS else ""))
    else:
        print("[WARN] Docker is not installed: diagrams cannot be exported or rendered")
    if shutil.which("node"):
        raiz = Path(__file__).resolve().parent / "mermaid-check"
        nm = (raiz / "node_modules").exists()
        print(f"[{'OK  ' if nm else 'WARN'}] Node present; mermaid-check {'installed' if nm else 'not installed: run npm install in scripts/mermaid-check/'}; tested with mermaid {PROBADAS['mermaid (npm)']}")
    else:
        print("[WARN] Node is not installed: Mermaid syntax will not be checked (V02)")
    return fallo


if __name__ == "__main__":
    for opcion in ("--manifest", "--manifiesto"):
        if opcion in sys.argv:
            sys.exit(manifiesto(sys.argv[sys.argv.index(opcion) + 1]))
    sys.exit(1 if requisitos() else 0)
