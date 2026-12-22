"""Shim kept until 2.0: runs scripts/test_package.py with the same arguments, exit code and stdin."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "test_package.py"), run_name="__main__")
