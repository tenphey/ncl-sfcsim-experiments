#!/usr/bin/env python3
"""Run e05e of experiments/51: the 5x scenario with a 10-CPU budget, with DHEFT, NHEFT, Dep-Comp, SDTS, BPPTS and PBTLA."""

import sys
from pathlib import Path

RUNNER_DIR = Path(__file__).resolve().parents[2] / "50"
if str(RUNNER_DIR) not in sys.path:
    sys.path.insert(0, str(RUNNER_DIR))

from common_runner import run_scenario_cli


if __name__ == "__main__":
    run_scenario_cli(
        "e05e",
        Path(__file__).resolve().parent,
        Path(__file__).resolve().parent / "b05e.properties",
    )
