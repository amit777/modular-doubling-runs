"""Estimate the period from lower run-length buckets before an exact long-run repeat."""

import argparse
from bisect import bisect_right
from collections import Counter
import json
from math import log2
import multiprocessing as mp
import os
from pathlib import Path
from random import Random
from statistics import median

from scout_histograms import bucket_width
from transfer_windows import cohorts
from worked_examples import runs


BUDGETS = (128, 512, 2048, 8192)
SIZES = (16, 20, 24)


def census(n):
    sizes = Counter()
    for _, _, length in runs(n):
        sizes[length] += 1
    bits = n.bit_length()
    assert sizes[bits] == 1
    r = sum(t * amount for t, amount in sizes.items())
    possible = (3 << (bits - 2)) < n
    j2 = 1 if n % 8 in (1, 7) else -1
    j3 = 0 if n % 3 == 0 else (1 if n % 12 in (1, 11) else -1)
    excluded = not possible or j3 == 0 or (j2 == 1 and j3 == -1)
    assert sizes[bits - 1] in (0, 1) and (not excluded or not sizes[bits - 1])
    runner = max((t for t in sizes if t < bits), default=0)
    return dict(period=r, histogram=dict(sizes), adjacent=sizes[bits - 1], eligible=possible,
                parity_excluded=bool(possible and excluded), runner_length=runner, runner_count=sizes[runner])


def features(n, hist, budget):
    used = range(2, (n.bit_length() + 1) // 2 + 1)
    width = sum(bucket_width(n, t) for t in used)
    total = sum(panel[t] for panel in hist for t in used)
    cross, norm = 0., 0.
    for t in used:
        q = bucket_width(n, t) / (n - 1)
        a, b = (2 * panel[t] / budget for panel in hist)
        cross += (a - q) * (b - q) / q
        norm += 1 - q
    raw = 1 / (n - 1) + (1 - 1 / (n - 1)) * cross / norm
    return dict(rough=n * raw, smooth=total / (budget * width))


def blind_samples(n, trial):
    """Yield samples up to, and excluding, the first long-start certificate."""
    threshold = (n.bit_length() + 1) // 2
    rng = Random(49_979_687 * n + trial)
    seen = {}
    for i in range(1, max(BUDGETS) + 1):
        k = rng.randrange(1, n*n + 1)
        x = pow(2, k, n)
        length = ((n - 1) // x).bit_length() if x % 2 else 0
        if length >= threshold:
            old = seen.setdefault(x, k)
            if x == 1 or old != k:
                break
        yield i, k, x, length


def collect(n):
    trials = []
    for trial in range(16):
        panels = [Counter(), Counter()]
        adjacent = False
        rows = {}
        for i, _, _, length in blind_samples(n, trial):
            if length:
                panels[i % 2][length] += 1
                adjacent |= length == n.bit_length() - 1
            if i in BUDGETS:
                rows[i] = dict(**features(n, panels, i), saw_adjacent=adjacent)
        trials.append(rows)
    # Whole-cycle labels are computed after sampling. They never enter the sampler.
    return dict(modulus=n, labels=census(n), trials=trials)


def samples(group, budget, common=False):
    return [(mod["modulus"], mod["labels"]["period"], trial[budget])
            for mod in group for trial in mod["trials"]
            if budget in trial and (not common or max(BUDGETS) in trial)]


def fit(train):
    prior = median(n / r for n, r, _ in train)
    ordered = sorted(row["rough"] for _, _, row in train)
    edges = [ordered[len(ordered) * i // 4] for i in (1, 2, 3)]
    groups = [[] for _ in range(4)]
    for n, r, row in train:
        groups[bisect_right(edges, row["rough"])].append(n / r)
    return prior, edges, [median(g) if g else prior for g in groups]


def measure(test, model):
    out = dict(schedules=len(test), moduli=len({n for n, _, _ in test}),
               adjacent_sighted=sum(row["saw_adjacent"] for _, _, row in test))
    if not test:
        return out
    rows = {"smooth": [], "raw": []}
    if model is not None:
        prior, edges, groups = model
        rows.update(prior=[], trained_shape=[])
    for n, r, row in test:
        lo = n.bit_length()
        smooth = 1 / row["smooth"] if row["smooth"] else n - 1
        raw = n / max(n / (n - 1), row["rough"])
        est = dict(smooth=smooth, raw=raw)
        if model is not None:
            est.update(prior=n/prior, trained_shape=n/groups[bisect_right(edges, row["rough"])])
        for method, guess in est.items():
            guess = max(lo, min(n - 1, guess))
            first = min(n - 128, max(1, round(guess) - 64))
            multiple = (first + r - 1) // r * r
            hit = multiple < first + 128
            if hit:
                assert pow(2, multiple, n) == 1
            rows[method].append((abs(log2(guess/r)), hit))
    out["metrics"] = {}
    for method, records in rows.items():
        errors, hits = zip(*records)
        out["metrics"][method] = dict(median_fold=2**median(errors), within_two=sum(e <= 1 for e in errors),
                                      window_hits=sum(hits))
    return out


def result(train, test):
    out = {}
    for budget in BUDGETS:
        train_rows = samples(train, budget)
        model = fit(train_rows) if train_rows else None
        out[budget] = dict(training=len(train_rows), training_moduli=len({n for n, _, _ in train_rows}),
                           eligible=measure(samples(test, budget), model),
                           common=measure(samples(test, budget, common=True), model))
    return dict(budgets=out, training_moduli=[m["modulus"] for m in train],
                test_census=[dict(modulus=m["modulus"], **m["labels"]) for m in test])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    train = {b[0].bit_length(): b for b in cohorts()}
    test = {b[0].bit_length(): b for b in cohorts(fresh=True)}
    output = {}
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for bits in SIZES:
            assert set(train[bits]).isdisjoint(test[bits])
            groups = pool.map(collect, train[bits] + test[bits])
            output[bits] = result(groups[:32], groups[32:])
            print(bits, [(s, v["eligible"]["schedules"]) for s, v in output[bits]["budgets"].items()],
                  flush=True)
    if args.output:
        args.output.write_text(json.dumps(output, indent=2) + "\n")
