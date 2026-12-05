"""Test zeta crossing angles as predictors of long-run counts in unvisited territories."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from math import cos, fsum, hypot, log, remainder, sin, tau
from pathlib import Path
from random import Random
from statistics import fmean

from locate_runs import packed_scan

ROOT = Path(__file__).resolve().parents[1]
SCHEDULES = 8
TERRITORIES = 100
PILOT = 20
POLICIES = ("directed", "directed_feedback", "heights_feedback", "shuffled_feedback")


def zero_data():
    import mpmath as mp

    with mp.workdps(45):
        rows = []
        for j in range(1, 9):
            rho = mp.zetazero(j)
            v = 1j * mp.zeta(rho, derivative=1)
            slope = mp.siegelz(rho.imag, derivative=1)
            assert abs(v - mp.exp(-1j * mp.siegeltheta(rho.imag)) * slope) < mp.mpf("1e-38")
            rows.append({"height": float(rho.imag), "angle": float(mp.arg(v))})
        return rows


def window_wave(omega, angle, start, width):
    """Sum cos(omega * e + angle) over the integer window by geometric summation."""
    size = sin(omega * width / 2) / sin(omega / 2)
    return size * cos(omega * (start + (width - 1) / 2) + angle)


def curves(zeros, width):
    shuffled = [row["angle"] for row in zeros]
    Random(14929).shuffle(shuffled)
    angles = {
        "directed": [r["angle"] for r in zeros],
        "heights": [0.0] * len(zeros),
        "shuffled": shuffled,
    }
    result = {}
    for label, phases in angles.items():
        wave = [0.0] * TERRITORIES
        for row, phase in zip(zeros, phases):
            gamma = row["height"]
            omega = remainder(gamma * log(2), tau)
            weight = 1 / hypot(0.5, gamma)
            for i in range(TERRITORIES):
                wave[i] += weight * window_wave(omega, phase, 1 + i * width, width)
        result[label] = wave
    return result


def pilot_orientation(scores, counts, pilot):
    avg = fmean(counts[i] for i in pilot)
    covariance = fsum(scores[i] * (counts[i] - avg) for i in pilot)
    return (covariance > 0) - (covariance < 0)


def chosen_count(scores, orientation, counts, group):
    if orientation == 0:
        return fmean(counts[i] for i in group)
    best = max(orientation * scores[i] for i in group)
    return fmean(counts[i] for i in group if orientation * scores[i] == best)


def run_modulus(n, zeros):
    width = (n - 1) // TERRITORIES
    scores = curves(zeros, width)
    targets = {}
    for label, t in (("half", (n.bit_length() + 1) // 2), ("rare", n.bit_length() - 3)):
        counts = [0] * TERRITORIES
        for e in packed_scan(n, 1, width * TERRITORIES, t):
            counts[(e - 1) // width] += 1
        totals = dict.fromkeys((*POLICIES, "blind", "best_possible"), 0.0)
        for trial in range(SCHEDULES):
            order = list(range(TERRITORIES))
            Random(788_341 * n + trial).shuffle(order)
            signs = {k: pilot_orientation(v, counts, order[:PILOT]) for k, v in scores.items()}
            for i in range(PILOT, TERRITORIES, 4):
                group = order[i:i + 4]
                totals["blind"] += fmean(counts[j] for j in group)
                totals["best_possible"] += max(counts[j] for j in group)
                totals["directed"] += chosen_count(scores["directed"], 1, counts, group)
                for k, curve in scores.items():
                    totals[k + "_feedback"] += chosen_count(curve, signs[k], counts, group)
        targets[label] = totals
    return {"n": n, "width": width, "targets": targets}


def summarize(rows):
    result = {}
    for target in ("half", "rare"):
        bands = [[r["targets"][target] for r in rows if r["n"].bit_length() == b] for b in (16, 20, 24)]
        contrasts = [(k, "blind") for k in POLICIES]
        contrasts.extend(("directed_feedback", k) for k in ("shuffled_feedback", "heights_feedback"))
        rng = Random(74467)
        estimates = {f"{a}_vs_{b}": [] for a, b in contrasts}
        for _ in range(2000):
            sample = [row for band in bands for row in rng.choices(band, k=len(band))]
            totals = {k: sum(r[k] for r in sample) for k in (*POLICIES, "blind")}
            for a, b in contrasts:
                estimates[f"{a}_vs_{b}"].append(100 * (totals[a] / totals[b] - 1))
        totals = {k: sum(r["targets"][target][k] for r in rows) for k in rows[0]["targets"][target]}
        summary = {}
        for a, b in contrasts:
            name = f"{a}_vs_{b}"
            values = sorted(estimates[name])
            summary[name] = {
                "gain_pct": 100 * (totals[a] / totals[b] - 1),
                "interval_95_pct": [values[49], values[1949]],
            }
        result[target] = {"hits": totals, "contrasts": summary}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    zeros = zero_data()
    source = json.loads((ROOT / "results/character-routing.json").read_text())
    cohorts = [[r["n"] for r in c["moduli"]] for c in (source, source["replication"])]
    assert set(cohorts[0]).isdisjoint(cohorts[1])
    result = {"zeros": zeros, "schedules": SCHEDULES, "territories": TERRITORIES, "pilot": PILOT}
    with ProcessPoolExecutor(args.workers) as workers:
        for name, numbers in zip(("primary", "replication"), cohorts):
            rows = list(workers.map(run_modulus, numbers, [zeros] * len(numbers)))
            result[name] = {"summary": summarize(rows), "moduli": rows}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
