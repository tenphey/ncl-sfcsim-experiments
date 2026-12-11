#!/usr/bin/env python3
"""Analyze experiments 51, 52, 53 and 54 together: cross-budget figures, tables and LaTeX numbers.

Kept in the series folder 50 (2026-12-11; was 51-52-53-54/analyze_results.py): the cross-set statistics of a series
live in its X0 folder; code shared across series lives in experiments/common.

5x series (2026-12-11): copy of 41-42-43-44/analyze_results.py with the set numbers changed. Only the design-only
path (RUNS_EXIST = False) is adapted to the 64 scenarios eNN<a-h> so far: scenario_design_outputs writes the
range table of the 8 x 8 buckets. The full analysis stops until it is adapted.

Written on 2026-11-19 as 22/report_supplement.py (moved to 21-22-23-24 on 2026-11-20; copied to
31-32-33-34 on 2026-11-25 for the 3x series, to 41-42-43-44 on 2026-12-10 for the 4x series and here on 2026-12-11
for the 5x series, each time with the set
numbers changed). Every result
that compares the CPU budgets comes from this script; results of one budget come from that set's own
analyze_results.py. The four sets run the same algorithms under 10, 20 and 30 CPUs and without a CPU
limit (51, 52, 53, 54). For each set the script reads the newest complete analysis with the given
--id (written by <set>/analyze_results.py) and, as those analyses do, writes one new folder
50/analysis_valid_<timestamp>_<seed version>_id_<ID>/ comparing NHEFT with Dep-Comp, SDTS,
BPPTS and PBTLA-w/o-RLS. DHEFT is included only if INCLUDE_DHEFT in 52/analyze_results.py is True
(default False); the four analyses must then include it too.
5x series (2026-12-10): while RUNS_EXIST (below SETS) is False, --id is not needed and the script writes only
50/analysis_design_valid_<timestamp>_<seed version>/ with the scenario design outputs (Table 4 of the
evaluation report), read from the scenario files of 51 and the seed catalog. The full analysis folder holds:
  makespan_by_budget.pdf/.png      2x2 panels (one per budget): mean makespan per NCCR bucket, NHEFT highlighted
  makespan_vs_budget.pdf/.png      mean makespan over all 24 scenarios against the CPU budget
  51-52-53-44_summary_table.csv/.md, summary_table.tex
                                   per baseline and budget: mean gain, win rate, significant scenarios
  budget_response.pdf/.png         one panel per NCCR bucket: each algorithm's mean makespan relative to its
                                   own 10-CPU value, against the CPU budget
  budget_response_rows.pdf/.png    the same with one y range per row of panels (buckets 1-4, buckets 5-8)
  makespan_budget_by_bucket.pdf/.png  absolute mean makespan (s) against the CPU budget, one panel per bucket
  gain_by_bucket.pdf/.png          one panel per baseline: mean gain per NCCR bucket, one line per budget
  51-52-53-44_budget_change.csv    per algorithm and bucket: relative change of the mean makespan from 10 CPUs
                                   to no CPU limit (signed, %)
  51-52-53-44_top_bucket_table.csv/.md, top_bucket_table.tex
                                   bucket 8, every algorithm and budget: CPUs used, image downloads, share of
                                   downloads from peer hosts, mean makespan (the .tex shows 10 CPUs and no limit)
  numbers.tex                      LaTeX macros \\v<Metric><Baseline><Budget>, e.g. \\vGainSDTSTwenty, plus the
                                   paper macros described in paper_numbers()
  paper_zh_summary_table.tex, paper_zh_top_bucket_table.tex, paper_zh_numbers.tex
                                   Chinese translation of summary_table.tex, top_bucket_table.tex and of the
                                   word-valued paper macros, for the Chinese draft of the AINA paper
  paper_example_numbers.tex, paper_example.pdf/.png, 51-52-53-44_paper_example.json
  paper_example_decision.pdf/.png  the example with the CPU decision on the same time axis (added 2026-11-21)
                                   hypothetical motivating example of the AINA paper (Sect. 2), not measured
  paper_zh_setup_table.tex         setup table of the Chinese draft (Sect. 5.1), same values as paper_setup_numbers.tex
  gain_cdf.pdf/.png, 51-52-53-44_gain_distribution.csv
                                   per-workflow gain of NHEFT over each baseline: CDF per budget, percentiles
  gain_share.pdf/.png, 51-52-53-44_gain_share.csv
                                   share of workflows per gain class (slower, equal, faster by <10% ... >=50%)
  critical_path_top_bucket.pdf/.png, critical_path_top_bucket_all.pdf/.png, 51-52-53-44_critical_path.csv
                                   critical-path decomposition (execution, data, image wait, CPU wait)
  paper_zh_win_tie_loss_table.tex  win/tie/loss shares per baseline and budget (Chinese draft)
  ablation_gain_by_bucket.pdf/.png, 51-52-53-44_ablation.csv
                                   ablation: NHEFT vs NHEFT-FR (same scheduler, serial fixed-rate transfers)
  51-52-53-44_ablation_vs_baselines.csv  NHEFT-FR vs each baseline per budget (both fixed-rate transfers)
  51-52-53-44_scenario_design.csv, scenario_design_table_en.tex, scenario_design_table_zh.tex
                                   (added 2026-12-10) how the 24 scenarios differ: data and image size ranges, kept
                                   candidates in range, NCCR of the kept workflows (report on the evaluation)
  51-52-53-44_two_steps.csv        (added 2026-12-10) per budget and bucket, the two steps from SDTS to NHEFT
                                   (NHEFT-FR vs SDTS, NHEFT vs NHEFT-FR) and the peer share of NHEFT and NHEFT-FR
  ablation_makespan_by_bucket.pdf/.png  NHEFT and NHEFT-FR mean makespan per bucket, one panel per budget
  paper_en_setup_table_compact.tex, makespan_budget_by_bucket_flat.pdf/.png,
  critical_path_top_bucket_all_flat.pdf/.png
  paper_example_low.pdf/.png, makespan_budget_by_bucket_low.pdf/.png
  paper_example_decision_low.pdf/.png  the example with the CPU decision, 2.6 in high, input-data note (2026-11-23)
                                   12-page version, round 3 (2026-11-22): the same two figures, lower (1.6 in / 2.2 in)
                                   12-page AINA version (2026-11-22): setup table with platform and workflow side
                                   by side; the two figures lower (budget response) or in one row (critical path)
  paper_example_sharing_numbers.tex, paper_example_sharing_decision_low.pdf/.png,
  51-52-53-44_paper_example_sharing.json
                                   the motivating example under bandwidth sharing, Fig. 1 of the fair-sharing
                                   paper (2026-11-28), not measured
  paper_en_setup_table_compact_title_no_core_cap.tex
                                   the title-only setup table without the core load cap (2026-11-28)
  paper_en_setup_table_compact_title_no_threads.tex
                                   the same without "CPUs per physical core" (2026-12-05)
  paper_en_setup_table_compact_title_candidate_cpus.tex, paper_en_summary_table_title_cpu_settings.tex,
  makespan_candidate_cpus_by_bucket_low.pdf/.png, critical_path_top_bucket_all_flat_no_limit.pdf/.png
                                   "CPU budget" renamed to candidate CPUs / CPU settings, "No CPU limit" to
                                   "No limit" (2026-12-05, Kanemitsu's comment on the fair-sharing paper)
  paper_en_setup_table_compact_title_available_cpus.tex, makespan_available_cpus_by_bucket_low.pdf/.png
                                   the same two with "available CPUs", the baselines' word (2026-12-05)
  paper_en_setup_table_compact_title_images.tex
                                   the same setup table with the row "Image types" named "Images" (2026-12-05)
  paper_en_setup_table_compact_title_ncc.tex
                                   the same with NCCR written out in the scenario rows (2026-12-06)
  51-52-53-44_timing.csv, paper_zh_timing_table.tex  scheduling time of 51p-54p across the budgets
  51-52-53-44_timing_mean.csv, paper_zh_timing_table_mean.tex  the same as means (used by the paper)
  paper_en_*.tex                   English versions of the paper tables (setup, summary, win/tie/loss,
                                   highest bucket, mean scheduling time), added 2026-11-22
  paper_en_setup_table_compact_title.tex, paper_en_summary_table_title.tex
                                   the same two tables with the caption as a title only (adviser's comment on the
                                   AINA draft, 2026-11-24); their explanations moved into the paper text
  51-52-53-44_depcomp_cp_ratio.csv  Dep-Comp vs NHEFT per budget and bucket: ratio of the mean data transfer and of
                                   the mean image wait on the critical path (added 2026-11-22)
  51-52-53-44_sdts_ties.csv        workflows with equal NHEFT and SDTS makespans per budget and bucket, with the
                                   share that end on the same execution chain (added 2026-11-22)
  paper_setup_numbers.tex          setup macros of the AINA paper (\\vSet...): platform and workflow settings
                                   from the frozen run configurations, seed-catalog filter, workflow counts
  analysis_manifest.json           input analyses with file hashes, seed catalog, output file list

Usage, from experiments/:
    .venv/bin/python 50/analyze_results.py --id 0001
"""

import argparse
import hashlib
import importlib.util
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
EXPERIMENT = HERE.name   # "50": prefix of the summary files, as <set>_... in the set analyses


def load_module(name, path):
    """Load a script by file path (experiment folders are numbered, so they are not importable packages)."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# Shared helpers (labels, colors, plot styles, DHEFT switch) of the set analyzer used by 21-24.
analysis12 = load_module("experiment12_analyze_results", HERE / "set_analysis.py")   # 5x: shared set analyzer in 50/
common = analysis12.common   # experiments/common (5x)
runner12 = analysis12.runner12

import matplotlib.patches
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullLocator
import numpy as np
import pandas as pd

# (set, CPU budget, macro word), from the tightest budget to none.
SETS = (("51", 10, "Ten"), ("52", 20, "Twenty"), ("53", 30, "Thirty"), ("54", 0, "NoCap"))
# 5x series (2026-12-10): False while 51-54 are not yet run and analyzed. The script then writes only what needs no
# runs, the scenario design (Table 4 of the evaluation report) from the scenario files and the seed catalog, and --id
# is not needed. Set it to True once the four sets are analyzed: the full analysis then runs as in 31-32-33-34.
RUNS_EXIST = False
# 5x series (2026-12-11): no composition rule any more (8 x 8 buckets of NCCR and (image size)/(data size), edges in
# 52/common_runner.py). The full analysis below still uses these two names and must be adapted before
# RUNS_EXIST = True (main() stops until then).
BALANCED_GAP_PERCENT = None
DOMINANT_GAP_PERCENT = None
BASE_WORDS = {"dheft": "DHEFT", "dep_comp": "DepComp", "sdts": "SDTS", "bppts": "BPPTS", "pbtla": "PBTLA"}
ALG_WORDS = {"nheft": "NHEFT", **BASE_WORDS}
BUCKET_WORDS = ("One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight")
COMPOSITION_WORDS = {"y": "Img", "x": "Bal", "z": "Data"}   # image-dominant, balanced, data-dominant
TOP_BUCKET = 8                                               # highest NCCR bucket, (5.62, 10.00]
# Budget lines in gain_by_bucket: one blue, light (10 CPUs) to dark (no limit), since the budgets are ordered.
BUDGET_COLORS = ("#9ECAE1", "#4292C6", "#2171B5", "#08306B")
BUDGET_MARKERS = ("o", "s", "^", "D")
SHORT = analysis12.SHORT_LABELS
COLORS = analysis12.COLORS
STYLES = analysis12.STYLES
RATIO = f"makespan_ratio_vs_{analysis12.METHOD}_mean"
FONT = analysis12.PRINT_FONT
SMALL = analysis12.PRINT_SMALL_FONT


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def budget_label(limit):
    return f"{limit} CPUs" if limit else "No CPU limit"


def newest_analysis(experiment, run_id, limit, algorithms):
    """Newest complete (non-preview) analysis of this set with this run id that covers the algorithms."""
    for folder in sorted((EXPERIMENTS / experiment).glob(f"analysis_valid_*_id_{run_id}"), reverse=True):
        path = folder / "analysis_manifest.json"
        if not path.is_file() or not (folder / f"{experiment}_statistical_summary.csv").is_file():
            continue
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if (manifest.get("preview") is False and manifest.get("run_id") == run_id
                and set(algorithms) <= set(manifest.get("algorithms", {}))):
            if manifest.get("available_vcpu_limit") != limit:
                raise SystemExit(f"Stopped: {folder} is for {manifest.get('available_vcpu_limit')} CPUs, "
                                 f"expected {limit}")
            return folder, manifest
    raise SystemExit(f"Stopped: {experiment} has no complete analysis with id {run_id} covering "
                     f"{', '.join(SHORT[alg] for alg in algorithms)} "
                     f"(run .venv/bin/python {experiment}/analyze_results.py --id {run_id} first)")


def load_set(experiment, folder):
    statistics = pd.read_csv(folder / f"{experiment}_statistical_summary.csv")
    statistics["alg"] = statistics["comparison"].str.extract(r"^nheft_vs_(.+)_makespan$")[0]
    buckets = pd.read_csv(folder / f"{experiment}_bucket_summary.csv")
    rows = pd.read_csv(folder / f"{experiment}_rows.csv")
    rows["bucket"] = rows["scenario"].str[1:3].astype(int)
    return statistics, buckets, rows


def summarize(data, baselines):
    rows = []
    for experiment, limit, word in SETS:
        statistics, buckets = data[experiment][:2]
        for alg in baselines:
            part = statistics[statistics["alg"].eq(alg)]
            better = part["p_holm"].lt(.05) & part["gain_pct_mean"].gt(0)
            worse = part["p_holm"].lt(.05) & part["gain_pct_mean"].lt(0)
            rows.append({
                "set": experiment, "budget": budget_label(limit), "budget_word": word, "baseline": SHORT[alg],
                "alg": alg, "scenarios": len(part), "seeds": int(part["n"].sum()),
                "gain_pct_mean": float(part["gain_pct_mean"].mean()),
                "win_rate_pct": float(100.0 * part["win_count"].sum() / part["n"].sum()),
                "wins": int(part["win_count"].sum()), "ties": int(part["tie_count"].sum()),
                "losses": int(part["loss_count"].sum()),
                "sig_better": int(better.sum()), "sig_worse": int(worse.sum()),
                "ratio_mean": float(part["ratio_mean"].mean()),
                "ratio_max_bucket": float(buckets[f"{alg}_{RATIO}"].max()),
            })
    return pd.DataFrame(rows)


def write_table(summary, baselines, output, seed_count):
    summary.drop(columns=["alg", "budget_word"]).to_csv(output / f"{EXPERIMENT}_summary_table.csv", index=False)
    display = summary.drop(columns=["alg", "budget_word"]).round(3)
    common.write_markdown(display, output / f"{EXPERIMENT}_summary_table.md",
                         f"NHEFT against each baseline under four CPU budgets ({seed_count} seeds per scenario)",
                         note="Gain: mean of the 24 scenario means of (baseline - NHEFT) / baseline. Win rate: "
                         "share of all seeds in which NHEFT is faster. sig_better / sig_worse: scenarios in which "
                         "NHEFT is significantly faster / slower (paired Wilcoxon, Holm-corrected across the 24 "
                         "scenarios, p < 0.05). Ratio: mean of baseline / NHEFT over all seeds; ratio_max_bucket: "
                         "the largest NCCR-bucket mean.")
    budgets = [budget_label(limit) for _, limit, _ in SETS]
    lines = [
        "% Auto-generated by experiments/50/analyze_results.py",
        r"\begin{table}[t]", r"\centering",
        rf"\caption{{NHEFT against each baseline under four CPU budgets ({seed_count} seeds in each of the 24 "
        r"scenarios). Gain: mean per-seed makespan reduction (\%). Win: share of seeds in which NHEFT is faster (\%). "
        r"Sig.: scenarios in which NHEFT is significantly faster (paired Wilcoxon test, Holm-corrected, $p<0.05$).}",
        r"\label{tab:nheft_budget_summary}",
        r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular}{@{}l|" + "|".join(["ccc"] * len(budgets)) + "@{}}", r"\hline",
        " & " + " & ".join(rf"\multicolumn{{3}}{{c{'|' if i < len(budgets) - 1 else ''}}}{{{b}}}"
                           for i, b in enumerate(budgets)) + r" \\",
        "Baseline & " + " & ".join(["Gain & Win & Sig."] * len(budgets)) + r" \\",
        r"\hline",
    ]
    for alg in baselines:
        cells = [SHORT[alg]]
        for experiment, _, _ in SETS:
            row = summary[summary["set"].eq(experiment) & summary["alg"].eq(alg)].iloc[0]
            cells += [f"{row['gain_pct_mean']:.1f}", f"{row['win_rate_pct']:.1f}", f"{row['sig_better']}"]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "summary_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_numbers(summary, output, seed_count, extra=None):
    macros = {"vSeedsPerScenario": str(seed_count), "vScenarioCount": str(len(analysis12.SPECS)),   # 5x: 64
              "vBaselineCount": str(summary["alg"].nunique())}
    macros.update(extra or {})
    for _, row in summary.iterrows():
        key = f"{BASE_WORDS[row['alg']]}{row['budget_word']}"
        macros[f"vGain{key}"] = f"{row['gain_pct_mean']:.1f}"
        macros[f"vWin{key}"] = f"{row['win_rate_pct']:.1f}"
        macros[f"vSig{key}"] = str(row["sig_better"])
        macros[f"vRatio{key}"] = f"{row['ratio_mean']:.2f}"
        macros[f"vRatioMax{key}"] = f"{row['ratio_max_bucket']:.2f}"
    macros["vWinMin"] = f"{summary['win_rate_pct'].min():.1f}"
    macros["vWinMax"] = f"{summary['win_rate_pct'].max():.1f}"
    macros["vGainMin"] = f"{summary['gain_pct_mean'].min():.1f}"
    macros["vGainMax"] = f"{summary['gain_pct_mean'].max():.1f}"
    macros["vSigCellsAll"] = str(int(summary["sig_better"].eq(summary["scenarios"]).sum()))
    macros["vCells"] = str(len(summary))
    lines = ["% Auto-generated by experiments/50/analyze_results.py",
             "% Budget words: Ten = 10 CPUs (51), Twenty = 20 (52), Thirty = 30 (53), NoCap = no limit (54)"]
    lines += [rf"\newcommand{{\{key}}}{{{value}}}" for key, value in sorted(macros.items())]
    (output / "numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def plot_makespan_by_budget(data, algorithms, output):
    """Mean makespan per NCCR bucket, one panel per budget; NHEFT is the red line."""
    fig, axes = plt.subplots(2, 2, figsize=(analysis12.PRINT_WIDTH_IN, 4.0), sharex=True, sharey=True)
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    values = []
    for ax, (experiment, limit, _) in zip(axes.flat, SETS):
        buckets = data[experiment][1].set_index("bucket_index").reindex(x)
        for alg in analysis12.plot_order(algorithms):
            series = buckets[f"{alg}_makespan_mean"]
            values.extend(series.dropna().tolist())
            analysis12.plot_makespan_line(ax, x, series, alg)
        ax.set_title(budget_label(limit), fontsize=FONT)
        ax.set_xticks(x)
        ax.grid(axis="y", linestyle=":", alpha=.45)
    for ax in axes.flat:
        analysis12.makespan_axis(ax, min(values), max(values))
        ax.tick_params(labelsize=SMALL, labelbottom=True, labelleft=True)   # 2026-11-21: no hidden tick labels
    for ax in axes[1]:
        ax.set_xlabel("NCCR bucket", fontsize=FONT)
    for ax in axes[:, 0]:
        ax.set_ylabel("Mean makespan (s)", fontsize=FONT)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99),
               ncol=len(algorithms) if len(algorithms) <= 5 else 3, fontsize=SMALL, frameon=False,
               handlelength=2.0, columnspacing=1.0)
    common.save_figure(fig, output, "makespan_by_budget")


def plot_makespan_vs_budget(data, algorithms, output):
    """Mean makespan over all 24 scenarios (equal weights) against the CPU budget."""
    fig, ax = plt.subplots(figsize=(analysis12.PRINT_WIDTH_IN / 2, 2.6))
    x = np.arange(len(SETS))
    values = []
    for alg in analysis12.plot_order(algorithms):
        means = [float(data[experiment][1][f"{alg}_makespan_mean"].mean()) for experiment, _, _ in SETS]
        values.extend(means)
        analysis12.plot_makespan_line(ax, x, means, alg)
    analysis12.makespan_axis(ax, min(values), max(values))
    ax.set_xticks(x, ["10", "20", "30", "No limit"])
    ax.tick_params(labelsize=SMALL)
    ax.set_xlabel("CPU budget", fontsize=FONT)
    ax.set_ylabel("Mean makespan (s)", fontsize=FONT)
    ax.grid(axis="y", linestyle=":", alpha=.45)
    ax.legend(fontsize=SMALL, ncol=2, frameon=False, loc="upper center", bbox_to_anchor=(.5, -.25),
              handlelength=2.0, columnspacing=1.0)
    common.save_figure(fig, output, "makespan_vs_budget")


def budget_changes(data, algorithms):
    """Signed relative change (%) of the mean makespan from 10 CPUs to no CPU limit, per bucket and overall."""
    ten = data[SETS[0][0]][1].set_index("bucket_index")
    nocap = data[SETS[-1][0]][1].set_index("bucket_index")
    rows = []
    for alg in algorithms:
        column = f"{alg}_makespan_mean"
        for bucket in ten.index:
            rows.append({"alg": alg, "algorithm": SHORT[alg], "bucket": str(int(bucket)),
                         "makespan_10": ten.at[bucket, column], "makespan_no_limit": nocap.at[bucket, column],
                         "change_pct": 100.0 * (nocap.at[bucket, column] / ten.at[bucket, column] - 1.0)})
        # Every bucket holds 3 scenarios x the same number of seeds, so the mean of the bucket means is the
        # mean over all workflows.
        rows.append({"alg": alg, "algorithm": SHORT[alg], "bucket": "all",
                     "makespan_10": ten[column].mean(), "makespan_no_limit": nocap[column].mean(),
                     "change_pct": 100.0 * (nocap[column].mean() / ten[column].mean() - 1.0)})
    return pd.DataFrame(rows)


def plot_budget_response(data, algorithms, output, stem="budget_response", row_scale=False):
    """Each algorithm's mean makespan relative to its own 10-CPU value, against the CPU budget; one panel per bucket.

    budget_response: one y axis shared by all eight panels. budget_response_rows (row_scale=True, added
    2026-11-21): each row of panels has its own y range, so the lines of buckets 1-4 are not squeezed by the
    large values of bucket 8; the y label states that below 1 means faster than with 10 CPUs.
    """
    fig, axes = plt.subplots(2, 4, figsize=(analysis12.PRINT_WIDTH_IN, 3.1), sharex=True,
                             sharey="row" if row_scale else True)
    x = np.arange(len(SETS))
    tables = [data[experiment][1].set_index("bucket_index") for experiment, _, _ in SETS]
    for bucket, ax in enumerate(axes.flat, start=1):
        for alg in analysis12.plot_order(algorithms):
            column = f"{alg}_makespan_mean"
            base = tables[0].at[bucket, column]
            analysis12.plot_makespan_line(ax, x, [table.at[bucket, column] / base for table in tables], alg)
        ax.axhline(1.0, color="#777777", linewidth=0.6, linestyle=":", zorder=1)
        ax.set_title(f"Bucket {bucket}", fontsize=SMALL, pad=2)
        ax.set_xticks(x, ["10", "20", "30", "∞"])
        ax.tick_params(labelsize=SMALL)
        ax.grid(axis="y", linestyle=":", alpha=.45)
    for ax in axes[1]:
        ax.set_xlabel("CPU budget", fontsize=SMALL)
    for ax in axes[:, 0]:
        ax.set_ylabel("Relative to 10 CPUs\n(<1: faster)" if row_scale else "Relative makespan", fontsize=SMALL)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=len(algorithms),
               fontsize=SMALL, frameon=False, handlelength=2.0, columnspacing=1.0)
    common.save_figure(fig, output, stem)


def plot_makespan_budget_by_bucket(data, algorithms, output, stem="makespan_budget_by_bucket", height=3.3,
                                   shared_ylabel=False, xlabel="CPU budget"):
    """Absolute mean makespan (s) against the CPU budget, one panel per NCCR bucket (added 2026-11-21).

    Same numbers as makespan_by_budget, sliced the other way: a line that falls means the algorithm finishes
    earlier with more CPUs. No reference budget and no ratio, so the figure reads without the text. Each panel
    has its own log y range (bucket 8 spans 175-2,367 s, bucket 1 only 40-125 s).
    stem/height (2026-11-22): makespan_budget_by_bucket_flat is the same figure, lower, for the 12-page version.
    """
    fig, axes = plt.subplots(2, 4, figsize=(analysis12.PRINT_WIDTH_IN, height), sharex=True)
    x = np.arange(len(SETS))
    tables = [data[experiment][1].set_index("bucket_index") for experiment, _, _ in SETS]
    candidates = (20, 30, 50, 70, 100, 150, 200, 300, 500, 700, 1000, 1500, 2000, 3000)
    for bucket, ax in enumerate(axes.flat, start=1):
        values = []
        for alg in analysis12.plot_order(algorithms):
            series = [table.at[bucket, f"{alg}_makespan_mean"] for table in tables]
            values.extend(series)
            analysis12.plot_makespan_line(ax, x, series, alg)
        low, high = min(values) * 0.9, max(values) * 1.12
        ax.set_yscale("log")
        ax.set_ylim(low, high)
        ticks = [t for t in candidates if low <= t <= high]
        if len(ticks) > 4:
            ticks = ticks[::2]
        ax.yaxis.set_major_locator(FixedLocator(ticks))
        ax.yaxis.set_minor_locator(NullLocator())
        ax.set_yticklabels([f"{t:,}" for t in ticks])
        ax.set_title(f"Bucket {bucket}", fontsize=SMALL, pad=2)
        ax.set_xticks(x, ["10", "20", "30", "∞"])
        ax.tick_params(labelsize=SMALL, labelbottom=True)   # 2026-11-21: x tick labels on the top row too
        ax.grid(axis="y", linestyle=":", alpha=.45)
    for ax in axes[1]:
        ax.set_xlabel(xlabel, fontsize=SMALL)   # xlabel (2026-12-05): "Candidate CPUs" for the fair-sharing paper
    if shared_ylabel:   # 2026-11-22: one y label for both rows (per-row labels collide in the low version)
        fig.supylabel("Mean makespan (s)", fontsize=SMALL, x=0.045)
    else:
        for ax in axes[:, 0]:
            ax.set_ylabel("Mean makespan (s)", fontsize=SMALL)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=len(algorithms),
               fontsize=SMALL, frameon=False, handlelength=2.0, columnspacing=1.0)
    common.save_figure(fig, output, stem)


def plot_gain_by_bucket(data, baselines, output):
    """Mean gain of NHEFT per NCCR bucket (mean of the three composition scenarios); one line per budget."""
    fig, axes = plt.subplots(1, len(baselines), figsize=(analysis12.PRINT_WIDTH_IN, 2.0), sharex=True, sharey=True)
    axes = np.atleast_1d(axes)
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    highest = 0.0
    for ax, alg in zip(axes, baselines):
        for (experiment, limit, _), color, marker in zip(SETS, BUDGET_COLORS, BUDGET_MARKERS):
            statistics = data[experiment][0]
            gains = (statistics[statistics["alg"].eq(alg)].groupby("bucket_index")["gain_pct_mean"].mean()
                     .reindex(x))
            highest = max(highest, float(gains.max()))
            ax.plot(x, gains, marker=marker, linestyle="-", color=color, linewidth=1.1, markersize=2.8,
                    label=budget_label(limit))
        ax.set_title(SHORT[alg], fontsize=SMALL, pad=2)
        ax.set_xticks(x, [str(b) for b in x])   # 2026-11-21: all buckets
        ax.tick_params(labelsize=SMALL)
        ax.set_xlabel("NCCR bucket", fontsize=SMALL)
        ax.grid(axis="y", linestyle=":", alpha=.45)
    axes[0].set_ylim(0, highest * 1.05)   # shared y axis: set once, after all lines are drawn
    axes[0].set_ylabel("Mean gain (%)", fontsize=SMALL)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=len(SETS), fontsize=SMALL,
               frameon=False, handlelength=2.0, columnspacing=1.0)
    common.save_figure(fig, output, "gain_by_bucket")


def top_bucket_rows(data, algorithms):
    """Bucket TOP_BUCKET, every algorithm and budget: CPUs used, downloads, peer share, makespan."""
    rows = []
    for experiment, limit, word in SETS:
        part = data[experiment][2]
        part = part[part["bucket"].eq(TOP_BUCKET)]
        for alg in algorithms:
            downloads = part[f"{alg}_image_dl_total"]
            rows.append({"set": experiment, "budget": budget_label(limit), "budget_word": word, "alg": alg,
                         "algorithm": SHORT[alg], "workflows": len(part),
                         "cpus_mean": part[f"{alg}_vcpus"].mean(),
                         "downloads_mean": downloads.mean(),
                         "peer_share_pct": 100.0 * part[f"{alg}_image_from_host"].sum() / downloads.sum(),
                         "makespan_mean": part[f"{alg}_makespan"].mean()})
    return pd.DataFrame(rows)


def write_top_bucket_table(top, algorithms, output):
    plain = top.drop(columns=["alg", "budget_word"])
    plain.to_csv(output / f"{EXPERIMENT}_top_bucket_table.csv", index=False)
    common.write_markdown(plain.round(2), output / f"{EXPERIMENT}_top_bucket_table.md",
                         f"NCCR bucket {TOP_BUCKET}: CPUs used, image downloads and makespan",
                         note="Means over the workflows of the bucket (three compositions x all seeds). CPUs: "
                         "distinct CPUs that run at least one task. Downloads: image transfers per workflow. Peer "
                         "share: share of all downloads served by another host instead of the repository.")
    _, low, high = common.BUCKET_SPECS[TOP_BUCKET - 1]
    shown = (SETS[0], SETS[-1])
    workflows = int(top["workflows"].iloc[0])
    lines = [
        "% Auto-generated by experiments/50/analyze_results.py",
        r"\begin{table}[t]", r"\centering",
        rf"\caption{{Highest NCCR bucket (NCCR in $({low:.2f}, {high:.0f}]$), {workflows:,} workflows per budget: "
        r"mean number of CPUs that run at least one task (CPUs), mean number of image downloads per workflow "
        r"(Downl.), share of the downloads served by a peer host (Peer, \%) and mean makespan (s).}",
        r"\label{tab:top_bucket}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular}{@{}l|cccc|cccc@{}}", r"\hline",
        " & " + " & ".join(rf"\multicolumn{{4}}{{c{'|' if i == 0 else ''}}}{{{budget_label(limit)}}}"
                           for i, (_, limit, _) in enumerate(shown)) + r" \\",
        "Algorithm & " + " & ".join(["CPUs & Downl. & Peer & Makespan"] * len(shown)) + r" \\", r"\hline",
    ]
    for alg in analysis12.plot_order(algorithms):
        cells = [SHORT[alg]]
        for experiment, _, _ in shown:
            row = top[top["set"].eq(experiment) & top["alg"].eq(alg)].iloc[0]
            cells += [f"{row['cpus_mean']:.1f}", f"{row['downloads_mean']:.1f}", f"{row['peer_share_pct']:.0f}",
                      f"{row['makespan_mean']:.1f}"]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "top_bucket_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def latex_sci(value):
    mantissa, exponent = f"{value:.1e}".split("e")
    return rf"{mantissa}\times10^{{{int(exponent)}}}"


def write_chinese_tables(summary, top, data, baselines, algorithms, output, seed_count):
    """Chinese reading-edition tables, using the same summaries."""
    header = "% Generated by experiments/50/analyze_results.py; Chinese edition"
    lines = [header, r"\begin{table}[t]", r"\centering",
             rf"\caption{{四种 CPU 预算下 NHEFT 相对各基线的结果。每个场景使用 {seed_count} 个配对输入。"
             r"降幅为逐输入 makespan 缩短率的平均值（\%），胜率为 NHEFT 更快的比例（\%），"
             r"显著为 Holm 校正后显著更快的场景数。百分比四舍五入，不表示每个输入均获胜。}",
             r"\label{tab:zh_summary}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
             r"\begin{tabular}{@{}l|ccc|ccc|ccc|ccc@{}}", r"\hline",
             r" & \multicolumn{3}{c|}{10 CPU} & \multicolumn{3}{c|}{20 CPU} & "
             r"\multicolumn{3}{c|}{30 CPU} & \multicolumn{3}{c}{无额外上限} \\",
             r"基线 & 降幅 & 胜率 & 显著 & 降幅 & 胜率 & 显著 & 降幅 & 胜率 & 显著 & 降幅 & 胜率 & 显著 \\",
             r"\hline"]
    for alg in baselines:
        cells = [SHORT[alg]]
        for experiment, _, _ in SETS:
            row = summary[summary["set"].eq(experiment) & summary["alg"].eq(alg)].iloc[0]
            cells += [f"{row['gain_pct_mean']:.1f}", f"{row['win_rate_pct']:.1f}", str(row["sig_better"])]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "summary_table_zh.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    lines = [header, r"\begin{table}[t]", r"\centering",
             r"\caption{最高 NCCR 区间的放置与下载结果，汇总三种通信组成。CPU 数为执行过至少一个任务的不同执行单元数；"
             r"下载为每个工作流的镜像传输次数；对等为从其他主机取镜像的传输占比（\%）；完成时间单位为秒。}",
             r"\label{tab:zh_top}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
             r"\begin{tabular}{@{}l|rrrr|rrrr@{}}", r"\hline",
             r" & \multicolumn{4}{c|}{10 CPU} & \multicolumn{4}{c}{无额外上限} \\",
             r"算法 & CPU & 下载 & 对等 & 完成时间 & CPU & 下载 & 对等 & 完成时间 \\", r"\hline"]
    for alg in analysis12.plot_order(algorithms):
        cells = [SHORT[alg]]
        for experiment in (SETS[0][0], SETS[-1][0]):
            row = top[top["set"].eq(experiment) & top["alg"].eq(alg)].iloc[0]
            cells += [f"{row['cpus_mean']:.1f}", f"{row['downloads_mean']:.1f}",
                      f"{row['peer_share_pct']:.0f}", f"{row['makespan_mean']:.1f}"]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "top_bucket_table_zh.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    statistics = data["52"][0]
    part = statistics[statistics["alg"].eq("sdts")]
    lines = [header, r"\begin{table}[t]", r"\centering",
             rf"\caption{{20 CPU 下 NHEFT 相对适配版 SDTS 的逐输入 makespan 降幅。每场景 {seed_count} 个输入；"
             r"均值与样本标准差（SD）的单位为\%；CI 为均值的 95\% bootstrap 置信区间。"
             r"星号表示该预算下 24 场景的配对 Wilcoxon 检验经 Holm 校正后显著。}",
             r"\label{tab:zh_sdts_uncertainty}", r"\scriptsize", r"\setlength{\tabcolsep}{2pt}",
             r"\begin{tabular}{@{}l|cc|cc|cc@{}}", r"\hline",
             r" & \multicolumn{2}{c|}{镜像主导} & \multicolumn{2}{c|}{均衡} & \multicolumn{2}{c}{数据主导} \\",
             r"NCCR 区间 & 均值 $\pm$ SD & 95\% CI & 均值 $\pm$ SD & 95\% CI & 均值 $\pm$ SD & 95\% CI \\",
             r"\hline"]
    for bucket, (label, _, _) in enumerate(common.BUCKET_SPECS, start=1):
        cells = [label]
        for composition in ("y", "x", "z"):
            row = part[part["bucket_index"].eq(bucket) & part["composition"].eq(composition)].iloc[0]
            star = r"$^{*}$" if row["p_holm"] < .05 else ""
            cells += [f"{row['gain_pct_mean']:.2f}" + r"$\pm$" + f"{row['gain_pct_sd']:.2f}" + star,
                      f"[{row['gain_pct_ci95_low']:.2f}, {row['gain_pct_ci95_high']:.2f}]"]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "sdts_20cpu_statistics_zh.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_paper_zh(summary, top, macros, baselines, algorithms, output, seed_count):
    """Chinese translation of the AINA paper inputs (added 2026-11-20 for the Chinese draft).

    paper_zh_summary_table.tex and paper_zh_top_bucket_table.tex: the same values and labels as
    summary_table.tex and top_bucket_table.tex, with the captions and headers translated.
    paper_zh_numbers.tex: Chinese values of the paper macros whose value is a word
    (\\vGainScenMinCompZh, \\vGainScenMinBudgetZh); all numeric macros stay in numbers.tex.
    """
    def label_zh(limit):
        return f"{limit} CPU" if limit else "无 CPU 上限"

    header = "% Generated by experiments/50/analyze_results.py; Chinese translation of {}"
    budgets = [label_zh(limit) for _, limit, _ in SETS]
    scenarios = int(summary["scenarios"].iloc[0])
    lines = [
        header.format("summary_table.tex"), r"\begin{table}[t]", r"\centering",
        rf"\caption{{四种 CPU 预算下 NHEFT 与各基线的比较（{scenarios} 个场景，每个场景 {seed_count} 个种子）。"
        r"收益：逐种子完成时间缩短率的平均值（\%）。胜率：NHEFT 更快的种子所占比例（\%）。"
        r"显著：NHEFT 显著更快的场景数（配对 Wilcoxon 检验，Holm 校正，$p<0.05$）。}",
        r"\label{tab:nheft_budget_summary}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular}{@{}l|" + "|".join(["ccc"] * len(budgets)) + "@{}}", r"\hline",
        " & " + " & ".join(rf"\multicolumn{{3}}{{c{'|' if i < len(budgets) - 1 else ''}}}{{{b}}}"
                           for i, b in enumerate(budgets)) + r" \\",
        "基线 & " + " & ".join(["收益 & 胜率 & 显著"] * len(budgets)) + r" \\", r"\hline",
    ]
    for alg in baselines:
        cells = [SHORT[alg]]
        for experiment, _, _ in SETS:
            row = summary[summary["set"].eq(experiment) & summary["alg"].eq(alg)].iloc[0]
            cells += [f"{row['gain_pct_mean']:.1f}", f"{row['win_rate_pct']:.1f}", f"{row['sig_better']}"]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_zh_summary_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    _, low, high = common.BUCKET_SPECS[TOP_BUCKET - 1]
    shown = (SETS[0], SETS[-1])
    workflows = int(top["workflows"].iloc[0])
    lines = [
        header.format("top_bucket_table.tex"), r"\begin{table}[t]", r"\centering",
        rf"\caption{{最高 NCCR 区间（NCCR 属于 $({low:.2f}, {high:.0f}]$），每种预算 {workflows:,} 个工作流："
        r"运行过至少一个任务的 CPU 的平均数量（CPU）、每个工作流的平均镜像下载次数（下载）、"
        r"从已持有该镜像的其他主机（对等主机）取得的下载所占比例（对等，\%）和平均完成时间（s）。}",
        r"\label{tab:top_bucket}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular}{@{}l|cccc|cccc@{}}", r"\hline",
        " & " + " & ".join(rf"\multicolumn{{4}}{{c{'|' if i == 0 else ''}}}{{{label_zh(limit)}}}"
                           for i, (_, limit, _) in enumerate(shown)) + r" \\",
        "算法 & " + " & ".join(["CPU & 下载 & 对等 & 完成时间"] * len(shown)) + r" \\", r"\hline",
    ]
    for alg in analysis12.plot_order(algorithms):
        cells = [SHORT[alg]]
        for experiment, _, _ in shown:
            row = top[top["set"].eq(experiment) & top["alg"].eq(alg)].iloc[0]
            cells += [f"{row['cpus_mean']:.1f}", f"{row['downloads_mean']:.1f}", f"{row['peer_share_pct']:.0f}",
                      f"{row['makespan_mean']:.1f}"]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_zh_top_bucket_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # paper_zh_top_bucket_table_all.tex (added 2026-11-21): the same values for all four budgets, one block of
    # rows per budget; same label as the two-budget table (the paper inputs one of them).
    lines = [header.format("top_bucket_table.tex, all four budgets"), r"\begin{table}[t]", r"\centering",
             rf"\caption{{最高 NCCR 区间（NCCR 属于 $({low:.2f}, {high:.0f}]$），每种预算 {workflows:,} 个工作流："
             r"使用的 CPU 个数为运行过至少一个任务的 CPU 的平均个数；下载次数为每个工作流的平均镜像下载次数；"
             r"取自其他主机为从已持有该镜像的其他主机取得的下载所占比例；完成时间为平均完成时间。}",
             r"\label{tab:top_bucket}", r"\scriptsize", r"\setlength{\tabcolsep}{4pt}",
             r"\begin{tabular}{@{}lrrrr@{}}", r"\hline",
             # 2026-11-21: self-explaining headers ("对等" was jargon)
             r"算法 & 使用的 CPU 个数 & 下载次数 & 取自其他主机（\%） & 完成时间（s） \\"]
    for experiment, limit, _ in SETS:
        lines += [r"\hline", rf"\multicolumn{{5}}{{@{{}}l}}{{\textbf{{{label_zh(limit)}}}}} \\"]
        for alg in analysis12.plot_order(algorithms):
            row = top[top["set"].eq(experiment) & top["alg"].eq(alg)].iloc[0]
            lines.append(" & ".join([SHORT[alg], f"{row['cpus_mean']:.1f}", f"{row['downloads_mean']:.1f}",
                                     f"{row['peer_share_pct']:.0f}", f"{row['makespan_mean']:.1f}"]) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_zh_top_bucket_table_all.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Win/tie/loss table (added 2026-11-21): shares of the workflows in which NHEFT is faster / equal / slower.
    lines = [header.format("the win/tie/loss counts of 51-52-53-44_summary_table.csv"),
             r"\begin{table}[t]", r"\centering",
             rf"\caption{{NHEFT 与各基线在每个工作流上的比较结果。每格依次为 NHEFT 比该基线更快、两者相同、NHEFT 比该基线更慢的工作流数"
             rf"（每种预算共 {scenarios * seed_count:,} 个工作流）。}}",
             r"\label{tab:win_tie_loss}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
             r"\begin{tabular}{@{}l|" + "|".join(["c"] * len(budgets)) + "@{}}", r"\hline",
             "基线 & " + " & ".join(budgets) + r" \\",
             # 2026-11-21: sub-header so each cell reads without the caption
             "（NHEFT 比基线） & " + " & ".join(["更快 / 相同 / 更慢"] * len(budgets)) + r" \\", r"\hline"]
    for alg in baselines:
        cells = [SHORT[alg]]
        for experiment, _, _ in SETS:
            row = summary[summary["set"].eq(experiment) & summary["alg"].eq(alg)].iloc[0]
            cells.append(" / ".join(f"{int(row[key]):,}" for key in ("wins", "ties", "losses")))
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_zh_win_tie_loss_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    compositions = {"image-dominant": "镜像主导", "balanced": "均衡", "data-dominant": "数据主导"}
    budget_words = {budget_label(limit): label_zh(limit) for _, limit, _ in SETS}
    words = {"vGainScenMinCompZh": compositions[macros["vGainScenMinComp"]],
             "vGainScenMinBudgetZh": budget_words[macros["vGainScenMinBudget"]]}
    lines = [header.format("the word-valued macros of numbers.tex")]
    lines += [rf"\newcommand{{\{key}}}{{{value}}}" for key, value in sorted(words.items())]
    (output / "paper_zh_numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")



def write_paper_en(summary, top, baselines, algorithms, output, seed_count):
    """English tables of the AINA paper (added 2026-11-22), the same values and layout as the paper_zh_* tables.

    paper_en_summary_table.tex, paper_en_win_tie_loss_table.tex, paper_en_top_bucket_table_all.tex. Word-valued
    macros already exist in English in numbers.tex (vGainScenMinComp, vGainScenMinBudget, ...).
    """
    def label_en(limit):
        return f"{limit} CPUs" if limit else "No limit"

    header = "% Generated by experiments/50/analyze_results.py; English table of the AINA paper ({})"
    budgets = [label_en(limit) for _, limit, _ in SETS]
    scenarios = int(summary["scenarios"].iloc[0])
    lines = [
        header.format("summary"), r"\begin{table}[t]", r"\centering",
        rf"\caption{{NHEFT against each baseline under four CPU budgets ({scenarios} scenarios, {seed_count} workflows "
        r"each). Gain: mean reduction of the makespan on the same workflow (\%). Win: share of workflows in which NHEFT "
        r"is faster (\%). Sig.: scenarios in which NHEFT is significantly faster (paired Wilcoxon test, "
        r"Holm-corrected, $p<0.05$).}",
        r"\label{tab:nheft_budget_summary}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular}{@{}l|" + "|".join(["ccc"] * len(budgets)) + "@{}}", r"\hline",
        " & " + " & ".join(rf"\multicolumn{{3}}{{c{'|' if i < len(budgets) - 1 else ''}}}{{{b}}}"
                           for i, b in enumerate(budgets)) + r" \\",
        "Baseline & " + " & ".join(["Gain & Win & Sig."] * len(budgets)) + r" \\", r"\hline",
    ]
    for alg in baselines:
        cells = [SHORT[alg]]
        for experiment, _, _ in SETS:
            row = summary[summary["set"].eq(experiment) & summary["alg"].eq(alg)].iloc[0]
            cells += [f"{row['gain_pct_mean']:.1f}", f"{row['win_rate_pct']:.1f}", f"{row['sig_better']}"]
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_en_summary_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # paper_en_summary_table_title.tex (added 2026-11-24, adviser's comment on the AINA draft: a caption is the title
    # of the table, its explanation belongs in the main text): the same table with the caption "NHEFT against each
    # baseline under four CPU budgets." only; the paper text now explains the Gain, Win and Sig. columns.
    title = [r"\caption{NHEFT against each baseline under four CPU budgets.}" if line.startswith(r"\caption{") else line
             for line in lines]
    (output / "paper_en_summary_table_title.tex").write_text("\n".join(title) + "\n", encoding="utf-8")

    # paper_en_summary_table_title_cpu_settings.tex (added 2026-12-05, fair-sharing paper): the same table with the
    # caption "NHEFT against each baseline in four CPU settings."; the paper calls the four numbers of candidate CPUs
    # (10, 20, 30, no limit) CPU settings instead of CPU budgets.
    settings = [r"\caption{NHEFT against each baseline in four CPU settings.}" if line.startswith(r"\caption{")
                else line for line in lines]
    (output / "paper_en_summary_table_title_cpu_settings.tex").write_text("\n".join(settings) + "\n",
                                                                         encoding="utf-8")

    lines = [header.format("win/tie/loss"), r"\begin{table}[t]", r"\centering",
             rf"\caption{{NHEFT against each baseline on every workflow. Win / tie / loss: numbers of workflows in which "
             rf"NHEFT is faster than, equal to and slower than the baseline ({scenarios * seed_count:,} workflows per "
             rf"budget).}}",
             r"\label{tab:win_tie_loss}", r"\scriptsize", r"\setlength{\tabcolsep}{3pt}",
             r"\begin{tabular}{@{}l|" + "|".join(["c"] * len(budgets)) + "@{}}", r"\hline",
             "Baseline & " + " & ".join(budgets) + r" \\",
             # 2026-11-22: "Win / Tie / Loss" (was "Faster / Equal / Slower", 86 pt wider than the text)
             r"(for NHEFT) & " + " & ".join(["Win / Tie / Loss"] * len(budgets)) + r" \\", r"\hline"]
    for alg in baselines:
        cells = [SHORT[alg]]
        for experiment, _, _ in SETS:
            row = summary[summary["set"].eq(experiment) & summary["alg"].eq(alg)].iloc[0]
            cells.append(" / ".join(f"{int(row[key]):,}" for key in ("wins", "ties", "losses")))
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_en_win_tie_loss_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    _, low, high = common.BUCKET_SPECS[TOP_BUCKET - 1]
    workflows = int(top["workflows"].iloc[0])
    lines = [header.format("highest bucket, all four budgets"), r"\begin{table}[t]", r"\centering",
             rf"\caption{{Highest NCCR bucket (NCCR in $({low:.2f}, {high:.0f}]$), {workflows:,} workflows per budget. "
             r"CPUs used: mean number of CPUs that ran at least one task. Downloads: mean number of image downloads per "
             r"workflow. From other hosts: share of the downloads taken from another host that holds the image. "
             r"Makespan: mean makespan.}",
             r"\label{tab:top_bucket}", r"\scriptsize", r"\setlength{\tabcolsep}{4pt}",
             r"\begin{tabular}{@{}lrrrr@{}}", r"\hline",
             r"Algorithm & CPUs used & Downloads & From other hosts (\%) & Makespan (s) \\"]
    for experiment, limit, _ in SETS:
        lines += [r"\hline", rf"\multicolumn{{5}}{{@{{}}l}}{{\textbf{{{label_en(limit)}}}}} \\"]
        for alg in analysis12.plot_order(algorithms):
            row = top[top["set"].eq(experiment) & top["alg"].eq(alg)].iloc[0]
            lines.append(" & ".join([SHORT[alg], f"{row['cpus_mean']:.1f}", f"{row['downloads_mean']:.1f}",
                                     f"{row['peer_share_pct']:.0f}", f"{row['makespan_mean']:.1f}"]) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_en_top_bucket_table_all.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_paper_setup(analyses, data, output, seed_count):
    """Setup macros of the AINA paper (Sect. 5.1), added 2026-11-20: paper_setup_numbers.tex.

    Read from the frozen run configurations (effective_properties_snapshot.properties and
    run_manifest.json of every run used), the seed catalog and the analyzed rows; nothing is typed in.
    Platform and workflow settings must be identical in all runs (else the script stops); image and
    data sizes are set per scenario and given as the envelope over all scenarios.
    paper_zh_setup_table.tex (added 2026-11-21): the same values as a table for the Chinese draft.
    """
    fixed = {   # macro name: property (same value in every run)
        "vSetDCs": "datacenter_num", "vSetHostsMin": "host_num_foreachdc_min",
        "vSetHostsMax": "host_num_foreachdc_max", "vSetVMsMin": "vm_num_foreachdc_min",
        "vSetVMsMax": "vm_num_foreachdc_max", "vSetVMCPUsMin": "vm_vcpu_num_min",
        "vSetVMCPUsMax": "vm_vcpu_num_max", "vSetMipsMin": "host_mips_min", "vSetMipsMax": "host_mips_max",
        "vSetHostBwMin": "host_bw_min", "vSetHostBwMax": "host_bw_max",
        "vSetDCBwMin": "datacenter_externalbw_min", "vSetDCBwMax": "datacenter_externalbw_max",
        "vSetRepoBw": "repository_bw", "vSetSubDAGs": "multiple_sfc_num",
        "vSetTasksMin": "multiple_sfc_vnf_num_min", "vSetTasksMax": "multiple_sfc_vnf_num_max",
        "vSetOutDegMin": "sfc_vnf_outdegree_min", "vSetOutDegMax": "sfc_vnf_outdegree_max",
        "vSetWorkMin": "vnf_weight_min", "vSetWorkMax": "vnf_weight_max",
        # Sect. 3 (added 2026-11-20): hardware threads (CPUs) per core, core utilization cap, task utilization
        "vSetThreads": "host_thread_num_foreeachcore", "vSetCoreCap": "core_max_usage",
        "vSetUsageMin": "vnf_usage_min", "vSetUsageMax": "vnf_usage_max",
    }
    envelope = {"vSetImageMin": ("vnf_image_size_min", min), "vSetImageMax": ("vnf_image_size_max", max),
                "vSetDataMin": ("vnf_datasize_min", min), "vSetDataMax": ("vnf_datasize_max", max)}
    # CPU speed = socket speed x core rate; the paper states the socket range, so the rate must be 1.
    checked = ("core_mips_rate_min", "core_mips_rate_max", "vnf_type_min", "vnf_type_max")
    values, pbtla = {}, set()
    for experiment, (_, manifest) in analyses.items():
        for scenario, source in sorted(manifest["inputs"].items()):
            run = EXPERIMENTS.parent / source["run"]
            prop = runner12.read_props(run / "effective_properties_snapshot.properties")
            for key in list(fixed.values()) + [key for key, _ in envelope.values()] + list(checked):
                values.setdefault(key, set()).add(float(prop[key]))
            recorded = json.loads((run / "run_manifest.json").read_text(encoding="utf-8"))
            pbtla.add(float(recorded["pbtla_settings"]["pbtla_batch_core_ratio"]))
    for key in list(fixed.values()) + list(checked):
        if len(values[key]) != 1:
            raise SystemExit(f"Stopped: {key} differs between runs: {sorted(values[key])}")
    if values["core_mips_rate_min"] != {1.0} or values["core_mips_rate_max"] != {1.0}:
        raise SystemExit("Stopped: core_mips_rate is not 1; CPU speed is not the socket speed range")
    if len(pbtla) != 1:
        raise SystemExit(f"Stopped: PBTLA batch core ratios differ between runs: {sorted(pbtla)}")
    macros = {name: f"{next(iter(values[key])):g}" for name, key in fixed.items()}
    macros.update({name: f"{pick(values[key]):g}" for name, (key, pick) in envelope.items()})
    macros["vSetImages"] = f"{max(values['vnf_type_max']) - min(values['vnf_type_min']) + 1:g}"
    macros["vSetPbtlaRatio"] = f"{next(iter(pbtla)):g}"

    catalogs = {manifest["seed_catalog"] for _, manifest in analyses.values()}
    catalog = json.loads(Path(catalogs.pop()).read_text(encoding="utf-8"))
    rule = catalog["filter"]
    edges = rule["nccr_edges"]
    if (len(edges) - 1 != len(common.BUCKET_SPECS)
            or rule["balanced_max_relative_gap_percent"] != BALANCED_GAP_PERCENT
            or rule["dominant_min_relative_gap_percent"] != DOMINANT_GAP_PERCENT):   # 4x: 30, not 08's 20
        raise SystemExit("Stopped: the seed catalog filter differs from the analysis buckets/compositions")
    macros["vSetCandidateSeeds"] = f"{catalog['candidate_count_per_scenario']:,}"
    macros["vSetBuckets"] = str(len(edges) - 1)
    macros["vSetNccrLow"] = f"{edges[0]:g}"
    macros["vSetNccrHigh"] = f"{edges[-1]:g}"
    macros["vSetBalancedGap"] = f"{rule['balanced_max_relative_gap_percent']:g}"
    macros["vSetDominantGap"] = f"{rule['dominant_min_relative_gap_percent']:g}"

    cohorts = [set(zip(data[experiment][2]["scenario"], data[experiment][2]["seed"].astype(int)))
               for experiment, _, _ in SETS]
    if any(cohort != cohorts[0] for cohort in cohorts[1:]):
        raise SystemExit("Stopped: the budgets do not use the same scenario/seed pairs")
    macros["vSetWorkflows"] = f"{len(cohorts[0]):,}"
    macros["vSetRuns"] = f"{sum(len(cohort) for cohort in cohorts):,}"
    macros["vSetBudgets"] = "/".join(str(limit) for _, limit, _ in SETS if limit)
    lines = ["% Generated by experiments/50/analyze_results.py; setup of the AINA paper (Sect. 5.1)"]
    lines += [rf"\newcommand{{\{key}}}{{{value}}}" for key, value in sorted(macros.items())]
    (output / "paper_setup_numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    m = macros
    span = lambda low, high, unit="": f"{m[low]}--{m[high]}{unit}"
    rows = [
        ("平台", None),
        ("数据中心数", m["vSetDCs"]),
        ("每个数据中心的主机数", span("vSetHostsMin", "vSetHostsMax")),
        ("每台主机的 VM 数", span("vSetVMsMin", "vSetVMsMax")),
        ("每台 VM 的 CPU 数", span("vSetVMCPUsMin", "vSetVMCPUsMax")),
        ("每个物理核的 CPU 数", m["vSetThreads"]),
        (r"同一核上各 CPU 平均负载的上限", m["vSetCoreCap"] + r"\%"),   # 2026-11-22: idle CPUs count as 0 (was 任务的平均利用率上限)
        ("CPU 速度", span("vSetMipsMin", "vSetMipsMax", " MIPS")),
        ("主机网卡（每个方向）", span("vSetHostBwMin", "vSetHostBwMax", " MB/s")),
        ("数据中心外部链路（每个方向）", span("vSetDCBwMin", "vSetDCBwMax", " MB/s")),
        ("镜像仓库出口", m["vSetRepoBw"] + " MB/s"),
        ("工作流", None),
        ("子 DAG 数", m["vSetSubDAGs"]),
        ("每个子 DAG 的任务数", span("vSetTasksMin", "vSetTasksMax")),
        ("任务出度", span("vSetOutDegMin", "vSetOutDegMax")),
        ("镜像种数", m["vSetImages"]),
        ("任务计算量", span("vSetWorkMin", "vSetWorkMax", " MI")),
        ("任务利用率", span("vSetUsageMin", "vSetUsageMax", r"\%")),
        ("镜像大小（全部场景）", span("vSetImageMin", "vSetImageMax", " MB")),
        ("每条依赖边的数据量（全部场景）", span("vSetDataMin", "vSetDataMax", " MB")),
        ("场景与预算", None),
        # 2026-11-21: named like the composition row instead of the raw bucket edges (defined in Sect. 5.1)
        ("总通信计算比（NCCR）", "计算主导、通信主导"),
        ("通信组成",   # 2026-11-21: category names only; the thresholds read like proportions (defined in Sect. 5.1)
         "镜像主导、均衡、数据主导"),
        ("每个场景的工作流数", f"{seed_count}"),   # 2026-11-21: candidate-seed count dropped from the table
        ("CPU 预算", " / ".join([str(limit) for _, limit, _ in SETS if limit] + ["不设上限"])),
    ]
    lines = ["% Generated by experiments/50/analyze_results.py; setup table of the Chinese draft (Sect. 5.1)",
             r"\begin{table}[t]", r"\centering",
             r"\caption{实验设置。镜像大小和依赖边的数据量按场景设置，表中给出全部场景的最小值和最大值。}",
             r"\label{tab:setup}", r"\small", r"\begin{tabular}{@{}ll@{}}", r"\hline"]
    for label, value in rows:
        if value is None:
            lines += ([r"\hline"] if label != rows[0][0] else []) + [rf"\multicolumn{{2}}{{@{{}}l}}{{\textbf{{{label}}}}} \\"]
        else:
            lines.append(rf"{label} & {value} \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_zh_setup_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # paper_en_setup_table.tex (added 2026-11-22): the same rows in English.
    rows_en = [
        ("Platform", None),
        ("Data centers", m["vSetDCs"]),
        ("Hosts per data center", span("vSetHostsMin", "vSetHostsMax")),
        ("VMs per host", span("vSetVMsMin", "vSetVMsMax")),
        ("CPUs per VM", span("vSetVMCPUsMin", "vSetVMCPUsMax")),
        ("CPUs per physical core", m["vSetThreads"]),
        ("Cap on the mean load of the CPUs of a core", m["vSetCoreCap"] + r"\%"),   # 2026-11-22: idle CPUs count as 0
        ("CPU speed", span("vSetMipsMin", "vSetMipsMax", " MIPS")),
        ("Host NIC (each direction)", span("vSetHostBwMin", "vSetHostBwMax", " MB/s")),
        ("Data-center external link (each direction)", span("vSetDCBwMin", "vSetDCBwMax", " MB/s")),
        ("Registry uplink", m["vSetRepoBw"] + " MB/s"),   # 2026-11-22: "registry" as in LDLS/PBTLA (was "Repository")
        ("Workflow", None),
        ("Sub-DAGs", m["vSetSubDAGs"]),
        ("Tasks per sub-DAG", span("vSetTasksMin", "vSetTasksMax")),
        ("Task out-degree", span("vSetOutDegMin", "vSetOutDegMax")),
        ("Image types", m["vSetImages"]),
        ("Task workload", span("vSetWorkMin", "vSetWorkMax", " MI")),
        ("Task utilization", span("vSetUsageMin", "vSetUsageMax", r"\%")),
        ("Image size (all scenarios)", span("vSetImageMin", "vSetImageMax", " MB")),
        ("Data per dependency edge (all scenarios)", span("vSetDataMin", "vSetDataMax", " MB")),
        ("Scenarios and budgets", None),
        # 2026-11-22: the two long values are stacked so the table fits the text width at \small
        ("Communication-to-computation ratio (NCCR)",
         r"\begin{tabular}[t]{@{}l@{}}computation-dominant,\\communication-dominant\end{tabular}"),
        ("Communication composition",
         r"\begin{tabular}[t]{@{}l@{}}image-dominant, balanced,\\data-dominant\end{tabular}"),
        ("Workflows per scenario", f"{seed_count}"),
        ("CPU budget", " / ".join([str(limit) for _, limit, _ in SETS if limit] + ["no limit"])),
    ]
    lines = ["% Generated by experiments/50/analyze_results.py; setup table of the English draft (Sect. 5.1)",
             r"\begin{table}[t]", r"\centering",
             r"\caption{Experimental settings. Image sizes and data per edge are set per scenario; the table gives the "
             r"minimum and maximum over all scenarios.}",
             r"\label{tab:setup}", r"\small", r"\begin{tabular}{@{}ll@{}}", r"\hline"]
    for label, value in rows_en:
        if value is None:
            lines += ([r"\hline"] if label != rows_en[0][0] else []) + [rf"\multicolumn{{2}}{{@{{}}l}}{{\textbf{{{label}}}}} \\"]
        else:
            lines.append(rf"{label} & {value} \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_en_setup_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # paper_en_setup_table_compact.tex (added 2026-11-22, 12-page AINA version): the same settings with platform and
    # workflow side by side and the scenarios and budgets in two full-width rows, about half the height of
    # paper_en_setup_table.tex. Link capacities are per direction (stated once in the platform header).
    left = [(label, value) for label, value in rows_en[1:11]]
    left = [("Data-center external link" if label.startswith("Data-center external") else
             "Host NIC" if label.startswith("Host NIC") else
             "Core load cap (mean of its CPUs)" if label.startswith("Cap on the mean load") else label, value)
            for label, value in left]
    right = [(label.replace(" (all scenarios)", ""), value) for label, value in rows_en[12:20]]
    budgets = " / ".join([str(limit) for _, limit, _ in SETS if limit] + ["no limit"])
    lines = ["% Generated by experiments/50/analyze_results.py; compact setup table of the English draft "
             "(Sect. 5.1, 12-page version)",
             r"\begin{table}[t]", r"\centering",
             r"\caption{Experimental settings. Image sizes and data per edge are set per scenario; the table gives the "
             r"minimum and maximum over all scenarios.}",
             r"\label{tab:setup}", r"\scriptsize", r"\begin{tabular}{@{}ll@{\hspace{1.5em}}ll@{}}", r"\hline",
             r"\multicolumn{2}{@{}l}{\textbf{Platform} (link capacities per direction)} & "
             r"\multicolumn{2}{l@{}}{\textbf{Workflow}} \\"]
    for index in range(max(len(left), len(right))):
        l_label, l_value = left[index] if index < len(left) else ("", "")
        r_label, r_value = right[index] if index < len(right) else ("", "")
        lines.append(rf"{l_label} & {l_value} & {r_label} & {r_value} \\")
    lines += [r"\hline",
              r"\multicolumn{4}{@{}l@{}}{\textbf{Scenarios and budgets}} \\",
              rf"\multicolumn{{4}}{{@{{}}l@{{}}}}{{{m['vSetBuckets']} NCCR buckets $\times$ 3 "
              rf"compositions (image-dominant, balanced, data-dominant)}} \\",
              rf"\multicolumn{{4}}{{@{{}}l@{{}}}}{{{seed_count} workflows per scenario; CPU budget: {budgets}}} \\",
              r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_en_setup_table_compact.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # paper_en_setup_table_compact_title.tex (added 2026-11-24, adviser's comment on the AINA draft: a caption is the
    # title of the table, its explanation belongs in the main text): the same table with the caption "Experimental
    # settings." only; the paper text now says that image sizes and data per edge are given as minimum and maximum.
    caption = lines.index(r"\caption{Experimental settings. Image sizes and data per edge are set per scenario; the "
                          r"table gives the minimum and maximum over all scenarios.}")
    title = lines[:caption] + [r"\caption{Experimental settings.}"] + lines[caption + 1:]
    (output / "paper_en_setup_table_compact_title.tex").write_text("\n".join(title) + "\n", encoding="utf-8")

    # paper_en_setup_table_compact_title_no_core_cap.tex (added 2026-11-28, fair-sharing paper): the title-only table
    # without the rows of the core load cap and of the task utilization. The 5x series runs with core_max_usage=100:
    # each of a core's CPUs runs one task at a time with a load of at most vSetUsageMax%, so the cap never binds and
    # the paper leaves it out of the model.
    drop = ("Core load cap (mean of its CPUs)", "Task utilization")
    left_nc = [(label, value) for label, value in left if label not in drop]
    right_nc = [(label, value) for label, value in right if label not in drop]
    head = title.index(r"\multicolumn{2}{@{}l}{\textbf{Platform} (link capacities per direction)} & "
                       r"\multicolumn{2}{l@{}}{\textbf{Workflow}} \\")
    tail = title.index(r"\multicolumn{4}{@{}l@{}}{\textbf{Scenarios and budgets}} \\") - 1   # the \hline before it
    body = []
    for index in range(max(len(left_nc), len(right_nc))):
        l_label, l_value = left_nc[index] if index < len(left_nc) else ("", "")
        r_label, r_value = right_nc[index] if index < len(right_nc) else ("", "")
        body.append(rf"{l_label} & {l_value} & {r_label} & {r_value} \\")
    no_cap = title[:head + 1] + body + title[tail:]
    no_cap[0] = no_cap[0] + "; without the core load cap (2026-11-28)"
    (output / "paper_en_setup_table_compact_title_no_core_cap.tex").write_text("\n".join(no_cap) + "\n",
                                                                              encoding="utf-8")

    # paper_en_setup_table_compact_title_no_threads.tex (added 2026-12-05, adviser's question on the fair-sharing
    # paper): the table above without "CPUs per physical core". The hardware threads served only the core load cap;
    # without the cap two CPUs of a core do not affect each other, so the paper no longer describes them.
    left_nt = [(label, value) for label, value in left_nc if label != "CPUs per physical core"]
    body_nt = []
    for index in range(max(len(left_nt), len(right_nc))):
        l_label, l_value = left_nt[index] if index < len(left_nt) else ("", "")
        r_label, r_value = right_nc[index] if index < len(right_nc) else ("", "")
        body_nt.append(rf"{l_label} & {l_value} & {r_label} & {r_value} \\")
    no_threads = title[:head + 1] + body_nt + title[tail:]
    no_threads[0] = no_threads[0] + "; without the core load cap and the hardware threads (2026-12-05)"
    (output / "paper_en_setup_table_compact_title_no_threads.tex").write_text("\n".join(no_threads) + "\n",
                                                                             encoding="utf-8")

    # paper_en_setup_table_compact_title_candidate_cpus.tex (added 2026-12-05, Kanemitsu's comment on the
    # fair-sharing paper): the table above with "CPU budget" renamed. The budget is the number of candidate CPUs
    # (exactly 10, 20 or 30, or all CPUs); the paper calls the four cases CPU settings.
    old_head = r"\multicolumn{4}{@{}l@{}}{\textbf{Scenarios and budgets}} \\"
    old_row = rf"\multicolumn{{4}}{{@{{}}l@{{}}}}{{{seed_count} workflows per scenario; CPU budget: {budgets}}} \\"
    assert old_head in no_threads and old_row in no_threads
    candidate = [r"\multicolumn{4}{@{}l@{}}{\textbf{Scenarios and CPU settings}} \\" if line == old_head else
                 rf"\multicolumn{{4}}{{@{{}}l@{{}}}}{{{seed_count} workflows per scenario; candidate CPUs: {budgets}}} \\"
                 if line == old_row else line for line in no_threads]
    candidate[0] = candidate[0] + "; \"CPU budget\" renamed (2026-12-05)"
    (output / "paper_en_setup_table_compact_title_candidate_cpus.tex").write_text("\n".join(candidate) + "\n",
                                                                                 encoding="utf-8")

    # paper_en_setup_table_compact_title_available_cpus.tex (added 2026-12-05): the same with "available CPUs", the
    # baselines' word for this set (BPPTS "the number of available processors", PBTLA "the set of available virtual
    # cores"); the paper keeps "candidate" for the CPUs compared when one task is placed.
    available = [line.replace("candidate CPUs: ", "available CPUs: ") for line in candidate]
    available[0] = available[0].replace("\"CPU budget\" renamed", "\"CPU budget\" renamed to available CPUs")
    (output / "paper_en_setup_table_compact_title_available_cpus.tex").write_text("\n".join(available) + "\n",
                                                                                 encoding="utf-8")

    # paper_en_setup_table_compact_title_images.tex (added 2026-12-05): the same with the row "Image types" named
    # "Images". "Type" is the simulator's word (vnf_type); the paper text says "The sub-DAGs share ... images".
    assert sum(" & Image types & " in line for line in available) == 1
    images = [line.replace(" & Image types & ", " & Images & ") for line in available]
    images[0] = images[0] + "; \"Image types\" named \"Images\" (2026-12-05)"
    (output / "paper_en_setup_table_compact_title_images.tex").write_text("\n".join(images) + "\n", encoding="utf-8")

    # paper_en_setup_table_compact_title_ncc.tex (added 2026-12-06): the same table with NCCR written out at its first
    # use. The table floats above the text of Sect. 5.1 that defines NCCR and must be readable on its own, so the
    # scenario row is split into the NCCR buckets and the compositions per bucket.
    old_row = (rf"\multicolumn{{4}}{{@{{}}l@{{}}}}{{{m['vSetBuckets']} NCCR buckets $\times$ 3 "
               rf"compositions (image-dominant, balanced, data-dominant)}} \\")
    assert sum(line == old_row for line in images) == 1
    ncc = []
    for line in images:
        if line == old_row:
            ncc += [rf"\multicolumn{{4}}{{@{{}}l@{{}}}}{{{m['vSetBuckets']} buckets of the new communication-to-computation "
                    rf"ratio (NCCR)}} \\",
                    r"\multicolumn{4}{@{}l@{}}{3 compositions per bucket: image-dominant, balanced, data-dominant} \\"]
        else:
            ncc.append(line)
    ncc[0] = ncc[0] + "; NCCR written out (2026-12-06)"
    (output / "paper_en_setup_table_compact_title_ncc.tex").write_text("\n".join(ncc) + "\n", encoding="utf-8")


def write_paper_example(output):
    """Motivating example of the AINA paper (Sect. 2), added 2026-11-21: a hypothetical illustration.

    Link-capacity model of Sect. 3. Hosts h1, h2, h3 in the repository's data center each need a different
    image (A, B, C) at time 0; the transfers are planned in this order under two rules: fixed rate (the path
    bottleneck rate, started only when that rate is free on every link for the whole transfer; the baselines)
    and residual bandwidth (Eq. 3: at each moment the bottleneck rate capped by what earlier transfers leave;
    NHEFT). The third task then chooses between a CPU on h3 and a CPU on host h0 in another data center that
    already holds image C but is busy until BUSY_UNTIL; image C may also come from h0. The settings below are
    the example's own; nothing is measured. Writes paper_example_numbers.tex (\\vEx...),
    paper_example.pdf/.png and 51-52-53-44_paper_example.json.
    """
    REPO, NIC, IMAGE = 2000.0, 1500.0, 3000.0          # MB/s, MB/s, MB
    REMOTE_DC, LOCAL_DC = 500.0, 1000.0                 # external links of h0's DC and of the repository's DC
    BUSY_UNTIL, EXECUTION = 5.5, 1.0                    # s: CPU on h0 free from; execution time of the task
    capacity = {"repo-out": REPO, "h1-in": NIC, "h2-in": NIC, "h3-in": NIC, "h0-out": NIC,
                "dcR-out": REMOTE_DC, "dc1-in": LOCAL_DC}
    paths = {"A": ("repo-out", "h1-in"), "B": ("repo-out", "h2-in"), "C": ("repo-out", "h3-in")}
    peer = ("h0-out", "dcR-out", "dc1-in", "h3-in")     # image C from h0 to h3

    def free(reserved, link, t):
        return capacity[link] - sum(rate for start, end, rate in reserved[link] if start <= t < end)

    def events(reserved, links, after, before=float("inf")):
        return sorted({x for link in links for start, end, _ in reserved[link] for x in (start, end)
                       if after < x < before})

    def plan_residual(reserved, links, t0):
        bottleneck = min(capacity[link] for link in links)
        t, left, segments = t0, IMAGE, []
        while left > 1e-9:
            rate = min(bottleneck, min(free(reserved, link, t) for link in links))
            later = events(reserved, links, t)
            if rate <= 0:
                if not later:
                    raise RuntimeError("example transfer cannot progress")
                t = later[0]
                continue
            end = t + left / rate if not later else min(later[0], t + left / rate)
            segments.append((t, end, rate))
            left -= rate * (end - t)
            t = end
        return segments

    def plan_fixed(reserved, links, t0):
        bottleneck = min(capacity[link] for link in links)
        duration = IMAGE / bottleneck
        for start in [t0] + events(reserved, links, t0):
            checks = [start] + events(reserved, links, start, start + duration)
            if all(free(reserved, link, x) >= bottleneck - 1e-9 for link in links for x in checks):
                return [(start, start + duration, bottleneck)]
        raise RuntimeError("example transfer never fits")

    results = {}
    for rule, planner in (("fixed", plan_fixed), ("residual", plan_residual)):
        reserved = {link: [] for link in capacity}
        profiles, peer_arrival = {}, None
        for name, links in paths.items():
            if name == "C":   # the third task's sources are compared before its transfer is reserved
                peer_arrival = planner(reserved, peer, 0.0)[-1][1]
            profiles[name] = planner(reserved, links, 0.0)
            for link in links:
                reserved[link].extend(profiles[name])
        arrival_h3 = min(profiles["C"][-1][1], peer_arrival)
        finish_h3, finish_h0 = arrival_h3 + EXECUTION, BUSY_UNTIL + EXECUTION
        results[rule] = {"profiles": profiles, "arrivals": {k: v[-1][1] for k, v in profiles.items()},
                         "peer_arrival": peer_arrival, "finish_h3": finish_h3, "finish_h0": finish_h0,
                         "choice": "h3" if finish_h3 < finish_h0 else "h0",
                         "finish": min(finish_h3, finish_h0)}
    fixed, res = results["fixed"], results["residual"]
    if fixed["choice"] != "h0" or res["choice"] != "h3":
        raise RuntimeError("example settings no longer show the change of CPU")

    one = lambda x: f"{x:.1f}"
    macros = {"vExRepo": f"{REPO:g}", "vExNic": f"{NIC:g}", "vExImage": f"{IMAGE:g}",
              "vExRemoteDC": f"{REMOTE_DC:g}", "vExAlone": one(IMAGE / NIC), "vExDemand": f"{3 * NIC:g}",
              "vExIdle": f"{REPO - NIC:g}", "vExBusy": one(BUSY_UNTIL), "vExExec": one(EXECUTION),
              "vExPeer": one(res["peer_arrival"]), "vExFixedFinish": one(fixed["finish"]),
              "vExResFinish": one(res["finish"]), "vExSaved": one(fixed["finish"] - res["finish"]),
              "vExFixedOnHThree": one(fixed["finish_h3"])}
    for name in paths:
        macros[f"vExFixed{name}"] = one(fixed["arrivals"][name])
        macros[f"vExRes{name}"] = one(res["arrivals"][name])
    macros["vExResBStart"] = f"{res['profiles']['B'][0][2]:g}"   # rate of B while A runs
    header = "% Generated by experiments/50/analyze_results.py; hypothetical example of Sect. 2 (not measured)"
    (output / "paper_example_numbers.tex").write_text(
        header + "\n" + "\n".join(rf"\newcommand{{\{k}}}{{{v}}}" for k, v in sorted(macros.items())) + "\n",
        encoding="utf-8")
    (output / f"{EXPERIMENT}_paper_example.json").write_text(json.dumps({
        "kind": "hypothetical illustration of Sect. 2, not measured",
        "settings": {"repository_MBps": REPO, "host_nic_MBps": NIC, "image_MB": IMAGE,
                     "remote_dc_link_MBps": REMOTE_DC, "repository_dc_link_MBps": LOCAL_DC,
                     "h0_cpu_free_from_s": BUSY_UNTIL, "execution_s": EXECUTION},
        "results": {rule: {k: v for k, v in r.items()} for rule, r in results.items()},
    }, indent=2) + "\n", encoding="utf-8")

    colors = {"A": "#0072B2", "B": "#E69F00", "C": "#009E73"}
    ink = {"A": "white", "B": "#172A33", "C": "white"}
    # paper_example_low (added 2026-11-22, 12-page version): the same figure, 1.6 in high instead of 1.95 in.
    for stem, height in (("paper_example", 1.95), ("paper_example_low", 1.6)):
        fig, axes = plt.subplots(1, 2, figsize=(analysis12.PRINT_WIDTH_IN, height), sharey=True)
        titles = {"fixed": "Fixed rate (baselines)", "residual": "Residual bandwidth (NHEFT)"}
        for ax, rule in zip(axes, ("fixed", "residual")):
            profiles = results[rule]["profiles"]
            points = sorted({0.0} | {x for segments in profiles.values() for s, e, _ in segments for x in (s, e)})
            widest = {}
            for left, right in zip(points, points[1:]):
                bottom = 0.0
                for name in paths:
                    rate = sum(r for s, e, r in profiles[name] if s <= left < e)
                    if rate > 0:
                        ax.bar(left, rate, width=right - left, bottom=bottom, align="edge", color=colors[name],
                               linewidth=0)
                        if (right - left) * rate > widest.get(name, (0,))[0]:
                            widest[name] = ((right - left) * rate, (left + right) / 2, bottom + rate / 2)
                        bottom += rate
                if bottom < REPO:
                    ax.bar(left, REPO - bottom, width=right - left, bottom=bottom, align="edge", color="white",
                           edgecolor="#A8A8A8", hatch="////", linewidth=0)
            for name, (_, x, y) in widest.items():
                ax.text(x, y, name, ha="center", va="center", fontsize=SMALL, color=ink[name])
            ax.axhline(REPO, color="#555555", linewidth=0.6, linestyle="--")
            finishes = sorted({0.0} | set(results[rule]["arrivals"].values()))
            ax.set_xticks(finishes, [f"{t:.1f}" if t else "0" for t in finishes])
            ax.set_xlim(0, 6.6)
            ax.set_ylim(0, REPO * 1.06)
            ax.set_title(titles[rule], fontsize=SMALL, pad=2)
            ax.set_xlabel("Time (s)", fontsize=SMALL)
            ax.tick_params(labelsize=SMALL)
        axes[0].set_ylabel("Registry uplink\n(MB/s)", fontsize=SMALL)   # 2026-11-22: was "Repository uplink"
        handles = [matplotlib.patches.Patch(color=colors[name], label=f"Image {name}") for name in paths]
        handles.append(matplotlib.patches.Patch(facecolor="white", edgecolor="#A8A8A8", hatch="////", label="Idle"))
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .97), ncol=4, fontsize=SMALL,
                   frameon=False, handlelength=1.6, columnspacing=1.2)
        common.save_figure(fig, output, stem)
    plot_paper_example_decision(results, paths, colors, ink, REPO, BUSY_UNTIL, output)
    plot_paper_example_decision(results, paths, colors, ink, REPO, BUSY_UNTIL, output,   # 2026-11-23
                                "paper_example_decision_low", 2.6, "Input data ready at 0 s on both hosts")


def plot_paper_example_decision(results, paths, colors, ink, repo, busy_until, output,
                                 stem="paper_example_decision", height=3.25, note=None,
                                 rules=("fixed", "residual"), titles=None, marks=None):
    """paper_example_decision.pdf/.png (added 2026-11-21): the motivating example with the CPU decision.

    Top row: repository uplink, as in paper_example. Bottom row, on the same time axis: region 1's terrain
    analysis on its two candidates, h0 (already holds image C, CPU busy until busy_until) and h3 (waits for
    image C), each bar ending at the task's finish time; the earlier finish is the chosen host. The dotted line
    marks the arrival of image C, so the reader sees the transfer plan move the arrival and flip the choice.
    stem/height/note (2026-11-23): paper_example_decision_low is the same figure, lower, with a note in the
    bottom row that the input data are ready at 0 s on both hosts (Fig. 1 of the 12-page version).
    rules/titles/marks (2026-11-28, fair-sharing paper): the two rules shown (left, right), their panel titles, and
    per rule a list of (time, label, color) lines drawn in the top row; the defaults draw the figures above.
    """
    fig, axes = plt.subplots(2, 2, figsize=(analysis12.PRINT_WIDTH_IN, height), sharex=True,
                             gridspec_kw={"height_ratios": [1.25, 1.0]})
    titles = titles or {"fixed": "Fixed rate (baselines)", "residual": "Residual bandwidth (NHEFT)"}
    marks = marks or {}
    xmax = 8.6
    run_color, wait_color = "#4D4D4D", "#D9D9D9"
    for col, rule in enumerate(rules):
        top, bottom_ax = axes[0, col], axes[1, col]
        result = results[rule]
        profiles = result["profiles"]
        points = sorted({0.0} | {x for segments in profiles.values() for s, e, _ in segments for x in (s, e)})
        widest = {}
        for left, right in zip(points, points[1:]):
            bottom = 0.0
            for name in paths:
                rate = sum(r for s, e, r in profiles[name] if s <= left < e)
                if rate > 0:
                    top.bar(left, rate, width=right - left, bottom=bottom, align="edge", color=colors[name],
                            linewidth=0)
                    if (right - left) * rate > widest.get(name, (0,))[0]:
                        widest[name] = ((right - left) * rate, (left + right) / 2, bottom + rate / 2)
                    bottom += rate
            if bottom < repo:
                top.bar(left, repo - bottom, width=right - left, bottom=bottom, align="edge", color="white",
                        edgecolor="#A8A8A8", hatch="////", linewidth=0)
        for name, (_, x, y) in widest.items():
            top.text(x, y, name, ha="center", va="center", fontsize=SMALL, color=ink[name])
        top.axhline(repo, color="#555555", linewidth=0.6, linestyle="--")
        top.set_ylim(0, repo * 1.06)
        top.set_title(titles[rule], fontsize=SMALL, pad=2)
        top.tick_params(labelsize=SMALL, labelbottom=True)   # 2026-11-29: x tick labels on the top row too
        arrival_c = min(result["arrivals"]["C"], result["peer_arrival"])
        for ax in (top, bottom_ax):
            ax.axvline(arrival_c, color=colors["C"], linewidth=0.9, linestyle=":", zorder=4)
        top.text(arrival_c + 0.12, repo * 0.5, f"C arrives\n{arrival_c:.1f} s", ha="left", va="center",
                 fontsize=SMALL - 1, color="#1F4E3D")
        for time, label, color in marks.get(rule, ()):
            top.axvline(time, color=color, linewidth=0.9, linestyle=":", zorder=4)
            # 2026-12-02: no white box behind the label; it covered the top of the C bar and the idle hatching.
            top.text(time + 0.12, repo * 0.86, label, ha="left", va="center", fontsize=SMALL - 1, color=color,
                     zorder=5)

        # Bottom: the two candidates of region 1's terrain analysis.
        rows = {"h0": (1, busy_until, "CPU busy"), "h3": (0, arrival_c, "waits for C")}
        finishes = {"h0": result["finish_h0"], "h3": result["finish_h3"]}
        chosen = result["choice"]
        for host, (y, ready, wait_label) in rows.items():
            wait_kw = ({"color": wait_color} if host == "h0" else {"color": "#CDEBDD"})
            bottom_ax.barh(y, ready, left=0.0, height=0.55, linewidth=0, **wait_kw)
            bottom_ax.barh(y, finishes[host] - ready, left=ready, height=0.55, color=run_color, linewidth=0)
            bottom_ax.text(ready / 2, y, wait_label, ha="center", va="center", fontsize=SMALL - 1,
                           color="#222222")
            label = f"{finishes[host]:.1f} s" + ("  chosen" if host == chosen else "")
            bottom_ax.text(finishes[host] + 0.08, y, label, ha="left", va="center", fontsize=SMALL - 1,
                           fontweight="bold" if host == chosen else "normal", color="#111111")
        bottom_ax.set_yticks([1, 0], ["h0: holds C", "h3: needs C"] if col == 0 else ["", ""])
        bottom_ax.set_ylim(-0.6, 1.95 if note else 1.6)
        if note and col == 0:
            bottom_ax.text(0.1, 1.62, note, ha="left", va="center", fontsize=SMALL - 1, color="#333333")
        bottom_ax.set_xlim(0, xmax)
        bottom_ax.set_xlabel("Time (s)", fontsize=SMALL)
        bottom_ax.tick_params(labelsize=SMALL)
        bottom_ax.set_xticks([0, 2, 4, 6])
    axes[0, 0].set_ylabel("Registry uplink\n(MB/s)", fontsize=SMALL)   # 2026-11-22: was "Repository uplink"
    axes[1, 0].set_ylabel("Terrain analysis,\nregion 1", fontsize=SMALL)
    handles = [matplotlib.patches.Patch(color=colors[name], label=f"Image {name}") for name in paths]
    handles.append(matplotlib.patches.Patch(facecolor="white", edgecolor="#A8A8A8", hatch="////", label="Idle"))
    handles.append(matplotlib.patches.Patch(color=run_color, label="Task runs"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .985), ncol=5, fontsize=SMALL,
               frameon=False, handlelength=1.4, columnspacing=1.0)
    common.save_figure(fig, output, stem)


def write_paper_example_sharing(output):
    """Motivating example of the fair-sharing paper (Sect. 1), added 2026-11-28: a hypothetical illustration.

    The same hosts, links and images as write_paper_example, under the transfer model of the 5x series. Hosts h1, h2,
    h3 in the registry's data center run the building, road and terrain analyses of region 1 (images A, B, C), planned
    in this order; the road and terrain analyses can start at 0 s, the building analysis waits for its input data
    until DATA_A. Two rules:
    - fixed (the baselines): each transfer sends at its path bottleneck rate and starts only when that rate is free on
      every link for the whole transfer (plan_fixed of write_paper_example);
    - sharing (NHEFT): transfers running at the same time share every link by max-min fairness (equal shares, a
      transfer limited elsewhere leaves its share to the others); a new transfer starts at the earliest time at
      which every planned transfer still arrives by the start of its task (its deadline), and a task starts when its
      data and image are both there. The earliest safe start is found by a 1 ms scan from the source's ready time
      and bisection in the first safe step (the Java simulator computes it exactly; the scan suffices here).
    The terrain analysis then chooses between h3 and host h0 in another data center, which holds image C but whose
    CPU is busy until BUSY_UNTIL; image C may also come from h0. Nothing is measured. Writes
    paper_example_sharing_numbers.tex (\\vEx...), paper_example_sharing_decision_low.pdf/.png and
    51-52-53-44_paper_example_sharing.json.
    """
    REPO, NIC, IMAGE = 2000.0, 1500.0, 3000.0          # MB/s, MB/s, MB
    REMOTE_DC, LOCAL_DC = 500.0, 1000.0                 # external links of h0's DC and of the registry's DC
    BUSY_UNTIL, EXECUTION = 5.5, 1.0                    # s: CPU on h0 free from; execution time of the task
    DATA_A = 4.0                                        # s: input data of the building analysis (image A) ready
    capacity = {"repo-out": REPO, "h1-in": NIC, "h2-in": NIC, "h3-in": NIC, "h0-out": NIC,
                "dcR-out": REMOTE_DC, "dc1-in": LOCAL_DC}
    paths = {"A": ("repo-out", "h1-in"), "B": ("repo-out", "h2-in"), "C": ("repo-out", "h3-in")}
    data_ready = {"A": DATA_A, "B": 0.0, "C": 0.0}
    peer = ("h0-out", "dcR-out", "dc1-in", "h3-in")     # image C from h0 to h3

    def max_min(active):
        """Max-min fair rates of the active transfers {name: links} (progressive filling)."""
        rate, spare, open_ = {}, dict(capacity), set(active)
        while open_:
            users = {link: sum(link in active[k] for k in open_) for link in capacity}
            share, bottleneck = min((spare[link] / users[link], link) for link in capacity if users[link])
            for k in sorted(open_):
                if bottleneck in active[k]:
                    rate[k] = share
                    open_.discard(k)
                    for link in active[k]:
                        spare[link] -= share
        return rate

    def simulate(flows):
        """flows {name: (links, start)}: rate segments {name: [(start, end, rate)]} under max-min sharing."""
        left = {k: IMAGE for k in flows}
        segments = {k: [] for k in flows}
        t = min(start for _, start in flows.values())
        while left:
            active = {k: flows[k][0] for k in left if flows[k][1] <= t + 1e-12}
            starts = [flows[k][1] for k in left if flows[k][1] > t + 1e-12]
            if not active:
                t = min(starts)
                continue
            rate = max_min(active)
            end = min([t + left[k] / rate[k] for k in active] + starts)
            for k in active:
                segments[k].append((t, end, rate[k]))
                left[k] -= rate[k] * (end - t)
                if left[k] <= 1e-9:
                    del left[k]
            t = end
        return segments

    def earliest_safe(committed, links, ready):
        """Earliest start >= ready of a new transfer on links at which every committed transfer meets its deadline."""
        def safe(s):
            flows = {k: (v[0], v[1]) for k, v in committed.items()}
            flows["new"] = (links, s)
            ends = simulate(flows)
            return all(ends[k][-1][1] <= committed[k][2] + 1e-9 for k in committed)
        if safe(ready):
            return ready
        step = 1e-3
        s = ready
        while not safe(s + step):
            s += step
            if s > 100.0:
                raise RuntimeError("example transfer never starts")
        lo, hi = s, s + step
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (lo, mid) if safe(mid) else (mid, hi)
        return hi

    # sharing (NHEFT)
    committed, arrivals, starts = {}, {}, {}
    for name in ("A", "B"):
        start = earliest_safe(committed, paths[name], 0.0)
        flows = {k: (v[0], v[1]) for k, v in committed.items()}
        flows[name] = (paths[name], start)
        arrival = simulate(flows)[name][-1][1]
        committed[name] = (paths[name], start, max(data_ready[name], arrival))   # deadline: the task's start
        starts[name] = start
    # the terrain analysis compares its two sources for h3 separately, each with the committed transfers
    c_start = earliest_safe(committed, paths["C"], 0.0)
    peer_start = earliest_safe(committed, peer, 0.0)
    flows = {k: (v[0], v[1]) for k, v in committed.items()}
    peer_c = simulate({**flows, "peer": (peer, peer_start)})["peer"][-1][1]
    flows["C"] = (paths["C"], c_start)
    profiles = simulate(flows)                          # the registry copy of C is the one planned
    registry_c = profiles["C"][-1][1]
    starts["C"] = c_start
    arrival_h3 = min(registry_c, peer_c)
    sharing = {"profiles": profiles, "arrivals": {k: v[-1][1] for k, v in profiles.items()}, "starts": starts,
               "deadlines": {k: v[2] for k, v in committed.items()}, "peer_arrival": peer_c,
               "finish_h3": arrival_h3 + EXECUTION, "finish_h0": BUSY_UNTIL + EXECUTION}
    sharing["choice"] = "h3" if sharing["finish_h3"] < sharing["finish_h0"] else "h0"
    sharing["finish"] = min(sharing["finish_h3"], sharing["finish_h0"])

    # fixed rate (the baselines), as in write_paper_example
    def free(reserved, link, t):
        return capacity[link] - sum(rate for start, end, rate in reserved[link] if start <= t < end)

    def events(reserved, links, after, before=float("inf")):
        return sorted({x for link in links for start, end, _ in reserved[link] for x in (start, end)
                       if after < x < before})

    def plan_fixed(reserved, links, t0):
        bottleneck = min(capacity[link] for link in links)
        duration = IMAGE / bottleneck
        for start in [t0] + events(reserved, links, t0):
            checks = [start] + events(reserved, links, start, start + duration)
            if all(free(reserved, link, x) >= bottleneck - 1e-9 for link in links for x in checks):
                return [(start, start + duration, bottleneck)]
        raise RuntimeError("example transfer never fits")

    reserved = {link: [] for link in capacity}
    fixed_profiles, fixed_peer = {}, None
    for name, links in paths.items():
        if name == "C":
            fixed_peer = plan_fixed(reserved, peer, 0.0)[-1][1]
        fixed_profiles[name] = plan_fixed(reserved, links, 0.0)
        for link in links:
            reserved[link].extend(fixed_profiles[name])
    fixed_h3 = min(fixed_profiles["C"][-1][1], fixed_peer) + EXECUTION
    fixed = {"profiles": fixed_profiles, "arrivals": {k: v[-1][1] for k, v in fixed_profiles.items()},
             "peer_arrival": fixed_peer, "finish_h3": fixed_h3, "finish_h0": BUSY_UNTIL + EXECUTION}
    fixed["choice"] = "h3" if fixed["finish_h3"] < fixed["finish_h0"] else "h0"
    fixed["finish"] = min(fixed["finish_h3"], fixed["finish_h0"])

    if fixed["choice"] != "h0" or sharing["choice"] != "h3":
        raise RuntimeError("example settings no longer show the change of CPU")
    if sharing["arrivals"]["A"] > DATA_A + 1e-9 or peer_c < registry_c - 1e-9 or fixed_peer < fixed_profiles["C"][-1][1] - 1e-9:
        raise RuntimeError("example settings no longer match the text of Sect. 1")
    rate_ab = {r for k in ("A", "B") for s, e, r in profiles[k] if s < 1e-9}
    if len(rate_ab) != 1:
        raise RuntimeError("A and B no longer share the uplink equally from time 0")

    one = lambda x: f"{x:.1f}"
    macros = {"vExRepo": f"{REPO:g}", "vExNic": f"{NIC:g}", "vExImage": f"{IMAGE:g}",
              "vExRemoteDC": f"{REMOTE_DC:g}", "vExIdle": f"{REPO - NIC:g}", "vExBusy": one(BUSY_UNTIL),
              "vExExec": one(EXECUTION), "vExDataA": one(DATA_A), "vExShareRate": f"{rate_ab.pop():g}",
              "vExShareCStart": one(starts["C"]), "vExPeer": one(peer_c),
              "vExFixedFinish": one(fixed["finish"]), "vExShareFinish": one(sharing["finish"]),
              "vExSaved": one(fixed["finish"] - sharing["finish"]), "vExFixedOnHThree": one(fixed["finish_h3"])}
    for name in paths:
        macros[f"vExFixed{name}"] = one(fixed["arrivals"][name])
        macros[f"vExShare{name}"] = one(sharing["arrivals"][name])
    header = ("% Generated by experiments/50/analyze_results.py; hypothetical example of Sect. 1 under "
              "bandwidth sharing (not measured)")
    (output / "paper_example_sharing_numbers.tex").write_text(
        header + "\n" + "\n".join(rf"\newcommand{{\{k}}}{{{v}}}" for k, v in sorted(macros.items())) + "\n",
        encoding="utf-8")
    (output / f"{EXPERIMENT}_paper_example_sharing.json").write_text(json.dumps({
        "kind": "hypothetical illustration of Sect. 1 under bandwidth sharing, not measured",
        "settings": {"registry_MBps": REPO, "host_nic_MBps": NIC, "image_MB": IMAGE,
                     "remote_dc_link_MBps": REMOTE_DC, "registry_dc_link_MBps": LOCAL_DC,
                     "h0_cpu_free_from_s": BUSY_UNTIL, "execution_s": EXECUTION, "data_A_ready_s": DATA_A},
        "results": {"fixed": fixed, "sharing": sharing},
    }, indent=2) + "\n", encoding="utf-8")

    colors = {"A": "#0072B2", "B": "#E69F00", "C": "#009E73"}
    ink = {"A": "white", "B": "#172A33", "C": "white"}
    plot_paper_example_decision({"fixed": fixed, "sharing": sharing}, paths, colors, ink, REPO, BUSY_UNTIL, output,
                                "paper_example_sharing_decision_low", 2.6, "Input data ready at 0 s on both hosts",
                                rules=("fixed", "sharing"),
                                titles={"fixed": "Without bandwidth sharing", "sharing": "With bandwidth sharing"},
                                marks={"sharing": [(DATA_A, f"A's task\nstarts {DATA_A:.1f} s", "#0B4F7A")]})


def write_setup_outputs(analyses, data, output, seed_count):
    """Read frozen run configurations, never live base properties."""
    keys = ("datacenter_num", "host_num_foreachdc_min", "host_num_foreachdc_max",
            "vm_num_foreachdc_min", "vm_num_foreachdc_max", "vm_vcpu_num_min", "vm_vcpu_num_max",
            "host_mips_min", "host_mips_max", "host_bw_min", "host_bw_max",
            "datacenter_externalbw_min", "datacenter_externalbw_max", "repository_bw",
            "multiple_sfc_num", "multiple_sfc_vnf_num_min", "multiple_sfc_vnf_num_max",
            "sfc_vnf_outdegree_min", "sfc_vnf_outdegree_max", "vnf_type_min", "vnf_type_max",
            "vnf_image_size_min", "vnf_image_size_max", "vnf_datasize_min", "vnf_datasize_max",
            "vnf_weight_min", "vnf_weight_max", "core_max_usage")
    properties, records, pbtla_settings = [], [], []
    cohorts = []
    for experiment, (_, manifest) in analyses.items():
        frame = data[experiment][2]
        cohorts.append(set(zip(frame["scenario"], frame["seed"].astype(int))))
        for scenario, source in sorted(manifest["inputs"].items()):
            run = EXPERIMENTS.parent / source["run"]
            path = run / "effective_properties_snapshot.properties"
            prop = runner12.read_props(path)
            missing = set(keys) - set(prop)
            if missing:
                raise ValueError(f"Missing frozen parameters in {path}: {sorted(missing)}")
            properties.append({key: float(prop[key]) for key in keys})
            recorded = json.loads((run / "run_manifest.json").read_text(encoding="utf-8"))
            pbtla_settings.append(recorded["pbtla_settings"])
            records.append({"set": experiment, "scenario": scenario,
                            "source": str(path.relative_to(EXPERIMENTS)), "sha256": sha256(path)})
    if any(cohort != cohorts[0] for cohort in cohorts[1:]):
        raise ValueError("The budgets do not use the same scenario/seed pairs")
    if any(setting != pbtla_settings[0] for setting in pbtla_settings[1:]):
        raise ValueError("Frozen PBTLA settings differ between runs")

    def bounds(low, high=None):
        high = high or low
        return min(p[low] for p in properties), max(p[high] for p in properties)

    def shown(low, high=None):
        a, b = bounds(low, high)
        return f"{a:g}" if a == b else rf"{a:g}--{b:g}"

    macros = {"zBudgetCount": str(len(SETS)), "zUniqueInputs": str(len(cohorts[0])),
              "zBudgetInputPairs": str(sum(len(c) for c in cohorts)),
              "zBootstrapDraws": str(common.BOOTSTRAP_RESAMPLES),
              "zBootstrapConfidence": f"{common.BOOTSTRAP_CONFIDENCE * 100:g}",
              "zBalancedGap": f"{BALANCED_GAP_PERCENT:g}",
              "zDominantGap": f"{DOMINANT_GAP_PERCENT:g}",   # 4x: 30, not 08's 20
              "zBucketCount": str(len(common.BUCKET_SPECS)),
              "zNccrLow": f"{common.BUCKET_SPECS[0][1]:.2f}",
              "zNccrHigh": f"{common.BUCKET_SPECS[-1][2]:.2f}",
              "zPbtlaBatchRatio": pbtla_settings[0]["pbtla_batch_core_ratio"],
              "zPbtlaLambda": pbtla_settings[0]["pbtla_lambda"],
              "zPbtlaAlphaOne": pbtla_settings[0]["pbtla_alpha1"],
              "zPbtlaAlphaTwo": pbtla_settings[0]["pbtla_alpha2"],
              "zPbtlaAlphaThree": pbtla_settings[0]["pbtla_alpha3"]}
    parameter_rows = [
        ("数据中心数", shown("datacenter_num")),
        ("每个数据中心的主机数", shown("host_num_foreachdc_min", "host_num_foreachdc_max")),
        ("每台主机的 VM 数", shown("vm_num_foreachdc_min", "vm_num_foreachdc_max")),
        ("每个 VM 的可调度 CPU 数", shown("vm_vcpu_num_min", "vm_vcpu_num_max")),
        ("CPU 速度配置范围（MIPS）", shown("host_mips_min", "host_mips_max")),
        ("主机网卡每方向带宽（MB/s）", shown("host_bw_min", "host_bw_max")),
        ("数据中心外链每方向带宽（MB/s）", shown("datacenter_externalbw_min", "datacenter_externalbw_max")),
        ("镜像仓库出口带宽（MB/s）", shown("repository_bw")),
        ("共享核心利用率上限（\\%）", shown("core_max_usage")),
        ("每个输入的子 DAG 数", shown("multiple_sfc_num")),
        ("每个子 DAG 的任务数", shown("multiple_sfc_vnf_num_min", "multiple_sfc_vnf_num_max")),
        ("生成器任务出度范围", shown("sfc_vnf_outdegree_min", "sfc_vnf_outdegree_max")),
        ("镜像类型数", str(int(bounds("vnf_type_max")[1] - bounds("vnf_type_min")[0] + 1))),
        ("任务工作量配置范围（仿真工作量单位）", shown("vnf_weight_min", "vnf_weight_max")),
        ("镜像大小配置包络（MB）", shown("vnf_image_size_min", "vnf_image_size_max")),
        ("依赖边数据大小配置包络（MB）", shown("vnf_datasize_min", "vnf_datasize_max")),
        ("CPU 候选预算", "10 / 20 / 30 / 无额外上限"),
        ("每场景的配对输入数", str(seed_count)),
    ]
    header = "% Generated by experiments/50/analyze_results.py; Chinese edition"
    (output / "setup_numbers.tex").write_text(
        header + "\n" + "\n".join(rf"\newcommand{{\{key}}}{{{value}}}" for key, value in sorted(macros.items()))
        + "\n", encoding="utf-8")
    lines = [header, r"\begin{table}[t]", r"\centering",
             r"\caption{冻结运行配置中的平台与输入参数。大小的包络汇总不同通信场景，不是一个单独场景的统一分布。}",
             r"\label{tab:zh_parameters}", r"\small", r"\begin{tabular}{@{}lr@{}}", r"\hline",
             r"参数 & 设置 \\", r"\hline"]
    lines += [f"{label} & {value}" + r" \\" for label, value in parameter_rows]
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "parameters_zh.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    lines = [header, r"\begin{table}[t]", r"\centering",
             r"\caption{NCCR 的近似等比区间。每个区间分别设置镜像主导、均衡和数据主导三种通信组成。}",
             r"\label{tab:zh_buckets}", r"\small", r"\begin{tabular}{@{}cl@{}}", r"\hline",
             r"区间编号 & NCCR 范围 \\", r"\hline"]
    lines += [f"{i} & {label}" + r" \\" for i, (label, _, _) in enumerate(common.BUCKET_SPECS, start=1)]
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "scenario_buckets_zh.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    payload = {"generated_by": "experiments/50/analyze_results.py", "parameters": dict(parameter_rows),
               "macros": macros, "frozen_configuration_inputs": records,
               "pbtla_settings": pbtla_settings[0]}
    (output / f"{EXPERIMENT}_paper_setup.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return records


def write_motivation_example(output):
    """An explicit hypothetical capacity example, not an experimental observation."""
    repository, receiver, image_size = 2000.0, 1500.0, 3000.0
    first = image_size / receiver
    residual = repository - receiver
    second = first + (image_size - residual * first) / receiver
    third = second + (image_size - residual * (second - first)) / receiver
    fixed = [first, 2.0 * first, 3.0 * first]
    dynamic = [first, second, third]
    macros = {"eRepository": f"{repository:.0f}", "eReceiver": f"{receiver:.0f}",
              "eImageSize": f"{image_size:.0f}", "eCount": "3", "eResidual": f"{residual:.0f}"}
    for word, a, b in zip(("First", "Second", "Third"), fixed, dynamic):
        macros[f"eFixed{word}"] = f"{a:.1f}"
        macros[f"eDynamic{word}"] = f"{b:.2f}"
    header = "% Hypothetical illustration generated by analyze_results.py; not experimental data"
    (output / "example_numbers.tex").write_text(
        header + "\n" + "\n".join(rf"\newcommand{{\{k}}}{{{v}}}" for k, v in sorted(macros.items()))
        + "\n", encoding="utf-8")
    (output / f"{EXPERIMENT}_motivation_example.json").write_text(json.dumps({
        "kind": "hypothetical mechanism illustration, not experimental data",
        "repository_MBps": repository, "receiver_MBps": receiver,
        "different_images_MB_each": image_size, "fixed_finish_s": fixed, "dynamic_finish_s": dynamic,
        "assumptions": "Same DC; different images; initially only the repository has each image; "
                       "three requests at time zero; earlier reservations are not changed",
    }, indent=2) + "\n", encoding="utf-8")
    lines = [header, r"\begin{table}[t]", r"\centering",
             r"\caption{同一数据中心内的镜像传输机制示例。参数为说明而设定，并非实验统计。"
             r"三次传输使用不同镜像，仓库出口及接收主机均满足容量约束；表中为镜像完成时间（秒）。}",
             r"\label{tab:zh_example}", r"\small", r"\begin{tabular}{@{}lrrr@{}}", r"\hline",
             r"传输处理 & 镜像 A & 镜像 B & 镜像 C \\", r"\hline",
             "固定满速率串行 & " + " & ".join(f"{x:.2f}" for x in fixed) + r" \\",
             "按剩余带宽分段 & " + " & ".join(f"{x:.2f}" for x in dynamic) + r" \\",
             r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "motivation_example_zh.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def gain_distribution(data, baselines, output):
    """Per-workflow gain of NHEFT (%) over each baseline (added 2026-11-21).

    gain_cdf.pdf/.png: one panel per baseline, one CDF per budget over all workflows of the budget.
    51-52-53-44_gain_distribution.csv: percentiles, minimum and maximum per baseline and budget.
    Returns the macros vGainPTen<Base><Budget> (10th percentile) and vGainMedian<Base><Budget>,
    and vGainWorkflowMin / vGainWorkflowMax over all baselines and budgets.
    """
    levels = (1, 5, 10, 25, 50, 75, 90, 95)
    rows, macros, low, high = [], {}, 0.0, 0.0
    fig, axes = plt.subplots(1, len(baselines), figsize=(analysis12.PRINT_WIDTH_IN, 2.0), sharex=True, sharey=True)
    axes = np.atleast_1d(axes)
    for ax, alg in zip(axes, baselines):
        for (experiment, limit, word), color in zip(SETS, BUDGET_COLORS):
            frame = data[experiment][2]
            base = frame[f"{alg}_makespan"]
            values = np.sort((100.0 * (base - frame[f"{analysis12.METHOD}_makespan"]) / base).to_numpy())
            low, high = min(low, float(values[0])), max(high, float(values[-1]))
            ax.plot(values, np.arange(1, len(values) + 1) / len(values), color=color, linewidth=1.1,
                    label=budget_label(limit))
            pct = np.percentile(values, levels)
            rows.append({"baseline": SHORT[alg], "budget": budget_label(limit), "workflows": len(values),
                         "min": float(values[0]), **{f"p{l}": float(v) for l, v in zip(levels, pct)},
                         "max": float(values[-1])})
            macros[f"vGainPTen{BASE_WORDS[alg]}{word}"] = f"{pct[levels.index(10)]:.1f}"
            macros[f"vGainMedian{BASE_WORDS[alg]}{word}"] = f"{pct[levels.index(50)]:.1f}"
        ax.axvline(0.0, color="#777777", linewidth=0.6, linestyle=":")
        ax.set_title(SHORT[alg], fontsize=SMALL, pad=2)
        ax.tick_params(labelsize=SMALL)
        ax.set_xticks([0, 50, 100])
        ax.grid(linestyle=":", alpha=.45)
    axes[0].set_xlim(np.floor(low / 10.0) * 10.0, 100.0)   # the whole range, nothing cut off
    axes[0].set_ylim(0, 1)
    axes[0].set_ylabel("Share of workflows", fontsize=SMALL)
    fig.supxlabel("Gain per workflow (%)", fontsize=SMALL)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=len(SETS), fontsize=SMALL,
               frameon=False, handlelength=2.0, columnspacing=1.0)
    common.save_figure(fig, output, "gain_cdf")
    pd.DataFrame(rows).round(3).to_csv(output / f"{EXPERIMENT}_gain_distribution.csv", index=False)
    macros["vGainWorkflowMin"] = f"{low:.1f}"
    macros["vGainWorkflowMax"] = f"{high:.1f}"
    return macros


def gain_shares(data, baselines, output):
    """Share of workflows per gain class, as stacked bars (added 2026-11-21; readable without the text).

    gain_share.pdf/.png: one panel per baseline, one bar per budget with all workflows of the budget, split into
    NHEFT slower, equal, faster by <10%, 10-30%, 30-50% and >=50%. 51-52-53-44_gain_share.csv: the shares.
    Returns macros vFasterTen<Base><Budget> and vFasterThirty<Base><Budget> (% of workflows with gain >= 10 / 30%).
    """
    classes = (("Slower", lambda g: g < 0, "#D6604D"), ("Equal", lambda g: g == 0, "#BDBDBD"),
               ("Faster by <10%", lambda g: (g > 0) & (g < 10), "#C6DBEF"),
               ("Faster by 10–30%", lambda g: (g >= 10) & (g < 30), "#6BAED6"),
               ("Faster by 30–50%", lambda g: (g >= 30) & (g < 50), "#2171B5"),
               ("Faster by ≥50%", lambda g: g >= 50, "#08306B"))
    rows, macros = [], {}
    fig, axes = plt.subplots(1, len(baselines), figsize=(analysis12.PRINT_WIDTH_IN, 2.3), sharey=True)
    axes = np.atleast_1d(axes)
    x = np.arange(len(SETS))
    for ax, alg in zip(axes, baselines):
        bottom = np.zeros(len(SETS))
        shares = {}
        for experiment, limit, word in SETS:
            frame = data[experiment][2]
            base = frame[f"{alg}_makespan"]
            gain = (100.0 * (base - frame[f"{analysis12.METHOD}_makespan"]) / base).to_numpy()
            shares[experiment] = [100.0 * float(test(gain).mean()) for _, test, _ in classes]
            rows.append({"baseline": SHORT[alg], "budget": budget_label(limit),
                         **{label: value for (label, _, _), value in zip(classes, shares[experiment])}})
            macros[f"vFasterTen{BASE_WORDS[alg]}{word}"] = f"{100.0 * float((gain >= 10).mean()):.1f}"
            macros[f"vFasterThirty{BASE_WORDS[alg]}{word}"] = f"{100.0 * float((gain >= 30).mean()):.1f}"
        for index, (label, _, color) in enumerate(classes):
            heights = np.array([shares[experiment][index] for experiment, _, _ in SETS])
            ax.bar(x, heights, bottom=bottom, width=0.7, color=color, linewidth=0, label=label)
            bottom += heights
        ax.set_title(SHORT[alg], fontsize=SMALL, pad=2)
        ax.set_xticks(x, ["10", "20", "30", "∞"])
        ax.tick_params(labelsize=SMALL)
        ax.set_ylim(0, 100)
    axes[0].set_ylabel("Share of workflows (%)", fontsize=SMALL)
    fig.supxlabel("CPU budget (∞: no limit)", fontsize=SMALL)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=3, fontsize=SMALL,
               frameon=False, handlelength=1.4, columnspacing=1.0, title="NHEFT compared with the baseline",
               title_fontsize=SMALL)
    common.save_figure(fig, output, "gain_share")
    pd.DataFrame(rows).round(3).to_csv(output / f"{EXPERIMENT}_gain_share.csv", index=False)
    return macros


MAIN_BASELINE = "sdts"   # the closest method, the main comparison in the paper (Sect. 5.1)


def baseline_range_numbers(summary, data, baselines):
    """Gain ranges per baseline and the bucket with the smallest gain (added 2026-11-21, merged into numbers.tex).

    vGainRangeMin<Base> / vGainRangeMax<Base>: smallest / largest mean gain over the four budgets.
    vGainOthersMin / vGainOthersMax: the same over all baselines except MAIN_BASELINE.
    vGainBucketArgMin<Base><Budget>: NCCR bucket with the smallest bucket mean gain (mean of its three scenarios),
    the bucket of vGainBucketMin<Base><Budget>.
    """
    macros = {}
    for alg in baselines:
        part = summary[summary["alg"].eq(alg)]["gain_pct_mean"]
        macros[f"vGainRangeMin{BASE_WORDS[alg]}"] = f"{part.min():.1f}"
        macros[f"vGainRangeMax{BASE_WORDS[alg]}"] = f"{part.max():.1f}"
    others = summary[~summary["alg"].eq(MAIN_BASELINE)]["gain_pct_mean"]
    macros["vGainOthersMin"] = f"{others.min():.1f}"
    macros["vGainOthersMax"] = f"{others.max():.1f}"
    for experiment, _, word in SETS:
        statistics = data[experiment][0]
        for alg in baselines:
            per_bucket = statistics[statistics["alg"].eq(alg)].groupby("bucket_index")["gain_pct_mean"].mean()
            macros[f"vGainBucketArgMin{BASE_WORDS[alg]}{word}"] = str(int(per_bucket.idxmin()))
    return macros


def outcome_numbers(summary):
    """Win/tie/loss shares (%) per baseline and budget (added 2026-11-21, merged into numbers.tex).

    vTie<Base><Budget>, vLoss<Base><Budget>; vLossMax: the largest loss share, vLossMaxBaseline its baseline.
    """
    macros = {}
    for _, row in summary.iterrows():
        key = f"{BASE_WORDS[row['alg']]}{row['budget_word']}"
        macros[f"vTie{key}"] = f"{100.0 * row['ties'] / row['seeds']:.1f}"
        macros[f"vLoss{key}"] = f"{100.0 * row['losses'] / row['seeds']:.1f}"
    worst = summary.loc[(summary["losses"] / summary["seeds"]).idxmax()]
    macros["vLossMax"] = f"{100.0 * worst['losses'] / worst['seeds']:.1f}"
    macros["vLossMaxBaseline"] = SHORT[worst["alg"]]
    return macros


CP_PARTS = ("cp_exec", "cp_data", "cp_image", "cp_cpu")
CP_WORDS = {"cp_exec": "Exec", "cp_data": "Data", "cp_image": "Image", "cp_cpu": "Cpu"}


def critical_path_outputs(paths, algorithms, output):
    """Critical-path decomposition across budgets (added 2026-11-21), from each set's <set>_critical_path.csv.

    51-52-53-44_critical_path.csv: per budget, NCCR bucket (and 'all') and algorithm, the mean execution, data
    transfer, image wait and CPU wait on the critical path (s) and the mean makespan.
    critical_path_top_bucket.pdf/.png: bucket TOP_BUCKET, 10 CPUs and no CPU limit, stacked bars per algorithm.
    Returns macros vCp<Part><Alg><Budget> (bucket TOP_BUCKET, s), vCpImageShare<Alg><Budget> (image wait as %
    of the mean makespan in bucket TOP_BUCKET) and vCpImageShareAll<Alg><Budget> (all 24 scenarios).
    """
    rows, macros = [], {}
    for experiment, limit, word in SETS:
        frame = paths[experiment].copy()
        frame["bucket"] = frame["scenario"].str[1:3].astype(int)
        for scope, part in [("all", frame)] + [(str(b), frame[frame["bucket"].eq(b)])
                                               for b in range(1, len(common.BUCKET_SPECS) + 1)]:
            means = part.groupby("alg")[["makespan", *CP_PARTS]].mean()
            for alg in algorithms:
                row = means.loc[alg]
                rows.append({"set": experiment, "budget": budget_label(limit), "bucket": scope,
                             "algorithm": SHORT[alg], **{key: float(row[key]) for key in ("makespan", *CP_PARTS)}})
                share = 100.0 * row["cp_image"] / row["makespan"]
                if scope == str(TOP_BUCKET):
                    for key in CP_PARTS:
                        macros[f"vCp{CP_WORDS[key]}{ALG_WORDS[alg]}{word}"] = f"{row[key]:.1f}"
                    macros[f"vCpImageShare{ALG_WORDS[alg]}{word}"] = f"{share:.0f}"
                elif scope == "all":
                    macros[f"vCpImageShareAll{ALG_WORDS[alg]}{word}"] = f"{share:.0f}"
    table = pd.DataFrame(rows)
    table.round(3).to_csv(output / f"{EXPERIMENT}_critical_path.csv", index=False)

    # Waiting on the critical path = image wait + CPU wait (added 2026-11-21).
    # vCpWait<Alg><Budget>: bucket TOP_BUCKET (s); vCpWaitOthersMin/Max<Budget>: range over the baselines;
    # vCpWaitLowestNHEFT: budgets (of the four) in which NHEFT has the smallest sum in bucket TOP_BUCKET;
    # vCpWaitLowestNHEFTCells / vCpWaitCells: the same over all budget-bucket cells.
    table["wait"] = table["cp_image"] + table["cp_cpu"]
    lowest_top, lowest_cells, cells = 0, 0, 0
    shorter_sdts = 0   # cells in which NHEFT's image wait plus CPU wait is shorter than that of SDTS (2026-12-06)
    exceptions, exec_longer, slower, exception_buckets = set(), 0, 0, []
    for experiment, _, word in SETS:
        for scope, part in table[table["set"].eq(experiment) & ~table["bucket"].eq("all")].groupby("bucket"):
            indexed = part.set_index("algorithm")
            waits = indexed["wait"]
            best = waits.idxmin() == SHORT[analysis12.METHOD]
            cells += 1
            lowest_cells += int(best)
            shorter_sdts += int(waits[SHORT[analysis12.METHOD]] < waits["SDTS"])   # 2026-12-06
            if not best:   # another algorithm waits less: does it execute longer, and is it still slower?
                other, method = indexed.loc[waits.idxmin()], indexed.loc[SHORT[analysis12.METHOD]]
                exceptions.add(waits.idxmin())
                exception_buckets.append(int(scope))
                exec_longer += int(other["cp_exec"] > method["cp_exec"])
                slower += int(other["makespan"] > method["makespan"])
            if scope == str(TOP_BUCKET):
                lowest_top += int(best)
                for alg in algorithms:
                    macros[f"vCpWait{ALG_WORDS[alg]}{word}"] = f"{waits[SHORT[alg]]:.1f}"
                others = waits.drop(SHORT[analysis12.METHOD])
                macros[f"vCpWaitOthersMin{word}"] = f"{others.min():.1f}"
                macros[f"vCpWaitOthersMax{word}"] = f"{others.max():.1f}"
    macros["vCpWaitLowestNHEFT"] = str(lowest_top)
    macros["vCpWaitLowestNHEFTCells"] = str(lowest_cells)
    macros["vCpWaitCells"] = str(cells)
    # vCpWaitShorterSDTSCells: cells in which NHEFT's wait sum is shorter than that of SDTS, the strongest baseline;
    # vCpWaitShorterSDTSAll: the same as text, "all <cells>" when it holds in every cell (added 2026-12-06).
    macros["vCpWaitShorterSDTSCells"] = str(shorter_sdts)
    macros["vCpWaitShorterSDTSAll"] = f"all {cells}" if shorter_sdts == cells else f"{shorter_sdts} of the {cells}"
    # vCpWaitExceptionBaselines: the algorithms that wait less than NHEFT in the other cells;
    # vCpWaitExceptionExecLonger / vCpWaitExceptionSlower: in how many of those cells they execute longer on the
    # critical path / still have the longer mean makespan.
    macros["vCpWaitExceptionBaselines"] = ", ".join(sorted(exceptions)) if exceptions else "none"
    macros["vCpWaitExceptionCells"] = str(cells - lowest_cells)
    macros["vCpWaitExceptionExecLonger"] = str(exec_longer)
    macros["vCpWaitExceptionSlower"] = str(slower)
    if exception_buckets:   # highest bucket among those cells and its upper NCCR edge
        top_exception = max(exception_buckets)
        macros["vCpWaitExceptionMaxBucket"] = str(top_exception)
        macros["vCpWaitExceptionMaxNccr"] = f"{common.BUCKET_SPECS[top_exception - 1][2]:g}"
    table = table.drop(columns=["wait"])

    colors = {"cp_exec": "#4D4D4D", "cp_data": "#56B4E9", "cp_image": "#E69F00", "cp_cpu": "#CC79A7"}
    names = {"cp_exec": "Execution", "cp_data": "Data transfer", "cp_image": "Image wait", "cp_cpu": "CPU wait"}
    shown = (SETS[0], SETS[-1])
    order = analysis12.plot_order(algorithms)
    fig, axes = plt.subplots(1, 2, figsize=(analysis12.PRINT_WIDTH_IN, 2.2), sharey=True)
    top = table[table["bucket"].eq(str(TOP_BUCKET))]
    for ax, (experiment, limit, _) in zip(axes, shown):
        part = top[top["set"].eq(experiment)].set_index("algorithm")
        y = np.arange(len(order))[::-1]
        left = np.zeros(len(order))
        for key in CP_PARTS:
            widths = np.array([part.at[SHORT[alg], key] for alg in order])
            ax.barh(y, widths, left=left, color=colors[key], height=0.62, linewidth=0,
                    label=names[key])
            left += widths
        ax.set_yticks(y, [SHORT[alg] for alg in order])
        ax.set_title(budget_label(limit), fontsize=SMALL, pad=2)
        ax.set_xlabel("Mean time on the critical path (s)", fontsize=SMALL)
        ax.tick_params(labelsize=SMALL)
        ax.grid(axis="x", linestyle=":", alpha=.45)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=4, fontsize=SMALL,
               frameon=False, handlelength=1.6, columnspacing=1.2)
    common.save_figure(fig, output, "critical_path_top_bucket")

    # critical_path_top_bucket_all (added 2026-11-21): all four budgets, one linear x axis shared by the four
    # panels, the mean makespan written at the end of each bar.
    fig, axes = plt.subplots(2, 2, figsize=(analysis12.PRINT_WIDTH_IN, 3.7), sharex=True, sharey=True)
    longest = float(top["makespan"].max())
    y = np.arange(len(order))[::-1]
    for ax, (experiment, limit, _) in zip(axes.flat, SETS):
        part = top[top["set"].eq(experiment)].set_index("algorithm")
        left = np.zeros(len(order))
        for key in CP_PARTS:
            widths = np.array([part.at[SHORT[alg], key] for alg in order])
            ax.barh(y, widths, left=left, color=colors[key], height=0.62, linewidth=0, label=names[key])
            left += widths
        for position, alg in zip(y, order):
            total = float(part.at[SHORT[alg], "makespan"])
            ax.text(total + 0.012 * longest, position, f"{total:.0f} s", va="center", ha="left", fontsize=SMALL - 1)
        ax.set_yticks(y, [SHORT[alg] for alg in order])
        ax.set_title(budget_label(limit), fontsize=SMALL, pad=2)
        ax.tick_params(labelsize=SMALL, labelbottom=True, labelleft=True)   # 2026-11-21: no hidden tick labels
        ax.grid(axis="x", linestyle=":", alpha=.45)
    axes[0, 0].set_xlim(0, longest * 1.52)   # 2026-11-21: room for the end labels once every panel shows names
    for ax in axes[1]:
        ax.set_xlabel("Time on the critical path (s)", fontsize=SMALL)   # shorter: the full label was clipped
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=4, fontsize=SMALL,
               frameon=False, handlelength=1.6, columnspacing=1.2)
    common.save_figure(fig, output, "critical_path_top_bucket_all")

    # critical_path_top_bucket_all_flat (added 2026-11-22, 12-page version): the same bars with the four budgets in
    # one row; algorithm names only on the first panel, one x label for the row.
    # critical_path_top_bucket_all_flat_no_limit (added 2026-12-05, fair-sharing paper): the same figure with the last
    # panel titled "No limit", as in Table 3 and the text, instead of "No CPU limit".
    flat_titles = (("critical_path_top_bucket_all_flat", budget_label),
                   ("critical_path_top_bucket_all_flat_no_limit",
                    lambda limit: f"{limit} CPUs" if limit else "No limit"))
    for stem, panel_title in flat_titles:
        fig, axes = plt.subplots(1, 4, figsize=(analysis12.PRINT_WIDTH_IN, 1.75), sharex=True, sharey=True)
        for ax, (experiment, limit, _) in zip(axes, SETS):
            part = top[top["set"].eq(experiment)].set_index("algorithm")
            left = np.zeros(len(order))
            for key in CP_PARTS:
                widths = np.array([part.at[SHORT[alg], key] for alg in order])
                ax.barh(y, widths, left=left, color=colors[key], height=0.62, linewidth=0, label=names[key])
                left += widths
            for position, alg in zip(y, order):
                total = float(part.at[SHORT[alg], "makespan"])
                ax.text(total + 0.02 * longest, position, f"{total:.0f}", va="center", ha="left",
                        fontsize=SMALL - 1)
            ax.set_yticks(y, [SHORT[alg] for alg in order])
            ax.set_title(panel_title(limit), fontsize=SMALL, pad=2)
            ax.tick_params(labelsize=SMALL)
            ax.grid(axis="x", linestyle=":", alpha=.45)
        axes[0].set_xlim(0, longest * 1.55)
        fig.subplots_adjust(bottom=0.3)
        fig.supxlabel("Time on the critical path (s)", fontsize=SMALL, y=0.09)
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=4, fontsize=SMALL,
                   frameon=False, handlelength=1.6, columnspacing=1.2)
        common.save_figure(fig, output, stem)
    return macros


def explanation_outputs(data, paths, output):
    """Causes of two results of Sect. 5.2 (added 2026-11-22), from each set's <set>_rows.csv and <set>_critical_path.csv.

    51-52-53-44_depcomp_cp_ratio.csv: per budget and NCCR bucket, the mean data transfer and the mean image wait on
    Dep-Comp's critical path divided by those of NHEFT. Macros vDepCompCpDataRatioB<Bucket><Budget> and
    vDepCompCpImageRatioB<Bucket><Budget> for buckets 5 and 8 under the three finite budgets (times, 1 decimal).
    51-52-53-44_sdts_ties.csv: per budget and bucket, the workflows with exactly equal NHEFT and SDTS makespans (the
    tie definition of the set analyses) and how many of them end on the same critical chain (same number of tasks
    and the same execution time on the critical path). Macros for no CPU limit: vTieSDTSNoCapCount,
    vTieSDTSNoCapLowShare (% of the ties in buckets 1..TIE_LOW_BUCKET), vTieSDTSNoCapLowMaxBucket,
    vTieSDTSNoCapSameChainShare (%), vTieSDTSNoCapExecShare (mean share of execution in NHEFT's makespan, %) and
    vTieSDTSNoCapExtraDownloads (mean number of images SDTS downloads more than NHEFT on those workflows).
    """
    TIE_LOW_BUCKET = 3
    macros, ratio_rows, tie_rows = {}, [], []
    for experiment, limit, word in SETS:
        frame = paths[experiment].copy()
        frame["bucket"] = frame["scenario"].str[1:3].astype(int)
        for bucket, part in frame.groupby("bucket"):
            means = part.groupby("alg")[["cp_data", "cp_image"]].mean()
            data_ratio = means.at["dep_comp", "cp_data"] / means.at["nheft", "cp_data"]
            image_ratio = means.at["dep_comp", "cp_image"] / means.at["nheft", "cp_image"]
            ratio_rows.append({"set": experiment, "budget": budget_label(limit), "bucket": int(bucket),
                               "cp_data_ratio": data_ratio, "cp_image_ratio": image_ratio})
            if limit and bucket in (5, TOP_BUCKET):
                macros[f"vDepCompCpDataRatioB{BUCKET_WORDS[bucket - 1]}{word}"] = f"{data_ratio:.1f}"
                macros[f"vDepCompCpImageRatioB{BUCKET_WORDS[bucket - 1]}{word}"] = f"{image_ratio:.1f}"

        rows = data[experiment][2]
        ties = rows[rows["nheft_makespan"] == rows["sdts_makespan"]][["scenario", "seed", "bucket",
                                                                     "nheft_makespan", "nheft_image_dl_total",
                                                                     "sdts_image_dl_total"]]
        cp = paths[experiment]
        nheft = cp[cp["alg"].eq("nheft")][["scenario", "seed", "cp_exec", "cp_tasks"]]
        sdts = cp[cp["alg"].eq("sdts")][["scenario", "seed", "cp_exec", "cp_tasks"]]
        merged = ties.merge(nheft, on=["scenario", "seed"]).merge(sdts, on=["scenario", "seed"],
                                                                   suffixes=("_nheft", "_sdts"))
        if len(merged) != len(ties):
            raise SystemExit(f"Stopped: {experiment}: critical-path rows missing for some tied workflows")
        merged["same_chain"] = (merged["cp_tasks_nheft"].eq(merged["cp_tasks_sdts"])
                                & ((merged["cp_exec_nheft"] - merged["cp_exec_sdts"]).abs() < 1e-6))
        for bucket in range(1, len(common.BUCKET_SPECS) + 1):
            part = merged[merged["bucket"].eq(bucket)]
            tie_rows.append({"set": experiment, "budget": budget_label(limit), "bucket": bucket,
                             "ties": len(part), "same_chain": int(part["same_chain"].sum())})
        if not limit and len(merged):
            macros["vTieSDTSNoCapCount"] = f"{len(merged):,}"
            macros["vTieSDTSNoCapLowShare"] = f"{100.0 * merged['bucket'].le(TIE_LOW_BUCKET).mean():.1f}"
            macros["vTieSDTSNoCapLowMaxBucket"] = str(TIE_LOW_BUCKET)
            macros["vTieSDTSNoCapSameChainShare"] = f"{100.0 * merged['same_chain'].mean():.1f}"
            macros["vTieSDTSNoCapExecShare"] = f"{100.0 * (merged['cp_exec_nheft'] / merged['nheft_makespan']).mean():.1f}"
            macros["vTieSDTSNoCapExtraDownloads"] = (
                f"{(merged['sdts_image_dl_total'] - merged['nheft_image_dl_total']).mean():.1f}")
    pd.DataFrame(ratio_rows).round(3).to_csv(output / f"{EXPERIMENT}_depcomp_cp_ratio.csv", index=False)
    pd.DataFrame(tie_rows).to_csv(output / f"{EXPERIMENT}_sdts_ties.csv", index=False)
    return macros


def ablation_outputs(ablations, ablation_paths, paths, output):
    """Ablation NHEFT vs NHEFT-FR across budgets (added 2026-11-21), from each set's <set>_ablation_*.csv.

    NHEFT-FR: the same scheduler with serial fixed-rate transfers (DHEFT in the code).
    ablation_gain_by_bucket.pdf/.png: mean gain of NHEFT over NHEFT-FR per NCCR bucket, one line per budget.
    51-52-53-44_ablation.csv: per budget, gain, win rate, significant scenarios; per bucket gains.
    Macros: vAblGain<Budget>, vAblGainMin/Max, vAblWin<Budget>, vAblSig<Budget>, vAblSigAll, vAblWorseAll, vAblTests,
    vAblGainBucketMin<Budget>/Max<Budget>, vAblCpImage<Budget>, vAblCpCpu<Budget>, vAblCpWait<Budget>, vAblCpData<Budget> (bucket TOP_BUCKET; vAblCpData
    added 2026-11-22).
    """
    macros, rows = {}, []
    fig, ax = plt.subplots(figsize=(analysis12.PRINT_WIDTH_IN * 0.62, 2.1))
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    sig_all = worse_all = tests = 0
    gains = []
    for (experiment, limit, word), color, marker in zip(SETS, BUDGET_COLORS, BUDGET_MARKERS):
        part = ablations[experiment].copy()
        part["bucket"] = part["scenario"].str[1:3].astype(int)
        better = part["p_holm"].lt(.05) & part["gain_pct_mean"].gt(0)
        worse = part["p_holm"].lt(.05) & part["gain_pct_mean"].lt(0)
        gain = float(part["gain_pct_mean"].mean())
        gains.append(gain)
        per_bucket = part.groupby("bucket")["gain_pct_mean"].mean().reindex(x)
        ax.plot(x, per_bucket, marker=marker, linestyle="-", color=color, linewidth=1.1, markersize=2.8,
                label=budget_label(limit))
        macros[f"vAblGain{word}"] = f"{gain:.1f}"
        macros[f"vAblWin{word}"] = f"{100.0 * part['win_count'].sum() / part['n'].sum():.1f}"
        macros[f"vAblSig{word}"] = str(int(better.sum()))
        macros[f"vAblGainBucketMin{word}"] = f"{per_bucket.min():.1f}"
        macros[f"vAblGainBucketMax{word}"] = f"{per_bucket.max():.1f}"
        for bucket, bucket_word in zip(x, BUCKET_WORDS):   # vAblGainB<Bucket><Budget>
            macros[f"vAblGainB{bucket_word}{word}"] = f"{per_bucket.loc[bucket]:.1f}"
        sig_all += int(better.sum())
        worse_all += int(worse.sum())
        tests += len(part)
        rows.append({"set": experiment, "budget": budget_label(limit), "gain_pct_mean": gain,
                     "win_rate_pct": 100.0 * part["win_count"].sum() / part["n"].sum(),
                     "sig_better": int(better.sum()), "sig_worse": int(worse.sum()),
                     **{f"bucket{b}_gain": float(per_bucket.loc[b]) for b in x}})
        fr = ablation_paths[experiment]
        fr = fr[fr["scenario"].str[1:3].astype(int).eq(TOP_BUCKET)][["cp_data", "cp_image", "cp_cpu"]].mean()
        macros[f"vAblCpImage{word}"] = f"{fr['cp_image']:.1f}"
        macros[f"vAblCpCpu{word}"] = f"{fr['cp_cpu']:.1f}"
        macros[f"vAblCpWait{word}"] = f"{fr['cp_image'] + fr['cp_cpu']:.1f}"
        macros[f"vAblCpData{word}"] = f"{fr['cp_data']:.1f}"   # 2026-11-22: dependency data transfer on NHEFT-FR's critical path
    macros["vAblGainMin"] = f"{min(gains):.1f}"
    macros["vAblGainMax"] = f"{max(gains):.1f}"
    macros["vAblSigAll"] = str(sig_all)
    macros["vAblWorseAll"] = str(worse_all)
    macros["vAblTests"] = str(tests)
    # 2026-11-28 (fair-sharing paper, Sect. 4.3): the combinations in which NHEFT is significantly slower than
    # NHEFT-FR. vAblWorseSlowMin/Max: how much slower (%, positive); vAblWorseBudgets: their budgets;
    # vAblWorseBuckets: their NCCR buckets; vAblWorseCp<Exec|Image><N|FR>: mean execution time and image wait on the
    # critical path of NHEFT and NHEFT-FR over the workflows of these scenarios (s).
    worse_rows = []
    for experiment, limit, word in SETS:
        part = ablations[experiment]
        part = part[part["p_holm"].lt(.05) & part["gain_pct_mean"].lt(0)]
        worse_rows += [(experiment, limit, scenario, float(gain))
                       for scenario, gain in zip(part["scenario"], part["gain_pct_mean"])]
    if worse_rows:
        macros["vAblWorseSlowMin"] = f"{min(-g for *_, g in worse_rows):.1f}"
        macros["vAblWorseSlowMax"] = f"{max(-g for *_, g in worse_rows):.1f}"
        macros["vAblWorseBudgets"] = ", ".join(sorted({budget_label(limit).replace("No CPU", "no CPU")
                                                        for _, limit, _, _ in worse_rows}))
        macros["vAblWorseBuckets"] = ", ".join(sorted({str(int(s[1:3])) for _, _, s, _ in worse_rows}))
        nheft_cp, fr_cp = [], []
        for experiment, _, scenario, _ in worse_rows:
            cp = paths[experiment]
            nheft_cp.append(cp[cp["scenario"].eq(scenario) & cp["alg"].str.lower().eq("nheft")])
            fr = ablation_paths[experiment]
            fr_cp.append(fr[fr["scenario"].eq(scenario)])
        nheft_cp, fr_cp = pd.concat(nheft_cp), pd.concat(fr_cp)
        macros["vAblWorseCpExecN"] = f"{nheft_cp['cp_exec'].mean():.1f}"
        macros["vAblWorseCpExecFR"] = f"{fr_cp['cp_exec'].mean():.1f}"
        macros["vAblWorseCpImageN"] = f"{nheft_cp['cp_image'].mean():.1f}"
        macros["vAblWorseCpImageFR"] = f"{fr_cp['cp_image'].mean():.1f}"
    ax.axhline(0.0, color="#777777", linewidth=0.6, linestyle=":")
    ax.set_xticks(x)
    ax.set_xlabel("NCCR bucket", fontsize=SMALL)
    ax.set_ylabel("NHEFT faster than\nNHEFT-FR (%)", fontsize=SMALL)
    ax.tick_params(labelsize=SMALL)
    ax.grid(axis="y", linestyle=":", alpha=.45)
    ax.legend(fontsize=SMALL - 1, frameon=False, ncol=1, loc="upper left", handlelength=1.6)
    common.save_figure(fig, output, "ablation_gain_by_bucket")
    pd.DataFrame(rows).round(3).to_csv(output / f"{EXPERIMENT}_ablation.csv", index=False)
    return macros


def plot_ablation_makespan(data, ablation_paths, output):
    """ablation_makespan_by_bucket.pdf/.png (added 2026-11-21): NHEFT and NHEFT-FR, absolute mean makespan (s).

    One panel per CPU budget, x = NCCR bucket, one line for NHEFT and one for NHEFT-FR (the same scheduler with
    serial fixed-rate transfers; DHEFT in the code, never labelled so). The gap between the two lines is what the
    residual-bandwidth planning saves; no ratio, so the figure reads without the text. Each panel has its own
    linear y range. NHEFT-FR's bucket mean is the mean of its three scenario means, as in the bucket summaries.
    """
    # 2026-11-21: one y axis shared by the four panels (Tenphey: a 100 s step must have the same length everywhere)
    fig, axes = plt.subplots(1, len(SETS), figsize=(analysis12.PRINT_WIDTH_IN, 1.9), sharex=True, sharey=True)
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    highest = 0.0
    for ax, (experiment, limit, _) in zip(axes, SETS):
        nheft = data[experiment][1].set_index("bucket_index").reindex(x)[f"{analysis12.METHOD}_makespan_mean"]
        fr = ablation_paths[experiment].copy()
        fr["bucket"] = fr["scenario"].str[1:3].astype(int)
        fr = fr.groupby(["bucket", "scenario"])["makespan"].mean().groupby("bucket").mean().reindex(x)
        highest = max(highest, float(fr.max()), float(nheft.max()))
        ax.plot(x, fr, "s--", color="#6B6B6B", linewidth=1.0, markersize=2.6, label="NHEFT-FR (fixed rate)")
        ax.plot(x, nheft, "o-", color=analysis12.COLORS[analysis12.METHOD], linewidth=1.4, markersize=2.8,
                label="NHEFT", zorder=5)
        ax.set_title(budget_label(limit), fontsize=SMALL, pad=2)
        ax.set_xticks(x, [str(b) for b in x])   # 2026-11-21: all buckets
        ax.tick_params(labelsize=SMALL, labelleft=True)
        ax.set_xlabel("NCCR bucket", fontsize=SMALL)
        ax.grid(axis="y", linestyle=":", alpha=.45)
    axes[0].set_ylim(0, highest * 1.05)   # shared: set once, after all lines are drawn
    axes[0].set_ylabel("Mean makespan (s)", fontsize=SMALL)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles[::-1], labels[::-1], loc="lower center", bbox_to_anchor=(.5, .98), ncol=2,
               fontsize=SMALL, frameon=False, handlelength=2.0, columnspacing=1.4)
    common.save_figure(fig, output, "ablation_makespan_by_bucket")


def ablation_versus_outputs(versus, baselines, output):
    """NHEFT-FR against each external baseline across budgets (added 2026-11-21), from <set>_ablation_vs_baselines.csv.

    Both sides transfer images at a fixed rate, so the gain isolates the scheduler's decisions; NHEFT vs NHEFT-FR
    (ablation_outputs) gives the residual-bandwidth planning on top. Same definitions as summarize(): gain = mean of
    the 24 scenario means, win = share of all seeds, significant = Holm-corrected p < 0.05 per baseline and budget.
    51-52-53-44_ablation_vs_baselines.csv: per budget and baseline.
    Macros: vAblFR{Gain,Win,Sig,Worse}<Base><Budget>, vAblFRGainMin<Base>/Max<Base>, vAblFRSigAll, vAblFRWorseAll,
    vAblFRTests, vAblFRGainOthersMin/Max (all baselines but MAIN_BASELINE).
    """
    macros, rows = {}, []
    for experiment, limit, word in SETS:
        part = versus[experiment].copy()
        part["alg"] = part["comparison"].str.extract(r"^dheft_vs_(.+)_makespan$")[0]
        for alg in baselines:
            cut = part[part["alg"].eq(alg)]
            better = cut["p_holm"].lt(.05) & cut["gain_pct_mean"].gt(0)
            worse = cut["p_holm"].lt(.05) & cut["gain_pct_mean"].lt(0)
            rows.append({"set": experiment, "budget": budget_label(limit), "budget_word": word, "alg": alg,
                         "baseline": SHORT[alg], "scenarios": len(cut),
                         "gain_pct_mean": float(cut["gain_pct_mean"].mean()),
                         "win_rate_pct": float(100.0 * cut["win_count"].sum() / cut["n"].sum()),
                         "sig_better": int(better.sum()), "sig_worse": int(worse.sum())})
    table = pd.DataFrame(rows)
    for _, row in table.iterrows():
        key = f"{BASE_WORDS[row['alg']]}{row['budget_word']}"
        macros[f"vAblFRGain{key}"] = f"{row['gain_pct_mean']:.1f}"
        macros[f"vAblFRWin{key}"] = f"{row['win_rate_pct']:.1f}"
        macros[f"vAblFRSig{key}"] = str(row["sig_better"])
        macros[f"vAblFRWorse{key}"] = str(row["sig_worse"])
    for alg in baselines:
        gains = table[table["alg"].eq(alg)]["gain_pct_mean"]
        macros[f"vAblFRGainMin{BASE_WORDS[alg]}"] = f"{gains.min():.1f}"
        macros[f"vAblFRGainMax{BASE_WORDS[alg]}"] = f"{gains.max():.1f}"
    others = table[~table["alg"].eq(MAIN_BASELINE)]["gain_pct_mean"]
    macros["vAblFRGainOthersMin"] = f"{others.min():.1f}"
    macros["vAblFRGainOthersMax"] = f"{others.max():.1f}"
    macros["vAblFRSigAll"] = str(int(table["sig_better"].sum()))
    macros["vAblFRWorseAll"] = str(int(table["sig_worse"].sum()))
    macros["vAblFRTests"] = str(int(table["scenarios"].sum()))
    table.drop(columns=["budget_word"]).round(3).to_csv(output / f"{EXPERIMENT}_ablation_vs_baselines.csv",
                                                        index=False)
    return macros


def scenario_file(experiment, scenario):
    """Scenario file of a set, e.g. 51/e04x/b04x.properties (5x series, 2026-12-10)."""
    return EXPERIMENTS / experiment / scenario / f"b{scenario[1:]}.properties"


def read_properties(path):
    values = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def scenario_design_outputs(catalog_path, output, analyses=None):
    """How the 64 scenarios are built (5x series, 2026-12-11; rewritten from the 3-composition version of 41-42-43-44).

    Each scenario eNN<letter> is NCCR bucket NN and (image size)/(data size) bucket <letter> (a-h), both with the edges
    of 52/common_runner.py. With the set analyses (full analysis) the properties come from the runs of the first set
    (base_properties_snapshot.properties); without them (RUNS_EXIST = False) from the scenario files of the first set,
    of which those snapshots are byte copies. 50_scenario_design.csv and scenario_design_table_{en,zh}.tex:
    per scenario, the data and image size ranges, and for the kept workflows the NCCR (median, smallest, largest) and
    the size ratio (median, smallest, largest; mean image size / mean data size of the edges that carry data).
    Macros: vScnParams, vScnParamsVaried, vScnCandidates, vScnKept, vScnAcceptMin/Max, per NCCR bucket
    vScn{Low,High}B<Bucket>, per size-ratio bucket vScn{Low,High}R<Bucket>, and per scenario
    vScn{DataMin,DataMax,ImgMin,ImgMax,NccrMed,RatioMed}B<Bucket>R<Bucket>.
    """
    experiment = SETS[0][0]
    catalog = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
    candidates = int(catalog["candidate_count_per_scenario"])
    kept_target = int(catalog["target_valid_seeds_per_scenario"])
    edges = catalog["filter"]["nccr_edges"]
    ratio_edges = catalog["filter"]["size_ratio_edges"]
    letters = "abcdefgh"
    names = sorted(catalog["scenarios"], key=lambda s: (int(s[1:3]), letters.index(s[3])))
    if analyses is not None:   # full analysis: the frozen run inputs, as in 31-32-33-34
        _, manifest = analyses[experiment]
        properties = {scenario: read_properties(EXPERIMENTS.parent / source["run"] / "base_properties_snapshot.properties")
                      for scenario, source in manifest["inputs"].items()}
    else:                      # RUNS_EXIST = False: the scenario files
        properties = {scenario: read_properties(scenario_file(experiment, scenario)) for scenario in names}
    keys = sorted(set().union(*(set(v) for v in properties.values())))
    varied = [key for key in keys if len({props.get(key) for props in properties.values()}) > 1]
    rows, macros = [], {}
    for scenario in names:
        props, record = properties[scenario], catalog["scenarios"][scenario]
        nccr = sorted(float(m["nccr_total"]) for m in record["selected_input_metrics"].values())
        ratio = sorted(float(m["size_ratio"]) for m in record["selected_size_metrics"].values())
        rows.append({"scenario": scenario, "bucket": int(scenario[1:3]), "ratio_bucket": letters.index(scenario[3]) + 1,
                     "ratio_letter": scenario[3],
                     "data_min_mb": int(float(props["vnf_datasize_min"])), "data_max_mb": int(float(props["vnf_datasize_max"])),
                     "image_min_mb": int(float(props["vnf_image_size_min"])),
                     "image_max_mb": int(float(props["vnf_image_size_max"])),
                     "candidates": candidates, "qualifying": int(record["qualifying_candidates"]), "kept": len(record["seeds"]),
                     "accept_pct": 100.0 * int(record["qualifying_candidates"]) / candidates,
                     "nccr_median": float(np.median(nccr)), "nccr_min": nccr[0], "nccr_max": nccr[-1],
                     "size_ratio_median": float(np.median(ratio)), "size_ratio_min": ratio[0], "size_ratio_max": ratio[-1]})
    table = pd.DataFrame(rows)
    table.round(4).to_csv(output / f"{EXPERIMENT}_scenario_design.csv", index=False)
    macros["vScnParams"] = str(len(keys))
    macros["vScnParamsVaried"] = str(len(varied))
    macros["vScnCandidates"] = f"{candidates:,}"
    macros["vScnKept"] = str(kept_target)
    macros["vScnAcceptMin"] = f"{table['accept_pct'].min():.1f}"
    macros["vScnAcceptMax"] = f"{table['accept_pct'].max():.1f}"
    for index in range(len(edges) - 1):
        macros[f"vScnLowB{BUCKET_WORDS[index]}"] = f"{edges[index]:.2f}"
        macros[f"vScnHighB{BUCKET_WORDS[index]}"] = f"{edges[index + 1]:.2f}"
        macros[f"vScnLowR{BUCKET_WORDS[index]}"] = f"{ratio_edges[index]:.2f}"
        macros[f"vScnHighR{BUCKET_WORDS[index]}"] = f"{ratio_edges[index + 1]:.2f}"
    for _, row in table.iterrows():
        key = f"B{BUCKET_WORDS[row['bucket'] - 1]}R{BUCKET_WORDS[row['ratio_bucket'] - 1]}"
        macros[f"vScnDataMin{key}"] = f"{row['data_min_mb']}"
        macros[f"vScnDataMax{key}"] = f"{row['data_max_mb']}"
        macros[f"vScnImgMin{key}"] = f"{row['image_min_mb']}"
        macros[f"vScnImgMax{key}"] = f"{row['image_max_mb']}"
        macros[f"vScnNccrMed{key}"] = f"{row['nccr_median']:.2f}"
        macros[f"vScnRatioMed{key}"] = f"{row['size_ratio_median']:.2f}"
    for language in ("en", "zh"):
        if language == "en":
            caption = "The 64 scenarios"
            header = (r"NCCR bucket & Image/data bucket & Data size (MB) & Image size (MB) & NCCR of kept workflows "
                      r"& Image/data of kept workflows \\")
        else:
            caption = "64 个场景"
            header = r"NCCR 区间 & 镜像/数据区间 & 数据大小 (MB) & 镜像大小 (MB) & 保留工作流的 NCCR & 保留工作流的镜像/数据 \\"
        lines = [f"% Generated by experiments/{EXPERIMENT}/analyze_results.py: scenario design ({language}).",
                 r"\begin{longtable}{@{}llrrrr@{}}", f"\\caption{{{caption}}}\\label{{tab:scenarios}}\\\\",
                 r"\toprule", header, r"\midrule", r"\endhead"]
        for bucket, group in table.groupby("bucket"):
            for i, (_, row) in enumerate(group.sort_values("ratio_bucket").iterrows()):
                first = f"{bucket} ({edges[bucket - 1]:.2f}--{edges[bucket]:.2f})" if i == 0 else ""
                k = row["ratio_bucket"]
                lines.append(f"{first} & {row['ratio_letter']} ({ratio_edges[k - 1]:.2f}--{ratio_edges[k]:.2f}) & "
                             f"{row['data_min_mb']}--{row['data_max_mb']} & {row['image_min_mb']}--{row['image_max_mb']} & "
                             f"{row['nccr_median']:.2f} ({row['nccr_min']:.2f}--{row['nccr_max']:.2f}) & "
                             f"{row['size_ratio_median']:.2f} ({row['size_ratio_min']:.2f}--{row['size_ratio_max']:.2f}) \\\\")
            if bucket < table["bucket"].max():
                lines.append(r"\addlinespace[2pt]")
        lines += [r"\bottomrule", r"\end{longtable}"]
        (output / f"scenario_design_table_{language}.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return macros


def two_step_outputs(versus, ablations, analyses, output):
    """The two steps from SDTS to NHEFT per NCCR bucket (added 2026-12-10, report on bandwidth sharing).

    Image step: NHEFT-FR vs MAIN_BASELINE (both fixed-rate transfers; image-aware CPU choice and multiple sources).
    Sharing step: NHEFT vs NHEFT-FR (bandwidth sharing). Each gain is the mean of the bucket's scenario means, as in
    ablation_outputs. Peer share: downloads taken from another host over all downloads of the bucket (sum over sum, as
    in top_bucket_rows), of NHEFT and NHEFT-FR, read from the result CSVs of the runs the set analyses used.
    51-52-53-44_two_steps.csv: per budget and bucket.
    Macros: vTwoImageB<Bucket><Budget>; vTwoImagePeak<Budget>, vTwoImagePeakBucket<Budget>, vTwoSharePeak<Budget>,
    vTwoSharePeakBucket<Budget> (the bucket with the largest gain of each step); vTwoPeer{NHEFT,FR}B<Bucket><Budget>
    and vTwoPeer{NHEFT,FR}B<Bucket>Min/Max over the budgets.
    """
    macros, rows = {}, []
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    peers = {"NHEFT": {}, "FR": {}}
    for experiment, limit, word in SETS:
        part = versus[experiment].copy()
        part = part[part["comparison"].eq(f"dheft_vs_{MAIN_BASELINE}_makespan")]
        part["bucket"] = part["scenario"].str[1:3].astype(int)
        image = part.groupby("bucket")["gain_pct_mean"].mean().reindex(x)
        share = ablations[experiment].assign(bucket=lambda t: t["scenario"].str[1:3].astype(int)) \
            .groupby("bucket")["gain_pct_mean"].mean().reindex(x)
        _, manifest = analyses[experiment]
        frames = []
        for scenario, source in sorted(manifest["inputs"].items()):
            frame = pd.read_csv(EXPERIMENTS.parent / source["run"] / f"{scenario}_results.csv")
            frame["bucket"] = int(scenario[1:3])
            frames.append(frame)
        raw = pd.concat(frames, ignore_index=True).groupby("bucket").sum(numeric_only=True).reindex(x)
        peer_n = 100.0 * raw["nheft_image_from_host"] / raw["nheft_image_dl_total"]
        peer_fr = 100.0 * raw["dheft_image_from_host"] / raw["dheft_image_dl_total"]
        for bucket, bucket_word in zip(x, BUCKET_WORDS):
            macros[f"vTwoImageB{bucket_word}{word}"] = f"{image.loc[bucket]:.1f}"
            macros[f"vTwoPeerNHEFTB{bucket_word}{word}"] = f"{peer_n.loc[bucket]:.0f}"
            macros[f"vTwoPeerFRB{bucket_word}{word}"] = f"{peer_fr.loc[bucket]:.0f}"
            peers["NHEFT"].setdefault(bucket_word, []).append(float(peer_n.loc[bucket]))
            peers["FR"].setdefault(bucket_word, []).append(float(peer_fr.loc[bucket]))
            rows.append({"set": experiment, "budget": budget_label(limit), "bucket": int(bucket),
                         "image_step_gain_pct": float(image.loc[bucket]), "sharing_step_gain_pct": float(share.loc[bucket]),
                         "peer_share_nheft_pct": float(peer_n.loc[bucket]), "peer_share_fr_pct": float(peer_fr.loc[bucket])})
        macros[f"vTwoImagePeak{word}"] = f"{image.max():.1f}"
        macros[f"vTwoImagePeakBucket{word}"] = str(int(image.idxmax()))
        macros[f"vTwoSharePeak{word}"] = f"{share.max():.1f}"
        macros[f"vTwoSharePeakBucket{word}"] = str(int(share.idxmax()))
    for alg, values in peers.items():
        for bucket_word, shares in values.items():
            macros[f"vTwoPeer{alg}B{bucket_word}Min"] = f"{min(shares):.0f}"
            macros[f"vTwoPeer{alg}B{bucket_word}Max"] = f"{max(shares):.0f}"
    pd.DataFrame(rows).round(3).to_csv(output / f"{EXPERIMENT}_two_steps.csv", index=False)
    return macros


def bucket_gain_numbers(data):
    """NHEFT's mean gain over MAIN_BASELINE per NCCR bucket (added 2026-12-10, report on bandwidth sharing).

    The mean of the bucket's scenario means of the paired per-workflow gain, as in plot_gain_by_bucket.
    Macros: vGainSDTSB<Bucket><Budget>, vGainSDTSB<Bucket>Min/Max over the budgets.
    """
    macros, values = {}, {}
    for experiment, _, word in SETS:
        statistics = data[experiment][0]
        part = statistics[statistics["comparison"].eq(f"nheft_vs_{MAIN_BASELINE}_makespan")].copy()
        part["bucket"] = part["scenario"].str[1:3].astype(int)
        per_bucket = part.groupby("bucket")["gain_pct_mean"].mean()
        for bucket, bucket_word in zip(range(1, len(common.BUCKET_SPECS) + 1), BUCKET_WORDS):
            gain = float(per_bucket.loc[bucket])
            macros[f"vGain{BASE_WORDS[MAIN_BASELINE]}B{bucket_word}{word}"] = f"{gain:.1f}"
            values.setdefault(bucket_word, []).append(gain)
    for bucket_word, gains in values.items():
        macros[f"vGain{BASE_WORDS[MAIN_BASELINE]}B{bucket_word}Min"] = f"{min(gains):.1f}"
        macros[f"vGain{BASE_WORDS[MAIN_BASELINE]}B{bucket_word}Max"] = f"{max(gains):.1f}"
    return macros


def paper_makespan_numbers(data, algorithms):
    """Absolute mean makespans of the makespan_by_budget figure (added 2026-11-21, merged into numbers.tex).

    vMs<Alg>B<Bucket><Budget>: mean makespan (s) of the bucket (compositions weighted equally, as in the figure).
    vMsLowestNHEFTCells / vMsCells: budget-bucket cells in which NHEFT has the lowest mean makespan / all cells.
    """
    macros, lowest, cells = {}, 0, 0
    for experiment, _, budget_word in SETS:
        buckets = data[experiment][1].set_index("bucket_index")
        for bucket, bucket_word in enumerate(BUCKET_WORDS, start=1):
            values = {alg: float(buckets.at[bucket, f"{alg}_makespan_mean"]) for alg in algorithms}
            for alg, value in values.items():
                macros[f"vMs{ALG_WORDS[alg]}B{bucket_word}{budget_word}"] = f"{value:.1f}"
            cells += 1
            lowest += int(min(values, key=values.get) == analysis12.METHOD)
    macros["vMsLowestNHEFTCells"] = str(lowest)
    macros["vMsCells"] = str(cells)
    return macros


def paper_numbers(data, algorithms, baselines, changes, top):
    """Macros for the paper text (merged into numbers.tex).

    vChange<Alg>All, vChange<Alg>B<Bucket>: absolute value of the relative change (%) of the mean makespan from
        10 CPUs to no CPU limit. The sign is in 51-52-53-44_budget_change.csv; vSlowerFrom<Alg> is the first bucket in which
        the change is positive ("none" if it never is). vChange<Alg>Min/Max: smallest/largest absolute change over
        the buckets. vLargestDropNHEFT: buckets in which NHEFT has the most negative change of all algorithms.
    vTop<CPUs|Dl|Peer|Ms><Alg><Budget>: the top_bucket_table values.
    vPeer<Alg><Budget>: share (%) of all downloads served by a peer host, over all 24 scenarios;
        vPeer<Alg>Min/Max over the four budgets.
    vCompOrderCells: baseline-budget pairs whose composition gains fall from image-dominant to data-dominant.
    vGainComp<Baseline><Budget><Img|Bal|Data>: mean gain over the 8 scenarios of one composition.
    vGainBucketMin/Max<Baseline><Budget>: smallest/largest bucket mean gain (bucket = mean of 3 scenarios).
    vGainScenMin...: the smallest scenario mean gain over all baselines and budgets, and where it is.
    vTests, vTestsSigBetter, vTestsSigWorse, vHolmPMax: paired tests (scenario x baseline x budget).
    """
    macros = {}
    signed = changes.set_index(["alg", "bucket"])["change_pct"]
    for alg in algorithms:
        word = ALG_WORDS[alg]
        macros[f"vChange{word}All"] = f"{abs(signed[(alg, 'all')]):.1f}"
        per_bucket = [signed[(alg, str(b))] for b in range(1, len(BUCKET_WORDS) + 1)]
        for bucket_word, value in zip(BUCKET_WORDS, per_bucket):
            macros[f"vChange{word}B{bucket_word}"] = f"{abs(value):.1f}"
        magnitudes = [abs(v) for v in per_bucket]
        macros[f"vChange{word}Min"] = f"{min(magnitudes):.1f}"
        macros[f"vChange{word}Max"] = f"{max(magnitudes):.1f}"
        rising = [b for b, v in enumerate(per_bucket, start=1) if v > 0]
        macros[f"vSlowerFrom{word}"] = str(rising[0]) if rising else "none"
    largest = sum(
        1 for b in range(1, len(BUCKET_WORDS) + 1)
        if min(algorithms, key=lambda alg: signed[(alg, str(b))]) == analysis12.METHOD)
    macros["vLargestDropNHEFT"] = str(largest)

    metrics = {"CPUs": ("cpus_mean", 1), "Dl": ("downloads_mean", 1), "Peer": ("peer_share_pct", 0),
               "Ms": ("makespan_mean", 1)}
    for _, row in top.iterrows():
        for name, (column, digits) in metrics.items():
            macros[f"vTop{name}{ALG_WORDS[row['alg']]}{row['budget_word']}"] = f"{row[column]:.{digits}f}"

    shares = {alg: [] for alg in algorithms}
    ordered_cells = 0
    sdts_bucket_min, sdts_bucket_max, sdts_bucket_argmin = [], [], set()   # 2026-12-06
    for experiment, _, budget_word in SETS:
        statistics, _, rows = data[experiment]
        for alg in algorithms:
            share = 100.0 * rows[f"{alg}_image_from_host"].sum() / rows[f"{alg}_image_dl_total"].sum()
            shares[alg].append(share)
            macros[f"vPeer{ALG_WORDS[alg]}{budget_word}"] = f"{share:.0f}"
        for alg in baselines:
            part = statistics[statistics["alg"].eq(alg)]
            by_composition = {}
            for composition, composition_word in COMPOSITION_WORDS.items():
                value = part[part["composition"].eq(composition)]["gain_pct_mean"].mean()
                by_composition[composition] = value
                macros[f"vGainComp{BASE_WORDS[alg]}{budget_word}{composition_word}"] = f"{value:.1f}"
            ordered_cells += int(by_composition["y"] > by_composition["x"] > by_composition["z"])
            per_bucket = part.groupby("bucket_index")["gain_pct_mean"].mean()
            macros[f"vGainBucketMin{BASE_WORDS[alg]}{budget_word}"] = f"{per_bucket.min():.1f}"
            macros[f"vGainBucketMax{BASE_WORDS[alg]}{budget_word}"] = f"{per_bucket.max():.1f}"
            if SHORT[alg] == "SDTS":   # 2026-12-06: ranges over the four CPU settings, for Sect. 5.2
                sdts_bucket_min.append(per_bucket.min())
                sdts_bucket_max.append(per_bucket.max())
                sdts_bucket_argmin.add(int(per_bucket.idxmin()))
    # vGainBucketMinSDTSLo/Hi: range over the CPU settings of the smallest bucket mean gain over SDTS;
    # vGainBucketMaxSDTSLo/Hi: the same for the largest; vGainBucketArgMinSDTS: the bucket of the smallest gain when it
    # is the same in all settings, otherwise "varies" (added 2026-12-06).
    macros["vGainBucketMinSDTSLo"] = f"{min(sdts_bucket_min):.1f}"
    macros["vGainBucketMinSDTSHi"] = f"{max(sdts_bucket_min):.1f}"
    macros["vGainBucketMaxSDTSLo"] = f"{min(sdts_bucket_max):.1f}"
    macros["vGainBucketMaxSDTSHi"] = f"{max(sdts_bucket_max):.1f}"
    macros["vGainBucketArgMinSDTS"] = str(sdts_bucket_argmin.pop()) if len(sdts_bucket_argmin) == 1 else "varies"
    for alg, values in shares.items():
        macros[f"vPeer{ALG_WORDS[alg]}Min"] = f"{min(values):.0f}"
        macros[f"vPeer{ALG_WORDS[alg]}Max"] = f"{max(values):.0f}"
    # Baseline-budget pairs in which the gain falls from image-dominant to balanced to data-dominant.
    macros["vCompOrderCells"] = str(ordered_cells)

    tests = pd.concat([data[experiment][0].assign(budget=budget_label(limit))
                       for experiment, limit, _ in SETS], ignore_index=True)
    tests = tests[tests["alg"].isin(baselines)]
    weakest = tests.loc[tests["gain_pct_mean"].idxmin()]
    composition_names = {"y": "image-dominant", "x": "balanced", "z": "data-dominant"}
    macros["vGainScenMin"] = f"{weakest['gain_pct_mean']:.1f}"
    macros["vGainScenMinBucket"] = str(int(weakest["bucket_index"]))
    macros["vGainScenMinComp"] = composition_names[weakest["composition"]]
    macros["vGainScenMinBaseline"] = SHORT[weakest["alg"]]
    macros["vGainScenMinBudget"] = weakest["budget"]
    macros["vGainScenMinWin"] = f"{weakest['win_rate_pct']:.1f}"
    macros["vTests"] = str(len(tests))
    macros["vTestsSigBetter"] = str(int((tests["p_holm"].lt(.05) & tests["gain_pct_mean"].gt(0)).sum()))
    macros["vTestsSigWorse"] = str(int((tests["p_holm"].lt(.05) & tests["gain_pct_mean"].lt(0)).sum()))
    macros["vHolmPMax"] = latex_sci(tests["p_holm"].max())
    return macros


# Scheduling-time sets (added 2026-11-22): 51p-54p time the schedulers on the seeds of 51-54; timing outputs are
# skipped while a set has no analysis.
TIMING_SETS = (("51p", 10, "Ten"), ("52p", 20, "Twenty"), ("53p", 30, "Thirty"), ("54p", 0, "NoCap"))
TIMING_ORDER = ("NHEFT", "Dep-Comp", "SDTS", "BPPTS", "PBTLA-w/o-RLS")
TIMING_BASE = {"NDep": "Dep-Comp", "NSDTS": "SDTS", "NBPPTS": "BPPTS", "NPBTLA": "PBTLA-w/o-RLS"}


def newest_timing_analysis(set_name, run_id):
    """Newest analysis of a scheduling-time set with this run id (written by 52p/analyze_results.py)."""
    for folder in sorted((EXPERIMENTS / set_name).glob(f"analysis_valid_*_id_{run_id}"), reverse=True):
        path = folder / "analysis_manifest.json"
        if path.is_file() and (folder / "timing_summary_overall.csv").is_file():
            manifest = json.loads(path.read_text(encoding="utf-8"))
            if manifest.get("run_id") == run_id and manifest.get("workflows"):
                return folder, manifest
    return None, None


def timing_outputs(run_id, output):
    """Scheduling time across the four budgets (added 2026-11-22), from each p set's newest analysis.

    51-52-53-44_timing.csv: per budget, every scheduler's median / p95 / max scheduling time of one workflow and
    its median time per task and candidate CPU; the median per-workflow ratio NHEFT / baseline; the share of
    workflows in which the makespan NHEFT saves exceeds its extra scheduling time (cost_benefit.csv, all buckets).
    paper_zh_timing_table.tex: median (p95) scheduling time per budget and scheduler, plus NHEFT / SDTS.
    Macros (cross-budget ranges; per-budget values come from the sets' own numbers.tex): vRtAllPerPairN/SDTSMin/Max,
    vRtAllRatioOthersMin/Max, vRtAllSavedShareMin/Max, vRtAllSavedMedSDTSMin/Max, vRtAllExtraMedSDTSMax,
    vRtMachine, vRtLogicalCPUs, vRtMemoryGB, vRtJava. Skipped (returns empty) while a set has no analysis.
    """
    found = {}
    for set_name, limit, word in TIMING_SETS:
        folder, manifest = newest_timing_analysis(set_name, run_id)
        if folder is None:
            print(f"{set_name}: no scheduling-time analysis with id {run_id}; timing outputs skipped", flush=True)
            return {}, {}
        found[set_name] = (folder, manifest, limit, word)
    rows, inputs, machines = [], {}, set()
    per_pair, others, shares, saved_sdts, extra_sdts = {}, [], [], [], []
    table_cells = {name: [] for name in TIMING_ORDER}
    ratio_sdts = []
    for set_name, (folder, manifest, limit, word) in found.items():
        overall = pd.read_csv(folder / "timing_summary_overall.csv").set_index("scheduler")
        cost = pd.read_csv(folder / "cost_benefit.csv")
        cost = cost[cost["bucket"].astype(str).eq("all")].set_index("comparison")
        for name in TIMING_ORDER:
            r = overall.loc[name]
            rows.append({"set": set_name, "budget": budget_label(limit), "item": name,
                         "median_s": float(r["median_s"]), "p95_s": float(r["p95_s"]), "max_s": float(r["max_s"]),
                         "us_per_task_candidate": float(r["median_us_per_task_candidate"])})
            per_pair.setdefault(name, []).append(float(r["median_us_per_task_candidate"]))
            table_cells[name].append(f"{float(r['median_s']):.3f} ({float(r['p95_s']):.3f})")
        for key, base in TIMING_BASE.items():
            ratio = float(overall.loc[f"ratio_{key}", "median_ratio"])
            share = float(cost.loc[key, "saved_exceeds_extra_pct"])
            rows.append({"set": set_name, "budget": budget_label(limit), "item": f"NHEFT/{base}",
                         "median_ratio": ratio, "saved_median_s": float(cost.loc[key, "saved_median"]),
                         "extra_median_s": float(cost.loc[key, "extra_median_s"]), "saved_exceeds_extra_pct": share})
            shares.append(share)
            if key == "NSDTS":
                ratio_sdts.append(ratio)
                saved_sdts.append(float(cost.loc[key, "saved_median"]))
                extra_sdts.append(float(cost.loc[key, "extra_median_s"]))
            else:
                others.append(ratio)
        machine = manifest.get("machine") or {}
        machines.add((machine.get("cpu"), machine.get("logical_cpus"), machine.get("memory_bytes"),
                      (manifest.get("java_version") or "").split("\n")[0]))
        files = [folder / "timing_summary_overall.csv", folder / "cost_benefit.csv"]
        inputs[set_name] = {"analysis": str(folder.relative_to(EXPERIMENTS)),
                            "files_sha256": {path.name: sha256(path) for path in files}}
    if len(machines) != 1:
        raise SystemExit(f"Stopped: the scheduling-time sets were measured on different machines: {sorted(machines)}")
    cpu, logical, memory, java = machines.pop()
    macros = {
        "vRtAllPerPairNMin": f"{min(per_pair['NHEFT']):.1f}", "vRtAllPerPairNMax": f"{max(per_pair['NHEFT']):.1f}",
        "vRtAllPerPairSDTSMin": f"{min(per_pair['SDTS']):.1f}", "vRtAllPerPairSDTSMax": f"{max(per_pair['SDTS']):.1f}",
        "vRtAllRatioOthersMin": f"{min(others):.1f}", "vRtAllRatioOthersMax": f"{max(others):.1f}",
        "vRtAllSavedShareMin": f"{min(shares):.1f}", "vRtAllSavedShareMax": f"{max(shares):.1f}",
        "vRtAllSavedMedSDTSMin": f"{min(saved_sdts):.1f}", "vRtAllSavedMedSDTSMax": f"{max(saved_sdts):.1f}",
        "vRtAllExtraMedSDTSMax": f"{max(extra_sdts):.2f}",
        "vRtMachine": str(cpu), "vRtLogicalCPUs": str(logical), "vRtMemoryGB": f"{int(memory) / 2**30:.0f}",
        "vRtJava": java.replace('"', "").replace("java version ", "").split()[0] if java else "",
    }
    pd.DataFrame(rows).round(6).to_csv(output / f"{EXPERIMENT}_timing.csv", index=False)
    budgets = ["10 CPU", "20 CPU", "30 CPU", "无 CPU 上限"]
    workflows = int(next(iter(found.values()))[1]["workflows"])
    lines = ["% Generated by experiments/50/analyze_results.py; scheduling time of 51p-54p (Chinese draft)",
             r"\begin{table}[t]", r"\centering",
             rf"\caption{{调度一个工作流所用时间的中位数（s），括号内为第 95 百分位；每种预算 {workflows:,} 个工作流。"
             r"最后一行为 NHEFT 与 SDTS 在同一个工作流上调度时间之比的中位数。}",
             r"\label{tab:runtime}", r"\scriptsize", r"\setlength{\tabcolsep}{4pt}",
             r"\begin{tabular}{@{}lcccc@{}}", r"\hline", "算法 & " + " & ".join(budgets) + r" \\", r"\hline"]
    for name in TIMING_ORDER:
        lines.append(" & ".join([name] + table_cells[name]) + r" \\")
    lines += [r"\hline", " & ".join(["NHEFT / SDTS"] + [f"{value:.2f}" for value in ratio_sdts]) + r" \\",
              r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_zh_timing_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return macros, inputs


TIMING_KEYS = {"NHEFT": "nheft", "Dep-Comp": "dep_comp", "SDTS": "sdts", "BPPTS": "bppts", "PBTLA-w/o-RLS": "pbtla"}


def timing_mean_outputs(run_id, output):
    """Mean scheduling time across the four budgets (added 2026-11-22), from the raw timing.csv of 51p-54p.

    The rest of the paper reports means (makespan, gain), so the scheduling time is also given as the mean over
    the workflows of each budget (warm-up rows left out, as in 52p/analyze_results.py). Ratios are ratios of the
    means. 51-52-53-44_timing_mean.csv and paper_zh_timing_table_mean.tex (mean scheduling time per budget and
    scheduler); macros vRtAllMeanRatioSDTS<Budget>, vRtAllMeanRatioOthersMin/Max, vRtAllMeanPerPairN/SDTSMin/Max
    (microseconds per task and candidate CPU, mean over workflows), vRtAllSavedMeanSDTSMin/Max (mean makespan saved
    against SDTS, cost_benefit.csv), vRtAllExtraMeanSDTSMax (largest mean extra scheduling time against SDTS).
    Added 2026-11-29 (scheduling time next to the makespan, same timed workflows): vRtAllMeanNMin/Max (NHEFT's mean
    scheduling time over the budgets, s), vRtAllShareMakespanNMin/Max (NHEFT's mean scheduling time as % of its mean
    makespan), vRtAllEndToEndSavedSDTSMin/Max (mean of SDTS's scheduling time + makespan minus NHEFT's, s) and
    vRtAllEarlierInclSchedSDTSMin/Max (% of workflows in which NHEFT's scheduling time + makespan is shorter than
    SDTS's); the CSV gets the matching columns. Skipped (returns empty) while a set has no analysis.
    timing_outputs (medians) is unchanged.
    """
    found = {}
    for set_name, limit, word in TIMING_SETS:
        folder, manifest = newest_timing_analysis(set_name, run_id)
        if folder is None:
            return {}
        found[set_name] = (folder, manifest, limit, word)
    rows, macros, cells = [], {}, {name: [] for name in TIMING_ORDER}
    pair, others, saved_sdts, extra_sdts = {"NHEFT": [], "SDTS": []}, [], [], []
    mean_n, share_n, e2e_sdts, earlier_sdts = [], [], [], []   # 2026-11-29
    for set_name, (folder, manifest, limit, word) in found.items():
        frames = []
        for scenario, source in sorted(manifest["inputs"].items()):
            frame = pd.read_csv(EXPERIMENTS.parent / source["run"] / "timing.csv")
            frames.append(frame[frame["warmup"].eq(0)])
        frame = pd.concat(frames, ignore_index=True)
        if len(frame) != int(manifest["workflows"]):
            raise SystemExit(f"Stopped: {set_name} has {len(frame)} timed workflows, its analysis {manifest['workflows']}")
        means = {name: float(frame[f"{key}_ms_time"].mean()) / 1000.0 for name, key in TIMING_KEYS.items()}
        # scheduling time next to the makespan of the same workflows (2026-11-29)
        total_n = frame["nheft_makespan"] + frame["nheft_ms_time"] / 1000.0
        total_s = frame["sdts_makespan"] + frame["sdts_ms_time"] / 1000.0
        share = 100.0 * means["NHEFT"] / float(frame["nheft_makespan"].mean())
        e2e = float((total_s - total_n).mean())
        earlier = 100.0 * float((total_n < total_s).mean())
        mean_n.append(means["NHEFT"])
        share_n.append(share)
        e2e_sdts.append(e2e)
        earlier_sdts.append(earlier)
        cost = pd.read_csv(folder / "cost_benefit.csv")
        cost = cost[cost["bucket"].astype(str).eq("all")].set_index("comparison")
        for name, key in TIMING_KEYS.items():
            per_pair = float((frame[f"{key}_ms_time"] * 1000.0 / (frame["tasks"] * frame["candidates"])).mean())
            row = {"set": set_name, "budget": budget_label(limit), "scheduler": name, "mean_s": means[name],
                   "mean_us_per_task_candidate": per_pair}
            if name == "NHEFT":
                row["share_of_mean_makespan_pct"] = share
            rows.append(row)
            cells[name].append(f"{means[name]:.3f}")
            if name in pair:
                pair[name].append(per_pair)
        for key, base in TIMING_BASE.items():
            ratio = means["NHEFT"] / means[base]
            row = {"set": set_name, "budget": budget_label(limit), "scheduler": f"NHEFT/{base}",
                   "ratio_of_means": ratio, "saved_mean_s": float(cost.loc[key, "saved_mean"]),
                   "extra_mean_s": means["NHEFT"] - means[base]}
            if key == "NSDTS":
                row["end_to_end_saved_mean_s"] = e2e
                row["earlier_incl_scheduling_pct"] = earlier
            rows.append(row)
            if key == "NSDTS":
                macros[f"vRtAllMeanRatioSDTS{word}"] = f"{ratio:.2f}"
                saved_sdts.append(float(cost.loc[key, "saved_mean"]))
                extra_sdts.append(means["NHEFT"] - means[base])
            else:
                others.append(ratio)
    macros.update({
        "vRtAllMeanRatioOthersMin": f"{min(others):.1f}", "vRtAllMeanRatioOthersMax": f"{max(others):.1f}",
        "vRtAllMeanPerPairNMin": f"{min(pair['NHEFT']):.1f}", "vRtAllMeanPerPairNMax": f"{max(pair['NHEFT']):.1f}",
        "vRtAllMeanPerPairSDTSMin": f"{min(pair['SDTS']):.1f}", "vRtAllMeanPerPairSDTSMax": f"{max(pair['SDTS']):.1f}",
        "vRtAllSavedMeanSDTSMin": f"{min(saved_sdts):.1f}", "vRtAllSavedMeanSDTSMax": f"{max(saved_sdts):.1f}",
        # three decimals, like Table 7 (0.120 - 0.065 = 0.055 must not print as 0.05); 2026-11-22
        "vRtAllExtraMeanSDTSMax": f"{max(extra_sdts):.3f}",
        # 2026-11-29: scheduling time next to the makespan (two significant digits below 1 %)
        "vRtAllMeanNMin": f"{min(mean_n):.2f}", "vRtAllMeanNMax": f"{max(mean_n):.2f}",
        "vRtAllShareMakespanNMin": f"{min(share_n):.2f}" if min(share_n) < 1 else f"{min(share_n):.1f}",
        "vRtAllShareMakespanNMax": f"{max(share_n):.2f}" if max(share_n) < 1 else f"{max(share_n):.1f}",
        "vRtAllEndToEndSavedSDTSMin": f"{min(e2e_sdts):.1f}", "vRtAllEndToEndSavedSDTSMax": f"{max(e2e_sdts):.1f}",
        "vRtAllEarlierInclSchedSDTSMin": f"{min(earlier_sdts):.1f}",
        "vRtAllEarlierInclSchedSDTSMax": f"{max(earlier_sdts):.1f}",
    })
    pd.DataFrame(rows).round(6).to_csv(output / f"{EXPERIMENT}_timing_mean.csv", index=False)
    budgets = ["10 CPU", "20 CPU", "30 CPU", "无 CPU 上限"]
    workflows = int(next(iter(found.values()))[1]["workflows"])
    lines = ["% Generated by experiments/50/analyze_results.py; mean scheduling time of 51p-54p (Chinese draft)",
             r"\begin{table}[t]", r"\centering",
             rf"\caption{{调度一个工作流所用的平均时间（s），每种预算 {workflows:,} 个工作流。}}",
             r"\label{tab:runtime}", r"\scriptsize", r"\setlength{\tabcolsep}{5pt}",
             r"\begin{tabular}{@{}lcccc@{}}", r"\hline", "算法 & " + " & ".join(budgets) + r" \\", r"\hline"]
    for name in TIMING_ORDER:
        lines.append(" & ".join([name] + cells[name]) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_zh_timing_table_mean.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    lines = ["% Generated by experiments/50/analyze_results.py; mean scheduling time of 51p-54p (English draft)",
             r"\begin{table}[t]", r"\centering",
             rf"\caption{{Mean time to schedule one workflow (s), {workflows:,} workflows per budget.}}",
             r"\label{tab:runtime}", r"\scriptsize", r"\setlength{\tabcolsep}{5pt}",
             r"\begin{tabular}{@{}lcccc@{}}", r"\hline",
             "Algorithm & " + " & ".join(["10 CPUs", "20 CPUs", "30 CPUs", "No limit"]) + r" \\", r"\hline"]
    for name in TIMING_ORDER:
        lines.append(" & ".join([name] + cells[name]) + r" \\")
    lines += [r"\hline", r"\end{tabular}", r"\end{table}"]
    (output / "paper_en_timing_table_mean.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return macros


def design_only_outputs():
    """Outputs that need no runs, written while RUNS_EXIST is False (5x series, 2026-12-10).

    analysis_design_valid_<timestamp>_<seed version>/ holds the scenario design outputs (51-52-53-44_scenario_design.csv,
    scenario_design_table_{en,zh}.tex), numbers.tex with their macros and vScenarioCount, and analysis_manifest.json
    (seed catalog and scenario files with SHA-256). The seed catalog is the default of 52/common_runner.py.
    """
    catalog_path = runner12.seed_catalog_path()
    scenarios, catalog_hash = runner12.load_seed_catalog(catalog_path)   # stops unless complete and screened from 51-54
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = HERE / f"analysis_design_valid_{stamp}_{runner12.seed_catalog_tag(catalog_path)}"
    output.mkdir(parents=False, exist_ok=False)
    macros = {"vScenarioCount": str(len(scenarios))}   # 5x (2026-12-11): 64, from the seed catalog
    macros.update(scenario_design_outputs(catalog_path, output))
    lines = [f"% Auto-generated by experiments/{EXPERIMENT}/analyze_results.py: scenario design only "
             f"(RUNS_EXIST = False; the runs of {', '.join(name for name, _, _ in SETS)} do not exist yet)"]
    lines += [rf"\newcommand{{\{key}}}{{{value}}}" for key, value in sorted(macros.items())]
    (output / "numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    files = [scenario_file(SETS[0][0], scenario) for scenario in sorted(scenarios)]   # 5x: the 64 scenarios
    manifest = {
        "experiment": EXPERIMENT, "design_only": True,
        "seed_catalog": str(catalog_path), "seed_catalog_sha256": catalog_hash,
        "scenario_files_sha256": {str(path.relative_to(EXPERIMENTS)): sha256(path) for path in files},
        "output_files": sorted([path.name for path in output.iterdir()] + ["analysis_manifest.json"]),
    }
    (output / "analysis_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{EXPERIMENT}: scenario design only (RUNS_EXIST = False); outputs: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--id", dest="run_id", required=RUNS_EXIST, type=runner12.run_id_value, metavar="ID",
                        help="Use the analyses of the runs with this id in 51, 52, 53 and 54")
    args = parser.parse_args()
    if not RUNS_EXIST:   # 5x series, 2026-12-10: only the outputs that need no runs
        design_only_outputs()
        return
    raise SystemExit("Stopped: the full analysis is not yet adapted to the 64 scenarios of the 5x series "
                     "(2026-12-11); only RUNS_EXIST = False works so far.")
    algorithms = analysis12.algorithm_set()   # DHEFT follows INCLUDE_DHEFT in analyze_results.py
    baselines = analysis12.baselines_of(algorithms)
    analyses, data, counts = {}, {}, set()
    for experiment, limit, _ in SETS:
        folder, manifest = newest_analysis(experiment, args.run_id, limit, algorithms)
        analyses[experiment] = (folder, manifest)
        data[experiment] = load_set(experiment, folder)
        counts.add(manifest["seed_count"])
        print(f"{experiment} ({budget_label(limit)}): {folder.name}", flush=True)
    if len(counts) != 1:
        raise SystemExit(f"Stopped: the analyses use different seed counts: {sorted(counts)}")
    seed_count = counts.pop()
    catalogs = {(manifest["seed_catalog"], manifest["seed_catalog_sha256"]) for _, manifest in analyses.values()}
    if len(catalogs) != 1:
        raise SystemExit(f"Stopped: the analyses use different seed catalogs: {sorted(catalogs)}")
    catalog_path, catalog_hash = catalogs.pop()

    # Same folder naming as the set analyses: analysis_valid_<timestamp>_<seed version>_id_<ID>.
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = HERE / f"analysis_valid_{stamp}_{runner12.seed_catalog_tag(catalog_path)}_id_{args.run_id}"
    output.mkdir(parents=False, exist_ok=False)
    summary = summarize(data, baselines)
    write_table(summary, baselines, output, seed_count)
    changes = budget_changes(data, list(algorithms))
    changes.drop(columns=["alg"]).round(4).to_csv(output / f"{EXPERIMENT}_budget_change.csv", index=False)
    top = top_bucket_rows(data, list(algorithms))
    write_top_bucket_table(top, list(algorithms), output)
    macros = paper_numbers(data, list(algorithms), baselines, changes, top)
    macros.update(paper_makespan_numbers(data, list(algorithms)))   # added 2026-11-21
    # added 2026-11-21: per-workflow gain distribution, win/tie/loss shares, critical-path decomposition
    paths = {}
    for experiment, (folder, _) in analyses.items():
        path = folder / f"{experiment}_critical_path.csv"
        if not path.is_file():
            raise SystemExit(f"Stopped: {path} is missing; rerun {experiment}/analyze_results.py first")
        paths[experiment] = pd.read_csv(path)
    macros.update(gain_distribution(data, baselines, output))
    macros.update(gain_shares(data, baselines, output))
    macros.update(outcome_numbers(summary))
    macros.update(baseline_range_numbers(summary, data, baselines))
    macros.update(critical_path_outputs(paths, list(algorithms), output))
    macros.update(explanation_outputs(data, paths, output))   # 2026-11-22: causes of two results in 5.2
    ablations, ablation_paths = {}, {}   # added 2026-11-21: NHEFT vs NHEFT-FR
    for experiment, (folder, _) in analyses.items():
        for kind, store in (("summary", ablations), ("critical_path", ablation_paths)):
            path = folder / f"{experiment}_ablation_{kind}.csv"
            if not path.is_file():
                raise SystemExit(f"Stopped: {path} is missing; rerun {experiment}/analyze_results.py first")
            store[experiment] = pd.read_csv(path)
    macros.update(ablation_outputs(ablations, ablation_paths, paths, output))
    plot_ablation_makespan(data, ablation_paths, output)   # 2026-11-21: absolute NHEFT vs NHEFT-FR
    versus = {}   # added 2026-11-21: NHEFT-FR vs each baseline
    for experiment, (folder, _) in analyses.items():
        path = folder / f"{experiment}_ablation_vs_baselines.csv"
        if not path.is_file():
            raise SystemExit(f"Stopped: {path} is missing; rerun {experiment}/analyze_results.py first")
        versus[experiment] = pd.read_csv(path)
    macros.update(ablation_versus_outputs(versus, baselines, output))
    macros.update(two_step_outputs(versus, ablations, analyses, output))   # 2026-12-10: report on bandwidth sharing
    macros.update(bucket_gain_numbers(data))   # 2026-12-10: report on bandwidth sharing
    macros.update(scenario_design_outputs(catalog_path, output, analyses))   # 2026-12-10: report on the evaluation
    timing_macros, timing_inputs = timing_outputs(args.run_id, output)   # 2026-11-22: 51p-54p
    macros.update(timing_macros)
    macros.update(timing_mean_outputs(args.run_id, output))   # 2026-11-22: means
    write_numbers(summary, output, seed_count, macros)
    plot_makespan_by_budget(data, list(algorithms), output)
    plot_makespan_vs_budget(data, list(algorithms), output)
    plot_budget_response(data, list(algorithms), output)
    plot_budget_response(data, list(algorithms), output, "budget_response_rows", row_scale=True)   # 2026-11-21
    plot_makespan_budget_by_bucket(data, list(algorithms), output)   # 2026-11-21, absolute values
    plot_makespan_budget_by_bucket(data, list(algorithms), output, "makespan_budget_by_bucket_flat", 2.6)   # 2026-11-22
    plot_makespan_budget_by_bucket(data, list(algorithms), output, "makespan_budget_by_bucket_low", 2.2,
                                   shared_ylabel=True)   # 2026-11-22
    plot_makespan_budget_by_bucket(data, list(algorithms), output, "makespan_candidate_cpus_by_bucket_low", 2.2,
                                   shared_ylabel=True, xlabel="Candidate CPUs")   # 2026-12-05, "CPU budget" renamed
    plot_makespan_budget_by_bucket(data, list(algorithms), output, "makespan_available_cpus_by_bucket_low", 2.2,
                                   shared_ylabel=True, xlabel="Available CPUs")   # 2026-12-05, baselines' word
    plot_gain_by_bucket(data, baselines, output)
    write_chinese_tables(summary, top, data, baselines, list(algorithms), output, seed_count)
    write_paper_zh(summary, top, macros, baselines, list(algorithms), output, seed_count)
    write_paper_en(summary, top, baselines, list(algorithms), output, seed_count)   # 2026-11-22: English draft
    write_paper_setup(analyses, data, output, seed_count)
    write_paper_example(output)
    write_paper_example_sharing(output)   # 2026-11-28: Fig. 1 of the fair-sharing paper
    configuration_inputs = write_setup_outputs(analyses, data, output, seed_count)
    write_motivation_example(output)

    inputs = {}
    for experiment, (folder, manifest) in analyses.items():
        files = [folder / f"{experiment}_statistical_summary.csv", folder / f"{experiment}_bucket_summary.csv",
                 folder / f"{experiment}_rows.csv"]
        inputs[experiment] = {"analysis": str(folder.relative_to(EXPERIMENTS)),
                              "available_vcpu_limit": manifest["available_vcpu_limit"],
                              "files_sha256": {str(path.relative_to(folder)): sha256(path) for path in files}}
    manifest = {
        "experiment": EXPERIMENT, "run_id": args.run_id,
        "sets": {experiment: budget_label(limit) for experiment, limit, _ in SETS},
        "seed_catalog": catalog_path, "seed_catalog_sha256": catalog_hash, "seed_count": seed_count,
        "algorithms": [SHORT[alg] for alg in algorithms],
        "comparisons": [f"{analysis12.METHOD}_vs_{baseline}_makespan" for baseline in baselines],
        "inputs": inputs,
        "frozen_configuration_inputs": configuration_inputs,
        "timing_inputs": timing_inputs,
        "output_files": sorted([path.name for path in output.iterdir()] + ["analysis_manifest.json"]),
    }
    (output / "analysis_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{EXPERIMENT}: analyzed {len(SETS)} CPU budgets ({seed_count} seeds per scenario; "
          f"{', '.join(SHORT[alg] for alg in algorithms)}); outputs: {output}")


if __name__ == "__main__":
    main()
