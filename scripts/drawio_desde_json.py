"""Shim kept until 2.0: runs scripts/drawio_from_json.py with the same arguments, exit code and stdin."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "drawio_from_json.py"), run_name="__main__")
