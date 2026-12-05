"""Screen whole exponent territories, and verify only tiles that may contain a run."""

import argparse
import json
from bisect import bisect_left
from collections import Counter, deque
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from math import isqrt
from pathlib import Path
from random import Random
from statistics import fmean
from time import perf_counter

from locate_runs import packed_scan
from run_parity import admissible_starts, scan, scan_all

ROOT = Path(__file__).resolve().parents[1]
MASK = (1 << 64) - 1
CHUNK = 32


def mix(x):
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & MASK
    return x ^ (x >> 31)


def half(x, n):
    return (x + (n if x & 1 else 0)) // 2


class Screen:
    def __init__(self, n, threshold, include_one, length, territories, mode="compact", *, use_parity=True):
        self.mode = mode
        self.use_parity = use_parity
        candidates = list(admissible_starts(n, threshold, include_one))
        signs = Counter(p for _, p in candidates)
        self.candidate_parities = [signs[0], signs[1], signs[None]]
        self.preferred = None
        if use_parity and signs[0] and signs[1] and signs[0] != signs[1]:
            self.preferred = int(signs[1] > signs[0])
        if not use_parity:
            candidates = [(x, None) for x, _ in candidates]
        region_width = (length + territories - 1) // territories
        suggested = isqrt(length // max(1, len(candidates)))
        self.width = max(2, min((region_width + 1) // 2 * 2, suggested // 2 * 2))
        self.n = n
        self.threshold = threshold
        self.include_one = include_one
        self.pairs = sum(self.width if p is None else self.width // 2 for _, p in candidates)
        size = 1 << (max(8, 12 * self.pairs) - 1).bit_length()
        self.bits = bytearray(size // 8) if mode != "exact" else bytearray()
        self.mask = size - 1
        self.stride = pow(2, self.width, n)
        self.offsets = {} if mode != "compact" else None
        for x, parity in candidates:
            first = 0 if parity is None else parity
            step = 1 if parity is None else 2
            v = x if first == 0 else half(x, n)
            for j in range(first, self.width, step):
                if self.bits:
                    for index in self.indices(v):
                        self.bits[index // 8] |= 1 << (index % 8)
                if self.offsets is not None:
                    self.offsets.setdefault(v, []).append(j)
                v = half(v, n)
                if step == 2:
                    v = half(v, n)

    def indices(self, value):
        seed = hash(value)
        a = mix(seed ^ 0x243F6A8885A308D3)
        b = mix(seed ^ 0x13198A2E03707344) | 1
        return a & self.mask, (a + b) & self.mask, (a + 2 * b) & self.mask

    def maybe(self, value):
        return all(self.bits[i // 8] & (1 << (i % 8)) for i in self.indices(value))

    def tiles(self, region, first, count):
        lo, hi = region
        base = lo - lo % 2 + first * self.width
        value = pow(2, base, self.n)
        for _ in range(count):
            left, right = max(lo, base), min(hi, base + self.width)
            matches = ()
            if self.offsets is not None:
                matches = tuple(
                    base + j for j in self.offsets.get(value, ()) if left - base <= j < right - base
                )
            possible = self.maybe(value) if self.bits else bool(matches)
            assert not matches or possible
            yield (left, right - left), possible, matches
            base += self.width
            value = value * self.stride % self.n


def regions(start, length, count):
    return [(start + j * length // count, start + (j + 1) * length // count) for j in range(count)]


def tile_count(region, width):
    lo, hi = region
    return (hi - lo + lo % 2 + width - 1) // width


def benchmark_one(n):
    length = n - 1
    territories = regions(1, length, 100)
    bits = n.bit_length()
    out = {}
    for name, t, inc in (
        ("half", (bits + 1) // 2, True),
        ("rare", bits - 3, True),
        ("rare_other", bits - 3, False),
    ):
        screen = Screen(n, t, inc, length, 100, "compare")
        hits = packed_scan(n, 1, length, t)
        if not inc:
            hits = [k for k in hits if pow(2, k, n) != 1]
        totals = Counter()
        totals.update(
            inputs=1,
            territories=100,
            hits=len(hits),
            pairs=screen.pairs,
            filter_bytes=len(screen.bits),
        )
        scores, labels = [], []
        rng = Random(46_239_913 * n + t)
        for lo, hi in territories:
            m = tile_count((lo, hi), screen.width)
            q = (m + 3) // 4
            sampled = set(rng.sample(range(m), q))
            flags = occupied = actual = checked_span = 0
            pilot_exact = pilot_filter = False
            for i, ((k, span), maybe, matches) in enumerate(screen.tiles((lo, hi), 0, m)):
                certain = bool(matches)
                amount = bisect_left(hits, k + span) - bisect_left(hits, k)
                assert amount == len(matches)
                actual += amount
                occupied += certain
                flags += maybe
                if maybe:
                    checked_span += span
                if i in sampled:
                    pilot_exact |= certain
                    pilot_filter |= maybe
            assert flags or actual == 0
            totals.update(
                tiles=m,
                positive_tiles=flags,
                occupied_tiles=occupied,
                empty=(actual == 0),
                excluded=(flags == 0),
                full_key_excluded=(occupied == 0),
                verification_span=checked_span,
                span=hi - lo,
                pilot_tiles=q,
                pilot_discarded=(not pilot_exact),
                pilot_wrong=(not pilot_exact and actual > 0),
                pilot_lost=actual if not pilot_exact else 0,
                compact_pilot_wrong=(not pilot_filter and actual > 0),
                single=(occupied == 1),
                single_missed=(occupied == 1 and not pilot_exact),
            )
            scores.append(flags)
            labels.append(actual)
        survivors = [v for s, v in zip(scores, labels) if s]
        totals.update(
            blind_all=fmean(labels),
            blind_survivors=fmean(survivors) if survivors else 0,
            ranked=fmean(v for s, v in zip(scores, labels) if s == max(scores)),
        )
        out[name] = dict(totals)
    return {"n": n, "targets": out}


def benchmark_main():
    parser = argparse.ArgumentParser(description="Evaluate complete and sampled territory screens.")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    prior = json.loads((ROOT / "results/character-routing.json").read_text())
    out = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for label, cohort in (("first", prior), ("replication", prior["replication"])):
            selected = []
            for bits in (20, 24):
                band = sorted(r["n"] for r in cohort["moduli"] if r["n"].bit_length() == bits)
                Random(1_015_983 + bits).shuffle(band)
                selected.extend(band[:16])
            rows = list(pool.map(benchmark_one, selected))
            totals = {}
            for target in rows[0]["targets"]:
                combined = Counter()
                for row in rows:
                    combined.update(row["targets"][target])
                totals[target] = dict(combined)
            out[label] = {"totals": totals, "rows": rows}
            print(label, {k: (v["excluded"], v["empty"]) for k, v in totals.items()}, flush=True)
    args.output.write_text(json.dumps(out, indent=2) + "\n")


def initialize_worker(screen):
    global _screen
    _screen = screen


def run_job(job):
    kind, _sector, region, payload = job
    if kind == "screen":
        first, count = payload
        flagged, hits = [], []
        for tile, possible, matches in _screen.tiles(region, first, count):
            if possible:
                flagged.append(tile)
                hits.extend((k, pow(2, k, _screen.n)) for k in matches)
        return flagged, hits
    if not _screen.use_parity:
        return scan_all(_screen.n, _screen.threshold, payload, _screen.include_one)
    parity = None
    if kind in ("preferred", "other"):
        parity = _screen.preferred if kind == "preferred" else 1 - _screen.preferred
    return scan(_screen.n, _screen.threshold, payload, _screen.include_one, parity)


def search(n, start, length, t, count, workers, include_one, mode="compact", *, use_parity=True):
    before = perf_counter()
    screen = Screen(n, t, include_one, length, count, mode, use_parity=use_parity)
    setup = perf_counter() - before
    territory = regions(start, length, count)
    remaining = deque((i, 0) for i in range(count))
    sizes = [tile_count(r, screen.width) for r in territory]
    queued = [deque() for _ in territory]
    second_pass = deque()
    positives = [0] * count
    cover = [0] * count
    hits, trace = [], []
    verified_tiles = verified_span = checked_tiles = early = 0

    def next_job():
        sector = max(range(count), key=lambda i: len(queued[i]))
        if queued[sector]:
            pieces = [queued[sector].popleft() for _ in range(min(CHUNK, len(queued[sector])))]
            return (
                "preferred" if screen.preferred is not None else "verify",
                sector,
                territory[sector],
                pieces,
            )
        if second_pass:
            return second_pass.popleft()
        if remaining:
            sector, first = remaining.popleft()
            batch = min(CHUNK, sizes[sector] - first)
            if first + batch < sizes[sector]:
                remaining.append((sector, first + batch))
            return ("screen", sector, territory[sector], (first, batch))
        return None

    with ProcessPoolExecutor(workers, initializer=initialize_worker, initargs=(screen,)) as pool:
        active = {}
        while True:
            while len(active) < workers:
                job = next_job()
                if job is None:
                    break
                active[pool.submit(run_job, job)] = job
            if not active:
                break
            done, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in done:
                kind, sector, _, payload = active.pop(future)
                result = future.result()
                if kind == "screen":
                    cover[sector] += payload[1]
                    checked_tiles += payload[1]
                    flags, located = result
                    positives[sector] += len(flags)
                    if mode == "compact":
                        queued[sector].extend(flags)
                    else:
                        hits.extend(located)
                else:
                    hits.extend(result)
                    if kind == "preferred":
                        second_pass.append(("other", sector, territory[sector], payload))
                    else:
                        verified_tiles += len(payload)
                        verified_span += sum(size for _, size in payload)
                    early += checked_tiles < sum(sizes)
                    if len(trace) < 8:
                        trace.append(
                            {
                                "territory": sector,
                                "path": kind,
                                "screen_tiles_reported": checked_tiles,
                                "verification_tiles": len(payload),
                                "hits": len(result),
                            }
                        )
    assert cover == sizes and verified_tiles == (sum(positives) if mode == "compact" else 0)
    hits.sort()
    assert all(hits[i - 1][0] < hits[i][0] for i in range(1, len(hits)))
    return {
        "modulus": n,
        "start": start,
        "length": length,
        "threshold": t,
        "include_one": include_one,
        "territories": count,
        "workers": workers,
        "width": screen.width,
        "candidate_parities": {
            "even": screen.candidate_parities[0],
            "odd": screen.candidate_parities[1],
            "either": screen.candidate_parities[2],
        },
        "preferred_verification_parity": screen.preferred,
        "mode": mode,
        "stored_exact_keys": len(screen.offsets) if screen.offsets is not None else 0,
        "positive_tiles": sum(positives),
        "setup_pairs": screen.pairs,
        "filter_bytes": len(screen.bits),
        "screened_tiles": checked_tiles,
        "verified_tiles": verified_tiles,
        "verification_span": verified_span,
        "excluded_territories": [i for i, num in enumerate(positives) if not num],
        "early_verification_batches": early,
        "example_completions": trace,
        "hits": hits,
        "setup_seconds": setup,
        "elapsed_seconds": perf_counter() - before,
    }


def search_main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modulus", type=int, required=True)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--length", type=int)
    parser.add_argument("--threshold", type=int)
    parser.add_argument("--exclude-one", action="store_true")
    parser.add_argument("--screen", choices=("compact", "exact"), default="compact")
    parser.add_argument(
        "--scouts", type=int, help="number of initial territories (default up to 100)"
    )
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    n = args.modulus
    length = n - 1 if args.length is None else args.length
    threshold = max(1, n.bit_length() - 3) if args.threshold is None else args.threshold
    count = min(100, length) if args.scouts is None else args.scouts
    if (
        n < 3
        or n % 2 == 0
        or args.start < 0
        or length < 1
        or threshold < 1
        or args.workers < 1
        or not 1 <= count <= length
    ):
        parser.error(
            "use an odd modulus ≥ 3, nonnegative start, positive length, threshold and workers, and 1..length territories"
        )
    result = search(
        n, args.start, length, threshold, count, args.workers, not args.exclude_one, args.screen
    )
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(
        f"{len(result['hits'])} starts, {len(result['excluded_territories'])}/{count} territories certified empty"
    )
    if not args.output:
        print(json.dumps(result["hits"]))


if __name__ == "__main__":
    benchmark_main()
