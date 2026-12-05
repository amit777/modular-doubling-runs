"""Select a distant modular-doubling window using small signed multipliers."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from math import gcd, isqrt
import multiprocessing as mp
import os
from random import Random

from compare_run_matches import recover_factor
from locate_runs import direct_scan
from partial_gap_search import read_block


WIDTH = 512
SCOUTS = 128
SIZES = (12, 16, 20, 24)
MULTIPLIERS = (3, -3, 5, -5, 7, -7, 11, -11, 13, -13)
RSA100 = int("15226050279225333605356183781326374297180681149613"
             "80688657908494580122963258952897654000350692006139")


def sample_scouts(modulus, rng, count):
    exponents = set()
    while len(exponents) < count:
        exponents.add(rng.randrange(1, modulus**2 + 1))
    return [(0, 1)] + [(k, pow(2, k, modulus)) for k in sorted(exponents)]


def scout(modulus, positions):
    """Find forward displacements and simple period certificates among pilot points."""
    by_residue = defaultdict(list)
    first_absolute = {}
    certificate = 0
    for k, value in positions:
        absolute = min(value, modulus - value)
        if absolute in first_absolute and not certificate:
            j, earlier = first_absolute[absolute]
            certificate = (k - j) * (1 if value == earlier else 2)
        first_absolute.setdefault(absolute, (k, value))
        by_residue[value].append(k)

    shifts = defaultdict(set)
    first_shift = {}
    for j, value in positions:
        for m in MULTIPLIERS:
            for i in by_residue.get(m * value % modulus, ()):
                if i <= j:
                    continue
                h = i - j
                shifts[m].add(h)
                old_m, old_h = first_shift.setdefault(abs(m), (m, h))
                if not certificate and old_h != h:
                    certificate = abs(h - old_h) * (1 if m == old_m else 2)
    if certificate:
        assert pow(2, certificate, modulus) == 1
    return shifts, certificate


def inverse_scout(modulus, positions, threshold):
    shifts = defaultdict(set)
    first_shift = {}
    certificate = 0
    limit = 1 << (threshold - 1)
    for idx, (j, value) in enumerate(positions[:-1]):
        inverse = pow(value, -1, modulus)
        for i, later in positions[idx + 1:]:
            h = i - j
            m = (later * inverse) % modulus
            if m > modulus // 2:
                m -= modulus
            if abs(m) == 1 and not certificate:
                certificate = h if m == 1 else 2 * h
            if not (3 <= abs(m) <= limit and m % 2):
                continue
            shifts[m].add(h)
            old_m, old_h = first_shift.setdefault(abs(m), (m, h))
            if not certificate and h != old_h:
                certificate = abs(h - old_h) * (1 if m == old_m else 2)
    if certificate:
        assert pow(2, certificate, modulus) == 1
    return shifts, certificate


def inverse_matches(entries, modulus, threshold, m):
    """No-wrap preimage of all small odd y with x = m*y modulo the modulus."""
    limit = (modulus - 1) >> (threshold - 1)
    if limit == 0:
        return [], 0
    a = abs(m)
    assert a * limit < modulus
    low, high = (a, a * limit) if m > 0 else (modulus - a * limit, modulus - a)
    left = bisect_left(entries, (low, -1))
    right = bisect_left(entries, (high + 1, -1))
    hits = []
    for value, exponent in entries[left:right]:
        distance = value if m > 0 else modulus - value
        if distance % (2 * a) == a:
            hits.append(exponent)
    return hits, right - left


def choose_shifts(shifts):
    selected = []
    for m in sorted(shifts, key=lambda m: (abs(m), m < 0)):
        for h in sorted(shifts[m]):
            if h >= WIDTH and all(abs(h - k) >= WIDTH for _, k in selected):
                selected.append((m, h))
                break
        if len(selected) == 4:
            break
    return selected


def parity_index(positions):
    index = [[], []]
    for k, value in positions:
        index[value % 2].append((value, k))
    for entries in index:
        entries.sort()
    return index


def matching_slices(index, modulus, threshold, m):
    """Find template entries for which m*x mod N is odd and at most the run bound."""
    limit = (modulus - 1) >> (threshold - 1)
    size = abs(m)
    slices = []
    for band in range(size):
        if m > 0:
            q = band
            lower, upper = q * modulus + 1, q * modulus + limit
        else:
            q = band + 1
            lower, upper = q * modulus - limit, q * modulus - 1
        entries = index[1 - q % 2]
        low = (lower + size - 1) // size
        high = upper // size
        left = bisect_left(entries, (low, -1))
        right = bisect_left(entries, (high + 1, -1))
        slices.append((entries, left, right))
    return slices


def check_identities():
    for n in range(3, 100, 2):
        index = parity_index(enumerate(range(1, n)))
        for t in range(1, n.bit_length() + 2):
            for m in MULTIPLIERS:
                portions = matching_slices(index, n, t, m)
                predicted = sorted(k for entries, lo, hi in portions for _, k in entries[lo:hi])
                expected = [x - 1 for x in range(1, n)
                            if (m * x % n) % 2 and ((m * x % n) << (t - 1)) < n]
                assert predicted == expected
                if abs(m) <= 1 << (t - 1) and gcd(m,n) == 1:
                    entries = sorted(index[0] + index[1])
                    hits, _ = inverse_matches(entries, n, t, m)
                    inverse = pow(m, -1, n)
                    expected = [x - 1 for x in range(1, n) if (x * inverse % n) % 2
                                and ((x * inverse % n) << (t - 1)) < n]
                    assert sorted(hits) == expected
    print("Interval identity verified on every residue of odd moduli 3 through 99.", flush=True)


def schedule(modulus, trial, counts, rule, scout_count):
    rng = Random(104729 * modulus + trial)
    threshold = (modulus.bit_length() + 1) // 2
    span = modulus**2
    reference = 4 * span + rng.randrange(span)
    random_start = 8 * span + rng.randrange(span)
    scouts = sample_scouts(modulus, rng, scout_count)
    if rule == "inverse":
        shifts, certificate = inverse_scout(modulus, scouts, threshold)
    else:
        shifts, certificate = scout(modulus, scouts)
    selected = choose_shifts(shifts)
    independent = len(direct_scan(modulus, random_start, WIDTH, threshold))
    counts["schedules"] += 1
    counts["independent"] += independent
    counts["scout certificate"] += bool(certificate)
    counts["scout factor"] += bool(recover_factor(modulus, certificate))
    if not selected:
        counts["chosen"] += independent
        counts["blind twelfths"] += 12 * independent
        return None

    counts["available"] += 1
    counts["choice"] += len(selected) >= 2
    counts["windows"] += len(selected)
    template = read_block(reference, WIDTH, modulus)
    if rule == "inverse":
        entries = sorted((x, k) for k, x in template)
    else:
        index = parity_index(template)
    plans = []
    for m, h in selected:
        assert pow(2, h, modulus) == m % modulus
        if rule == "inverse":
            hits, examined = inverse_matches(entries, modulus, threshold, m)
            counts["records examined"] += examined
            counts["intervals"] += 1
            h = -h
        else:
            portions = matching_slices(index, modulus, threshold, m)
            hits = [k for row, lo, hi in portions for _, k in row[lo:hi]]
            counts["intervals"] += abs(m)
        plans.append((len(hits), m, h, hits))
    scores = [plan[0] for plan in plans]
    best = max(scores)
    blind = sum(scores) * (12 // len(scores))
    counts["chosen"] += best
    counts["blind twelfths"] += blind
    counts["strict choice"] += 12 * best > blind
    if not certificate:
        counts["choice without certificate"] += len(selected) >= 2
        counts["strict without certificate"] += 12 * best > blind
        counts["gain twelfths without certificate"] += 12 * best - blind
    for score, m, h, hits in plans:
        predicted = sorted(k + h for k in hits)
        assert len(predicted) == score
        assert predicted == direct_scan(modulus, reference + h, WIDTH, threshold)
    if not certificate and len(scores) >= 2 and max(scores) > min(scores):
        options = [(m, h, score) for score, m, h, _ in plans]
        return modulus, trial, reference, options
    return None


def study_modulus(item):
    modulus, trials, rule, scout_count = item
    counts = Counter()
    example = None
    for trial in range(trials):
        result = schedule(modulus, trial, counts, rule, scout_count)
        if example is None and result is not None:
            example = result
    return counts, example


def cohorts(fresh=False):
    sizes = (16, 20, 24, 28) if fresh else SIZES
    bound = isqrt(2 ** (max(sizes) + 1))
    primes = [p for p in range(3, bound + 1, 2)
              if all(p % d for d in range(3, isqrt(p) + 1, 2))]
    bands = defaultdict(list)
    for i, p in enumerate(primes):
        for q in primes[i + 1:]:
            if q >= 2 * p:
                break
            bits = (p * q).bit_length()
            if bits in sizes:
                bands[bits].append(p * q)
    selected = []
    for bits in sizes:
        pool = sorted(bands[bits])
        original = set(Random(65537 + bits).sample(pool, 32)) if bits in SIZES else set()
        if fresh:
            remaining = [n for n in pool if n not in original]
            chosen = Random(524287 + bits).sample(remaining, 32)
        else:
            chosen = original
        selected.append(sorted(chosen))
    return selected


def summarize(inputs, outputs):
    total = Counter()
    example = None
    for counts, sample in outputs:
        total.update(counts)
        if example is None and sample is not None:
            example = sample
    print(f"bits={inputs[0].bit_length()} moduli={len(inputs)} schedules={total['schedules']}")
    for key in ("available", "choice", "strict choice", "windows", "intervals", "chosen",
                "blind twelfths", "independent", "scout certificate", "scout factor",
                "choice without certificate", "strict without certificate",
                "gain twelfths without certificate", "records examined"):
        print(f"  {key}: {total[key]}")
    if example:
        print("  first unequal choice without a scout certificate (N, trial, reference, "
              "[(multiplier, shift, score)]):", example)
    print(flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scaling", action="store_true", help="vary the inverse rule's scout budget")
    parser.add_argument("--fresh", action="store_true", help="compare forward and inverse on fresh cohorts")
    parser.add_argument("--rsa100", action="store_true", help="run the same 16 schedules on RSA-100")
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    check_identities()
    if args.rsa100:
        assert RSA100.bit_length() == 330 and RSA100 % 991889 == 294805
        for rule in ("forward", "inverse"):
            print(rule)
            summarize([RSA100], [study_modulus((RSA100, 16, rule, SCOUTS))])
    else:
        with mp.get_context("spawn").Pool(args.workers) as pool:
            for inputs in cohorts(args.fresh or args.scaling):
                if args.scaling:
                    if inputs[0].bit_length() >= 20:
                        for count in (32, 64, 128, 256):
                            print(f"inverse scouts={count}")
                            jobs = [(n, 16, "inverse", count) for n in inputs]
                            summarize(inputs, pool.map(study_modulus, jobs))
                    continue
                for rule in (("forward", "inverse") if args.fresh else ("forward",)):
                    print(rule)
                    summarize(inputs, pool.map(study_modulus, [(n, 16, rule, SCOUTS) for n in inputs]))
