#!/usr/bin/env python3
"""Generate paired DHEFT/NHEFT/Dep-Comp/SDTS/BPPTS/PBTLA data for experiments 51-54.

Shared runner of the 5x series (51 = 10 CPUs, 52 = 20, 53 = 30, 54 = no limit), kept in the series folder 50 together
with the seed catalog, the seed generator, the shared set analyzer and the cross-set analysis (2026-12-11).
5x series (2026-12-11): copy of experiments/42/common_runner.py with SERIES 51-54, the seed catalog
valid_seeds_500_size_ratio.json and its rule: 8 NCCR buckets x 8 (image size)/(data size) buckets, both 0.1-10 on a
log scale (Java branch fair-sharing-path-ccr). 64 scenarios eNN<a-h>, the letter being the size-ratio bucket.
Copy of experiments/12/common_runner.py, itself adapted from 09 (same 24
scenarios and prescreened seed catalog; the CPU budget comes from each set's
base properties).  GHEFT (G-NHEFT) is not run.  Three baselines are
added: SDTS (Edge Scheduling, adapted), BPPTS (container-adapted) and
PBTLA-w/o-RLS (adapted, single designated image source).  Each seed is
evaluated by one Java invocation with all six algorithms.  ``--seeds N`` runs
the first N seeds of the scenario's list (default: all 500).
Inputs are selected from the shared, scenario-specific prescreened cohort.
"""

import argparse
import csv
import hashlib
import math
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
from collections import Counter
from datetime import datetime
from pathlib import Path


FIVE_DIR = Path(__file__).resolve().parent
EXPERIMENTS_DIR = FIVE_DIR.parent
JAVA_RUNTIME_PROPS = EXPERIMENTS_DIR / "java_runtime.properties"
SEED_MANIFEST_PATH = FIVE_DIR / "valid_seeds_500_size_ratio.json"   # 5x: the catalog lives in 50/

SEED_COUNT = 500
SERIES = ("51", "52", "53", "54")   # scenario files the seed catalog is screened from
# 5x series (2026-12-11): the seed catalog (generate_valid_seeds_size_ratio.py) puts each workflow into an NCCR bucket
# and an (image size)/(data size) bucket with these edges, (lower, upper]; the size ratio is the mean image size over
# the mean data size of the edges that carry data. load_seed_catalog accepts only a catalog with these edges and run
# manifests record them. There is no composition rule (08 and the 3x/4x series used one).
BUCKET_EDGES = (0.10, 0.18, 0.32, 0.56, 1.00, 1.78, 3.16, 5.62, 10.00)
SIZE_RATIO_EDGES = BUCKET_EDGES
RATIO_FIELDS = ("ccr_data", "idr_image", "nccr_total")
DEFAULT_TIMEOUT_SECONDS = 180
DATA_REVISION = "schedule-state-20261004-v1"
EFFICIENCY_DEFINITION = "shared-serial-reference-per-busy-cpu-time-v1"

ALGORITHM_LABELS = {
    "DHEFT": "dheft",
    "NHEFT": "nheft",
    "DEP-COMP": "dep_comp",
    "SDTS": "sdts",
    "BPPTS": "bppts",
    "PBTLA": "pbtla",
}
PBTLA_SETTINGS = {
    "pbtla_tab_mode": "single",
    "pbtla_batch_core_ratio": "0.5",
    "pbtla_alpha1": "1.0",
    "pbtla_alpha2": "1.0",
    "pbtla_alpha3": "1.0",
    "pbtla_lambda": "0.5",
}
PBTLA_STAT_FIELDS = ("pbtla_batches", "pbtla_deferred", "pbtla_same_host_fetches")
ALGORITHM_METRICS = (
    "makespan", "slr", "vcpus", "hosts", "instances", "image_dl_total",
    "image_from_repo", "image_from_host", "cpu_busy_time", "efficiency",
)

CSV_FIELDS = [
    "seed",
    "scenario",
    "bucket_index",
    "composition",
    "variant",
    "variant_display_label",
    "ccr_data",
    "idr_image",
    "nccr_total",
    "serial_reference_time",
]
for _algorithm in ALGORITHM_LABELS.values():
    CSV_FIELDS.extend(f"{_algorithm}_{metric}" for metric in ALGORITHM_METRICS)
CSV_FIELDS.extend(["dep_comp_capacity_fallbacks", *PBTLA_STAT_FIELDS,
                   "time_sec", "return_code", "status", "log_file"])

MAKESPAN_RE = re.compile(r"^\[(DHEFT|NHEFT|DEP-COMP|SDTS|BPPTS|PBTLA)\]makespan:\s*([-+0-9.eE]+)\s*$")
RESOURCE_RE = re.compile(
    r"^\[(DHEFT|NHEFT|DEP-COMP|SDTS|BPPTS|PBTLA)\]SLR:\s*([-+0-9.eE]+)\s*"
    r"/\s*# of vCPUs:\s*(\d+)\s*"
    r"/\s*# of Hosts:\s*(\d+)\s*"
    r"/# of Ins:\s*(\d+)\s*$"
)
IMAGE_RE = re.compile(
    r"^\[(DHEFT|NHEFT|DEP-COMP|SDTS|BPPTS|PBTLA)\]imageDL_total=(\d+)\s*"
    r"/\s*fromRepo=(\d+)\s*"
    r"/\s*fromHost=(\d+)\s*$"
)
FALLBACK_RE = re.compile(r"^\[DEP-COMP\]capacity_fallbacks=(\d+)\s*$")
PBTLA_STATS_RE = re.compile(
    r"^\[PBTLA\]batches=(\d+)\s*/\s*deferred=(\d+)\s*/\s*same_host_fetches=(\d+)\s*$"
)
EXECUTION_TIMES_RE = re.compile(
    r"^\[(DHEFT|NHEFT|DEP-COMP|SDTS|BPPTS|PBTLA)\]cpu_busy_time=([-+0-9.eE]+)"
    r"\s*/\s*serial_reference_time=([-+0-9.eE]+)$"
)
COMMUNICATION_RE = re.compile(
    r"^CCR_data:\s*([-+0-9.eE]+)\s*"
    r"/\s*IDR_image:\s*([-+0-9.eE]+)\s*"
    r"/\s*NCCR_total:\s*([-+0-9.eE]+)\s*$"
)


def read_props(path):
    props = {}
    with open(path, encoding="utf-8") as source:
        for raw_line in source:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            props[key.strip()] = value.strip()
    return props


def write_props(props, path):
    with open(path, "w", encoding="utf-8") as target:
        for key, value in props.items():
            target.write(f"{key}={value}\n")


def require_prop(props, key, source_path):
    value = props.get(key, "").strip()
    if not value:
        raise RuntimeError(f"Missing required property '{key}' in {source_path}")
    return value


def resolve_runtime():
    runtime = read_props(JAVA_RUNTIME_PROPS)
    project_root_raw = require_prop(runtime, "project_root", JAVA_RUNTIME_PROPS)
    project_root = Path(project_root_raw)
    if not project_root.is_absolute():
        project_root = (EXPERIMENTS_DIR / project_root).resolve()

    java_bin = require_prop(runtime, "java_bin", JAVA_RUNTIME_PROPS)
    java_heap = require_prop(runtime, "java_heap", JAVA_RUNTIME_PROPS)
    classes_dir_rel = require_prop(runtime, "classes_dir_rel", JAVA_RUNTIME_PROPS)
    lib_glob_rel = require_prop(runtime, "lib_glob_rel", JAVA_RUNTIME_PROPS)
    main_class = require_prop(runtime, "main_class", JAVA_RUNTIME_PROPS)

    classpath = f"{project_root / classes_dir_rel}{os.pathsep}{project_root / lib_glob_rel}"
    command = [java_bin] + shlex.split(java_heap) + ["-cp", classpath, main_class]
    return project_root, command


def input_properties_sha256(properties):
    # The CPU cap changes scheduler eligibility, not the generated input.
    canonical = json.dumps(
        {key: value for key, value in properties.items()
         if key not in {"random_seed", "available_vcpu_limit"}},
        sort_keys=True, separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def seed_catalog_path():
    override = os.getenv("FIVE_SEED_CATALOG")
    return Path(override).expanduser().resolve() if override else SEED_MANIFEST_PATH


def seed_catalog_filename(filename):
    if "/" in filename or "\\" in filename or Path(filename).suffix != ".json":
        raise argparse.ArgumentTypeError("use the full JSON filename without a directory")
    for path in FIVE_DIR.iterdir():   # 5x: catalogs are kept in the series folder 50/
        if path.name == filename and path.is_file():
            return path
    raise argparse.ArgumentTypeError(f"seed catalog {filename!r} not found in {FIVE_DIR}")


def add_seed_catalog_argument(parser):
    parser.add_argument("--seed-catalog", type=seed_catalog_filename, metavar="FILENAME.json",
                        help="Exact filename in experiments/50/ (default: valid_seeds_500_size_ratio.json, "
                             "or the path set by FIVE_SEED_CATALOG)")


RUN_ID_PATTERN = re.compile(r"[A-Za-z0-9-]+")


def seed_count_value(value):
    try:
        count = int(value)
    except ValueError:
        count = 0
    if not 1 <= count <= SEED_COUNT:
        raise argparse.ArgumentTypeError(f"use a whole number from 1 to {SEED_COUNT}")
    return count


def run_id_value(value):
    if not RUN_ID_PATTERN.fullmatch(value):
        raise argparse.ArgumentTypeError("use letters, digits and '-' only")
    return value


def seed_catalog_tag(path):
    """Seed version shown in run folder names: valid_seeds_500.json -> 500, valid_seeds_500-2.json -> 500-2."""
    stem = Path(path).stem
    return stem[len("valid_seeds_"):] if stem.startswith("valid_seeds_") else stem


def load_seed_catalog(path=None):
    path = seed_catalog_path() if path is None else path
    raw = path.read_bytes()
    catalog = json.loads(raw)
    if (catalog.get("schema_version") != 1 or catalog.get("complete") is not True
            or catalog.get("target_valid_seeds_per_scenario") != SEED_COUNT
            or catalog.get("experiment_series") != list(SERIES)):
        raise ValueError(f"Invalid or incomplete seed catalog: {path}")
    rule = catalog.get("filter", {})
    if (rule.get("nccr_edges") != list(BUCKET_EDGES) or rule.get("size_ratio_edges") != list(SIZE_RATIO_EDGES)):
        raise ValueError(f"Seed catalog {path} was screened with other buckets "
                         f"(5x series: NCCR and (image size)/(data size) edges {BUCKET_EDGES})")
    return catalog["scenarios"], hashlib.sha256(raw).hexdigest()


def checked_scenario_cohort(catalog, scenario, properties):
    cohort = catalog[scenario]
    seeds = cohort["seeds"]
    metrics = cohort["selected_input_metrics"]
    if (cohort.get("complete") is not True or len(seeds) != SEED_COUNT
            or any(type(seed) is not int for seed in seeds) or len(set(seeds)) != SEED_COUNT
            or set(metrics) != {str(seed) for seed in seeds}
            or any(set(row) != set(RATIO_FIELDS)
                   or any(not math.isfinite(value) or value < 0 for value in row.values())
                   for row in metrics.values())):
        raise ValueError(f"{scenario}: invalid screened seed list")
    if cohort["input_properties_sha256"] != input_properties_sha256(properties):
        raise ValueError(f"{scenario}: base input properties differ from the screened seed catalog")
    check_size_records(cohort, scenario)   # 5x series (2026-12-11)
    return cohort


SIZE_FIELDS = ("mean_data_mb", "mean_image_mb", "size_ratio")


def check_size_records(cohort, scenario):
    """5x series (2026-12-11): every seed of the cohort must carry its size record, and both of its buckets must be
    the scenario's: NCCR in bucket NN and (image size)/(data size) in bucket <letter> of eNN<letter>, (lower, upper].
    The runs re-check CCR/IDR/NCCR against the catalog but print no sizes, so the sizes are checked here, before any
    JVM starts."""
    seeds = cohort["seeds"]
    sizes = cohort.get("selected_size_metrics")
    bucket = int(scenario[1:3])
    ratio_bucket = "abcdefgh".index(scenario[3]) + 1
    if not isinstance(sizes, dict) or set(sizes) != {str(seed) for seed in seeds}:
        raise ValueError(f"{scenario}: missing or extra size records in the seed catalog")
    for seed in seeds:
        row = sizes[str(seed)]
        if set(row) != set(SIZE_FIELDS) or any(not math.isfinite(row[key]) or row[key] <= 0 for key in SIZE_FIELDS):
            raise ValueError(f"{scenario}: invalid size record for seed {seed}")
        if abs(row["size_ratio"] - row["mean_image_mb"] / row["mean_data_mb"]) > 1e-9 * row["size_ratio"]:
            raise ValueError(f"{scenario}: size ratio of seed {seed} differs from mean image / mean data")
        if not SIZE_RATIO_EDGES[ratio_bucket - 1] < row["size_ratio"] <= SIZE_RATIO_EDGES[ratio_bucket]:
            raise ValueError(f"{scenario}: seed {seed} is outside size-ratio bucket {scenario[3]}")
        nccr = cohort["selected_input_metrics"][str(seed)]["nccr_total"]
        if not BUCKET_EDGES[bucket - 1] < nccr <= BUCKET_EDGES[bucket]:
            raise ValueError(f"{scenario}: seed {seed} is outside NCCR bucket {bucket}")


def empty_metrics():
    metrics = dict.fromkeys(("ccr_data", "idr_image", "nccr_total",
                             "dep_comp_capacity_fallbacks", "serial_reference_time",
                             *PBTLA_STAT_FIELDS))
    for algorithm in ALGORITHM_LABELS.values():
        metrics.update(dict.fromkeys(f"{algorithm}_{metric}" for metric in ALGORITHM_METRICS))
    return metrics


def parse_output(output):
    parsed = empty_metrics()
    references = {}
    duplicate_execution_times = False
    parsed["validated_algorithms"] = []
    parsed["data_revision"] = None
    for raw_line in output.splitlines():
        line = raw_line.strip()
        if line.startswith("[SIMULATOR-REVISION] "):
            parsed["data_revision"] = line.split(" ", 1)[1]
        for label in ALGORITHM_LABELS:
            if line == f"[{label}-VALIDATION] PASS":
                parsed["validated_algorithms"].append(label)
        communication_match = COMMUNICATION_RE.match(line)
        if communication_match:
            parsed["ccr_data"] = float(communication_match.group(1))
            parsed["idr_image"] = float(communication_match.group(2))
            parsed["nccr_total"] = float(communication_match.group(3))
            continue

        makespan_match = MAKESPAN_RE.match(line)
        if makespan_match:
            prefix = ALGORITHM_LABELS[makespan_match.group(1)]
            parsed[f"{prefix}_makespan"] = float(makespan_match.group(2))
            continue

        resource_match = RESOURCE_RE.match(line)
        if resource_match:
            prefix = ALGORITHM_LABELS[resource_match.group(1)]
            parsed[f"{prefix}_slr"] = float(resource_match.group(2))
            parsed[f"{prefix}_vcpus"] = int(resource_match.group(3))
            parsed[f"{prefix}_hosts"] = int(resource_match.group(4))
            parsed[f"{prefix}_instances"] = int(resource_match.group(5))
            continue

        fallback_match = FALLBACK_RE.match(line)
        if fallback_match:
            parsed["dep_comp_capacity_fallbacks"] = int(fallback_match.group(1))
            continue

        pbtla_match = PBTLA_STATS_RE.match(line)
        if pbtla_match:
            for field, value in zip(PBTLA_STAT_FIELDS, pbtla_match.groups()):
                parsed[field] = int(value)
            continue

        execution_match = EXECUTION_TIMES_RE.fullmatch(line)
        if execution_match:
            prefix = ALGORITHM_LABELS[execution_match.group(1)]
            duplicate_execution_times |= prefix in references
            parsed[f"{prefix}_cpu_busy_time"] = float(execution_match.group(2))
            references[prefix] = float(execution_match.group(3))
            continue

        image_match = IMAGE_RE.match(line)
        if image_match:
            prefix = ALGORITHM_LABELS[image_match.group(1)]
            parsed[f"{prefix}_image_dl_total"] = int(image_match.group(2))
            parsed[f"{prefix}_image_from_repo"] = int(image_match.group(3))
            parsed[f"{prefix}_image_from_host"] = int(image_match.group(4))
    if not duplicate_execution_times and references.keys() == set(ALGORITHM_LABELS.values()):
        reference = references["nheft"]
        if all(value == reference for value in references.values()) and positive_finite(reference):
            parsed["serial_reference_time"] = reference
            for prefix in ALGORITHM_LABELS.values():
                makespan = parsed[f"{prefix}_makespan"]
                busy = parsed[f"{prefix}_cpu_busy_time"]
                if positive_finite(makespan) and positive_finite(busy):
                    parsed[f"{prefix}_efficiency"] = (reference / makespan) / busy
    return parsed


def positive_finite(value):
    return value is not None and math.isfinite(value) and value > 0


def has_required_metrics(parsed):
    required = ("ccr_data", "idr_image", "nccr_total")
    if not all(parsed.get(key) is not None and math.isfinite(parsed[key]) and parsed[key] >= 0
               for key in required):
        return False
    for prefix in ALGORITHM_LABELS.values():
        if not all(positive_finite(parsed.get(f"{prefix}_{metric}"))
                   for metric in ("makespan", "vcpus", "cpu_busy_time", "efficiency")):
            return False
    return positive_finite(parsed.get("serial_reference_time"))


def fingerprint_files(paths, root):
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(str(path.relative_to(root)).encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
    return digest.hexdigest()


def freeze_runtime(project_root, command, output_dir):
    """Freeze class files and libraries so rebuilding cannot change a running batch."""
    command = list(command)
    cp_position = command.index("-cp") + 1
    entries = command[cp_position].split(os.pathsep)
    classes = Path(entries[0])
    if not (classes / "net/gripps/cloud/nfv/main/NFVSchedulingTest.class").is_file():
        raise RuntimeError("Compiled simulator missing; run ant build before starting experiments")
    source_root = project_root / "src"
    for source in source_root.rglob("*.java"):
        compiled = classes / source.relative_to(source_root).with_suffix(".class")
        if not compiled.is_file() or source.stat().st_mtime_ns > compiled.stat().st_mtime_ns:
            raise RuntimeError(f"Simulator classes are stale for {source}; run ant build before experiments")
    snapshot = output_dir / "classes_snapshot"
    before = fingerprint_files(classes.rglob("*.class"), classes)
    shutil.copytree(classes, snapshot)
    after = fingerprint_files(classes.rglob("*.class"), classes)
    frozen = fingerprint_files(snapshot.rglob("*.class"), snapshot)
    if before != after or frozen != before:
        raise RuntimeError("Class files changed while creating the snapshot; retry after the build finishes")
    entries[0] = str(snapshot)
    command[cp_position] = os.pathsep.join(entries)
    jars = []
    for index, entry in enumerate(entries[1:]):
        path = Path(entry)
        dependencies = sorted(path.parent.glob("*.jar")) if path.name == "*" else [path]
        if not dependencies or not all(dependency.is_file() for dependency in dependencies):
            raise RuntimeError(f"Unsupported or missing runtime dependency: {entry}")
        library_snapshot = output_dir / f"libraries_snapshot_{index}"
        library_snapshot.mkdir()
        for dependency in dependencies:
            shutil.copy2(dependency, library_snapshot / dependency.name)
        if path.name == "*":
            entries[index + 1] = str(library_snapshot / "*")
        else:
            entries[index + 1] = str(library_snapshot / path.name)
        originals = fingerprint_files(dependencies, path.parent)
        copied = fingerprint_files(library_snapshot.iterdir(), library_snapshot)
        if originals != copied:
            raise RuntimeError("Dependencies changed during snapshot creation")
        jars.extend(library_snapshot.iterdir())
    command[cp_position] = os.pathsep.join(entries)
    # Every process in this batch loads the same frozen classes and dependencies.
    git_commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=project_root,
                                capture_output=True, text=True, check=False).stdout.strip()
    git_diff = subprocess.run(["git", "diff", "HEAD", "--", "src"], cwd=project_root,
                              capture_output=True, check=False).stdout
    metadata = {
        "data_revision": DATA_REVISION,
        "classes_sha256": frozen,
        "sources_sha256": fingerprint_files(source_root.rglob("*.java"), source_root),
        "libraries_sha256": fingerprint_files(jars, output_dir),
        "git_commit": git_commit,
        "source_diff_sha256": hashlib.sha256(git_diff).hexdigest(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "java_version": subprocess.run([command[0], "-version"], capture_output=True, text=True, check=True).stderr.strip(),
        "java_command": command,
        "bandwidth_model": "full-duplex image-transfer capacities: host NIC in/out, repository out, DC external in/out",
        "dheft_bandwidth_model": "serialized host queues; inter-DC transfers also wait for DC link capacity",
        "validation_required": True,
    }
    return command, metadata


def write_manifest(path, manifest):
    temporary_path = str(path) + ".tmp"
    with open(temporary_path, "w", encoding="utf-8") as target:
        json.dump(manifest, target, indent=2)
        target.write("\n")
    os.replace(temporary_path, path)


def build_row(seed, scenario, parsed, elapsed, return_code, status, log_path, output_dir):
    bucket_index = int(scenario[1:3])
    composition = scenario[-1]
    row = {field: None for field in CSV_FIELDS}
    row.update(
        {
            "seed": seed,
            "scenario": scenario,
            "bucket_index": bucket_index,
            "composition": composition,
            "variant": "baselines_dep_comp_sdts_bppts_pbtla",
            "variant_display_label": "DHEFT/NHEFT/DEP-COMP/SDTS/BPPTS/PBTLA",
            "ccr_data": parsed.get("ccr_data"),
            "idr_image": parsed.get("idr_image"),
            "nccr_total": parsed.get("nccr_total"),
            "serial_reference_time": parsed.get("serial_reference_time"),
            "dep_comp_capacity_fallbacks": parsed.get("dep_comp_capacity_fallbacks"),
            **{field: parsed.get(field) for field in PBTLA_STAT_FIELDS},
            "time_sec": round(elapsed, 6) if elapsed is not None else None,
            "return_code": return_code,
            "status": status,
            "log_file": os.path.relpath(log_path, output_dir),
        }
    )
    for prefix in ALGORITHM_LABELS.values():
        for suffix in ALGORITHM_METRICS:
            row[f"{prefix}_{suffix}"] = parsed.get(f"{prefix}_{suffix}")
    return row


def run_scenario_cli(scenario, experiment_dir, base_properties_path):
    parser = argparse.ArgumentParser(description=f"Run the {scenario} experiment scenario.")
    add_seed_catalog_argument(parser)
    parser.add_argument("--id", dest="run_id", required=True, type=run_id_value, metavar="ID",
                        help="Run id, written as _id_<ID> at the end of the run folder name; "
                             "the run stops if this scenario already has a run with this id")
    parser.add_argument("--seeds", dest="seed_count", type=seed_count_value, default=SEED_COUNT, metavar="N",
                        help=f"Run the first N seeds of this scenario's list (1-{SEED_COUNT}, "
                             f"default {SEED_COUNT})")
    args = parser.parse_args()
    run_scenario(scenario, experiment_dir, base_properties_path, catalog_path=args.seed_catalog,
                 run_id=args.run_id, seed_count=args.seed_count)


def run_scenario(scenario, experiment_dir, base_properties_path, raw_csv_name=None, *, catalog_path=None, run_id,
                 seed_count=SEED_COUNT):
    """Run one of E01X--E08Z and preserve partial output on Ctrl+C."""
    experiment_dir = Path(experiment_dir).resolve()
    used = sorted(path.name for path in experiment_dir.glob(f"run_*_id_{run_id}") if path.is_dir())
    if used:
        raise SystemExit(f"{scenario}: id {run_id} already exists ({used[0]}); stopped. Choose another --id.")
    base_properties_path = Path(base_properties_path).resolve()
    if not base_properties_path.is_file():
        raise FileNotFoundError(f"Base properties file not found: {base_properties_path}")

    limit_runs = int(os.getenv("FIVE_LIMIT_RUNS", "0"))
    timeout = int(os.getenv("FIVE_TIMEOUT", str(DEFAULT_TIMEOUT_SECONDS)))
    dry_run = os.getenv("FIVE_DRY_RUN", "0") == "1"

    project_root, java_command = resolve_runtime()
    base_properties = read_props(base_properties_path)
    catalog_path = seed_catalog_path() if catalog_path is None else catalog_path
    catalog, catalog_sha256 = load_seed_catalog(catalog_path)
    cohort = checked_scenario_cohort(catalog, scenario, base_properties)
    # The first N seeds of the list, in catalog order, so a smaller run is a prefix of the full one.
    seeds = cohort["seeds"][:seed_count]
    expected_inputs = cohort["selected_input_metrics"]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output_dir = experiment_dir / f"run_{timestamp}_valid_{seed_catalog_tag(catalog_path)}_id_{run_id}"
    logs_dir = output_dir / "logs"
    output_dir.mkdir(parents=True, exist_ok=False)
    logs_dir.mkdir(parents=True, exist_ok=True)
    raw_csv_name = raw_csv_name or f"{scenario}_results.csv"
    csv_path = output_dir / raw_csv_name
    manifest_path = output_dir / "run_manifest.json"

    manifest = {
        "experiment": scenario,
        "purpose": ("Paired raw data for DHEFT, NHEFT, Dep-Comp (DAG-adapted), SDTS (Edge Scheduling, adapted), "
                    "BPPTS (container-adapted) and PBTLA-w/o-RLS (adapted, single designated image source)"),
        "timestamp": timestamp,
        "run_id": run_id,
        "project_root": str(project_root),
        "base_properties": str(base_properties_path),
        "java_runtime_properties": str(JAVA_RUNTIME_PROPS),
        "num_seeds": len(seeds),
        "seed_count": seed_count,
        "seed_selection": f"first {seed_count} of the {len(cohort['seeds'])} listed seeds, in catalog order",
        "shared_seed_manifest": str(catalog_path),
        "seed_catalog_sha256": catalog_sha256,
        "seeds_used": seeds,
        "available_vcpu_limit": int(base_properties.get("available_vcpu_limit", "0")),
        "algorithms": list(ALGORITHM_LABELS),
        "efficiency_definition": EFFICIENCY_DEFINITION,
        "pbtla_settings": PBTLA_SETTINGS,
        "filter_policy": {
            "nccr_buckets": "(0.10,0.18] ... (5.62,10.00]",
            "size_ratio_buckets": "(0.10,0.18] ... (5.62,10.00], letters a-h",
            "size_ratio": "mean image size / mean data size of the edges that carry data",
            "inputs_prescreened": True,
            "raw_rows_are_not_filtered": True,
        },
        "loop_order": "one_java_invocation_per_seed_with_six_algorithms",
        "total_planned_runs": len(seeds),
        "completed_runs": 0,
        "status_counts": {},
        "timeout_seconds": timeout,
        "dry_run": dry_run,
        "interrupted": False,
        "complete": False,
    }
    if not dry_run:
        java_command, runtime_metadata = freeze_runtime(project_root, java_command, output_dir)
        manifest.update(runtime_metadata)
    manifest["base_properties_sha256"] = hashlib.sha256(base_properties_path.read_bytes()).hexdigest()
    write_manifest(manifest_path, manifest)
    write_manifest(output_dir / "selected_seeds_snapshot.json", {
        "scenario": scenario, "seed_catalog_sha256": catalog_sha256, **cohort, "seeds_used": seeds,
    })
    shutil.copy2(base_properties_path, output_dir / "base_properties_snapshot.properties")
    shutil.copy2(JAVA_RUNTIME_PROPS, output_dir / "java_runtime_snapshot.properties")

    statuses = Counter()
    completed_runs = 0
    interrupted = False
    total_planned_runs = len(seeds)

    # Short progress as in 09p: one line per tenth of the seeds; each seed's Java output is in logs/.
    progress_step = max(1, total_planned_runs // 10)
    print(f"{scenario}: first {total_planned_runs} of {len(cohort['seeds'])} seeds, six algorithms"
          f"{' (dry run)' if dry_run else ''}; output: {output_dir}", flush=True)

    with open(csv_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        csv_file.flush()

        try:
            for seed in seeds:
                if limit_runs > 0 and completed_runs >= limit_runs:
                    break

                run_number = completed_runs + 1
                log_path = logs_dir / f"seed_{seed}.log"
                properties = base_properties.copy()
                properties.update(
                    {
                        "random_seed": str(seed),
                        # The six paired download-aware methods run; GHEFT (NHEFT mode2) does not.
                        "run_heft": "0",
                        "run_random_clustering": "0",
                        "run_dheft": "1",
                        "run_nheft": "1",
                        "run_nheft_mode2": "0",
                        "run_dep_comp": "1",
                        "run_sdts": "1",
                        "run_bppts": "1",
                        "run_pbtla": "1",
                        "nheft_mode2_enabled": "0",
                        # NHEFT itself keeps the 09 settings.
                        "nheft_vcpu_eft_tolerance": "0.0",
                        "nheft_vcpu_open_requires_comp_advantage": "0",
                        "nheft_vcpu_open_requires_drt_advantage": "0",
                        "nheft_vcpu_open_requires_irt_advantage": "0",
                        "nheft_vcpu_open_gate_logic": "all",
                        **PBTLA_SETTINGS,
                    }
                )

                temp_path = None
                try:
                    with tempfile.NamedTemporaryFile(
                        delete=False, suffix=".properties", mode="w", encoding="utf-8"
                    ) as temp_file:
                        temp_path = temp_file.name
                    write_props(properties, temp_path)
                    if completed_runs == 0:
                        write_props(properties, output_dir / "effective_properties_snapshot.properties")
                    command = java_command + [temp_path]
                    detail = ""

                    if dry_run:
                        parsed = empty_metrics()
                        elapsed = 0.0
                        return_code = None
                        status = "dry_run"
                        if run_number == 1:
                            print(f"  {shlex.join(command)}")
                    else:
                        start_time = time.time()
                        try:
                            process = subprocess.run(
                                command,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT,
                                text=True,
                                timeout=timeout,
                                cwd=str(project_root),
                                check=False,
                            )
                            elapsed = time.time() - start_time
                            output = process.stdout or ""
                            log_path.write_text(output, encoding="utf-8")
                            parsed = parse_output(output)
                            return_code = process.returncode
                            if return_code != 0:
                                status = f"java_error_{return_code}"
                            elif not has_required_metrics(parsed):
                                status = "parse_error"
                            elif (parsed.get("data_revision") != DATA_REVISION
                                  or set(parsed.get("validated_algorithms", [])) != set(ALGORITHM_LABELS)):
                                status = "validation_missing"
                            elif any(parsed[key] != expected_inputs[str(seed)][key] for key in RATIO_FIELDS):
                                status = "input_mismatch"
                                detail = (f" (expected {expected_inputs[str(seed)]}, "
                                          f"got { {key: parsed[key] for key in RATIO_FIELDS} })")
                            else:
                                status = "ok"
                        except subprocess.TimeoutExpired as exc:
                            elapsed = timeout
                            partial_output = exc.stdout or ""
                            if isinstance(partial_output, bytes):
                                partial_output = partial_output.decode(errors="replace")
                            log_path.write_text(partial_output, encoding="utf-8")
                            parsed = parse_output(partial_output)
                            return_code = None
                            status = "timeout"
                            detail = f" (>{timeout}s)"

                    row = build_row(
                        seed,
                        scenario,
                        parsed,
                        elapsed,
                        return_code,
                        status,
                        log_path,
                        output_dir,
                    )
                    writer.writerow(row)
                    csv_file.flush()
                    statuses[status] += 1
                finally:
                    if temp_path:
                        try:
                            os.unlink(temp_path)
                        except OSError:
                            pass

                completed_runs += 1
                manifest["completed_runs"] = completed_runs
                manifest["status_counts"] = dict(statuses)
                write_manifest(manifest_path, manifest)
                if not dry_run and status != "ok":
                    raise SystemExit(f"{scenario}: stopped at seed {seed} ({completed_runs}/{total_planned_runs}): "
                                     f"{status}{detail}; inspect {log_path}")
                if completed_runs % progress_step == 0 or completed_runs == total_planned_runs:
                    print(f"  {scenario}: {completed_runs}/{total_planned_runs} seeds", flush=True)
        except KeyboardInterrupt:
            interrupted = True
            print(f"\n{scenario}: interrupted; partial results kept in {output_dir}")

    manifest["completed_runs"] = completed_runs
    manifest["status_counts"] = dict(statuses)
    manifest["interrupted"] = interrupted
    manifest["complete"] = not interrupted and completed_runs == total_planned_runs and statuses.get("ok", 0) == total_planned_runs
    write_manifest(manifest_path, manifest)
    counts = ", ".join(f"{status} {count}" for status, count in sorted(statuses.items()))
    print(f"{scenario}: {completed_runs}/{total_planned_runs} seeds ({counts or 'none'}); "
          f"complete={manifest['complete']}")
    if interrupted:
        raise SystemExit(130)
