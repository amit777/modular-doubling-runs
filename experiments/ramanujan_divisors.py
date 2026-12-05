"""Can long-run reports flag a small prime divisor before a repeat gives an order multiple?"""

import argparse
import json
from math import prod, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, median


ROOT = Path(__file__).resolve().parents[1]
PRIMES = (3, 5, 7)
SCHEDULES = 8
BUDGET = 8192


def pilot(n, schedule):
    rng = Random(n * 936_713 + schedule)
    limit = (n - 1) >> ((n.bit_length() + 1) // 2 - 1)
    phases = {q: [0] * q for q in PRIMES}
    phase_period = prod(PRIMES)
    stop = n * n // phase_period * phase_period
    seen = {}
    for probe in range(1, BUDGET + 1):
        e = rng.randrange(1, stop + 1)
        x = pow(2, e, n)
        if x > limit or x % 2 == 0:
            continue
        if x in seen and seen[x] == e:
            continue
        if x == 1 or x in seen:
            return phases, probe
        seen[x] = e
        for q in PRIMES:
            phases[q][e % q] += 1
    return phases, None


def score(bins):
    """Standardized excess of ordered hit pairs in the same phase."""
    count, q = sum(bins), len(bins)
    pairs = count * (count - 1)
    if not pairs:
        return 0.0
    equal = sum(v * (v - 1) for v in bins)
    return (q * equal - pairs) / sqrt(2 * (q - 1) * pairs)


def summarize(rows, q):
    # Compare independent moduli of the same size on the same schedule index.
    # Resample entire moduli, keeping each modulus's eight outcomes together.
    bands = []
    counts = {}
    for bits in (16, 20, 24):
        band = [r for r in rows if r["n"].bit_length() == bits]
        positive = [r["scores"][q] for r in band if r["period"] % q == 0]
        negative = [r["scores"][q] for r in band if r["period"] % q != 0]
        counts[bits] = [len(positive), len(negative)]
        if not positive or not negative:
            continue
        matrix = [
            [fmean((x > y) + 0.5 * (x == y) for x, y in zip(p, n)) for n in negative]
            for p in positive
        ]
        bands.append(matrix)
    mean_auc = fmean(fmean(fmean(row) for row in band) for band in bands)
    rng = Random(1280 + q)
    bootstrap = []
    for _ in range(2000):
        estimates = []
        for matrix in bands:
            pos, neg = len(matrix), len(matrix[0])
            ix = rng.choices(range(pos), k=pos)
            iy = rng.choices(range(neg), k=neg)
            estimates.append(fmean(matrix[i][j] for i in ix for j in iy))
        bootstrap.append(fmean(estimates))
    bootstrap.sort()
    return {"auc": mean_auc, "interval_95": [bootstrap[49], bootstrap[1949]], "classes_by_bits": counts}


def study(cohort):
    rows = []
    for record in cohort["moduli"]:
        n = record["n"]
        schedules = [pilot(n, j) for j in range(SCHEDULES)]
        rows.append({
            "n": n,
            "scores": {q: [score(phases[q]) for phases, _ in schedules] for q in PRIMES},
            "hits": [sum(phases[PRIMES[0]]) for phases, _ in schedules],
            "certificate_at": [end for _, end in schedules],
        })
    # The known orders enter only after the pilots and scores are fixed.
    truth = {row["n"]: row["period"] for row in cohort["moduli"]}
    for r in rows:
        r["period"] = truth[r["n"]]
    hits = [h for r in rows for h in r["hits"]]
    return {
        "schedules": len(hits),
        "median_reports": median(hits),
        "under_two_reports": sum(h < 2 for h in hits),
        "stopped_at_certificate": sum(end is not None for r in rows for end in r["certificate_at"]),
        "by_prime": {q: summarize(rows, q) for q in PRIMES},
        "moduli": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = json.loads((ROOT / "results/character-routing.json").read_text())
    result = {"probe_budget": BUDGET, "schedules_per_modulus": SCHEDULES}
    for label, cohort in (("first", source), ("replication", source["replication"])):
        result[label] = study(cohort)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
