"""Shim kept until 2.0: runs scripts/verify_outputs.py with the same arguments, exit code and stdin."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "verify_outputs.py"), run_name="__main__")
