from __future__ import annotations

from pathlib import Path
import runpy
import sys


REPO_ROOT = Path(__file__).resolve().parent.parent
PROJECT_SRC = REPO_ROOT / "projects" / "swiss_hiring_lead_lag" / "src"


def main() -> None:
    sys.path.insert(0, str(PROJECT_SRC))
    runpy.run_path(str(PROJECT_SRC / "main.py"), run_name="__main__")


if __name__ == "__main__":
    main()
