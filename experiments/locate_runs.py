"""Locate every long modular-doubling run in an exponent interval. Python 3.9+."""

import argparse
from collections import defaultdict
from math import isqrt
import multiprocessing as mp
import os
from statistics import median
from time import perf_counter


CHUNK_BITS = 4096
INDEX_LIMIT = 65536
MODULI = (600851475143, 1000003 * 1000033)
THRESHOLDS = (10, 20, 32, 36, 40)
_TABLE = {}


def direct_scan(modulus, start, length, threshold):
    limit = (modulus - 1) >> (threshold - 1)
    value = pow(2, start, modulus)
    hits = []
    for k in range(start, start + length):
        if value & 1 and value <= limit:
            hits.append(k)
        value = (2 * value) % modulus
    return hits


def packed_scan(modulus, start, length, threshold, chunk_bits=CHUNK_BITS):
    """Read wrap digits starting at exponent start-1, including the right halo."""
    needle = "1" + "0" * (threshold - 1)
    remainder = pow(2, start - 1, modulus)
    digits_needed = length + threshold - 1
    tail = ""
    hits = []
    for offset in range(0, digits_needed, chunk_bits):
        size = min(chunk_bits, digits_needed - offset)
        word, remainder = divmod(remainder << size, modulus)
        digits = tail + format(word, f"0{size}b")
        base = start + offset - len(tail)
        position = digits.find(needle)
        while position >= 0:
            hits.append(base + position)
            position = digits.find(needle, position + threshold)
        tail = digits[-(threshold - 1):] if threshold > 1 else ""
    return hits


def target_count(modulus, threshold):
    limit = (modulus - 1) >> (threshold - 1)
    return (limit + 1) // 2


def choose_width(length, targets):
    """Minimize the integer work estimate near its continuous optimum, within budget."""
    if not 0 < targets <= INDEX_LIMIT:
        return None
    width_limit = min(length, INDEX_LIMIT // targets)
    root = min(width_limit, max(1, isqrt(length // targets)))
    candidates = (root, min(root + 1, width_limit))
    return min(candidates, key=lambda w: targets * w + (length + w - 1) // w)


def build_index(modulus, threshold, width):
    index = defaultdict(list)
    limit = (modulus - 1) >> (threshold - 1)
    for target in range(1, limit + 1, 2):
        value = target
        for offset in range(width):
            index[value].append(offset)
            if offset + 1 < width:
                value = (value + (modulus if value & 1 else 0)) // 2
    return dict(index)


def indexed_scan(modulus, start, length, width, index):
    stride = pow(2, width, modulus)
    value = pow(2, start, modulus)
    end = start + length
    hits = []
    for block in range(start, end, width):
        hits.extend(block + j for j in index.get(value, ()) if block + j < end)
        value = value * stride % modulus
    return sorted(hits)


def set_index(index):
    global _TABLE
    _TABLE = index


def worker(job):
    method, modulus, start, length, threshold, width = job
    if method == "direct":
        return direct_scan(modulus, start, length, threshold)
    if method == "packed":
        return packed_scan(modulus, start, length, threshold)
    return indexed_scan(modulus, start, length, width, _TABLE)


def parallel_search(method, modulus, start, length, threshold, workers, width):
    index = build_index(modulus, threshold, width) if method == "index" else {}
    unit = width if method == "index" else 1
    units = (length + unit - 1) // unit
    count = min(workers, units)
    jobs = []
    for part in range(count):
        left = unit * (part * units // count)
        right = min(length, unit * ((part + 1) * units // count))
        jobs.append((method, modulus, start + left, right - left, threshold, width))
    with mp.get_context("spawn").Pool(count, initializer=set_index, initargs=(index,)) as pool:
        sections = pool.map(worker, jobs)
    return [k for section in sections for k in section], len(index)


def check_small():
    """Independent step-by-step definition, including predecessor and right edge."""
    checks = 0
    for modulus in range(3, 100, 2):
        for threshold in range(1, modulus.bit_length() + 2):
            for start, length in ((0, 1), (0, 2 * modulus), (17, 13)):
                expected = []
                for k in range(start, start + length):
                    value = pow(2, k, modulus)
                    if pow(2, k - 1, modulus) <= value:
                        continue
                    for _ in range(threshold - 1):
                        following = (2 * value) % modulus
                        if following <= value:
                            break
                        value = following
                    else:
                        expected.append(k)
                assert direct_scan(modulus, start, length, threshold) == expected
                for size in (1, 5, 17):
                    assert packed_scan(modulus, start, length, threshold, size) == expected
                for width in (1, 5, 18):
                    index = build_index(modulus, threshold, width)
                    assert indexed_scan(modulus, start, length, width, index) == expected
                checks += 1
    print(f"Boundary and orbit checks passed for {checks} interval/threshold cases.", flush=True)


def compare(modulus, start, length, thresholds, workers):
    print(f"N={modulus}, start={start}, length={length}, workers={workers}", flush=True)
    for threshold in thresholds:
        targets = target_count(modulus, threshold)
        if targets == 0:
            print(f"t={threshold} has no eligible residues.", flush=True)
            continue
        width = choose_width(length, targets)
        methods = ["direct", "packed"] + (["index"] if width else [])
        expected = None
        times = {method: [] for method in methods}
        keys = 0
        for repeat in range(3):
            order = methods[repeat % len(methods):] + methods[:repeat % len(methods)]
            for method in order:
                before = perf_counter()
                hits, size = parallel_search(method, modulus, start, length, threshold, workers, width)
                times[method].append(perf_counter() - before)
                if method == "index":
                    keys = size
                if expected is None:
                    expected = hits
                    assert all(a < b for a, b in zip(hits, hits[1:]))
                    for exponent in hits:
                        value = pow(2, exponent, modulus)
                        assert start <= exponent < start + length
                        assert value & 1 and (value << (threshold - 1)) < modulus
                assert hits == expected
        probes = (length + width - 1) // width if width else 0
        occupied = len({(k - start) // width for k in expected}) if width else 0
        print(f"t={threshold} targets={targets} width={width} keys={keys} probes={probes} "
              f"occupied={occupied} hits={len(expected)}", flush=True)
        if 0 < len(expected) <= 12:
            print("  offsets from start:", [k - start for k in expected], flush=True)
        if threshold == modulus.bit_length() and len(expected) >= 2:
            order = expected[1] - expected[0]
            assert all(b - a == order for a, b in zip(expected, expected[1:]))
            assert pow(2, order, modulus) == 1
            print(f"  exact order from consecutive full-length starts: {order}", flush=True)
        for method, values in times.items():
            print(f"  {method:7} median={median(values):.4f}s  "
                  + " ".join(f"{seconds:.4f}" for seconds in values), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--length", type=int, default=2**23)
    parser.add_argument("--modulus", type=int, help="one odd modulus (default: both benchmark inputs)")
    parser.add_argument("--start", type=int, help="first exponent (default: modulus squared + 12345)")
    parser.add_argument("--threshold", type=int, action="append", help="minimum terms, repeatable")
    parser.add_argument("--method", choices=("compare", "direct", "packed", "index"), default="compare",
                        help="compare all methods or list every hit with a single method")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if min(args.workers, args.length) < 1 or (args.start is not None and args.start < 0):
        parser.error("workers and length must be positive and start nonnegative")
    if args.modulus is not None and (args.modulus < 3 or args.modulus % 2 == 0):
        parser.error("modulus must be odd and at least 3")
    if args.threshold and min(args.threshold) < 1:
        parser.error("threshold must be positive")
    if args.check_only:
        check_small()
    else:
        if args.method == "compare":
            check_small()
        for number in MODULI if args.modulus is None else [args.modulus]:
            first = number**2 + 12345 if args.start is None else args.start
            thresholds = args.threshold or THRESHOLDS
            if args.method == "compare":
                compare(number, first, args.length, thresholds, args.workers)
                continue
            for threshold in thresholds:
                print(f"N={number} threshold={threshold} exponents:")
                if threshold > number.bit_length():
                    continue
                width = choose_width(args.length, target_count(number, threshold))
                if args.method == "index" and width is None:
                    parser.error("backward index exceeds the target budget; use --method packed")
                hits, _ = parallel_search(args.method, number, first, args.length,
                                          threshold, args.workers, width)
                for exponent in hits:
                    print(exponent)
