from __future__ import annotations

import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
PLANNER = REPO_ROOT / "scripts" / "llm_as_planner.py"
EXECUTOR = REPO_ROOT / "scripts" / "execute_LLM_plan.py"


def run_script(path: Path) -> None:
    result = subprocess.run([sys.executable, str(path)], text=True, capture_output=True)
    print(f"===== {path.name} =====")
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print(result.stderr)
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    run_script(PLANNER)
    run_script(EXECUTOR)
