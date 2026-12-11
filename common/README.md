# Experiments/common

Code shared by the experiment sets, so that a set never imports an older experiment folder.

- `analysis_common.py`: copied verbatim from `08/analyze_results.py`: `BUCKET_SPECS` (the 8 log-spaced buckets
  over 0.1-10), bootstrap CI (`BOOTSTRAP_*`, `bootstrap_mean_ci`, `distribution_summary`, `add_distribution`),
  `wilcoxon_summary`, `holm_adjust`, the figure colors, `save_figure`, `markdown_table`, `write_markdown`.

Each set keeps its own entry points (`<set>/analyze_results.py`, `<hub>/common_runner.py`); experiment-specific
logic stays there. Only add to this folder; do not change a function a set already uses. Used by the 5x series
(`52/analyze_results.py`, `51-52-53-54/analyze_results.py`); the 3x series still loads `08/` and `06/` as before.
