# Experiments/50

Series folder of the 5x series (51-54). Rule from now on: a series X keeps what its sets share and its cross-set statistics in the folder X0; code shared across series goes to `experiments/common/`.

The 5x series replaces the three compositions of the earlier series (advisers, 2026-12-11: "The ratio (image
size)/(data size) should be from 0.1 to 10 like for CCR"). Each of the 64 scenarios `eNN<letter>` is NCCR bucket NN and
(image size)/(data size) bucket <letter>; both axes use the same 8 log-spaced buckets over 0.1-10, each 10^(1/4) = 1.78
times the previous one (0.10, 0.18, 0.32, 0.56, 1.00, 1.78, 3.16, 5.62, 10.00; letters a-h). The size ratio is the
mean image size over the mean data size of the edges that carry data (the edges of the virtual start and end tasks
carry none); CCR's mean data size counts the same edges (path-based CCR of the Java branch `fair-sharing-path-ccr`).
Each scenario file is a copy of the 3x file of the same NCCR bucket with only the four size ranges changed: data and
image each +-20% around the centre that gives the middle of both buckets (centred again after the CCR change).

**Layout (2026-12-11).** The series folder `50/` holds what the four sets share and the cross-set statistics:
`50/common_runner.py` (runner; checks the bucket edges and size records of the catalog), `50/generate_valid_seeds.py`
and `50/valid_seeds_500_size_ratio.json` (3,000 candidates per scenario, the first 500 in both buckets, in candidate
order; earlier catalogs in `_archive/old_seeds/`), `50/set_analysis.py` (shared set analyzer, called by
`<set>/analyze_results.py`), and `50/analyze_results.py` with its outputs (cross-set analysis; with `RUNS_EXIST = False`
only the range table). Code shared across series is in `experiments/common/`; no 5x script imports an older
experiment folder. `50/set_analysis.py` and the full cross-set analysis are not yet adapted to the 64 scenarios.

## Seed catalog

Build the simulator on `fair-sharing-path-ccr` first. From `experiments/` (about 3 minutes):

```bash
python3 50/generate_valid_seeds.py --jobs 4
```

It refuses to overwrite an existing catalog; move the old one first.

## Range table before the runs

With `RUNS_EXIST = False` near the top of `50/analyze_results.py`, no `--id` is needed; outputs go to
`50/analysis_design_valid_<timestamp>_500_size_ratio/` (`50_scenario_design.csv`, `scenario_design_table_en.tex`,
`scenario_design_table_zh.tex`, `numbers.tex`, `analysis_manifest.json`):

```bash
.venv/bin/python 50/analyze_results.py
```
