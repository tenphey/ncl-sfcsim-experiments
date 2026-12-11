#!/usr/bin/env python3
"""Freeze the first 500 qualifying seeds per scenario from 3,000 candidates.

5x series (2026-12-11): copy of generate_valid_seeds_path_ccr.py that screens the 64 scenario files of 51-54
(SERIES in 50/common_runner.py) and writes 50/valid_seeds_500_size_ratio.json. A workflow qualifies for scenario
eNN<letter> if its NCCR is in NCCR bucket NN and its (image size)/(data size) is in size-ratio bucket <letter> (a-h);
both use the same 8 log-spaced buckets over 0.1-10. The size ratio is the mean image size over the mean data size of
the edges that carry data (the [SEED-SIZES] line of the Java screening). There is no composition rule. Build the Java
branch fair-sharing-path-ccr first. The earlier generators are not changed.

Build the simulator with `ant build` first. This script only generates DAGs
and environments; it does not execute any scheduling algorithms.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent   # 5x: the series folder 50
EXPERIMENTS = HERE.parent
# Inputs: the scenario files of the 5x series (51-54; SERIES in 50/common_runner.py).
sys.path.insert(0, str(HERE))
from common_runner import (
    SERIES, SIZE_RATIO_EDGES, fingerprint_files, input_properties_sha256, read_props, resolve_runtime, write_props,
)

BUCKET_EDGES = (0.10, 0.18, 0.32, 0.56, 1.00, 1.78, 3.16, 5.62, 10.00)
SIZE_RATIO_LETTERS = "abcdefgh"   # 5x series: size-ratio bucket 1-8 (edges SIZE_RATIO_EDGES of 52/common_runner.py)
INITIAL_COUNT = 500
INITIAL_SEED = 151
CANDIDATE_COUNT = 3000   # 2000 until 2026-11-25; with the CPU-speed fix e01y found only 375 of 2000
TARGET_COUNT = 500
EXTENSION_SEED = 152
SCENARIOS = tuple(
    f"e{bucket:02d}{letter}"
    for bucket in range(1, len(BUCKET_EDGES))
    for letter in SIZE_RATIO_LETTERS
)
ROW_PREFIX = "[SEED-INPUT] "
SIZE_PREFIX = "[SEED-SIZES] "   # mean data size (edges that carry data) and mean image size


def candidate_seeds(initial_seed=INITIAL_SEED, extension_seed=EXTENSION_SEED, excluded=()):
    seen = set(excluded)
    pool = range(1000, 1_000_000)
    initial_candidates = random.Random(initial_seed).sample(pool, INITIAL_COUNT + len(seen))
    seeds = [seed for seed in initial_candidates if seed not in seen][:INITIAL_COUNT]
    seen.update(seeds)
    rng = random.Random(extension_seed)
    while len(seeds) < CANDIDATE_COUNT:
        seed = rng.randrange(pool.start, pool.stop)
        if seed not in seen:
            seeds.append(seed)
            seen.add(seed)
    return seeds


def input_properties(scenario):
    configs = [
        read_props(EXPERIMENTS / series / scenario / f"b{scenario[1:]}.properties")
        for series in SERIES
    ]
    hashes = [input_properties_sha256(config) for config in configs]
    if len(set(hashes)) != 1:
        raise ValueError(f"{scenario}: generation properties differ across {'/'.join(SERIES)}")
    return configs[0], hashes[0]


def matches_scenario(scenario, nccr, size_ratio):
    bucket = int(scenario[1:3])
    ratio_bucket = SIZE_RATIO_LETTERS.index(scenario[3]) + 1
    return (BUCKET_EDGES[bucket - 1] < nccr <= BUCKET_EDGES[bucket]
            and SIZE_RATIO_EDGES[ratio_bucket - 1] < size_ratio <= SIZE_RATIO_EDGES[ratio_bucket])


def probe_inputs(command, project_root, properties, seeds):
    with tempfile.TemporaryDirectory(prefix="screen-workflows-") as directory:
        paths = []
        for seed in seeds:
            path = Path(directory) / f"{seed}.properties"
            write_props({**properties, "random_seed": str(seed)}, path)
            paths.append(f"{path}\n")
        result = subprocess.run(
            [*command, "--screen-inputs"], cwd=project_root, input="".join(paths),
            capture_output=True, text=True, encoding="utf-8", timeout=180, check=False,
        )
    if result.returncode or result.stderr.strip():
        raise RuntimeError(f"Java input probe failed: {result.stderr.strip() or result.stdout[-1000:]}")
    rows, sizes = [], {}
    for line in result.stdout.splitlines():
        if line.startswith(ROW_PREFIX):
            seed, ccr, idr, nccr = line[len(ROW_PREFIX):].split()
            ratios = tuple(map(float, (ccr, idr, nccr)))
            if not all(math.isfinite(value) and value >= 0 for value in ratios):
                raise RuntimeError(f"Invalid communication ratios: {line}")
            rows.append((int(seed), *ratios))
        elif line.startswith(SIZE_PREFIX):
            seed, data, image = line[len(SIZE_PREFIX):].split()
            data, image = float(data), float(image)
            if not (math.isfinite(data) and math.isfinite(image) and data > 0 and image > 0):
                raise RuntimeError(f"Invalid mean sizes: {line}")
            sizes[int(seed)] = (data, image)
    if [row[0] for row in rows] != list(seeds) or set(sizes) != set(seeds):
        raise RuntimeError("Java input probe did not return the requested seeds (with sizes) in order; run ant build")
    return [(*row, *sizes[row[0]]) for row in rows]


def screen_scenario(scenario, command, project_root, candidates, properties, config_sha256):
    rows = probe_inputs(command, project_root, properties, candidates)
    accepted = [
        (position, seed, ccr, idr, nccr, data, image)
        for position, (seed, ccr, idr, nccr, data, image) in enumerate(rows, start=1)
        if matches_scenario(scenario, nccr, image / data)
    ]
    selected = accepted[:TARGET_COUNT]
    complete = len(selected) == TARGET_COUNT
    return {
        "input_properties_sha256": config_sha256,
        "qualifying_candidates": len(accepted),
        "qualifying_initial_candidates": sum(row[0] <= INITIAL_COUNT for row in accepted),
        "selection_cutoff": selected[-1][0] if complete else len(candidates),
        "complete": complete,
        "seeds": [row[1] for row in selected],
        "selected_input_metrics": {
            str(seed): {"ccr_data": ccr, "idr_image": idr, "nccr_total": nccr}
            for _, seed, ccr, idr, nccr, _, _ in selected
        },
        "selected_size_metrics": {
            str(seed): {"mean_data_mb": data, "mean_image_mb": image, "size_ratio": image / data}
            for _, seed, _, _, _, data, image in selected
        },
    }


def save_manifest(output, manifest):
    # Publish atomically and never overwrite an existing experimental cohort.
    with tempfile.TemporaryDirectory(prefix=".valid-seeds-", dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        with temporary.open("w", encoding="utf-8") as target:
            json.dump(manifest, target, indent=2, allow_nan=False)
            target.write("\n")
        os.link(temporary, output)


def main(*, initial_seed=INITIAL_SEED, extension_seed=EXTENSION_SEED,
         output_name="valid_seeds_500_size_ratio.json", exclude_catalog=None, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--output", type=Path, default=HERE / output_name)
    parser.add_argument("--jobs", type=int, default=2, help="Concurrent input probes (default: 2)")
    parser.add_argument("--classes-dir", type=Path, help="Override the compiled simulator directory")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    output = args.output.resolve()
    if output.exists():
        parser.error(f"output already exists: {output}; choose another --output")

    exclusions = {}
    excluded = set()
    if exclude_catalog is not None:
        raw = exclude_catalog.read_bytes()
        reference = json.loads(raw)
        ids = reference.get("candidate_seeds", [])
        if (reference.get("complete") is not True or len(ids) != CANDIDATE_COUNT
                or any(type(seed) is not int or not 1000 <= seed < 1_000_000 for seed in ids)
                or len(set(ids)) != CANDIDATE_COUNT
                or any(not set(cohort["seeds"]).issubset(ids)
                       for cohort in reference["scenarios"].values())):
            parser.error(f"invalid reference catalog: {exclude_catalog}")
        excluded = set(ids)
        exclusions = {
            "excluded_catalog": exclude_catalog.name,
            "excluded_catalog_sha256": hashlib.sha256(raw).hexdigest(),
        }

    project_root, command = resolve_runtime()
    classpath_index = command.index("-cp") + 1
    entries = command[classpath_index].split(os.pathsep)
    if args.classes_dir is not None:
        entries[0] = str(args.classes_dir.resolve())
    classes_dir = Path(entries[0])
    if not (classes_dir / "net/gripps/cloud/nfv/main/NFVSchedulingTest.class").is_file():
        parser.error("simulator classes not found; run ant build first")
    command[classpath_index] = os.pathsep.join(entries)
    classes_hash = fingerprint_files(classes_dir.rglob("*.class"), classes_dir)
    candidates = candidate_seeds(initial_seed, extension_seed, excluded)
    configs = {scenario: input_properties(scenario) for scenario in SCENARIOS}
    results = {}
    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        futures = {
            executor.submit(
                screen_scenario, scenario, command, project_root, candidates, *configs[scenario]
            ): scenario
            for scenario in SCENARIOS
        }
        for future in as_completed(futures):
            scenario = futures[future]
            row = future.result()
            results[scenario] = row
            print(f"{scenario}: selected={len(row['seeds'])}/{TARGET_COUNT}, "
                  f"qualified={row['qualifying_candidates']}/{CANDIDATE_COUNT}, "
                  f"cutoff={row['selection_cutoff']}", flush=True)
    if classes_hash != fingerprint_files(classes_dir.rglob("*.class"), classes_dir):
        raise RuntimeError("Simulator classes changed during screening; rerun after the build finishes")

    shortfalls = [scenario for scenario in SCENARIOS if not results[scenario]["complete"]]
    save_manifest(output, {
        "schema_version": 1,
        "complete": not shortfalls,
        "experiment_series": list(SERIES),
        "target_valid_seeds_per_scenario": TARGET_COUNT,
        "candidate_count_per_scenario": CANDIDATE_COUNT,
        "initial_candidate_count": INITIAL_COUNT,
        "initial_rng_seed": initial_seed,
        "extension_rng_seed": extension_seed,
        "candidate_seeds": candidates,
        **exclusions,
        "classes_sha256": classes_hash,
        "filter": {
            "nccr_edges": BUCKET_EDGES,
            "nccr_interval": "(lower, upper]",
            "size_ratio_edges": SIZE_RATIO_EDGES,
            "size_ratio_interval": "(lower, upper]",
            "size_ratio": "mean image size / mean data size of the edges that carry data",
            "size_ratio_letters": "a-h = size-ratio buckets 1-8",
        },
        "shortfalls": shortfalls,
        "scenarios": {scenario: results[scenario] for scenario in SCENARIOS},
    })
    print(f"Wrote {output}")
    if shortfalls:
        print(f"Incomplete cohort: {', '.join(shortfalls)}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
