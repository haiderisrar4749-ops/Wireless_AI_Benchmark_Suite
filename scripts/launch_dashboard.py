#!/usr/bin/env python3
"""CLI entry point: launch the Streamlit dashboard."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_PATH = PROJECT_ROOT / "src" / "dashboard" / "app.py"


def main() -> None:
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(APP_PATH), "--server.headless", "true"],
        cwd=str(PROJECT_ROOT),
    )


if __name__ == "__main__":
    main()
