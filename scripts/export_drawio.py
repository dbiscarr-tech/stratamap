#!/usr/bin/env python3
"""Export a .drawio to SVG/PNG with the Azure icons embedded (the only supported export path).

Usage: python3 -I scripts/export_drawio.py privado/diagrama.drawio
Runs the headless draw.io image in Docker (no network, nothing leaves the machine) and fails if the SVG
still points to files outside itself. It refuses a symbolic link as the .drawio, as an output or as a folder on the
way, because the container would write wherever it leads. Hand-editing a generated SVG is not allowed: fix the script instead.
"""
import re, subprocess, sys
from pathlib import Path

import os
IMAGEN = os.environ.get("STRATAMAP_IMG_DRAWIO") or os.environ.get("DOCUMENTAR_IMG_DRAWIO", "rlespinasse/drawio-desktop-headless")
sys.dont_write_bytecode = True  # no __pycache__ inside the repository that holds the tools
sys.path.insert(0, str(Path(__file__).resolve().parent))
from drawio_from_json import refuse_links
from safe_print import one_line, report_crashes, say

report_crashes()  # a name in a traceback must not start a CI command

src = Path(sys.argv[1])
for p in (src, src.with_suffix(".svg"), src.with_suffix(".png")):
    refuse_links(p)
src = src.resolve()
for ext, extra in (("svg", ["--embed-svg-images"]), ("png", ["-s", "2"])):
    out = src.with_suffix("." + ext)
    subprocess.run(["docker", "run", "--rm", "--network", "none", "-v", f"{src.parent}:/data", IMAGEN,
                    "-x", "-f", ext, *extra, "-o", f"/data/{out.name}", f"/data/{src.name}"], check=True)
svg = src.with_suffix(".svg").read_text(errors="ignore")
ext = [u for u in re.findall(r'(?:xlink:)?href="((?:file:|https?:|img/)[^"]*)"', svg) if "drawio.com/doc" not in u]
if ext:
    sys.exit(one_line(f"FAIL: the SVG still has {len(ext)} external refs, e.g. {ext[0][:70]}"))
say(f"OK {src.with_suffix('.svg').name} {src.with_suffix('.png').name}")
