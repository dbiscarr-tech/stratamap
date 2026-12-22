#!/usr/bin/env python3
"""Rebuild MANIFEST.json after editing the package.

Usage: python3 -I desarrollo/manifiesto.py            rewrite MANIFEST.json
       python3 -I desarrollo/manifiesto.py --check    exit 1 if it is out of date (used by CI)
"""
import hashlib, json, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUERA = {".git", ".github", ".gitignore", ".instalado", "desarrollo", "node_modules", "__pycache__", "dist", "MANIFEST.json", ".DS_Store"}


def manifiesto():
    archivos = {
        str(f.relative_to(RAIZ)): hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted(RAIZ.rglob("*"))
        if f.is_file() and f.suffix != ".pyc" and not FUERA & set(f.relative_to(RAIZ).parts)
    }
    version = (RAIZ / "VERSION").read_text().strip()
    return json.dumps({"version": version, "archivos": archivos}, indent=1, ensure_ascii=False) + "\n"


destino = RAIZ / "MANIFEST.json"
if "--check" in sys.argv:
    if destino.read_text() != manifiesto():
        sys.exit("MANIFEST.json no está al día: python3 -I desarrollo/manifiesto.py")
    print("MANIFEST.json al día")
else:
    destino.write_text(manifiesto())
    print("MANIFEST.json regenerado")
