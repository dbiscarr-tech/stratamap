"""Shim kept until 2.0: runs scripts/deliver_to_repo.py with the same arguments, exit code and stdin."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "deliver_to_repo.py"), run_name="__main__")
