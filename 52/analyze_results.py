#!/usr/bin/env python3
"""Analyze this CPU budget with the shared 5x set analyzer (50/set_analysis.py)."""

from pathlib import Path
import sys

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here.parent / "50"))
    from set_analysis import main

    main(here.name)
