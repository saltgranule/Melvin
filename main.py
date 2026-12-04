import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from bot.main import main  # ruff: ignore[module-import-not-at-top-of-file]

if __name__ == "__main__":
    asyncio.run(main())
