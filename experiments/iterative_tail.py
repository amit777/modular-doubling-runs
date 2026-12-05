"""Blind sequential forecasts of a modular run histogram, with two measurement controls."""

import argparse
import json
import multiprocessing as mp
from collections import Counter
from functools import partial
from math import exp, isqrt, log
from pathlib import Path
from random import Random
from statistics import fmean

from scout_histograms import bucket_width, histogram
from transfer_windows import cohorts
from worked_examples import runs

BITS = (16, 20, 24)
PROBES = (128, 512, 2048, 8192, 32768)
PACKETS = (1, 4, 8, 16)
TRIALS = 8


def held_out(bits, exclude):
    bound = isqrt(2 ** (bits + 1))
    primes = [p for p in range(3, bound + 1, 2) if all(p % d for d in range(3, isqrt(p) + 1, 2))]
    pool = [
        p * q
        for i, p in enumerate(primes)
        for q in primes[i + 1 :]
        if q < 2 * p and (p * q).bit_length() == bits and p * q not in exclude
    ]
    return sorted(Random(5_730_077 + bits).sample(pool, 32))


def probabilities(n):
    counts = Counter(length for _, _, length in runs(n))
    period = sum(j * c for j, c in counts.items())
    return [counts[j] / period for j in range(n.bit_length() + 1)]


class Library:
    def __init__(self, n, donors):
        self.bits = n.bit_length()
        self.cut = (self.bits + 1) // 2
        allowed = [bucket_width(n, j) > 0 for j in range(self.cut, self.bits + 1)]
        if n % 3 == 0 or (n % 8 in (1, 7) and n % 12 in (5, 7)):
            allowed[-2] = False
        self.tails = [[p if ok else 0 for p, ok in zip(row[self.cut :], allowed)] for row in donors]
        self.fixed = list(map(fmean, zip(*self.tails)))
        self.profile = list(map(fmean, zip(*donors)))[: self.cut] + self.fixed
        bodies = [row[2 : self.cut] for row in donors]
        mean_body = list(map(fmean, zip(*bodies)))
        self.logs = []
        for body in bodies:
            # A small uniform-residue contribution keeps every observable category possible.
            probs = [
                0.9 * p + 0.09 * m + 0.01 * bucket_width(n, j) / (n - 1)
                for j, (p, m) in enumerate(zip(body, mean_body), 2)
            ]
            self.logs.append([log(p) for p in [*probs, 1 - sum(probs)]])
        self.shifts = Random(1_299_709 + self.bits).sample(range(1, len(donors)), 8)

    def weights(self, counts, exposure):
        assert len(counts) == self.cut
        visible = counts[2 : self.cut]
        categories = [*visible, exposure - sum(visible)]
        scores = [sum(c * p for c, p in zip(categories, row)) for row in self.logs]
        peak = max(scores)
        raw = [exp(s - peak) for s in scores]
        total = sum(raw)
        return [w / total for w in raw]

    def predict(self, weights, shift=0):
        tails = self.tails
        return [
            sum(w * tails[(i + shift) % len(tails)][j] for i, w in enumerate(weights))
            for j in range(len(self.fixed))
        ]

    def tilt(self, counts, exposure, cut, last):
        prior = 2048
        early = sum(self.profile[cut - 4 : cut - 2])
        late = sum(self.profile[cut - 2 : cut])
        early_scale = (sum(counts[cut - 4 : cut - 2]) / early + prior) / (exposure + prior)
        late_scale = (sum(counts[cut - 2 : cut]) / late + prior) / (exposure + prior)
        slope = max(-log(2) / 2, min(log(2) / 2, log(late_scale / early_scale) / 2))
        rates = [
            self.profile[j] * late_scale * exp(slope * (j - (cut - 1.5)))
            for j in range(cut, last + 1)
        ]
        coverage = sum(j * p for j, p in enumerate(rates, cut))
        return [p / max(1, coverage) for p in rates]


def errors(guess, actual, fallback):
    rate, truth = sum(guess), sum(actual)
    conditional = [p / rate for p in guess] if rate else [p / sum(fallback) for p in fallback]
    tv = sum(abs(p - a / truth) for p, a in zip(conditional, actual)) / 2
    return {
        "shape": tv,
        "relative_rate": abs(rate / truth - 1),
        "relative_top": abs(guess[-1] / actual[-1] - 1),
    }


def point_search(n, trial, library, actual):
    rng = Random(104_395_301 * n + trial)
    cut = library.cut
    starts = [0] * (library.bits + 1)
    covers = starts.copy()
    result = {}
    rehearsal = cut - 2
    fixed_interior = library.profile[rehearsal:cut]
    next_interior = fixed_interior
    last_counts = [0, 0]
    last_s = 0
    log_odds = 0.0
    for s in range(1, PROBES[-1] + 1):
        k = rng.randrange(1, n * n + 1)
        x = pow(2, k, n)
        trailing = (x & -x).bit_length() - 1
        odd = x >> trailing
        length = ((n - 1) // odd).bit_length()
        covers[length] += 1
        if trailing == 0:
            starts[length] += 1
        if s not in PROBES:
            continue
        body = starts[:cut]
        weights = library.weights(body, s)
        learned = library.predict(weights)
        if s == PROBES[0]:
            frozen = learned
        estimates = {
            "family": library.fixed,
            "frozen": frozen,
            "learned": learned,
            "start": [v / s for v in starts[cut:]],
            "covering": [covers[j] / (s * j) for j in range(cut, library.bits + 1)],
        }
        changes = [starts[rehearsal + i] - old for i, old in enumerate(last_counts)]
        classes = [*changes, s - last_s - sum(changes)]
        candidate = [*next_interior, 1 - sum(next_interior)]
        reference = [*fixed_interior, 1 - sum(fixed_interior)]
        log_odds += sum(c * log(p / q) for c, p, q in zip(classes, candidate, reference))
        weight = 1 / (1 + exp(-max(-700, min(700, log_odds))))
        tilted = library.tilt(body, s, cut, library.bits)
        estimates["tilt"] = tilted
        estimates["rehearsal"] = [
            weight * p + (1 - weight) * q for p, q in zip(tilted, library.fixed)
        ]
        last_counts = starts[rehearsal:cut]
        last_s = s
        next_interior = library.tilt(body[:rehearsal], s, rehearsal, cut - 1)
        scored = {name: errors(pred, actual, library.fixed) for name, pred in estimates.items()}
        shuffled = [
            errors(library.predict(weights, shift), actual, library.fixed)
            for shift in library.shifts
        ]
        scored["shuffled"] = {key: fmean(row[key] for row in shuffled) for key in shuffled[0]}
        result[s] = {
            "scores": scored,
            "saw_top_start": int(bool(starts[-1])),
            "saw_top_cover": int(bool(covers[-1])),
        }
    return result


def packet(n, x, cut):
    """Scan to the first complete-run boundary at least 128 positions away."""
    lower = [0] * cut
    hidden = Counter()  # evaluation only
    span = 0
    total_runs = 0
    while span < 128:
        length = ((n - 1) // x).bit_length()
        if length < cut:
            lower[length] += 1
        else:
            hidden[length] += 1
        span += length
        total_runs += 1
        x = (x << length) - n
    return x, span, lower, total_runs, hidden


def window_search(n, trial, library, actual):
    rng = Random(32_452_843 * n + trial)
    bits, cut = library.bits, library.cut
    regions = []
    for region in range(4):
        base = (2 * region + 1) * n * n + rng.randrange(n * n)
        x = pow(2, base, n)
        while x % 2 == 0:
            x = 2 * x % n
        records = {}
        exposure = residual = 0
        body = [0] * cut
        decoded = [0] * (bits - cut + 1)
        augmented = [0] * len(decoded)
        hidden = [0] * len(decoded)
        for batch in range(1, PACKETS[-1] + 1):
            x, width, lower, run_count, labels = packet(n, x, cut)
            remaining = width - sum(j * c for j, c in enumerate(lower))
            assert remaining == sum(j * c for j, c in labels.items())
            if 0 < remaining < 2 * cut:
                assert cut <= remaining <= bits and labels == {remaining: 1}
                decoded[remaining - cut] += 1
            h = run_count - sum(lower)
            if h and (h == 1 or remaining in (h * cut, h * bits)):
                length = remaining // h
                assert labels == {length: h}
                augmented[length - cut] += h
            exposure += width
            residual += remaining
            for j, count in enumerate(lower):
                body[j] += count
            for j, count in labels.items():
                hidden[j - cut] += count
            if batch in PACKETS:
                weights = library.weights(body, exposure)
                records[batch] = {
                    "exposure": exposure,
                    "hidden": hidden.copy(),
                    "decoded": decoded.copy(),
                    "augmented": augmented.copy(),
                    "rate": sum(library.predict(weights)),
                    "mass": residual / exposure,
                    "decoded_rate": sum(decoded) / exposure,
                }
        # No possible pilot overlaps the fixed future window, including the initial alignment.
        future = base + bits + max(PACKETS) * (128 + bits)
        truth = sum(histogram(n, future, 1024)[cut:])
        regions.append((records, truth))
    rng.shuffle(regions)  # unbiased resolution of exact forecast ties
    outcomes = [hits for _, hits in regions]
    result = {}
    for batch in PACKETS:
        reports = [records[batch] for records, _ in regions]
        exposure = sum(v["exposure"] for v in reports)
        decoded = list(map(sum, zip(*(v["decoded"] for v in reports))))
        hidden = list(map(sum, zip(*(v["hidden"] for v in reports))))
        augmented = list(map(sum, zip(*(v["augmented"] for v in reports))))
        counts = {
            "decoded": sum(decoded),
            "hidden": sum(hidden),
            "decoded_final": decoded[-1],
            "hidden_final": hidden[-1],
            "augmented": sum(augmented),
            "augmented_final": augmented[-1],
            "exposure": exposure,
        }
        choices = {
            key: outcomes[max(range(4), key=lambda i: reports[i][key])]
            for key in ("rate", "mass", "decoded_rate")
        }
        choices.update(blind=fmean(outcomes), oracle=max(outcomes))
        pred = [c / exposure for c in decoded]
        result[batch] = {
            "counts": counts,
            "choices": choices,
            "decoded": decoded,
            "hidden": hidden,
            "scores": errors(pred, actual, library.fixed),
        }
    return result


def field_mean(rows):
    return {key: fmean(r[key] for r in rows) for key in rows[0]}


def study(n, donors):
    library = Library(n, donors)
    # Truth is used exclusively by the scoring routines.
    actual = probabilities(n)[library.cut :]
    points = [point_search(n, trial, library, actual) for trial in range(TRIALS)]
    windows = [window_search(n, trial, library, actual) for trial in range(TRIALS)]
    probes, blocks = {}, {}
    for s in PROBES:
        rows = [p[s] for p in points]
        scores = {m: field_mean([r["scores"][m] for r in rows]) for m in rows[0]["scores"]}
        probes[s] = {
            "scores": scores,
            "top_starts": sum(r["saw_top_start"] for r in rows),
            "top_covers": sum(r["saw_top_cover"] for r in rows),
        }
    for b in PACKETS:
        rows = [w[b] for w in windows]
        blocks[b] = {
            "counts": {k: sum(r["counts"][k] for r in rows) for k in rows[0]["counts"]},
            "choices": {k: sum(r["choices"][k] for r in rows) for k in rows[0]["choices"]},
            "scores": field_mean([r["scores"] for r in rows]),
            "decoded": list(map(sum, zip(*(r["decoded"] for r in rows)))),
            "hidden": list(map(sum, zip(*(r["hidden"] for r in rows)))),
        }
    return {"n": n, "actual": actual, "probes": probes, "blocks": blocks}


def interval(values):
    rng = Random(499_979)
    boot = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(3000))
    return [fmean(values), boot[74], boot[2924]]


def summarize(rows):
    probes, blocks = {}, {}
    for s in PROBES:
        group = [r["probes"][s] for r in rows]
        scores = {m: field_mean([e["scores"][m] for e in group]) for m in group[0]["scores"]}
        probes[s] = {
            "scores": scores,
            "top_starts": sum(e["top_starts"] for e in group),
            "top_covers": sum(e["top_covers"] for e in group),
        }
        if s == PROBES[-1]:
            probes[s]["paired_shape_gain"] = {
                m: interval(
                    [e["scores"][m]["shape"] - e["scores"]["learned"]["shape"] for e in group]
                )
                for m in ("family", "shuffled", "frozen")
            }
    for b in PACKETS:
        group = [r["blocks"][b] for r in rows]
        blocks[b] = {
            "counts": {k: sum(e["counts"][k] for e in group) for k in group[0]["counts"]},
            "choices": {k: sum(e["choices"][k] for e in group) for k in group[0]["choices"]},
            "scores": field_mean([e["scores"] for e in group]),
        }
        if b == PACKETS[-1]:
            blocks[b]["paired_extra_starts_per_window"] = {
                m: interval([(e["choices"][m] - e["choices"]["blind"]) / TRIALS for e in group])
                for m in ("rate", "mass", "decoded_rate")
            }
    return {"probes": probes, "blocks": blocks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    original = {group[0].bit_length(): group for group in cohorts()}
    past = {group[0].bit_length(): group for group in cohorts(fresh=True)}
    output = {}
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for bits in BITS:
            training = original[bits].copy()
            Random(860_281 + bits).shuffle(training)
            numbers = held_out(bits, set(training + past[bits]))
            donors = pool.map(probabilities, training)
            rows = pool.map(partial(study, donors=donors), numbers)
            summary = summarize(rows)
            output[bits] = {
                "training": training,
                "trials": TRIALS,
                "summary": summary,
                "moduli": rows,
            }
            print(bits, summary["probes"][PROBES[-1]]["paired_shape_gain"], flush=True)
    args.output.write_text(json.dumps(output, separators=(",", ":"), allow_nan=False) + "\n")
