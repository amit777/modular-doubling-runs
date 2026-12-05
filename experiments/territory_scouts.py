"""Asynchronous statistical reassignment of scouts covering [1, N).

The paired benchmark uses a reproducible event clock. --live uses the same
coordinator with asyncio scout tasks and a local process pool.
"""

import argparse
import asyncio
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from heapq import heapify, heappop, heappush
import json
import multiprocessing as mp
import os
from pathlib import Path
from random import Random

from compare_run_matches import recover_factor
from locate_runs import packed_scan
from transfer_windows import cohorts


DEFAULT_SCOUTS = 100
CHECKPOINT = 128
BUDGET = 6
SHRINKAGE = 2 * CHECKPOINT


class Layout:
    def __init__(self, n, trial, count=DEFAULT_SCOUTS):
        self.count = count
        self.labels = range(count)
        self.n = n
        self.threshold = (n.bit_length() + 1) // 2
        self.bounds = [1 + j * (n - 1) // count for j in range(count + 1)]
        lengths = [b - a for a, b in zip(self.bounds, self.bounds[1:])]
        self.capacity = min(lengths) // CHECKPOINT
        if self.capacity < BUDGET:
            raise ValueError("range too short for this scout count and six checkpoints")
        rng = Random(67_108_859 * n + trial)
        self.origins = [rng.randrange(size) for size in lengths]
        self.priority = rng.sample(list(self.labels), count)
        # Different finish times, independent of counts and territory.
        self.costs = [[rng.randint(80, 160) for _ in range(BUDGET)] for _ in self.labels]

    def pieces(self, sector, block):
        lo, hi = self.bounds[sector:sector + 2]
        length = hi - lo
        assert 0 <= block < self.capacity
        offset = (self.origins[sector] + block * CHECKPOINT) % length
        first = min(CHECKPOINT, length - offset)
        pieces = [(lo + offset, first)]
        if first < CHECKPOINT:
            pieces.append((lo, CHECKPOINT - first))
        return pieces


def scan(n, threshold, pieces):
    hits = []
    for start, length in pieces:
        for k in packed_scan(n, start, length, threshold):
            x = pow(2, k, n)
            assert x & 1 and x << (threshold - 1) < n
            hits.append((k, x))
    return hits


class Coordinator:
    def __init__(self, layout, adaptive, mobile_count=None):
        self.layout = layout
        self.adaptive = adaptive
        self.mobile_count = layout.count // 2 if mobile_count is None else mobile_count
        self.routes = list(self.layout.labels)
        self.pending = {}
        self.begun = [0] * self.layout.count
        self.done = [0] * self.layout.count
        self.claims = [0] * self.layout.count
        self.exposure = [0] * self.layout.count
        self.hits = [0] * self.layout.count
        self.seen = {}
        self.total_hits = 0
        self.reports = 0
        self.initial_reports = 0
        self.first_certificate = None
        self.multiple = False
        self.factor = None
        self.sent = self.applied = self.early = self.exhausted = 0
        self.trace = []

    def occupancy(self):
        # In-flight work retains its slot until its scout reads the message.
        occupied = Counter(self.routes[i] for i in self.layout.labels if self.done[i] < BUDGET)
        occupied.update(dest for dest, _ in self.pending.values())
        return occupied

    def begin(self, i):
        assert self.begun[i] == self.done[i] < BUDGET
        if i in self.pending:
            sector, trace = self.pending.pop(i)
            self.routes[i] = sector
            self.applied += 1
            self.early += self.initial_reports < self.layout.count
            if trace is not None:
                trace["applied_after_report"] = self.reports
                trace["initial_reports_at_switch"] = self.initial_reports
        sector = self.routes[i]
        if self.claims[sector] >= self.layout.capacity:
            occupied = self.occupancy()
            sector = min((j for j in self.layout.labels if occupied[j] < 3), key=self.claims.__getitem__)
            self.routes[i] = sector
            self.exhausted += 1
        block = self.claims[sector]
        assert block < self.layout.capacity
        self.claims[sector] += 1
        self.begun[i] += 1
        return sector, block

    def finish(self, i, job, hits):
        sector, block = job
        assert self.begun[i] == self.done[i] + 1 and self.routes[i] == sector
        if not self.done[i]:
            assert (sector, block) == (i, 0)
            self.initial_reports += 1
        self.done[i] += 1
        self.reports += 1
        self.hits[sector] += len(hits)
        self.exposure[sector] += CHECKPOINT
        self.total_hits += len(hits)
        for k, x in hits:
            earlier = self.seen.setdefault(x, k)
            if earlier != k or x == 1:
                gap = k if x == 1 else abs(k - earlier)
                assert gap > 0 and pow(2, gap, self.layout.n) == 1
                self.multiple = True
                if self.first_certificate is None:
                    self.first_certificate = self.reports
                if self.factor is None:
                    self.factor = recover_factor(self.layout.n, gap)
        if self.adaptive and (hits or self.reports % 8 == 0):
            self.offer_redirect(i)

    def offer_redirect(self, reporter):
        if not self.total_hits:
            return
        pooled = self.total_hits / (self.reports * CHECKPOINT)
        rates = [(c + SHRINKAGE * pooled) / (v + SHRINKAGE)
                 for c, v in zip(self.hits, self.exposure)]
        occupied = self.occupancy()
        order = self.layout.priority
        destinations = [j for j in order if self.hits[j] and occupied[j] < 3
                        and self.claims[j] < self.layout.capacity]
        # Never send to the scout that just reported, an idle scout, or a
        # scout on its last checkpoint. A guarded policy retains home scouts.
        mobile = [i for i in order[:self.mobile_count] if i != reporter and i not in self.pending
                  and self.done[i] < self.begun[i] < BUDGET]
        if not destinations or not mobile:
            return
        dest = max(destinations, key=rates.__getitem__)
        scout = min(mobile, key=lambda i: rates[self.routes[i]])
        if rates[dest] <= rates[self.routes[scout]]:
            return
        trace = None
        if len(self.trace) < 12:
            trace = dict(sent_after_report=self.reports, reporter=reporter, scout=scout,
                         from_sector=self.routes[scout], to_sector=dest,
                         in_flight_checkpoint=self.begun[scout])
            self.trace.append(trace)
        self.pending[scout] = (dest, trace)
        self.sent += 1

    def result(self):
        assert self.done == [BUDGET] * self.layout.count and self.sent == self.applied and not self.pending
        assert self.reports == sum(self.claims) == self.layout.count * BUDGET
        assert sum(self.exposure) == self.reports * CHECKPOINT
        return dict(hits=self.total_hits, distinct=len(self.seen), multiple=int(self.multiple),
                    factor=int(self.factor is not None), switches=self.applied, early=self.early,
                    exhausted=self.exhausted)


class DiversionCoordinator(Coordinator):
    """A scout takes a reserved one-block diversion, then resumes unclaimed home blocks."""
    def __init__(self, layout):
        super().__init__(layout, True, layout.count)
        self.reserved = set()
        self.home_cursor = [0] * layout.count

    def begin(self, i):
        assert self.begun[i] == self.done[i] < BUDGET
        if i in self.pending:
            job, trace = self.pending.pop(i)
            self.applied += 1
            self.early += self.initial_reports < self.layout.count
            if trace is not None:
                trace.update(applied_after_report=self.reports, initial_reports_at_switch=self.initial_reports)
        else:
            block = self.home_cursor[i]
            while (i, block) in self.reserved:
                block += 1
            assert block < self.layout.capacity
            job = (i, block)
            self.reserved.add(job)
            self.home_cursor[i] = block + 1
        self.routes[i] = job[0]
        self.begun[i] += 1
        self.claims[job[0]] += 1
        return job


def replay(layout, adaptive, observe, mobile_count=None):
    return run_clock(Coordinator(layout, adaptive, mobile_count), observe)


def run_clock(coordinator, observe):
    layout = coordinator.layout
    queue = [(layout.costs[i][0], i, coordinator.begin(i)) for i in layout.labels]
    heapify(queue)
    while queue:
        clock, i, job = heappop(queue)
        coordinator.finish(i, job, observe(*job))
        if coordinator.done[i] < BUDGET:
            new_job = coordinator.begin(i)
            heappush(queue, (clock + layout.costs[i][coordinator.done[i]], i, new_job))
    return coordinator


async def live(layout, pool, hold_report=False, coordinator=None):
    if coordinator is None:
        coordinator = Coordinator(layout, True, layout.count)
    loop = asyncio.get_running_loop()
    switch_applied = asyncio.Event()
    demonstration = {}

    async def work(i):
        for checkpoint in range(BUDGET):
            before = coordinator.applied
            job = coordinator.begin(i)
            if coordinator.applied > before and not switch_applied.is_set():
                demonstration.update(first_switched_scout=i, reports_at_first_switch=coordinator.reports,
                                     initial_reports_at_first_switch=coordinator.initial_reports)
                switch_applied.set()
            hits = await loop.run_in_executor(pool, scan, layout.n, layout.threshold, layout.pieces(*job))
            if hold_report and i == layout.count - 1 and checkpoint == 0:
                # Fault-injection check only. Other scouts must progress while
                # this scout withholds its first result from the coordinator.
                await asyncio.wait_for(switch_applied.wait(), timeout=15)
                demonstration["held_scout"] = i
                demonstration["held_first_report_released_after"] = coordinator.reports
            coordinator.finish(i, job, hits)

    # Only shutdown joins all actors; each scout claims its own next block.
    await asyncio.gather(*(work(i) for i in layout.labels))
    if hold_report:
        assert demonstration["initial_reports_at_first_switch"] < layout.count
        assert demonstration["first_switched_scout"] != layout.count - 1
    return dict(counts=coordinator.result(), example_messages=coordinator.trace,
                interruption_check=demonstration)


def one_modulus(item):
    n, count = item
    totals = Counter()
    example = None
    trials = []
    for trial in range(8):
        layout = Layout(n, trial, count)
        cache = {}
        def observe(sector, block):
            key = sector, block
            if key not in cache:
                cache[key] = scan(n, layout.threshold, layout.pieces(sector, block))
            return cache[key]

        fixed = replay(layout, False, observe)
        guided = replay(layout, True, observe)
        unrestricted = replay(layout, True, observe, count)
        controls = fixed.result(), guided.result(), unrestricted.result()
        for prefix, counts in zip(("fixed_", "guided_", "open_"), controls):
            totals.update({prefix + k: v for k, v in counts.items()})
        # Score all rotations only after the two policies have finished.
        prefixes = []
        ceiling = max(max(guided.claims), max(unrestricted.claims))
        for sector in layout.labels:
            sums = [0]
            for block in range(ceiling):
                sums.append(sums[-1] + len(observe(sector, block)))
            prefixes.append(sums)
        assert sum(prefixes[j][guided.claims[j]] for j in layout.labels) == guided.total_hits
        rotated = sum(prefixes[j][guided.claims[(j - offset) % count]]
                      for j in layout.labels for offset in range(1, count))
        totals["rotated_sum"] += rotated
        open_rotated = sum(prefixes[j][unrestricted.claims[(j - offset) % count]]
                           for j in layout.labels for offset in range(1, count))
        assert sum(prefixes[j][unrestricted.claims[j]] for j in layout.labels) == unrestricted.total_hits
        totals["open_rotated_sum"] += open_rotated
        # The fixed policy visits six adjacent checkpoints per territory.
        # Compare the next five after a positive versus an empty first sample,
        # pairing the two types within each schedule to remove modulus effects.
        positive = [j for j in layout.labels if prefixes[j][1]]
        if 0 < len(positive) < count:
            exposed = len(positive)
            after = sum(prefixes[j][BUDGET] - prefixes[j][1] for j in positive)
            all_after = fixed.total_hits - sum(row[1] for row in prefixes)
            other = all_after - after
            totals["conditional_sum"] += (after / exposed - other / (count - exposed)) / (BUDGET - 1)
            totals["conditional_trials"] += 1
        delta = guided.total_hits - fixed.total_hits
        totals["wins" if delta > 0 else "losses" if delta < 0 else "ties"] += 1
        trials.append(dict(fixed=fixed.total_hits, guarded=guided.total_hits, open=unrestricted.total_hits,
                           guarded_rotations=rotated, open_rotations=open_rotated,
                           guarded_switches=guided.applied, open_switches=unrestricted.applied))
        if example is None and guided.trace:
            example = dict(modulus=n, trial=trial, messages=guided.trace)
    return dict(modulus=n, totals=totals, trials=trials, example=example)


def summarize(rows, count):
    totals = Counter()
    for row in rows:
        totals.update(row["totals"])
    # Paired bootstrap: all eight campaigns on one modulus stay together.
    rng = Random(161803)
    changes, open_changes = [], []
    for _ in range(4000):
        sample = rng.choices(rows, k=len(rows))
        baseline = sum(r["totals"]["fixed_hits"] for r in sample)
        guided = sum(r["totals"]["guided_hits"] for r in sample)
        changes.append(100 * (guided / baseline - 1))
        open_hits = sum(r["totals"]["open_hits"] for r in sample)
        open_changes.append(100 * (open_hits / baseline - 1))
    changes.sort()
    open_changes.sort()
    return dict(totals=dict(totals), rotated_expected=totals["rotated_sum"] / (count - 1),
                percent_interval=[changes[99], changes[3899]],
                open_percent_interval=[open_changes[99], open_changes[3899]],
                examples=next((r["example"] for r in rows if r["example"]), None),
                moduli=[{k: r[k] for k in ("modulus", "totals", "trials")} for r in rows])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scouts", type=int, default=DEFAULT_SCOUTS, help="logical scouts and initial territories")
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--hold-report", action="store_true", help="live test withholding the last scout's first report")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.scouts < 1 or (not args.live and args.scouts < 2):
        parser.error("choose at least one scout, or two for the rotation comparison")
    if args.hold_report and args.scouts < 3:
        parser.error("the delayed-report test needs a reporter, a recipient and a separate delayed scout")
    if args.workers <= 0:
        parser.error("workers must be positive")
    if args.hold_report and not args.live:
        parser.error("--hold-report requires --live")
    fresh = {band[0].bit_length(): band for band in cohorts(fresh=True)}
    if args.live:
        n = fresh[20][0]
        with ProcessPoolExecutor(args.workers, mp_context=mp.get_context("spawn")) as pool:
            result = dict(modulus=n, trial=0, logical_scouts=args.scouts, cpu_workers=args.workers,
                          **asyncio.run(live(Layout(n, 0, args.scouts), pool, args.hold_report)))
        print(result["counts"], flush=True)
    else:
        old = {band[0].bit_length(): band for band in cohorts()}
        assert set(old[24]).isdisjoint(fresh[24])
        result = {}
        with mp.get_context("spawn").Pool(args.workers) as pool:
            for label, band in (("20", fresh[20]), ("24", fresh[24]), ("24 replication", old[24])):
                result[label] = summarize(pool.map(one_modulus, [(n, args.scouts) for n in band]), args.scouts)
                print(label, result[label]["totals"], result[label]["percent_interval"], flush=True)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
