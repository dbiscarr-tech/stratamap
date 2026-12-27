#!/usr/bin/env python3
"""Rebuild MANIFEST.json after editing the package.

Usage: python3 -I desarrollo/manifiesto.py            rewrite MANIFEST.json
       python3 -I desarrollo/manifiesto.py --check    exit 1 if it is out of date (used by CI)
"""
import hashlib, json, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUERA = {".git", ".github", ".gitignore", ".betterleaksignore", ".instalado", "node_modules", "__pycache__", "MANIFEST.json", ".DS_Store"}
FUERA_RAIZ = {"desarrollo", "dist"}  # only at the top level


def candidatos():
    """In a clone, only what git tracks or has staged: a local file never enters the manifest."""
    if (RAIZ / ".git").exists():
        r = subprocess.run(["git", "-C", str(RAIZ), "ls-files", "-z"], capture_output=True, check=True)
        return sorted(RAIZ / n for n in r.stdout.decode("utf-8").split("\0") if n)
    return sorted(RAIZ.rglob("*"))


def manifiesto():
    archivos = {
        str(f.relative_to(RAIZ)): hashlib.sha256(f.read_bytes()).hexdigest()
        for f in candidatos()
        if f.is_file() and f.suffix != ".pyc" and not FUERA & set(f.relative_to(RAIZ).parts)
        and f.relative_to(RAIZ).parts[0] not in FUERA_RAIZ
    }
    version = (RAIZ / "VERSION").read_text().strip()
    return json.dumps({"version": version, "archivos": archivos}, indent=1, ensure_ascii=False) + "\n"


destino = RAIZ / "MANIFEST.json"
if "--check" in sys.argv:
    if destino.read_text() != manifiesto():
        sys.exit("MANIFEST.json is out of date: run python3 -I desarrollo/manifiesto.py")
    print("MANIFEST.json is up to date")
else:
    destino.write_text(manifiesto())
    print("MANIFEST.json rewritten")
