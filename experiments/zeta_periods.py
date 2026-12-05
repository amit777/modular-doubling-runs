"""Check whether the observed modular orders bring zeta crossing angles back to zero."""

import json
from math import degrees, remainder, tau
from pathlib import Path
from random import Random
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]
TOLERANCE = 10  # degrees after one complete modular orbit
CONTROLS = 256


def near_returns(order, angles):
    return sum(abs(degrees(remainder(order * angle, tau))) <= TOLERANCE for angle in angles)


def compare(record, angles):
    r = record["period"]
    # Match the binary length and the exact power of two dividing the order.
    unit = r & -r
    lower = 1 << (r.bit_length() - 1)
    first = lower + (unit - lower) % (2 * unit)
    candidates = range(first, 2 * lower, 2 * unit)
    rng = Random(3012421 * record["n"])
    controls = candidates if len(candidates) <= CONTROLS else rng.sample(candidates, CONTROLS)
    return {
        "n": record["n"], "period": r,
        "near": near_returns(r, angles),
        "control_mean": fmean(near_returns(c, angles) for c in controls),
        "control_count": len(controls),
    }


def study(records, angles):
    rows = [compare(r, angles) for r in records]
    bands = [[r for r in rows if r["n"].bit_length() == b] for b in (16, 20, 24)]
    rng = Random(16339)
    scale = 100 / (len(rows) * len(angles))
    differences = []
    for _ in range(2000):
        sample = [r for band in bands for r in rng.choices(band, k=len(band))]
        differences.append(scale * sum(r["near"] - r["control_mean"] for r in sample))
    differences.sort()
    observed = sum(r["near"] for r in rows)
    control = sum(r["control_mean"] for r in rows)
    return {
        "angle_order_pairs": len(rows) * len(angles),
        "close_pairs": observed, "observed_pct": scale * observed, "control_pct": scale * control,
        "difference_pp": scale * (observed - control),
        "paired_95_interval_pp": [differences[49], differences[1949]], "moduli": rows,
    }


if __name__ == "__main__":
    data = ROOT / "results"
    angles = [z["angle"] for z in json.loads((data / "zeta-directions.json").read_text())["zeros"]]
    source = json.loads((data / "character-routing.json").read_text())
    result = {"tolerance_degrees": TOLERANCE, "max_controls_per_modulus": CONTROLS}
    for name, cohort in (("primary", source), ("replication", source["replication"])):
        result[name] = study(cohort["moduli"], angles)
    (data / "zeta-periods.json").write_text(json.dumps(result, indent=2) + "\n")
