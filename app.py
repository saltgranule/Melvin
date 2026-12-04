import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from website.app import app, run  # ruff: ignore[module-import-not-at-top-of-file]

__all__ = ["app"]

if __name__ == "__main__":
    run()
