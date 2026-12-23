"""Shim kept until 2.0: runs scripts/export_structurizr.py with the same arguments, exit code and stdin."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "export_structurizr.py"), run_name="__main__")
