"""Prospective whole-window routing with shifted finite Ramanujan sums."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from math import gcd, lcm
from pathlib import Path
from random import Random
from statistics import fmean

from locate_runs import packed_scan

ROOT = Path(__file__).resolve().parents[1]


PERIODS = (2, 3, 4, 5, 7, 8)
CYCLE = lcm(*PERIODS)
PILOT = 8192
TRIALS = 8


def mobius(n):
    factors = 0
    for p in range(2, n + 1):
        if n % p == 0:
            n //= p
            factors += 1
            if n % p == 0:
                return 0
    return (-1) ** factors


def ramanujan(q, h):
    return sum(d * mobius(q // d) for d in range(1, q + 1) if gcd(q, h) % d == 0)


def fit(exposures, hits):
    """Compute the shifted-kernel fit from exposed phases and binary pilot labels."""
    total = sum(hits)
    centered = [PILOT * h - total * s for h, s in zip(hits, exposures)]
    curves = []
    for q in PERIODS:
        folded = [sum(centered[j::q]) for j in range(q)]
        cq = [ramanujan(q, j) for j in range(q)]
        curves.append([sum(c * cq[(x - j) % q] for j, c in enumerate(folded)) for x in range(q)])
    return curves


def score_window(curves, start, width):
    # Complete periods cancel. The common positive normalization does not affect ranking.
    return sum(
        sum(curve[(start + j) % len(curve)] for j in range(width % len(curve))) for curve in curves
    )


def study(n):
    threshold = (n.bit_length() + 1) // 2
    upper = (n - 1) >> (threshold - 1)
    totals = {}
    for trial in range(TRIALS):
        rng = Random(860_354_219 * n + trial)
        exposures, hits = [0] * CYCLE, [0] * CYCLE
        for _ in range(PILOT):
            e = rng.randrange(2 * n**2, 3 * n**2)
            x = pow(2, e, n)
            phase = e % CYCLE
            exposures[phase] += 1
            hits[phase] += x % 2 == 1 and x <= upper
        curves = fit(exposures, hits)
        for name, width in (("territory", (n - 1) // 100), ("128", 128), ("840", CYCLE)):
            if name == "territory":
                starts = [1 + index * (n - 1) // 100 for index in rng.sample(range(100), 4)]
            else:
                starts = [1 + index * width for index in rng.sample(range((n - 1) // width), 4)]
            scores = [score_window(curves, first, width) for first in starts]
            if name == "840":
                assert scores == [0] * 4
            choices = [i for i, value in enumerate(scores) if value == max(scores)]
            outcomes = [len(packed_scan(n, e, width, threshold)) for e in starts]
            row = totals.setdefault(name, {"chosen": 0.0, "blind": 0.0, "oracle": 0, "choices": 0})
            row["chosen"] += fmean(outcomes[i] for i in choices)
            row["blind"] += fmean(outcomes)
            row["oracle"] += max(outcomes)
            row["choices"] += len(choices) < 4
    return {"n": n, "scores": totals}


def summarize(rows):
    result = {}
    bands = [[r for r in rows if r["n"].bit_length() == b] for b in (16, 20, 24)]
    for name in ("territory", "128", "840"):
        group = [r["scores"][name] for r in rows]
        total = {key: sum(x[key] for x in group) for key in group[0]}
        by_size = [[r["scores"][name] for r in band] for band in bands]
        rng = Random(5_432_501)
        gains = []
        for _ in range(2000):
            resample = [r for band in by_size for r in rng.choices(band, k=len(band))]
            gains.append(
                100 * (sum(r["chosen"] for r in resample) / sum(r["blind"] for r in resample) - 1)
            )
        gains.sort()
        result[name] = {
            "total": total,
            "gain_percent": 100 * (total["chosen"] / total["blind"] - 1),
            "paired_gain_percent_interval": [gains[49], gains[1949]],
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    source = json.loads((ROOT / "results" / "character-routing.json").read_text())
    groups = {
        label: [r["n"] for r in band["moduli"]]
        for label, band in (("primary", source), ("replication", source["replication"]))
    }
    assert not set(groups["primary"]).intersection(groups["replication"])
    result = {"periods": PERIODS, "pilot_probes": PILOT, "trials_per_modulus": TRIALS}
    with ProcessPoolExecutor(args.workers) as pool:
        for name, numbers in groups.items():
            rows = list(pool.map(study, numbers))
            result[name] = {"summary": summarize(rows), "moduli": rows}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
