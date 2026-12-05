"""Two-phase CPU cluster simulation for classical modular-doubling experiments."""

import argparse
from math import gcd, isqrt, prod
import multiprocessing as mp
import os
from random import Random
from time import perf_counter

from partial_gap_search import backward_table


def walk_worker(conn, worker, options):
    try:
        modulus = options.modulus
        span = modulus**2
        band = span + max(options.pilot, options.width * options.probes)
        rng = Random(options.seed * 65536 + worker)
        first = 1 + worker * band + rng.randrange(span)
        start = 1 + (options.workers + worker) * band + rng.randrange(span)
        residue = pow(2, first, modulus)
        threshold = (modulus.bit_length() + 3) // 4
        limit = (modulus - 1) >> (threshold - 1)
        reports = []
        for j in range(options.pilot):
            if residue % 2 and residue <= limit:
                reports.append((residue, first + j))
            residue = (2 * residue) % modulus
        conn.send((os.getpid(), reports))

        table = conn.recv()
        residue = pow(2, start, modulus)
        if options.method == "scan":
            for i in range(options.probes * options.width):
                seen = table.get(residue)
                if seen is not None:
                    block, offset = divmod(i, options.width)
                    conn.send((block + 1, start + i - offset, start + i - seen, i + 1))
                    return
                residue *= 2
                if residue >= modulus:
                    residue -= modulus
            conn.send((options.probes, None, None, options.probes * options.width))
            return
        stride = pow(2, options.width, modulus)
        for j in range(options.probes):
            implied = table.get(residue)
            if implied is not None:
                k = start + j * options.width
                conn.send((j + 1, k, k - implied, j + 1))
                return
            residue = residue * stride % modulus
        conn.send((options.probes, None, None, options.probes))
    finally:
        conn.close()


def run_workers(options):
    ctx = mp.get_context("spawn")
    workers = []
    channels = []
    try:
        for worker in range(options.workers):
            parent, child = ctx.Pipe()
            process = ctx.Process(target=walk_worker, args=(child, worker, options))
            process.start()
            child.close()
            workers.append(process)
            channels.append(parent)
        anchors = {1: 0}
        reports = 0
        pids = set()
        for channel in channels:
            pid, batch = channel.recv()
            pids.add(pid)
            reports += len(batch)
            for residue, k in batch:
                anchors.setdefault(residue, k)
        table = anchors
        if options.method == "lookup":
            table = backward_table(anchors, options.width, options.modulus)
        for channel in channels:
            channel.send(table)
        results = [channel.recv() for channel in channels]
        for process in workers:
            process.join()
            if process.exitcode:
                raise RuntimeError(f"Worker exited with status {process.exitcode}")
        return len(pids), reports, anchors, len(table), results
    finally:
        for channel in channels:
            channel.close()
        for process in workers:
            if process.is_alive():
                process.terminate()
            process.join()


def prime(value):
    if value < 2 or value % 2 == 0:
        return value == 2
    return all(value % p for p in range(3, isqrt(value) + 1, 2))


def split_from_multiples(modulus, certificates):
    exponent = 0
    for cert in certificates:
        assert cert > 0 and pow(2, cert, modulus) == 1
        exponent = gcd(exponent, cert)
    if not exponent:
        raise ValueError("at least one positive order multiple is required")
    primes = [p for p in range(2, 1001) if prime(p)]
    for p in primes:
        while exponent % p == 0 and pow(2, exponent // p, modulus) == 1:
            exponent //= p

    # A fully smooth exponent can be certified as the exact order.
    residual = exponent
    for p in primes:
        while residual % p == 0:
            residual //= p
    exact = residual == 1 and all(
        pow(2, exponent // p, modulus) != 1 for p in primes if exponent % p == 0
    )
    pieces = [modulus]
    for p in primes:
        reduced = exponent
        while reduced % p == 0:
            reduced //= p
            shared = gcd(pow(2, reduced, modulus) - 1, modulus)
            refined = []
            for piece in pieces:
                d = gcd(piece, shared)
                if 1 < d < piece:
                    refined.extend([d, piece // d])
                else:
                    refined.append(piece)
            pieces = refined
    assert prod(pieces) == modulus
    return exponent, exact, sorted(pieces)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modulus", type=int, default=600851475143)
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--pilot", type=int, default=8192, help="pilot positions per worker")
    parser.add_argument("--width", type=int, default=128, help="positions per prospective block")
    parser.add_argument("--probes", type=int, default=262144, help="maximum block starts per worker")
    parser.add_argument("--seed", type=int, default=20261205)
    parser.add_argument("--method", choices=("lookup", "scan"), default="lookup")
    options = parser.parse_args()
    if options.modulus <= 1 or options.modulus % 2 == 0:
        parser.error("the modulus must be an odd integer greater than one")
    if min(options.workers, options.pilot, options.width, options.probes) < 1:
        parser.error("all search dimensions must be positive")

    before = perf_counter()
    pids, reports, anchors, entries, results = run_workers(options)
    certs = [d for _, _, d, _ in results if d is not None]
    probes = sum(count for count, _, _, _ in results)
    examined = sum(checks for _, _, _, checks in results)
    print(f"N={options.modulus}, bits={options.modulus.bit_length()}, "
          f"method={options.method}, processes={pids}")
    print(f"Pilot positions={options.pilot * pids}, reports={reports}, "
          f"distinct markers including 1={len(anchors)}, table entries={entries}")
    print(f"Probed blocks={probes}, represented positions={probes * options.width}, "
          f"probe lookups={examined}, successful workers={len(certs)}/{pids}")
    if not certs:
        print("Search budget exhausted without a period multiple.")
        return
    modulus = options.modulus
    exponent, exact, factors = split_from_multiples(modulus, certs)
    # Trace one actual pilot-to-probe return with absolute exponents.
    hits = [(k, d) for _, k, d, _ in results if k is not None]
    k, d = hits[0]
    residue = pow(2, k, modulus)
    for offset in range(options.width):
        if residue in anchors and k + offset - anchors[residue] == d:
            print(f"Example: probe start={k}, offset={offset}, residue={residue}, "
                  f"pilot exponent={anchors[residue]}, difference={d}")
            break
        residue = 2 * residue % modulus
    else:
        raise AssertionError("unverified match")
    print(f"Reduced period multiple={exponent}, certified exact={exact}")
    print(f"Factors={factors}, all prime={all(prime(p) for p in factors)}, "
          f"product={prod(factors)}")
    print(f"Elapsed seconds including worker startup and verification={perf_counter()-before:.3f}")


if __name__ == "__main__":
    main()
