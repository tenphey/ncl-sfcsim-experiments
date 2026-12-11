#!/usr/bin/env python3
"""Analyze the six-algorithm runs of experiments 51-54 (2026-11-19).

Shared set analyzer of the 5x series, kept in the series folder 50 (2026-12-11; was 52/analyze_results.py). Each set
calls main(<set>) through its own analyze_results.py, e.g. .venv/bin/python 52/analyze_results.py --id 0001.

NOT YET ADAPTED to the 5x series (2026-12-11): this is still the 4x analyzer with the set numbers changed. It
assumes the 24 scenarios and three compositions of 08 (scenario_valid, scenario specs, figures); adapt it to the 64
scenarios eNN<a-h> before analyzing the 5x runs.

5x series (2026-12-10): copy of experiments/32/analyze_results.py with the set numbers changed;
the runner of this folder points at the seed catalog valid_seeds_500_path_ccr.json.

Shared analyzer of the 5x series (51 = 10 CPUs, 52 = 20, 53 = 30, 54 = no limit); copy of
experiments/12/analyze_results.py (itself adapted from 09), makespan only. Uses the runs with the given --id,
one per scenario (as in 09p); every scenario must have a complete run with that id, and all
runs must use the same seed count (--seeds of the runner). NHEFT is compared with Dep-Comp,
SDTS, BPPTS and PBTLA-w/o-RLS on the same seeds. All outputs go directly into one analysis folder.

DHEFT is analyzed only if INCLUDE_DHEFT (below) is set to True; by default it is False, so no DHEFT
column is read and no DHEFT result is written. Holm correction is per comparison, so the switch
changes no other p-value.

Usage, from experiments/:
    .venv/bin/python 52/analyze_results.py --id 0001
    (51-54 call main() of this file through their own analyze_results.py)
"""

import argparse
import hashlib
import importlib.util
import io
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
ROOT = EXPERIMENTS.parent


def load_module(name, path):
    """Load a script by file path (experiment folders are numbered, so they are not importable packages)."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# The 08 analyzer imports its own common_runner from 06; keep the two separate.
runner12 = load_module("experiment12_common_runner", HERE / "common_runner.py")
# 5x series (2026-12-11): shared helpers from experiments/common (copied from 08), so that no older experiment
# folder is imported.
common = load_module("experiments_common_analysis", EXPERIMENTS / "common" / "analysis_common.py")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, NullLocator

# 5x series (2026-12-11): the 64 scenarios eNN<letter>, NCCR bucket NN and (image size)/(data size) bucket <letter>.
SIZE_RATIO_LETTERS = "abcdefgh"
COMPOSITIONS = {letter: f"Image/data ({lower:.2f}, {upper:.2f}]"
                for letter, (_, lower, upper) in zip(SIZE_RATIO_LETTERS, common.BUCKET_SPECS)}


def scenario_specs():
    """The 64 scenarios of the 5x series, with the keys of 08's scenario_specs (composition = size-ratio letter)."""
    specs = []
    for index, (label, lower, upper) in enumerate(common.BUCKET_SPECS, start=1):
        for letter in SIZE_RATIO_LETTERS:
            specs.append({"scenario": f"e{index:02d}{letter}", "bucket_index": index, "bucket_label": label,
                          "lower": lower, "upper": upper, "composition": letter,
                          "composition_label": COMPOSITIONS[letter]})
    return specs


SPECS = {spec["scenario"]: spec for spec in scenario_specs()}
LABELS = {
    "dheft": "DHEFT",
    "nheft": "NHEFT",
    "dep_comp": "Dep-Comp (DAG-adapted)",
    "sdts": "SDTS (adapted)",
    "bppts": "BPPTS (container-adapted)",
    "pbtla": "PBTLA-w/o-RLS (adapted)",
}
# DHEFT, NHEFT and Dep-Comp keep their 08/09 colors; each line also has its own marker.
COLORS = {"dheft": common.DARK, "nheft": common.WASEDA_RED, "dep_comp": "#2166AC",
          "sdts": "#EB6834", "bppts": "#9085E9", "pbtla": common.GREEN}
STYLES = {"dheft": "o-", "nheft": "o-", "dep_comp": "D-", "sdts": "^-", "bppts": "v-", "pbtla": "P-"}
ALL_ALGORITHMS = tuple(LABELS)
METHOD = "nheft"
OPTIONAL = "dheft"
# DHEFT switch (also used by 50/analyze_results.py).
#   False (default): DHEFT is ignored completely; no DHEFT column is read, no DHEFT result is written.
#   True: DHEFT is analyzed with the other algorithms (for group presentations only).
INCLUDE_DHEFT = False
SHORT_LABELS = {"dheft": "DHEFT", "nheft": "NHEFT", "dep_comp": "Dep-Comp", "sdts": "SDTS",
                "bppts": "BPPTS", "pbtla": "PBTLA-w/o-RLS"}
PRINT_FONT = 8          # figures are drawn at print size (Springer LN text width 12.2 cm)
PRINT_SMALL_FONT = 7
PRINT_WIDTH_IN = 4.8
PRINT_NHEFT_LINE_WIDTH = 1.1  # Half the previous 2.2-pt width; retain marker size.


def algorithm_set():
    return tuple(alg for alg in ALL_ALGORITHMS if INCLUDE_DHEFT or alg != OPTIONAL)


def baselines_of(algorithms):
    return tuple(alg for alg in algorithms if alg != METHOD)
ALGORITHM_METRICS = ("makespan", "slr", "vcpus", "hosts", "instances",
                     "image_dl_total", "image_from_repo", "image_from_host")
IMAGE_METRICS = ("image_dl_total", "image_from_repo", "image_from_host")
EXTRA_COLUMNS = ["dep_comp_capacity_fallbacks", *runner12.PBTLA_STAT_FIELDS]
RATIO_METRIC = f"makespan_ratio_vs_{METHOD}"
RATIOS = list(runner12.RATIO_FIELDS)
KEYS = ["scenario", "seed"]
RUNTIME_KEYS = ("data_revision", "git_commit", "sources_sha256", "source_diff_sha256", "classes_sha256",
                "libraries_sha256", "runner_sha256")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def budget_label(limit):
    return f"{limit} CPUs" if limit else "No CPU limit"   # same wording as 50/analyze_results.py


def run_manifest(run):
    path = run / "run_manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def select_runs(experiment_dir, names, run_id, cohorts, catalog_hash, limit):
    """One complete run per scenario with this id; all runs must use the same seed count."""
    selected, problems = {}, []
    for name in names:
        runs = sorted(path for path in (experiment_dir / name).glob(f"run_*_id_{run_id}") if path.is_dir())
        if not runs:
            problems.append(f"{name}: no run with id {run_id}")
            continue
        run = runs[-1]
        manifest = run_manifest(run)
        if manifest.get("complete") is not True:
            problems.append(f"{name}: {run.name} is not complete")
            continue
        count = manifest.get("seed_count")
        if (manifest.get("seed_catalog_sha256") != catalog_hash or manifest.get("experiment") != name
                or manifest.get("available_vcpu_limit") != limit
                or not isinstance(count, int) or manifest.get("seeds_used") != cohorts[name]["seeds"][:count]):
            problems.append(f"{name}: {run.name} does not match the seed catalog or the CPU budget")
            continue
        selected[name] = (run, count)
    if problems:
        raise SystemExit("Stopped:\n  " + "\n  ".join(problems))
    counts = {count for _, count in selected.values()}
    if len(counts) != 1:
        raise SystemExit(f"Stopped: the runs with id {run_id} use different seed counts: {sorted(counts)}")
    return {name: run for name, (run, _) in selected.items()}, counts.pop()


def metric_columns(algorithms):
    return [f"{alg}_{metric}" for alg in algorithms for metric in ALGORITHM_METRICS]


def scenario_valid(frame, spec):
    """5x series (2026-12-11): a row is valid if its NCCR lies in the scenario's NCCR bucket, (lower, upper]. The
    (image size)/(data size) bucket is fixed by the seed catalog, which 52/common_runner.py checks before any run
    (check_size_records), and every run re-checks CCR/IDR/NCCR against the catalog; the rows carry no sizes.
    """
    return frame["nccr_total"].gt(spec["lower"]) & frame["nccr_total"].le(spec["upper"])


def checked_frame(raw, path, name, limit, cohort, seeds, algorithms):
    columns = metric_columns(algorithms)
    frame = pd.read_csv(io.BytesIO(raw), float_precision="round_trip")
    numeric = RATIOS + columns + EXTRA_COLUMNS
    required = KEYS + numeric + ["status", "return_code"]
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing columns {sorted(missing)} in {path}")
    if (frame["seed"].tolist() != seeds or not frame["scenario"].eq(name).fillna(False).all()
            or not frame["status"].eq("ok").fillna(False).all() or not frame["return_code"].eq(0).all()):
        raise ValueError(f"Expected the same {len(seeds)} successful scenario/seed rows: {path}")
    values = frame[numeric].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(values.to_numpy(dtype=float)).all() or (values < 0).any().any():
        raise ValueError(f"Non-finite or negative metrics: {path}")
    frame[numeric] = values
    for alg in algorithms:
        cpu = frame[f"{alg}_vcpus"]
        if (not cpu.ge(1).all() or (limit and not cpu.le(limit).all()) or not cpu.mod(1).eq(0).all()
                or not frame[f"{alg}_makespan"].gt(0).all()):
            raise ValueError(f"Invalid {alg} CPU count or makespan: {path}")
    frame["scenario_valid"] = scenario_valid(frame, SPECS[name])
    expected = [tuple(cohort["selected_input_metrics"][str(seed)][key] for key in RATIOS) for seed in seeds]
    if not frame["scenario_valid"].all() or not np.array_equal(frame[RATIOS].to_numpy(), expected):
        raise ValueError(f"{name}: recorded input metrics differ from the screened cohort: {path}")
    return frame[KEYS + RATIOS + columns + ["scenario_valid"] + EXTRA_COLUMNS]


def load_scenario(name, run, limit, cohort, seeds, algorithms):
    csv_path = run / f"{name}_results.csv"
    raw = csv_path.read_bytes()
    frame = checked_frame(raw, csv_path, name, limit, cohort, seeds, algorithms)
    manifest = run_manifest(run)
    provenance = {
        "run": str(run.relative_to(ROOT)),
        "csv_sha256": sha256(raw),
        **{key: manifest[key] for key in RUNTIME_KEYS if key in manifest},
    }
    return frame, provenance


def summarize(spec, rows, algorithms):
    row = {**spec, "data_status": "ok", "raw_rows": len(rows), "ok_rows": len(rows),
           "valid_rows": int(rows["scenario_valid"].sum())}
    name = spec["scenario"]
    method = rows[f"{METHOD}_makespan"]
    for alg in algorithms:
        makespan = rows[f"{alg}_makespan"]
        common.add_distribution(row, f"{alg}_makespan", makespan, f"{name}:{alg}:makespan")
        if alg != METHOD:
            common.add_distribution(row, f"{alg}_{RATIO_METRIC}", makespan / method, f"{name}:{alg}:{RATIO_METRIC}")
        for metric in IMAGE_METRICS:
            row[f"{alg}_{metric}_mean"] = float(rows[f"{alg}_{metric}"].mean())
    for column in EXTRA_COLUMNS:
        row[f"{column}_mean"] = float(rows[column].mean())

    comparisons = []
    for baseline in baselines_of(algorithms):
        a = rows[f"{METHOD}_makespan"].to_numpy(dtype=float)
        b = rows[f"{baseline}_makespan"].to_numpy(dtype=float)
        comparison = f"{METHOD}_vs_{baseline}_makespan"
        wins = a < b
        result = {
            **spec, "comparison": comparison, "method": LABELS[METHOD],
            "baseline": LABELS[baseline], "metric": "makespan",
            "win_count": int(wins.sum()), "tie_count": int((a == b).sum()),
            "loss_count": int((a > b).sum()), "win_rate_pct": float(wins.mean() * 100.0),
            **common.wilcoxon_summary(b, a),
        }
        common.add_distribution(result, "gain_pct", (b - a) / b * 100.0, f"{name}:{comparison}:gain")
        common.add_distribution(result, "ratio", b / a, f"{name}:{comparison}:ratio")
        comparisons.append(result)
    return row, comparisons


def bucket_summary(scenarios, algorithms):
    means = ([f"{alg}_makespan_mean" for alg in algorithms]
             + [f"{alg}_{RATIO_METRIC}_mean" for alg in algorithms if alg != METHOD])
    grouped = scenarios.groupby(["bucket_index", "bucket_label"], sort=True)
    return grouped[means].mean().assign(
        n_available_compositions=grouped["composition"].nunique(),
        valid_rows=grouped["valid_rows"].sum(),
    ).reset_index()


def write_summary(frame, output, stem, title, columns=None, note=None):
    frame.to_csv(output / f"{stem}.csv", index=False)
    display = frame.round(4)
    for key in ("p_raw", "p_holm"):
        if key in frame:
            display[key] = frame[key].map(lambda x: f"{x:.3g}" if pd.notna(x) else "")
    common.write_markdown(display, output / f"{stem}.md", title, columns, note)


def plot_scenario_lines(scenarios, output, metric, ylabel, stem, preview, algorithms):
    fig, axes = plt.subplots(1, 3, figsize=(18, 5), sharex=True)
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    for ax, composition in zip(axes, COMPOSITION_ORDER):
        part = scenarios[scenarios["composition"].eq(composition)].set_index("bucket_index").reindex(x)
        for alg in algorithms:
            ax.plot(x, part[f"{alg}_{metric}_mean"], STYLES[alg], linewidth=2, label=LABELS[alg], color=COLORS[alg])
        ax.set_title(COMPOSITIONS[composition])
        ax.set_xticks(x, [bucket for bucket, _, _ in common.BUCKET_SPECS], rotation=45, ha="right")
        ax.set_xlabel("NCCR bucket")
        ax.set_ylabel(ylabel)
        ax.grid(axis="y", linestyle=":", alpha=.45)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, 1), ncol=len(algorithms),
               title="Preview" if preview else None)
    common.save_figure(fig, output, stem)


def plot_overview(buckets, output, stem, preview, algorithms):
    if buckets.empty:
        return
    x = np.arange(len(buckets))
    fig, makespan = plt.subplots(figsize=common.OVERVIEW_FIGSIZE)
    for alg in algorithms:
        makespan.plot(x, buckets[f"{alg}_makespan_mean"], STYLES[alg], color=COLORS[alg],
                      label=LABELS[alg], linewidth=common.OVERVIEW_LINE_WIDTH)
    makespan.set_ylabel("Mean makespan", fontsize=16)
    makespan.set_ylim(bottom=0)
    makespan.set_xticks(x, buckets["bucket_label"], fontsize=12)
    makespan.grid(axis="y", linestyle=":", alpha=.45)
    makespan.legend(loc="lower center", bbox_to_anchor=(.5, 1.02), ncol=3,
                    title="Preview: available compositions only" if preview else None)
    common.save_figure(fig, output, stem)


def plot_gain_win(statistics, output, baseline, preview):
    comparison = statistics[statistics["comparison"].eq(f"{METHOD}_vs_{baseline}_makespan")]
    fig, (gain, win) = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    colors = {"x": "#2166AC", "y": "#B55400", "z": "#0B7F5B"}   # each composition keeps its color
    for composition in COMPOSITION_ORDER:
        part = comparison[comparison["composition"].eq(composition)].set_index("bucket_index").reindex(x)
        gain.plot(x, part["gain_pct_mean"], "o-", label=COMPOSITIONS[composition], color=colors[composition])
        win.plot(x, part["win_rate_pct"], "s-", color=colors[composition])
    gain.axhline(0, color="#777777", linewidth=.8)
    gain.set_title(f"NHEFT vs {LABELS[baseline]}" + (" (preview)" if preview else ""))
    gain.set_ylabel("Mean makespan gain (%)")
    gain.legend(loc="best")
    win.set_ylabel("Makespan win rate (%)")
    win.set_ylim(0, 105)
    win.set_xticks(x, [bucket for bucket, _, _ in common.BUCKET_SPECS], rotation=35, ha="right")
    win.set_xlabel("NCCR bucket")
    for ax in (gain, win):
        ax.grid(axis="y", linestyle=":", alpha=.45)
    common.save_figure(fig, output, f"{METHOD}_vs_{baseline}_gain_win_rate")


def plot_order(algorithms):
    """NHEFT first, so it leads the legend; it is also drawn last, on top of the other lines."""
    return [METHOD] + [alg for alg in algorithms if alg != METHOD]


def plot_makespan_line(ax, x, values, alg):
    if alg == METHOD:
        ax.plot(x, values, STYLES[alg], color=COLORS[alg], label=SHORT_LABELS[alg],
                linewidth=PRINT_NHEFT_LINE_WIDTH, markersize=4.2, zorder=5)
    else:
        ax.plot(x, values, STYLES[alg], color=COLORS[alg], label=SHORT_LABELS[alg],
                linewidth=1.1, markersize=3.2, zorder=3)


def makespan_axis(ax, low, high):
    """Log scale (makespan spans about 40 to 2,300 s) with plain tick labels."""
    ax.set_yscale("log")
    ax.set_ylim(low * 0.9, high * 1.12)
    ticks = [t for t in (20, 50, 100, 200, 500, 1000, 2000, 5000, 10000) if low * 0.9 <= t <= high * 1.12]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_yticklabels([f"{t:,}" for t in ticks])


# All figures and tables: compositions ordered by the image share of communication, high to low.
COMPOSITION_ORDER = ("y", "x", "z")
COMPOSITION_TICKS = ("Image-\ndominant", "Balanced", "Data-\ndominant")
COMPOSITION_TICKS_SHORT = ("Image\ndom.", "Bal.", "Data\ndom.")
COMPOSITION_AXIS = "Image share (high → low)"


def bucket_log_axis(ax, low, high):
    """Log scale with plain, round tick labels that also work for narrow ranges (e.g. 112 to 126 s)."""
    ax.set_yscale("log")
    lo, hi = low * 0.93, high * 1.07
    ax.set_ylim(lo, hi)
    mantissas = (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8)
    candidates = sorted({round(m * 10 ** e, 6) for e in range(0, 6) for m in mantissas})
    ticks = [t for t in candidates if lo <= t <= hi]
    while len(ticks) > 5:
        ticks = ticks[::2]
    if len(ticks) < 2:
        ticks = sorted(set(ticks) | {t for t in (float(f"{low:.2g}"), float(f"{high:.2g}")) if lo <= t <= hi})
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_yticklabels([f"{t:,.0f}" for t in ticks])


def bucket_makespans(scenarios, bucket, algorithms):
    part = scenarios[scenarios["bucket_index"].eq(bucket)].set_index("composition").reindex(COMPOSITION_ORDER)
    return {alg: part[f"{alg}_makespan_mean"].to_numpy(dtype=float) for alg in algorithms}


def plot_bucket_makespan(scenarios, output, algorithms, limit, preview):
    """One figure per NCCR bucket: mean makespan against the composition (image share high to low)."""
    x = np.arange(len(COMPOSITION_ORDER))
    for bucket, (label, _, _) in enumerate(common.BUCKET_SPECS, start=1):
        values = bucket_makespans(scenarios, bucket, algorithms)
        finite = np.concatenate(list(values.values()))
        finite = finite[np.isfinite(finite)]
        if finite.size == 0:
            continue
        fig, ax = plt.subplots(figsize=(PRINT_WIDTH_IN / 2, 2.75))
        for alg in plot_order(algorithms):
            plot_makespan_line(ax, x, values[alg], alg)
        bucket_log_axis(ax, finite.min(), finite.max())
        ax.set_xticks(x, COMPOSITION_TICKS)
        ax.set_xlim(-0.3, len(x) - 0.7)
        ax.tick_params(labelsize=PRINT_SMALL_FONT)
        ax.set_xlabel(COMPOSITION_AXIS, fontsize=PRINT_FONT)
        ax.set_ylabel("Mean makespan (s)", fontsize=PRINT_FONT)
        ax.set_title(f"NCCR bucket {bucket} {label}, {budget_label(limit)}" + (" (preview)" if preview else ""),
                     fontsize=PRINT_SMALL_FONT)
        ax.grid(axis="y", linestyle=":", alpha=.45)
        handles, labels = ax.get_legend_handles_labels()
        fig.legend(handles, labels, fontsize=PRINT_SMALL_FONT, ncol=2, frameon=False, loc="lower center",
                   bbox_to_anchor=(.5, .98), handlelength=2.0, columnspacing=1.0)
        common.save_figure(fig, output, f"makespan_bucket{bucket}")


def plot_bucket_grid(scenarios, output, algorithms, limit, preview):
    """The eight per-bucket figures in one print-size figure (2 x 4 panels, each with its own y range)."""
    fig, axes = plt.subplots(2, 4, figsize=(PRINT_WIDTH_IN, 3.9), sharex=True)
    x = np.arange(len(COMPOSITION_ORDER))
    for ax, (bucket, (label, _, _)) in zip(axes.flat, enumerate(common.BUCKET_SPECS, start=1)):
        values = bucket_makespans(scenarios, bucket, algorithms)
        finite = np.concatenate(list(values.values()))
        finite = finite[np.isfinite(finite)]
        ax.set_title(f"Bucket {bucket} {label}", fontsize=PRINT_SMALL_FONT - 0.5)
        if finite.size == 0:
            continue
        for alg in plot_order(algorithms):
            plot_makespan_line(ax, x, values[alg], alg)
        bucket_log_axis(ax, finite.min(), finite.max())
        ax.set_xticks(x, COMPOSITION_TICKS_SHORT)
        ax.set_xlim(-0.3, len(x) - 0.7)
        ax.tick_params(labelsize=PRINT_SMALL_FONT - 1)
        ax.grid(axis="y", linestyle=":", alpha=.45)
    for ax in axes[:, 0]:
        ax.set_ylabel("Mean makespan (s)", fontsize=PRINT_SMALL_FONT)
    fig.supxlabel(COMPOSITION_AXIS, fontsize=PRINT_SMALL_FONT, y=0.045)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99),
               ncol=len(algorithms) if len(algorithms) <= 5 else 3, fontsize=PRINT_SMALL_FONT, frameon=False,
               handlelength=2.0, columnspacing=1.0,
               title=budget_label(limit) + (", preview" if preview else ""), title_fontsize=PRINT_SMALL_FONT)
    common.save_figure(fig, output, "makespan_by_bucket")


def plot_composition_makespan(scenarios, output, algorithms, limit, preview):
    """Print-size figure: mean makespan per NCCR bucket, NHEFT highlighted, one panel per composition."""
    fig, axes = plt.subplots(1, 3, figsize=(PRINT_WIDTH_IN, 2.15), sharex=True, sharey=True)
    x = np.arange(1, len(common.BUCKET_SPECS) + 1)
    titles = {"x": "Balanced", "y": "Image-dominant", "z": "Data-dominant"}
    values = []
    for ax, composition in zip(axes, COMPOSITION_ORDER):
        part = scenarios[scenarios["composition"].eq(composition)].set_index("bucket_index").reindex(x)
        for alg in plot_order(algorithms):
            series = part[f"{alg}_makespan_mean"]
            values.extend(series.dropna().tolist())
            plot_makespan_line(ax, x, series, alg)
        ax.set_title(titles[composition], fontsize=PRINT_FONT)
        ax.set_xticks(x)
        ax.set_xlabel("NCCR bucket", fontsize=PRINT_FONT)
        ax.grid(axis="y", linestyle=":", alpha=.45)
    for ax in axes:
        makespan_axis(ax, min(values), max(values))
        ax.tick_params(labelsize=PRINT_SMALL_FONT)
    axes[0].set_ylabel("Mean makespan (s)", fontsize=PRINT_FONT)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .99), ncol=len(algorithms),
               fontsize=PRINT_SMALL_FONT, frameon=False, handlelength=2.0, columnspacing=1.0,
               title=(f"{budget_label(limit)}" + (", preview" if preview else "")),
               title_fontsize=PRINT_SMALL_FONT)
    common.save_figure(fig, output, "makespan_by_composition")


def write_latex(statistics, output, experiment, baseline, limit, seed_count):
    detail = statistics[statistics["comparison"].eq(f"{METHOD}_vs_{baseline}_makespan")].set_index("scenario")
    name = {"dep_comp": "DAG-adapted Dep-Comp", "sdts": "adapted SDTS", "bppts": "container-adapted BPPTS",
            "pbtla": "adapted PBTLA-w/o-RLS"}.get(baseline, LABELS[baseline])
    lines = [
        f"% Auto-generated by experiments/{experiment}/analyze_results.py",
        r"\begin{table}[t]", r"\centering",
        rf"\caption{{Paired per-seed NHEFT makespan gains over {name} ({budget_label(limit)}, "
        rf"{seed_count} seeds per scenario).}}",
        rf"\label{{tab:nheft_{baseline}_statistics_{experiment}}}",
        r"\scriptsize", r"\resizebox{\columnwidth}{!}{%",
        r"\begin{tabular}{@{}l|cc|cc|cc@{}}", r"\hline",
        r"& \multicolumn{2}{c|}{Image-dominant} & \multicolumn{2}{c|}{Balanced}"
        r" & \multicolumn{2}{c}{Data-dominant} \\",
        r"\cline{2-7}",
        r"NCCR bucket & Gain $\pm$ SD & 95\% CI & Gain $\pm$ SD & 95\% CI & Gain $\pm$ SD & 95\% CI \\",
        r"\hline",
    ]
    for index, (bucket, _, _) in enumerate(common.BUCKET_SPECS, start=1):
        cells = [bucket]
        for composition in COMPOSITION_ORDER:
            row = detail.loc[f"e{index:02d}{composition}"]
            sd = "--" if pd.isna(row["gain_pct_sd"]) else f"{row['gain_pct_sd']:.2f}"
            gain = f"{row['gain_pct_mean']:.2f}" + r"$\pm$" + sd
            if row["p_holm"] < .05:
                gain += r"$^{*}$"
            cells.extend([gain, f"[{row['gain_pct_ci95_low']:.2f}, {row['gain_pct_ci95_high']:.2f}]"])
        lines.append(" & ".join(cells) + r" \\")
    lines += [
        r"\hline", r"\end{tabular}", r"}", r"\vspace{1mm}",
        r"\parbox{\columnwidth}{\raggedright\scriptsize\textit{Note:} Gains are calculated"
        r" per seed and reported as mean $\pm$ SD (\%). Brackets show 95\% bootstrap CIs."
        r" $^{*}$Significant after Holm correction across the 24 paired Wilcoxon tests.}",
        r"\end{table}",
    ]
    (output / f"{METHOD}_vs_{baseline}_statistical_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


# Log labels of the critical-path blocks printed by BaseVNFSchedulingAlgorithm.printCriticalPathSummary.
CP_LABELS = {"dheft": "DHEFT", "nheft": "NHEFT", "dep_comp": "DEP-COMP", "sdts": "SDTS", "bppts": "BPPTS",
             "pbtla": "PBTLA"}
CP_PARTS = ("cp_exec", "cp_data", "cp_image", "cp_cpu")


def critical_path_rows(name, run, seeds, frame, algorithms):
    """Critical-path decomposition per seed and algorithm, read from the seed logs (added 2026-11-21).

    The simulator prints each algorithm's actual critical path ([<LABEL>-CP] rows): from the exit task back
    along the predecessor whose data arrive last. For every task on it, the time since its predecessor
    finished splits exactly into data transfer (com), image wait max(0, dlFinish - arrival) and CPU wait
    max(0, start - max(arrival, dlFinish)), where arrival = predecessor finish + com; with the execution
    times these four parts add up to the makespan. The logged SUMMARY totalWait is only the CPU wait.
    """
    import re
    pattern = re.compile(r"(\w+)=(\S+)")
    labels = {f"[{CP_LABELS[alg]}-CP] #": alg for alg in algorithms}
    makespans = frame.set_index("seed")
    rows = []
    for seed in seeds:
        parts = {alg: dict.fromkeys(CP_PARTS, 0.0) | {"cp_tasks": 0} for alg in algorithms}
        with open(run / "logs" / f"seed_{seed}.log", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if "-CP] #" not in line:
                    continue
                alg = next((a for prefix, a in labels.items() if line.startswith(prefix)), None)
                if alg is None:
                    continue
                v = {key: value for key, value in pattern.findall(line)}
                com, arrival, ready = float(v["com"]), float(v["arrival"]), float(v["dlFinish"])
                start, finish = float(v["start"]), float(v["finish"])
                part = parts[alg]
                part["cp_exec"] += max(0.0, finish - start)
                part["cp_data"] += com
                part["cp_image"] += max(0.0, ready - arrival)
                part["cp_cpu"] += max(0.0, start - max(arrival, ready))
                part["cp_tasks"] += 1
        for alg, part in parts.items():
            if part["cp_tasks"] == 0:
                raise ValueError(f"{name} seed {seed}: no {CP_LABELS[alg]} critical path in the log")
            makespan = float(makespans.at[seed, f"{alg}_makespan"])
            residual = makespan - sum(part[key] for key in CP_PARTS)
            rows.append({"scenario": name, "seed": seed, "alg": alg, "makespan": makespan, **part,
                         "residual": residual})
    return pd.DataFrame(rows)


def write_critical_path(paths, output, experiment, title, setting, algorithms):
    paths.to_csv(output / f"{experiment}_critical_path.csv", index=False)
    summary = paths.groupby(["scenario", "alg"], sort=False)[["makespan", *CP_PARTS]].mean().reset_index()
    summary["algorithm"] = summary["alg"].map(SHORT_LABELS)
    summary.drop(columns=["alg"]).to_csv(output / f"{experiment}_critical_path_summary.csv", index=False)
    common.write_markdown(summary.drop(columns=["alg"]).round(3), output / f"{experiment}_critical_path_summary.md",
                         f"{title} critical-path decomposition ({setting})",
                         note="Means over the seeds of each scenario (s). cp_exec: execution, cp_data: dependency "
                         "data transfer, cp_image: waiting for the image after the data arrived, cp_cpu: waiting "
                         "for the CPU after data and image were ready. The four parts add up to the makespan "
                         f"(largest absolute residual over all seeds: {paths['residual'].abs().max():.4f} s).")


def fr_comparisons(spec, rows, baselines):
    """NHEFT-FR (DHEFT in the code) against each external baseline (added 2026-11-21).

    Same fields as the comparisons of summarize(), with NHEFT-FR in place of NHEFT. Both sides transfer images at a
    fixed rate, so the gain measures the scheduler's decisions (priority, image sources, CPU choice by earliest
    finish including the image arrival); NHEFT vs NHEFT-FR measures the residual-bandwidth planning on top.
    """
    name, results = spec["scenario"], []
    a = rows[f"{OPTIONAL}_makespan"].to_numpy(dtype=float)
    for baseline in baselines:
        b = rows[f"{baseline}_makespan"].to_numpy(dtype=float)
        comparison = f"{OPTIONAL}_vs_{baseline}_makespan"
        wins = a < b
        result = {
            **spec, "comparison": comparison, "method": "NHEFT-FR", "baseline": LABELS[baseline],
            "metric": "makespan", "win_count": int(wins.sum()), "tie_count": int((a == b).sum()),
            "loss_count": int((a > b).sum()), "win_rate_pct": float(wins.mean() * 100.0),
            **common.wilcoxon_summary(b, a),
        }
        common.add_distribution(result, "gain_pct", (b - a) / b * 100.0, f"{name}:{comparison}:gain")
        common.add_distribution(result, "ratio", b / a, f"{name}:{comparison}:ratio")
        results.append(result)
    return results


def write_ablation(names, selected, cohorts, seed_count, limit, output, experiment, title, setting):
    """Ablation (added 2026-11-21): NHEFT against NHEFT-FR, the same scheduler (priority, image sources, CPU choice
    by earliest finish) with serial fixed-rate transfers (each host sends or receives one image at a time at the
    path bottleneck rate). NHEFT-FR is DHEFT in the code; every seed already runs it, independently of
    INCLUDE_DHEFT. Writes <set>_ablation_summary.csv/.md (per scenario: gain, win/tie/loss, Wilcoxon, Holm over
    this set's scenarios) and <set>_ablation_critical_path.csv (NHEFT-FR's critical-path decomposition).
    """
    pair = (METHOD, OPTIONAL)
    rows, paths = [], []
    for name in names:
        run, seeds = selected[name], cohorts[name]["seeds"][:seed_count]
        path = run / f"{name}_results.csv"
        frame = checked_frame(path.read_bytes(), path, name, limit, cohorts[name], seeds, pair)
        rows.extend(summarize(SPECS[name], frame, pair)[1])
        paths.append(critical_path_rows(name, run, seeds, frame, (OPTIONAL,)))
    ablation = pd.DataFrame(rows)
    ablation["p_holm"] = common.holm_adjust(ablation["p_raw"])
    ablation.to_csv(output / f"{experiment}_ablation_summary.csv", index=False)
    common.write_markdown(ablation[["scenario", "gain_pct_mean", "win_rate_pct", "win_count", "tie_count",
                                   "loss_count", "p_raw", "p_holm"]].round(4),
                         output / f"{experiment}_ablation_summary.md",
                         f"{title} ablation: NHEFT against NHEFT-FR ({setting})",
                         note="NHEFT-FR = the same scheduler with serial fixed-rate transfers (DHEFT in the code). "
                         "Gain = (NHEFT-FR - NHEFT) / NHEFT-FR per seed, averaged; Wilcoxon signed-rank test on the "
                         "paired makespans; Holm correction across the scenarios of this set.")
    pd.concat(paths, ignore_index=True).to_csv(output / f"{experiment}_ablation_critical_path.csv", index=False)

    # Added 2026-11-21: NHEFT-FR against each external baseline, paired on the same seeds; Holm per comparison
    # across this set's scenarios, as in <set>_statistical_summary.
    externals = baselines_of(algorithm_set())
    versus = []
    for name in names:
        run, seeds = selected[name], cohorts[name]["seeds"][:seed_count]
        path = run / f"{name}_results.csv"
        frame = checked_frame(path.read_bytes(), path, name, limit, cohorts[name], seeds, (OPTIONAL, *externals))
        versus.extend(fr_comparisons(SPECS[name], frame, externals))
    versus = pd.DataFrame(versus)
    versus["p_holm"] = versus.groupby("comparison")["p_raw"].transform(common.holm_adjust)
    versus.to_csv(output / f"{experiment}_ablation_vs_baselines.csv", index=False)
    common.write_markdown(versus[["scenario", "baseline", "gain_pct_mean", "win_rate_pct", "win_count", "tie_count",
                                 "loss_count", "p_raw", "p_holm"]].round(4),
                         output / f"{experiment}_ablation_vs_baselines.md",
                         f"{title} ablation: NHEFT-FR against each baseline ({setting})",
                         note="NHEFT-FR = NHEFT's scheduler with serial fixed-rate transfers (DHEFT in the code). "
                         "Gain = (baseline - NHEFT-FR) / baseline per seed, averaged; Wilcoxon signed-rank test on "
                         "the paired makespans; Holm correction per baseline across the scenarios of this set.")


def analyze(experiment, names, run_id, output_dir=None, *, catalog_path=None):
    algorithms = algorithm_set()
    baselines = baselines_of(algorithms)
    experiment_dir = EXPERIMENTS / experiment
    preview = len(names) != len(SPECS)
    configs = {name: runner12.read_props(experiment_dir / name / f"b{name[1:]}.properties")
               for name in names}
    limits = {int(config.get("available_vcpu_limit", "0")) for config in configs.values()}
    if len(limits) != 1:
        raise ValueError(f"{experiment}: scenario properties use different CPU budgets {sorted(limits)}")
    limit = limits.pop()
    catalog_path = runner12.seed_catalog_path() if catalog_path is None else catalog_path
    catalog, catalog_hash = runner12.load_seed_catalog(catalog_path)
    cohorts = {name: runner12.checked_scenario_cohort(catalog, name, configs[name]) for name in names}
    selected, seed_count = select_runs(experiment_dir, names, run_id, cohorts, catalog_hash, limit)
    frames, sources = {}, {}
    for name in names:
        seeds = cohorts[name]["seeds"][:seed_count]
        frames[name], sources[name] = load_scenario(name, selected[name], limit, cohorts[name], seeds, algorithms)
        print(f"{experiment} {name}: {len(frames[name])} seeds ({selected[name].name})", flush=True)

    scenario_rows, stat_rows = [], []
    for name, rows in frames.items():
        row, comparisons = summarize(SPECS[name], rows, algorithms)
        scenario_rows.append(row)
        stat_rows.extend(comparisons)
    scenarios = pd.DataFrame(scenario_rows)
    statistics = pd.DataFrame(stat_rows)
    statistics["p_holm"] = statistics.groupby("comparison")["p_raw"].transform(common.holm_adjust)
    buckets = bucket_summary(scenarios, algorithms)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    kind = "analysis_preview_valid" if preview else "analysis_valid"
    output = output_dir or experiment_dir / f"{kind}_{stamp}_{runner12.seed_catalog_tag(catalog_path)}_id_{run_id}"
    output.mkdir(parents=True, exist_ok=False)
    title = f"Experiment {experiment}"
    setting = f"{budget_label(limit)}, {seed_count} seeds per scenario"
    pd.concat(frames.values(), ignore_index=True).to_csv(output / f"{experiment}_rows.csv", index=False)
    preview_note = "Preview: only explicitly selected scenarios are included. " if preview else ""
    ratio_note = ("The makespan ratio is the compared algorithm's makespan divided by NHEFT's on the same seed "
                  "(above 1: NHEFT is faster), averaged over seeds.")
    schedulers = ", ".join(SHORT_LABELS[alg] for alg in algorithms)
    mean_cols = ([f"{alg}_makespan_mean" for alg in algorithms]
                 + [f"{alg}_{RATIO_METRIC}_{stat}" for alg in baselines for stat in ("mean", "ci95_low", "ci95_high")])
    count_cols = ["scenario", "bucket_label", "composition", "raw_rows", "ok_rows", "valid_rows"]
    write_summary(scenarios, output, f"{experiment}_scenario_summary", f"{title} scenario summary ({setting})",
                  count_cols + mean_cols,
                  preview_note + f"{schedulers} run on the same seeds. " + ratio_note)
    write_summary(buckets, output, f"{experiment}_bucket_summary", f"{title} bucket summary ({setting})",
                  note=preview_note + "Each bucket is the equal-weight mean of its available composition means. "
                  + ratio_note)
    write_summary(statistics, output, f"{experiment}_statistical_summary",
                  f"{title} paired statistical summary ({setting})",
                  ["scenario", "method", "baseline", "n", "gain_pct_mean", "gain_pct_sd",
                   "gain_pct_ci95_low", "gain_pct_ci95_high", "ratio_mean", "win_rate_pct", "tie_count",
                   "p_raw", "p_holm"],
                  preview_note + "A win means a smaller NHEFT makespan. Gain is (baseline - NHEFT) / baseline "
                  "and ratio is baseline / NHEFT, both calculated per seed and then averaged. "
                  "Wilcoxon signed-rank tests compare the paired makespans; Holm correction is separate "
                  f"for each comparison, across the {len(names)} included scenarios.")
    common.write_markdown(scenarios, output / f"{experiment}_valid_counts.md", f"{title} valid row counts", count_cols)
    paths = pd.concat([critical_path_rows(name, selected[name], cohorts[name]["seeds"][:seed_count],
                                          frames[name], algorithms) for name in names], ignore_index=True)
    write_critical_path(paths, output, experiment, title, setting, algorithms)   # added 2026-11-21
    write_ablation(names, selected, cohorts, seed_count, limit, output, experiment, title, setting)   # 2026-11-21

    plot_composition_makespan(scenarios, output, algorithms, limit, preview)
    plot_bucket_makespan(scenarios, output, algorithms, limit, preview)
    plot_bucket_grid(scenarios, output, algorithms, limit, preview)
    plot_scenario_lines(scenarios, output, "makespan", "Mean makespan", "makespan_comparison", preview, algorithms)
    plot_overview(buckets, output, "makespan_overview", preview, algorithms)
    for suffix, mask in (("low", buckets["bucket_index"] <= 4), ("high", buckets["bucket_index"] > 4)):
        plot_overview(buckets[mask], output, f"makespan_overview-{suffix}", preview, algorithms)
    for baseline in baselines:
        plot_gain_win(statistics, output, baseline, preview)
        if not preview:
            write_latex(statistics, output, experiment, baseline, limit, seed_count)

    manifest = {
        "experiment": experiment, "run_id": run_id, "available_vcpu_limit": limit, "preview": preview,
        "seed_catalog": str(catalog_path), "seed_catalog_sha256": catalog_hash,
        "seed_count": seed_count, "seed_selection": f"first {seed_count} seeds of each scenario's list",
        "scenario_count": len(names), "valid_rows": int(scenarios["valid_rows"].sum()),
        "algorithms": {alg: LABELS[alg] for alg in algorithms},
        "comparisons": [f"{METHOD}_vs_{baseline}_makespan" for baseline in baselines],
        "ratio_aggregation": "mean of per-seed makespan ratios (algorithm / NHEFT)",
        "holm_family_size": len(names),
        "bootstrap_resamples": common.BOOTSTRAP_RESAMPLES, "bootstrap_confidence": common.BOOTSTRAP_CONFIDENCE,
        "inputs": sources,
        "output_files": sorted([p.name for p in output.iterdir()] + ["analysis_manifest.json"]),
    }
    (output / "analysis_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{experiment}: analyzed {len(names)}/{len(SPECS)} scenarios ({setting}; {schedulers}); outputs: {output}")


def main(experiment):
    # 5x series (2026-12-11): the tables and figures below still assume the three compositions (x/y/z) of
    # the 3x/4x series (e.g. COMPOSITION_ORDER) and would fail on a-h after writing part of the outputs. Stop before
    # anything is written until this analyzer is adapted to the 64 scenarios eNN<a-h>; then remove this line.
    raise SystemExit("Stopped: 50/set_analysis.py is not yet adapted to the 64 scenarios eNN<a-h> of the 5x series.")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--id", dest="run_id", required=True, type=runner12.run_id_value, metavar="ID",
                        help="Use the runs whose folder name ends with _id_<ID> (one per scenario)")
    parser.add_argument("--scenarios", nargs="+", choices=SPECS, default=tuple(SPECS),
                        help="Explicit preview subset; by default all 24 scenarios are required")
    parser.add_argument("--output-dir", type=Path, help="New output directory (default: under this experiment)")
    runner12.add_seed_catalog_argument(parser)
    args = parser.parse_args()
    if len(set(args.scenarios)) != len(args.scenarios):
        parser.error("scenarios must be unique")
    names = [name for name in SPECS if name in args.scenarios]
    analyze(experiment, names, args.run_id, args.output_dir, catalog_path=args.seed_catalog)


if __name__ == "__main__":
    main()
