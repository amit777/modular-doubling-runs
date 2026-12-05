"""Compare exact and perfect-power run matches on small balanced semiprimes.

Run with Python 3. The experiment fixes both methods' worker positions and
counts schedules that produce at least one verified positive order multiple.
"""

from collections import Counter
from functools import cache
from math import gcd, isqrt
from random import Random


def moduli():
    # If p < q < 2p and pq < 2**16, then q < sqrt(2 * 2**16).
    primes = [
        p for p in range(3, isqrt(2 * 2**16) + 1, 2)
        if all(p % d for d in range(3, isqrt(p) + 1, 2))
    ]
    for i, p in enumerate(primes):
        for q in primes[i + 1:]:
            if q >= 2 * p:
                break
            if 8 <= (p * q).bit_length() <= 16:
                yield p * q


@cache
def perfect_powers(limit):
    """Map every perfect power through limit to its primitive base and exponent."""
    powers = {}
    for base in range(2, isqrt(limit) + 1):
        if base in powers:
            continue
        value = base * base
        degree = 2
        while value <= limit:
            powers[value] = (base, degree)
            value *= base
            degree += 1
    return powers


def sample_positions(modulus, trial):
    rng = Random(16 * modulus + trial)
    block_length = 16
    blocks = rng.sample(range(modulus**2 // block_length), 8)
    for block in blocks:
        first = block * block_length
        residue = pow(2, first, modulus)
        for k in range(first, first + block_length):
            yield k, residue
            residue = 2 * residue % modulus


def compare(modulus, threshold, positions):
    limit = (modulus - 1) >> (threshold - 1)
    powers = perfect_powers(limit)
    first_exact = {1: 0}
    first_by_base = {1: (0, 1)}
    exact_multiple = power_multiple = reports = 0
    for k, residue in positions:
        if residue % 2 == 0 or residue > limit:
            continue
        reports += 1
        earlier = first_exact.setdefault(residue, k)
        if not exact_multiple and k != earlier:
            exact_multiple = abs(k - earlier)
            assert pow(2, exact_multiple, modulus) == 1

        base, degree = powers.get(residue, (residue, 1))
        old_k, old_degree = first_by_base.setdefault(base, (k, degree))
        difference = abs(old_degree * k - degree * old_k)
        if not power_multiple and difference:
            assert pow(2, difference, modulus) == 1
            power_multiple = difference
    assert not exact_multiple or power_multiple
    return exact_multiple, power_multiple, reports


def unfiltered_multiple(modulus, positions):
    first = {1: 0}
    for k, residue in positions:
        earlier = first.setdefault(residue, k)
        if earlier != k:
            difference = abs(k - earlier)
            assert pow(2, difference, modulus) == 1
            return difference
    return 0


def recover_factor(modulus, multiple):
    while multiple and multiple % 2 == 0:
        multiple //= 2
        root = pow(2, multiple, modulus)
        if root != 1:
            divisor = gcd(root - 1, modulus)
            if 1 < divisor < modulus:
                assert modulus % divisor == 0
                return divisor
            break
    return None


def main():
    counts = Counter()
    inputs = list(moduli())
    for modulus in inputs:
        n = modulus.bit_length()
        for trial in range(16):
            positions = list(sample_positions(modulus, trial))
            unfiltered = unfiltered_multiple(modulus, positions)
            counts["all", "reports"] += len(positions)
            counts["all", "exact"] += bool(unfiltered)
            counts["all", "exact_factor"] += bool(recover_factor(modulus, unfiltered))
            for divisor in (2, 4):
                threshold = (n + divisor - 1) // divisor
                exact, power, reports = compare(modulus, threshold, positions)
                counts[divisor, "reports"] += reports
                for name, multiple in (("exact", exact), ("power", power)):
                    counts[divisor, name] += bool(multiple)
                    counts[divisor, name + "_factor"] += bool(recover_factor(modulus, multiple))
    print(f"{len(inputs)} moduli; {16 * len(inputs)} paired schedules per threshold")
    print(f"all positions: reports={counts['all', 'reports']}; "
          f"multiples={counts['all', 'exact']}; factors={counts['all', 'exact_factor']}")
    for divisor in (2, 4):
        print(f"ceil(n/{divisor}): reports={counts[divisor, 'reports']}; "
              f"multiples exact/power={counts[divisor, 'exact']}/{counts[divisor, 'power']}; "
              f"factors exact/power={counts[divisor, 'exact_factor']}/{counts[divisor, 'power_factor']}")


if __name__ == "__main__":
    main()
