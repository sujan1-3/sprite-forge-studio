"""Repository entry point for the standalone sprite-review skill."""
import runpy
from pathlib import Path

if __name__ == "__main__":
    script = Path(__file__).resolve().parents[1] / "skills/sprite-review/scripts/studio.py"
    runpy.run_path(str(script), run_name="__main__")
