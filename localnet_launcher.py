"""PyInstaller entry point for the desktop and console builds."""

import sys
from pathlib import Path

from localnet.__main__ import cli_main, main

if __name__ == "__main__":
    console = Path(sys.executable).stem.casefold() == "localnet-console"
    sys.exit(cli_main() if console else main())
