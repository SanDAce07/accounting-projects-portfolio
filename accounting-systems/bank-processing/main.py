"""
Bank Account Reconciliation System — Entry Point
=================================================
Course    : CIS Programming / Data Structures
Assignment: Bank Reconciliation with GUI Front-End

Usage
-----
    python main.py

Description
-----------
This script ensures the project root is on sys.path so all package imports
resolve correctly regardless of where the user launches it from.  It then
delegates entirely to app.ui.main() to build and run the Tkinter window.

No business logic lives here.  If the UI or service modules fail to import,
a human-readable error is printed and the process exits with code 1.
"""

import sys
from pathlib import Path

# Guarantee project root is importable regardless of CWD
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    """Bootstrap the application and start the Tkinter event loop."""
    try:
        from app.ui import main as run_app
        run_app()
    except ImportError as exc:
        print(f"[ERROR] Could not import application modules: {exc}")
        print("Make sure you are running from the project root folder.")
        sys.exit(1)
    except Exception as exc:
        print(f"[ERROR] Unexpected startup error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
