"""Shared analysis helpers for the experiment sets (2026-12-11).

Extracted verbatim from experiments/08/analyze_results.py so that later sets (5x onward) do not import any older
experiment folder: the 8 NCCR buckets (the same edges serve the (image size)/(data size) buckets of the 5x series), the
bootstrap and Wilcoxon/Holm statistics, the colors of the earlier figures, and the Markdown/figure writers. The set
analyzers load this file by path (experiment folders are not packages). Only add to it; do not change a function that
a set already uses, so that earlier analyses can be reproduced. Experiment-specific logic (scenario lists, validity
rules, figures) stays in each set's own analyze_results.py.
"""

import zlib

import matplotlib

matplotlib.use("Agg")
# Embed TrueType fonts (PDF Type 42), as in 08: EDAS rejects Matplotlib's default Type 3 PDF fonts.
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import wilcoxon


BOOTSTRAP_CONFIDENCE = 0.95
BOOTSTRAP_RESAMPLES = 10000
BOOTSTRAP_RANDOM_SEED = 20260827
WASEDA_RED = "#8E1728"
GREEN = "#0B7F5B"
GREY = "#BDBDBD"
DARK = "#172A33"
BUCKET_SPECS = [
    ("(0.10, 0.18]", 0.10, 0.18),
    ("(0.18, 0.32]", 0.18, 0.32),
    ("(0.32, 0.56]", 0.32, 0.56),
    ("(0.56, 1.00]", 0.56, 1.00),
    ("(1.00, 1.78]", 1.00, 1.78),
    ("(1.78, 3.16]", 1.78, 3.16),
    ("(3.16, 5.62]", 3.16, 5.62),
    ("(5.62, 10.00]", 5.62, 10.00),
]
PLOT_DPI = 300
OVERVIEW_FIGSIZE = (13.8, 4.8)
OVERVIEW_LINE_WIDTH = 2.8


def finite_array(values):
    array = np.asarray(values, dtype=float)
    return array[np.isfinite(array)]


def deterministic_seed(seed_key):
    key_bytes = str(seed_key).encode("utf-8")
    return BOOTSTRAP_RANDOM_SEED + (zlib.crc32(key_bytes) & 0xFFFFFFFF)


def bootstrap_mean_ci(values, seed_key):
    array = finite_array(values)
    if array.size == 0:
        return np.nan, np.nan
    if array.size == 1 or np.allclose(array, array[0]):
        value = float(array.mean())
        return value, value

    rng = np.random.default_rng(deterministic_seed(seed_key))
    bootstrap_means = []
    remaining = BOOTSTRAP_RESAMPLES
    batch_size = 1000
    while remaining > 0:
        current_batch = min(batch_size, remaining)
        indices = rng.integers(0, array.size, size=(current_batch, array.size))
        bootstrap_means.append(array[indices].mean(axis=1))
        remaining -= current_batch

    bootstrap_means = np.concatenate(bootstrap_means)
    tail = (1.0 - BOOTSTRAP_CONFIDENCE) / 2.0
    low, high = np.quantile(bootstrap_means, [tail, 1.0 - tail])
    return float(low), float(high)


def distribution_summary(values, seed_key):
    array = finite_array(values)
    if array.size == 0:
        return {"n": 0, "mean": np.nan, "sd": np.nan, "ci95_low": np.nan, "ci95_high": np.nan}
    mean = float(array.mean())
    if array.size == 1:
        return {"n": 1, "mean": mean, "sd": np.nan, "ci95_low": mean, "ci95_high": mean}
    sd = float(array.std(ddof=1))
    ci_low, ci_high = bootstrap_mean_ci(array, seed_key)
    return {
        "n": int(array.size),
        "mean": mean,
        "sd": sd,
        "ci95_low": ci_low,
        "ci95_high": ci_high,
    }


def add_distribution(row, prefix, values, seed_key):
    summary = distribution_summary(values, seed_key)
    for suffix, value in summary.items():
        row[f"{prefix}_{suffix}"] = value


def wilcoxon_summary(left, right):
    left = np.asarray(left, dtype=float)
    right = np.asarray(right, dtype=float)
    finite = np.isfinite(left) & np.isfinite(right)
    left = left[finite]
    right = right[finite]
    differences = left - right
    if differences.size == 0:
        return {"n": 0, "nonzero_n": 0, "statistic": np.nan, "p_raw": np.nan}
    nonzero = ~np.isclose(differences, 0.0, rtol=1e-12, atol=1e-12)
    if not nonzero.any():
        statistic, p_value = 0.0, 1.0
    else:
        result = wilcoxon(
            left,
            right,
            zero_method="wilcox",
            correction=False,
            alternative="two-sided",
            method="auto",
        )
        statistic, p_value = float(result.statistic), float(result.pvalue)
    return {
        "n": int(differences.size),
        "nonzero_n": int(nonzero.sum()),
        "statistic": statistic,
        "p_raw": p_value,
    }


def holm_adjust(values):
    values = np.asarray(values, dtype=float)
    adjusted = np.full(values.shape, np.nan, dtype=float)
    positions = np.flatnonzero(np.isfinite(values))
    if positions.size == 0:
        return adjusted
    order = positions[np.argsort(values[positions])]
    sorted_values = values[order]
    corrected = np.maximum.accumulate(sorted_values * (len(sorted_values) - np.arange(len(sorted_values))))
    corrected = np.minimum(corrected, 1.0)
    adjusted[order] = corrected
    return adjusted


def markdown_table(frame, columns=None):
    if columns is not None:
        frame = frame[columns]
    frame = frame.copy()
    values = frame.fillna("").astype(str)
    header = "| " + " | ".join(values.columns) + " |"
    divider = "| " + " | ".join("---" for _ in values.columns) + " |"
    lines = [header, divider]
    for _, row in values.iterrows():
        lines.append("| " + " | ".join(row.tolist()) + " |")
    return "\n".join(lines) + "\n"


def write_markdown(frame, path, title, columns=None, note=None):
    with path.open("w", encoding="utf-8") as target:
        target.write(f"# {title}\n\n")
        if note:
            target.write(note + "\n\n")
        target.write(markdown_table(frame, columns))


def save_figure(fig, output_dir, stem):
    fig.tight_layout()
    fig.savefig(output_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(output_dir / f"{stem}.pdf", format="pdf", bbox_inches="tight")
    plt.close(fig)
