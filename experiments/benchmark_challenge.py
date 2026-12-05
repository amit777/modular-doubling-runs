"""End-to-end benchmark for the published 40-bit challenge. Run with Python 3.9+."""

import argparse
from math import prod
from pathlib import Path
from shutil import which
from statistics import median
import subprocess
import sys
from time import perf_counter_ns

from cluster_factor import prime, split_from_multiples


TARGET = 600851475143
TABLE_KEYS = 14505
EXPECTED = [71, 839, 1471, 6857]
SCRIPT = Path(__file__).resolve()


def trial_factors(number):
    factors = []
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            factors.append(divisor)
            number //= divisor
        else:
            divisor = 3 if divisor == 2 else divisor + 2
    if number > 1:
        factors.append(number)
    return factors


def standard_order(number, capacity):
    """Find the first positive return among successive intervals of size capacity."""
    baby_steps = {}
    value = 1
    for exponent in range(capacity):
        if value in baby_steps:
            return exponent, len(baby_steps), 0
        baby_steps[value] = exponent
        value = 2 * value % number
    stride = value
    giant_steps = 1
    while value not in baby_steps:
        value = value * stride % number
        giant_steps += 1
    return giant_steps * capacity - baby_steps[value], len(baby_steps), giant_steps


def factor_from_order():
    order, _, _ = standard_order(TARGET, TABLE_KEYS)
    reduced, exact, factors = split_from_multiples(TARGET, [order])
    assert exact and reduced == order and prod(factors) == TARGET and all(map(prime, factors))
    return factors


def benchmark():
    commands = {}
    for name in ("gfactor", "factor"):
        utility = which(name)
        if utility and "GNU coreutils" in subprocess.run(
            [utility, "--version"], capture_output=True, text=True
        ).stdout:
            commands["GNU factor"] = [utility, str(TARGET)]
            break
    else:
        print("GNU factor unavailable. Timing the three Python commands.")
    commands.update({
        "Trial division": [sys.executable, str(SCRIPT), "trial"],
        "Baby-step giant-step": [sys.executable, str(SCRIPT), "order"],
        "Run markers": [sys.executable, str(SCRIPT.with_name("cluster_factor.py")), "--workers", "14"],
    })
    print("Order, distinct keys, giant probes:", standard_order(TARGET, TABLE_KEYS))
    times = {name: [] for name in commands}
    for repetition in range(11):
        names = list(commands)
        offset = repetition % len(names)
        names = names[offset:] + names[:offset]
        if repetition % 2:
            names.reverse()
        for name in names:
            start = perf_counter_ns()
            output = subprocess.run(commands[name], capture_output=True, text=True, check=True).stdout
            elapsed_ms = (perf_counter_ns() - start) / 1_000_000
            if name == "Run markers":
                assert f"Factors={EXPECTED}, all prime=True" in output
                assert "Reduced period multiple=87975335, certified exact=True" in output
            else:
                assert list(map(int, output.split(":")[-1].split())) == EXPECTED
            if repetition:
                times[name].append(elapsed_ms)
    print("Milliseconds across ten runs (median, minimum, maximum)")
    for name, values in times.items():
        print(f"{name:22} {median(values):8.3f} {min(values):8.3f} {max(values):8.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", nargs="?", choices=("trial", "order"))
    method = parser.parse_args().method
    if method == "trial":
        print(*trial_factors(TARGET))
    elif method == "order":
        print(*factor_from_order())
    else:
        benchmark()
