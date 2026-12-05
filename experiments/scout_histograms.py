"""Pool scout histograms, predict an unseen exact bucket, and test window selection."""

import argparse
import gzip
import json
from math import sqrt
import multiprocessing as mp
import os
from pathlib import Path
from random import Random

from locate_runs import direct_scan, target_count
from transfer_windows import cohorts
from worked_examples import runs


BUDGETS = (4, 16, 64)
BUCKET = 10
PILOT = 32
TEST = 1024
REGIONS = 4
TRIALS = 16


def histogram(modulus, start, length):
    counts = [0] * (modulus.bit_length() + 1)
    value = pow(2, start, modulus)
    for _ in range(length):
        if value & 1:
            counts[((modulus - 1) // value).bit_length()] += 1
        value = 2 * value % modulus
    return counts


def sum_histograms(rows):
    return list(map(sum, zip(*rows)))


def collect(modulus):
    span = modulus**2
    records = []
    for trial in range(TRIALS):
        rng = Random(982451653 * modulus + trial)
        labels = list(range(REGIONS))
        rng.shuffle(labels)
        pilots, tests, starts, all_blocks = [], [], [], []
        for label in labels:
            first = (2 + 3 * label) * span + rng.randrange(span)
            blocks = rng.sample(range(4096 // PILOT), 16)
            rows = [histogram(modulus, first - 4096 + b * PILOT, PILOT) for b in blocks]
            all_blocks.extend(rows)
            pilots.append([sum_histograms(rows[:budget // REGIONS]) for budget in BUDGETS])
            counts = histogram(modulus, first, TEST)
            # The independently written start predicate checks the primary test bucket.
            assert counts[BUCKET] == (len(direct_scan(modulus, first, TEST, BUCKET))
                                      - len(direct_scan(modulus, first, TEST, BUCKET + 1)))
            tests.append(counts)
            starts.append(first)
        four_workers = [sum_histograms(all_blocks[j::4]) for j in range(4)]
        assert sum_histograms(four_workers) == sum_histograms(all_blocks)
        records.append(dict(modulus=modulus, trial=trial, starts=starts, pilots=pilots, tests=tests))
    return records


def bucket_width(modulus, length):
    return target_count(modulus, length) - target_count(modulus, length + 1)


def forecast(counts, modulus, exposure, future):
    donor_counts = sum(counts[BUCKET - 3:BUCKET])
    donor_width = sum(bucket_width(modulus, t) for t in range(BUCKET - 3, BUCKET))
    return (future / exposure) * donor_counts * bucket_width(modulus, BUCKET) / donor_width


def evaluate(records):
    output = {}
    for i, budget in enumerate(BUDGETS):
        sums = dict(observed=0, predicted=0., geometry=0., error_sq=0.,
                    geometry_error_sq=0., zero_error_sq=0., chosen=0, blind=0., oracle=0)
        for row in records:
            n = row["modulus"]
            samples = [region[i] for region in row["pilots"]]
            local = [forecast(hist, n, PILOT * budget // REGIONS, TEST) for hist in samples]
            observed = [hist[BUCKET] for hist in row["tests"]]
            truth = sum(observed)
            prediction = sum(local)
            geometry = TEST * REGIONS * bucket_width(n, BUCKET) / (n - 1)
            sums["observed"] += truth
            sums["predicted"] += prediction
            sums["geometry"] += geometry
            sums["error_sq"] += (prediction - truth)**2
            sums["geometry_error_sq"] += (geometry - truth)**2
            sums["zero_error_sq"] += truth**2
            sums["chosen"] += observed[local.index(max(local))]
            sums["blind"] += truth / REGIONS
            sums["oracle"] += max(observed)
        for method, key in (("pilot", "error_sq"), ("geometry", "geometry_error_sq"),
                            ("zero", "zero_error_sq")):
            sums[method + "_rmse"] = sqrt(sums.pop(key) / len(records))
        output[str(budget)] = sums
    return dict(schedules=len(records), moduli=len({r["modulus"] for r in records}), budgets=output)


def missing(row):
    return all(not region[-1][BUCKET] for region in row["pilots"])


def spatial_interval(records):
    """Exploratory paired bootstrap, preserving each modulus's entire set of trials."""
    groups = {}
    for row in records:
        n = row["modulus"]
        group = groups.setdefault(n.bit_length(), {}).setdefault(n, [0, 0.])
        if missing(row):
            donors = [sum(region[-1][BUCKET - 3:BUCKET]) for region in row["pilots"]]
            truth = [hist[BUCKET] for hist in row["tests"]]
            group[0] += 1
            group[1] += truth[donors.index(max(donors))] - sum(truth) / REGIONS
    rng = Random(20261205)
    gains = []
    for _ in range(4000):
        count, gain = 0, 0.
        for group in groups.values():
            for trials, delta in rng.choices(list(group.values()), k=len(group)):
                count += trials
                gain += delta
        gains.append(gain / count)
    gains.sort()
    return [gains[99], gains[3899]]


def calibration(original, test):
    """Use a single cohort-specific correction learned only on the original moduli."""
    scores = {}
    for bits in (16, 20, 24):
        old = original[str(bits)]["missing"]["budgets"]["64"]
        scale = old["observed"] / old["predicted"]
        rows = [row for row in test if row["modulus"].bit_length() == bits and missing(row)]
        observed = raw_total = raw_sse = corrected_sse = 0
        for row in rows:
            truth = sum(h[BUCKET] for h in row["tests"])
            pooled = sum_histograms([p[-1] for p in row["pilots"]])
            estimate = forecast(pooled, row["modulus"], PILOT * 64, REGIONS * TEST)
            observed += truth
            raw_total += estimate
            raw_sse += (truth - estimate)**2
            corrected_sse += (truth - scale * estimate)**2
        scores[bits] = dict(schedules=len(rows), scale=scale, observed=observed,
                            raw=raw_total, corrected=scale*raw_total,
                            raw_rmse=sqrt(raw_sse/len(rows)), corrected_rmse=sqrt(corrected_sse/len(rows)))
    return scores


def summary(records):
    result = {}
    for bits in (12, 16, 20, 24):
        band = [r for r in records if r["modulus"].bit_length() == bits]
        result[str(bits)] = dict(
            all=evaluate(band), missing=evaluate([r for r in band if missing(r)]),
            pilot_histogram=sum_histograms([r[-1] for row in band for r in row["pilots"]]),
            test_histogram=sum_histograms([h for row in band for h in row["tests"]]),
        )
    result["pooled_missing"] = evaluate([r for r in records if missing(r)])
    example = next(r for r in records if r["modulus"].bit_length() == 16 and missing(r))
    pooled = sum_histograms([pilot[-1] for pilot in example["pilots"]])
    tests = sum_histograms(example["tests"])
    result["example"] = dict(modulus=example["modulus"], trial=example["trial"], pilot=pooled,
                             test=tests, predicted=forecast(pooled, example["modulus"],
                                                            PILOT * BUDGETS[-1], REGIONS * TEST))
    result["spatial_gain_interval"] = spatial_interval(records)
    for bits in (12, 16):
        empty = 0
        for n in sorted({r["modulus"] for r in records if r["modulus"].bit_length() == bits}):
            cycle = list(runs(n))
            empty += all(length != BUCKET for _, _, length in cycle)
            if n == example["modulus"]:
                result["example"]["cycle_length"] = sum(length for _, _, length in cycle)
                result["example"]["cycle_histogram"] = [
                    sum(length == j for _, _, length in cycle) for j in range(bits + 1)]
        result[str(bits)]["whole_cycle_empty"] = empty
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    args.out.mkdir(parents=True, exist_ok=True)
    inputs = [n for band in cohorts() for n in band]
    with mp.get_context("spawn").Pool(args.workers) as pool:
        records = [row for group in pool.map(collect, inputs) for row in group]
        fresh_inputs = [n for band in cohorts(fresh=True) if band[0].bit_length() <= 24 for n in band]
        assert set(fresh_inputs).isdisjoint(inputs)
        held_out = [row for group in pool.map(collect, fresh_inputs) for row in group]
    raw = json.dumps(records, separators=(",", ":")).encode()
    (args.out / "scout-histograms.json.gz").write_bytes(gzip.compress(raw, mtime=0))
    fresh_raw = json.dumps(held_out, separators=(",", ":")).encode()
    (args.out / "scout-histograms-calibration.json.gz").write_bytes(gzip.compress(fresh_raw, mtime=0))
    result = summary(records)
    result["held_out_calibration"] = calibration(result, held_out)
    (args.out / "scout-histogram-summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["pooled_missing"], indent=2))
