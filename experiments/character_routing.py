"""Rank interleaved exponent paths using candidate Jacobi signs and optional pilot hits."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from statistics import fmean

from transfer_windows import cohorts
from worked_examples import runs

ROOT = Path(__file__).resolve().parents[1]
PILOT = 4096
TRIALS = 8


def jacobi(x, n):
    """Return (x/n) for positive odd n by quadratic reciprocity."""
    sign = 1
    x %= n
    while x:
        while x % 2 == 0:
            x //= 2
            if n % 8 in (3, 5):
                sign = -sign
        if x % 4 == n % 4 == 3:
            sign = -sign
        x, n = n % x, x
    return sign if n == 1 else 0


def choose_even(even, odd):
    if even == odd:
        return 0.5
    return float(even > odd)


def candidate_counts(n, threshold, include_one):
    limit = (n - 1) >> (threshold - 1)
    counts = [0, 0]
    for x in range(1 if include_one else 3, limit + 1, 2):
        symbol = jacobi(x, n)
        if symbol:
            counts[int(symbol == -1)] += 1
    return counts


def predictions(candidates, pilot, eligible):
    even_weight = {"blind": 0.5, "even": 0.5, "sign": 0.5, "pilot": 0.5, "updated": 0.5}
    if not eligible:
        return even_weight
    even_weight["even"] = 1.0
    total = sum(candidates)
    if not total:
        return even_weight
    even_weight["sign"] = choose_even(*candidates)
    even_weight["pilot"] = choose_even(*pilot)
    # The common denominator cancels in the updated majority comparison.
    even_weight["updated"] = choose_even(*(4 * c + p * total for c, p in zip(candidates, pilot)))
    return even_weight


def study(n):
    bits = n.bit_length()
    eligible = jacobi(2, n) == -1
    targets = {
        "half": ((bits + 1) // 2, True),
        "rare": (bits - 3, True),
        "half_other": ((bits + 1) // 2, False),
        "rare_other": (bits - 3, False),
        "maximum": (bits, True),
    }
    candidates = {key: candidate_counts(n, t, inc) for key, (t, inc) in targets.items()}
    routes = {key: [] for key in targets}
    for trial in range(TRIALS):
        rng = Random(53_121_511 * n + trial)
        pilot = {key: [0, 0] for key in targets}
        for _ in range(PILOT):
            e = rng.randrange(1, n * n + 1)
            x = pow(2, e, n)
            if x % 2 == 0 or (x << (targets["half"][0] - 1)) >= n:
                continue
            length = ((n - 1) // x).bit_length()
            for key, (t, inc) in targets.items():
                if length >= t and (inc or x != 1):
                    pilot[key][e % 2] += 1
        for key in targets:
            routes[key].append(predictions(candidates[key], pilot[key], eligible))

    # Evaluation starts after the routes have been chosen.
    observed = {key: [0, 0] for key in targets}
    period = 0
    for e, x, length in runs(n):
        period += length
        if length >= targets["half"][0] and eligible:
            assert jacobi(x, n) == (-1) ** (e % 2)
        for key, (t, inc) in targets.items():
            if length >= t and (inc or x != 1):
                observed[key][e % 2] += 1
    assert not eligible or period % 2 == 0
    scores = {}
    for key, trials in routes.items():
        counts = observed[key]
        # Over two successive odd-length periods, both parities see every phase.
        rates = [2 * c / period for c in counts] if period % 2 == 0 else [sum(counts) / period] * 2
        weights = {m: fmean(r[m] for r in trials) for m in trials[0]}
        scores[key] = {
            "candidates": candidates[key],
            "orbit_counts": counts,
            "choose_even": weights,
            "rates": {m: w * rates[0] + (1 - w) * rates[1] for m, w in weights.items()},
        }
    assert sum(observed["maximum"]) == 1
    if eligible:
        assert scores["maximum"]["rates"]["sign"] == 2 / period
    return {"n": n, "period": period, "eligible": eligible, "targets": scores}


def summarize(rows):
    out = {}
    by_size = [[r for r in rows if r["n"].bit_length() == b] for b in (16, 20, 24)]
    rng = Random(20261205)
    # Resample independent numbers, preserving all outcomes for a number.
    samples = [[r for band in by_size for r in rng.choices(band, k=len(band))] for _ in range(2000)]
    for key in rows[0]["targets"]:
        rates = [r["targets"][key]["rates"] for r in rows]
        mean = {m: fmean(a[m] for a in rates) for m in rates[0]}
        gain = {}
        for m in ("sign", "updated"):
            diffs = []
            for sample in samples:
                a = [r["targets"][key]["rates"] for r in sample]
                diffs.append(100 * (sum(row[m] for row in a) / sum(row["blind"] for row in a) - 1))
            diffs.sort()
            gain[m] = [diffs[49], diffs[1949]]
        out[key] = {"rates": mean, "gain_percent_interval": gain}
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    earlier = json.loads((ROOT / "results/iterative-tail.json").read_text())
    numbers = [row["n"] for band in earlier.values() for row in band["moduli"]]
    replication = [
        n for group in cohorts(fresh=True) for n in group if n.bit_length() in (16, 20, 24)
    ]
    assert len(set(numbers)) == len(set(replication)) == 96 and set(numbers).isdisjoint(replication)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(study, numbers))
        repeat_rows = list(pool.map(study, replication))
    report = {
        "pilot_probes": PILOT,
        "pilot_schedules": TRIALS,
        "moduli": rows,
        "summary": summarize(rows),
        "replication": {"moduli": repeat_rows, "summary": summarize(repeat_rows)},
    }
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
