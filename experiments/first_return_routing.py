"""Test learned period priors against distribution-free and arithmetic first-return controls."""

import argparse
import asyncio
from bisect import bisect_right
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
import json
from math import isqrt, sqrt
import multiprocessing as mp
import os
from pathlib import Path
from random import Random
from statistics import median

from benchmark_challenge import standard_order
from territory_scouts import BUDGET, CHECKPOINT, DiversionCoordinator, Layout, live, replay, run_clock, scan
from transfer_windows import cohorts


RULES = ("home", "spread", "fraction", "scaled", "scaled_only", "short", "totient")


def sample_family(bits, low_ratio, high_ratio):
    """Rejection sampling of prime pairs, with bounds derived only from the family."""
    lo, hi = 1 << (bits - 1), 1 << bits
    bound = isqrt(hi * high_ratio) + 1
    sieve = bytearray(b"\x01") * (bound + 1)
    sieve[:2] = b"\x00\x00"
    for p in range(2, isqrt(bound) + 1):
        if sieve[p]:
            sieve[p*p::p] = bytes((bound-p*p)//p + 1)
    ps = [p for p in range(max(3, isqrt(lo//high_ratio)), isqrt(hi//low_ratio)+2) if sieve[p]]
    qs = [q for q in range(isqrt(lo*low_ratio), bound + 1) if sieve[q]]
    rng = Random(6_700_417 * bits + high_ratio)
    numbers = set()
    while len(numbers) < 32:
        p, q = rng.choice(ps), rng.choice(qs)
        if lo <= p*q < hi and low_ratio*p < q < high_ratio*p:
            numbers.add(p*q)
    return sorted(numbers)


def fermat_checks(n):
    a = isqrt(n - 1) + 1
    first = a
    while True:
        delta = a*a - n
        b = isqrt(delta)
        if b*b == delta:
            assert (a-b)*(a+b) == n and 1 < a-b < n
            return a - first + 1
        a += 1


def hypotheses(n, donors, rule, trial):
    if rule == "spread":
        rng = Random(12_000_007 * n + trial)
        k = len(donors)
        return Counter(rng.randrange(1 + i*(n-1)//k, 1 + (i+1)*(n-1)//k) for i in range(k))
    if rule == "fraction":
        return Counter(round(n*r/m) for m,r in donors)
    if rule in ("scaled", "scaled_only"):
        guesses = []
        for m,r in donors:
            divisor, remainder = divmod(m, r)
            guesses.append(round((n - remainder * sqrt(n/m)) / divisor))
        return Counter(guesses)
    return Counter()


class ReturnCoordinator(DiversionCoordinator):
    def __init__(self, layout, donors, rule, trial):
        super().__init__(layout)
        self.rule = rule
        self.particles = hypotheses(layout.n, donors, rule, trial)
        self.anchors = deque(maxlen=8)
        self.completed = set()
        self.region_counts = Counter()
        self.lookups = self.rejected = 0
        self.candidate = 1 if rule == "short" else layout.n + 1 - 2 * (isqrt(layout.n - 1) + 1)
        self.tie_seed = Random(layout.n * 53 + trial).getrandbits(64)

    def cell(self, k):
        layout = self.layout
        if not 1 <= k < layout.n:
            return None
        sector = bisect_right(layout.bounds, k) - 1
        lo, hi = layout.bounds[sector:sector + 2]
        offset = (k - lo - layout.origins[sector]) % (hi - lo)
        block = offset // CHECKPOINT
        return (sector, block) if block < layout.capacity else None

    def available(self, job):
        return (job is not None and job not in self.reserved
                and self.layout.capacity - self.region_counts[job[0]] > BUDGET - self.begun[job[0]])

    def begin(self, scout):
        reserved = scout in self.pending
        job = super().begin(scout)
        if not reserved:
            self.region_counts[job[0]] += 1
        return job

    def sweep(self):
        step = 1 if self.rule == "short" else -2
        while 0 < self.candidate < self.layout.n:
            job = self.cell(self.candidate)
            self.lookups += 1
            self.candidate += step
            if self.available(job):
                return [job]
        return []

    def rank(self):
        votes = Counter()
        anchors = [0] if self.rule == "scaled_only" else [0, *self.anchors]
        for d, weight in list(self.particles.items()):
            locations = set()
            for k in anchors:
                for target in (k+d, k-d):
                    job = self.cell(target)
                    if job is not None:
                        locations.add(job)
            self.lookups += 2 * len(anchors)
            # Until a certificate exists, a completed predicted return falsifies d.
            if locations & self.completed:
                del self.particles[d]
                self.rejected += weight
                continue
            # Let an in-flight test resolve the hypothesis before spending more work.
            if locations & self.reserved:
                continue
            for job in locations:
                if self.available(job):
                    votes[job] += weight
        def order(job):
            # Seeded integer mixing keeps equal-scoring ties independent of observations.
            cell_id = job[0] * self.layout.capacity + job[1]
            tie = ((cell_id ^ self.tie_seed) * 11400714819323198485) % (1 << 64)
            return -votes[job], tie, job
        return sorted(votes, key=order)

    def offer_redirect(self, reporter):
        if self.multiple or self.reports % 8:
            return
        possible = self.sweep() if self.rule in ("short", "totient") else self.rank()
        for job in possible:
            scout = next((i for i in self.layout.priority if i != reporter and i != job[0]
                          and i not in self.pending and self.done[i] < self.begun[i] < BUDGET), None)
            if scout is None:
                continue
            self.reserved.add(job)
            self.region_counts[job[0]] += 1
            trace = None
            if len(self.trace) < 12:
                trace = dict(sent_after_report=self.reports, reporter=reporter, scout=scout,
                             destination=list(job))
                self.trace.append(trace)
            self.pending[scout] = job, trace
            self.sent += 1
            break

    def finish(self, scout, job, hits):
        self.completed.add(job)
        self.anchors.extend(k for k, _ in hits)
        super().finish(scout, job, hits)


def study(item):
    n, donors = item
    metrics = {rule: Counter() for rule in RULES}
    trials = []
    for trial in range(8):
        layout = Layout(n, trial)
        cache = {}
        def observe(s, b):
            job = s, b
            if job not in cache:
                cache[job] = scan(n, layout.threshold, layout.pieces(s,b))
            return cache[job]
        reports = {}
        for rule in RULES:
            if rule == "home":
                ctrl = replay(layout, False, observe)
            else:
                ctrl = ReturnCoordinator(layout, donors, rule, trial)
                run_clock(ctrl, observe)
                metrics[rule].update(projections=ctrl.lookups, eliminated=ctrl.rejected)
            scores = ctrl.result()
            reports[rule] = ctrl.first_certificate
            metrics[rule].update(certificates=scores["multiple"], factors=scores["factor"],
                                 reports=ctrl.first_certificate or (layout.count*BUDGET+1),
                                 sent=ctrl.sent)
        trials.append(reports)
    return dict(n=n, fermat_checks=fermat_checks(n), totals=metrics, first_repeat_reports=trials)


def summarize(rows):
    totals = {rule: Counter() for rule in RULES}
    for row in rows:
        for rule in RULES:
            totals[rule].update(row["totals"][rule])
    return dict(campaigns=len(rows)*8, totals=totals, median_fermat=median(r["fermat_checks"] for r in rows),
                max_fermat=max(r["fermat_checks"] for r in rows), moduli=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    base = {b[0].bit_length(): b for b in cohorts()}
    fresh = {b[0].bit_length(): b for b in cohorts(fresh=True)}
    donors = [(n, standard_order(n, 1024)[0]) for n in base[20]]
    if args.live:
        n = fresh[24][0]
        layout = Layout(n, 0)
        ctrl = ReturnCoordinator(layout, donors, "scaled", 0)
        with ProcessPoolExecutor(args.workers, mp_context=mp.get_context("spawn")) as pool:
            out = asyncio.run(live(layout, pool, coordinator=ctrl))
        out.update(modulus=n, policy="scaled", logical_scouts=layout.count, cpu_workers=args.workers,
                   first_repeat_report=ctrl.first_certificate)
        print(out["first_repeat_report"])
    else:
        out = dict(training=donors, cohorts={})
        with mp.get_context("spawn").Pool(args.workers) as pool:
            for label, numbers in (("balanced24", fresh[24]), ("balanced28", fresh[28]),
                                   ("balanced36", sample_family(36,1,2)), ("skew24", sample_family(24,16,64))):
                assert set(numbers).isdisjoint(base[20])
                res = summarize(pool.map(study, [(n, donors) for n in numbers]))
                out["cohorts"][label] = res
                print(label, [(key,v["certificates"]) for key,v in res["totals"].items()], flush=True)
    if args.output:
        args.output.write_text(json.dumps(out, indent=2) + "\n")
