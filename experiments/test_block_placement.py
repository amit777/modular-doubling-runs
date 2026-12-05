"""Exploratory paired test of a run-frequency rule for choosing exponent blocks.

Run directly with Python 3.9+. No training or external dependencies.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isqrt
from random import Random

from compare_run_matches import compare, moduli, recover_factor, sample_positions


BLOCK = 16
PILOT = 64
TRIALS = 16


def frequency_plan(modulus, pilot, threshold):
    """Estimate candidate periods from the counts for the four longest reports."""
    reports = [
        (residue, ((modulus - 1) // residue).bit_length())
        for _, residue in pilot
        if residue % 2 and residue << (threshold - 1) < modulus
    ]
    if len(reports) < 4:
        return ()
    cutoff = sorted((length for _, length in reports), reverse=True)[3]
    starts = [s for s, length in reports if length >= cutoff]
    occupied = len(set(starts) | {1})
    largest = (modulus - 1) >> (cutoff - 1)
    possible = (largest + 1) // 2
    rate = len(starts) / len(pilot)
    low = min(modulus - 1, occupied / rate)
    high = min(modulus - 1, possible / rate)
    return tuple(round(low * (high / low) ** (j / 3)) for j in range(4))


def guided_positions(modulus, pilot, fallback, plan):
    if not plan:
        return fallback
    taken = {k // BLOCK for k, _ in pilot}
    after = []
    for center in plan:
        block = max(1, center // BLOCK)
        # Move upward to keep all eight blocks disjoint.
        while block in taken:
            block += 1
        taken.add(block)
        first = block * BLOCK
        residue = pow(2, first, modulus)
        for k in range(first, first + BLOCK):
            after.append((k, residue))
            residue = 2 * residue % modulus
    return after


def larger_moduli():
    upper = isqrt(2 * 2**20)
    primes = [p for p in range(3, upper + 1, 2)
              if all(p % d for d in range(3, isqrt(p) + 1, 2))]
    bands = defaultdict(list)
    for i, p in enumerate(primes):
        for q in primes[i + 1:]:
            if q >= 2 * p:
                break
            n = (p * q).bit_length()
            if 17 <= n <= 20:
                bands[n].append(p * q)
    return [N for n in sorted(bands) for N in Random(73729+n).sample(sorted(bands[n]), 64)]


@dataclass
class Search:
    pilot: list
    fallback: list
    plan: tuple


def fermat_steps(modulus):
    """Count square tests from ceil(sqrt(N)) to the first factor pair."""
    a = isqrt(modulus - 1) + 1
    for steps in range(1, isqrt(9 * modulus // 8) - a + 2):
        delta = a * a - modulus
        b = isqrt(delta)
        if b*b == delta:
            assert 1 < a-b <= a+b < modulus and (a-b)*(a+b) == modulus
            return steps
        a += 1
    raise AssertionError("input outside balanced-semiprime bounds")


def run_cohort(name, inputs):
    counts = Counter()
    paired = Counter()
    bands = defaultdict(list)
    for modulus in inputs:
        bands[modulus.bit_length()].append(modulus)

    for n, band in sorted(bands.items()):
        # Pass plans to a different modulus of identical bit length. Each plan
        # is used once per treatment and permutation control in this band.
        band.sort()
        Random(48121+n).shuffle(band)
        assert len(band) >= 2
        threshold = (n + 3) // 4
        searches = {}
        for modulus in band:
            for trial in range(TRIALS):
                positions = list(sample_positions(modulus, trial))
                pilot = positions[:PILOT]
                searches[modulus, trial] = Search(
                    pilot, positions[PILOT:], frequency_plan(modulus, pilot, threshold)
                )
        for idx, modulus in enumerate(band):
            donor = band[(idx + 1) % len(band)]
            for trial in range(TRIALS):
                search = searches[modulus, trial]
                plans = {
                    "random": (),
                    "own": search.plan,
                    "other modulus": searches[donor, trial].plan,
                    "other pilot": searches[modulus, (trial+1) % TRIALS].plan,
                }
                counts["active"] += bool(search.plan)
                outcomes = {}
                for arm, plan in plans.items():
                    after = guided_positions(modulus, search.pilot, search.fallback, plan)
                    all_positions = search.pilot + after
                    assert len({k for k, _ in all_positions}) == 128
                    multiple, _, reports = compare(modulus, threshold, all_positions)
                    found = bool(recover_factor(modulus, multiple))
                    counts[arm, "certificate"] += bool(multiple)
                    counts[arm, "factor"] += found
                    counts[arm, "reports"] += reports
                    outcomes[arm] = found
                for arm in plans:
                    paired[arm, "own only"] += outcomes["own"] and not outcomes[arm]
                    paired[arm, "control only"] += outcomes[arm] and not outcomes["own"]

    max_steps = max(fermat_steps(N) for N in inputs)
    print(f"{name}: {len(inputs)} moduli, {len(inputs) * TRIALS} schedules; "
          f"own plan available {counts['active']}; max Fermat square tests {max_steps}")
    for arm in ("random", "own", "other modulus", "other pilot"):
        print(f"  {arm:14} multiples={counts[arm, 'certificate']:5}, "
              f"factors={counts[arm, 'factor']:5}, reports={counts[arm, 'reports']:6}, "
              f"own-only/control-only={paired[arm, 'own only']}/{paired[arm, 'control only']}")


if __name__ == "__main__":
    run_cohort("original 8–16 bits", list(moduli()))
    run_cohort("additional 17–20 bits", larger_moduli())
