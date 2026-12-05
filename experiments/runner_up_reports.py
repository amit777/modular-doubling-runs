"""Locate a run starting at 3 from pairs of retained, shorter-run observations."""

import argparse
from collections import Counter
import json
import multiprocessing as mp
import os
from pathlib import Path

from top_bucket import BUDGETS, SIZES, blind_samples
from transfer_windows import cohorts


def ratio_witnesses(n, first):
    pairs = []
    for x, a in first.items():
        y = 3 * x % n
        if y != x and y in first:
            delta = first[y] - a
            assert pow(2, delta, n) == 3
            pairs.append((delta, x, y))
    for i, (d, x, y) in enumerate(pairs):
        for j in range(i + 1, len(pairs)):
            e, u, v = pairs[j]
            if d != e and x not in (u, v) and y not in (u, v):
                assert pow(2, abs(d - e), n) == 1
                return pairs, True
    return pairs, False


def collect(n):
    bits = n.bit_length()
    possible = (3 << (bits - 2)) < n
    totals = {budget: Counter() for budget in BUDGETS}
    example = None
    for trial in range(16):
        first = {}
        direct = collision = False
        for i, k, x, length in blind_samples(n, trial):
            direct |= length == bits - 1
            if 2 <= length <= (bits + 1) // 2:
                old = first.setdefault(x, k)
                if old != k and not collision:
                    assert pow(2, abs(k - old), n) == 1
                    collision = True
            if i not in totals:
                continue
            pairs, two = ratio_witnesses(n, first) if possible else ([], False)
            positive = next((pair for pair in pairs if pair[0] > 0), None)
            totals[i].update(schedules=1, possible=int(possible), direct=int(direct),
                             witness=int(bool(pairs)), positive=int(positive is not None),
                             positive_unseen=int(positive is not None and not direct),
                             two_disjoint=int(two), collision=int(collision),
                             two_without_collision=int(two and not collision))
            if example is None and positive and not direct:
                delta, u, v = positive
                example = dict(trial=trial, budget=i, first=[first[u], u], second=[first[v], v],
                               predicted_exponent=delta)
    return dict(modulus=n, budgets=totals, example=example)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    output = {}
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for numbers in cohorts(fresh=True):
            bits = numbers[0].bit_length()
            if bits in SIZES:
                rows = pool.map(collect, numbers)
                totals = {s: Counter() for s in BUDGETS}
                for row in rows:
                    for s, counts in row["budgets"].items():
                        totals[s].update(counts)
                output[bits] = dict(totals=totals, moduli=rows)
                print(bits, [(s, v["witness"]) for s, v in totals.items()], flush=True)
    if args.output:
        args.output.write_text(json.dumps(output, indent=2) + "\n")
