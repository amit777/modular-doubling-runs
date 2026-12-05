"""Reproduce the cycle, histogram comparison, and two-report factor certificate."""

from collections import Counter
from math import gcd


def runs(modulus):
    """Yield (exponent, first residue, length) for one cycle starting at 1."""
    if modulus <= 1 or modulus % 2 == 0:
        raise ValueError("Use an odd modulus greater than 1")
    exponent = 0
    residue = 1
    while True:
        length = ((modulus - 1) // residue).bit_length()
        yield exponent, residue, length
        residue = (residue << length) - modulus
        exponent += length
        if residue == 1:
            break


def main():
    for modulus in (35, 741, 777):
        cycle = list(runs(modulus))
        print(f"N={modulus}: period={sum(length for _, _, length in cycle)}, "
              f"counts by length={dict(sorted(Counter(length for _, _, length in cycle).items()))}")
        if modulus in (741, 777):
            print("  Five-term run:", next(entry for entry in cycle if entry[2] == 5))
            period = sum(length for _, _, length in cycle)
            markers = [k for k, _, length in cycle if length >= 5]
            successors = markers[1:] + [markers[0] + period]
            gaps = [b - a for a, b in zip(markers, successors)]
            width = 16
            predicted = sum(min(width, gap) for gap in gaps)
            good_phases = {(k - offset) % period for k in markers for offset in range(width)}
            assert predicted == len(good_phases)
            print(f"  Gaps {gaps}: a width-{width} block hits in {predicted}/{period} phases")

    modulus = 437
    assert pow(2, 85, modulus) == 3
    assert pow(2, 57, modulus) == 27 == 3**3
    difference = 3 * 85 - 57
    assert pow(2, difference, modulus) == 1
    half = pow(2, difference // 2, modulus)
    first, second = gcd(half - 1, modulus), gcd(half + 1, modulus)
    assert first * second == modulus
    print(f"N={modulus}: period multiple={difference}, half-power={half}, factors={first} and {second}")


if __name__ == "__main__":
    main()
