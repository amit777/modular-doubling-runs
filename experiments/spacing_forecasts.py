"""Test whether repeated spacings between reported runs can guide an interruptible scout."""

import argparse
import asyncio
from bisect import bisect_right
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing as mp
import os
from pathlib import Path
from random import Random

from territory_scouts import BUDGET, CHECKPOINT, Coordinator, Layout, live, replay, run_clock, scan
from transfer_windows import cohorts


def supported_distances(history, match_lengths):
    first_edge = {}
    counts = Counter()
    supported = set()
    ordered = sorted(history)
    for i, (start, length) in enumerate(ordered):
        for end, other_length in ordered[i + 1:]:
            d = end - start
            if d < CHECKPOINT or (match_lengths and length != other_length):
                continue
            counts[d] += 1
            if d not in first_edge:
                first_edge[d] = (start, end)
            else:
                a, b = first_edge[d]
                if start != a and start != b and end != a and end != b:
                    supported.add(d)
    return [(d, counts[d]) for d in sorted(supported, key=lambda d: (-counts[d], d))[:4]]


class ForecastCoordinator(Coordinator):
    def __init__(self, layout, trial, match_lengths):
        super().__init__(layout, True, layout.count)
        self.match_lengths = match_lengths
        self.history = deque(maxlen=64)
        self.dirty = False
        self.ranked = []
        self.distance_checks = {}
        self.reserved = set()
        self.home_cursor = [0] * layout.count
        self.forecasts = {}
        self.trace_for_job = {}
        self.shadow_rng = Random(32_452_843 * layout.n + trial)
        self.metrics = Counter()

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

    def rank_predictions(self):
        layout = self.layout
        votes = defaultdict(Counter)
        self.metrics["fits"] += 1
        self.metrics["lag_pair_checks"] += len(self.history) * (len(self.history) - 1) // 2
        distances = supported_distances(self.history, self.match_lengths)
        for d, weight in distances:
            if d not in self.distance_checks:
                # Evaluation only. The outcome never enters the votes.
                self.distance_checks[d] = pow(2, d, layout.n) == 1
                # A genuine period multiple between two observed exponents
                # necessarily already caused a duplicate in the exact matcher.
                assert self.multiple or not self.distance_checks[d]
            for start, _ in self.history:
                for predicted in (start - d, start + d):
                    if 1 <= predicted < layout.n:
                        sector = bisect_right(layout.bounds, predicted) - 1
                        lo, hi = layout.bounds[sector:sector + 2]
                        offset = (predicted - lo - layout.origins[sector]) % (hi - lo)
                        block = offset // CHECKPOINT
                        if block < layout.capacity and (sector, block) not in self.reserved:
                            votes[sector, block][predicted] += weight
        self.ranked = sorted(votes.items(), key=lambda row: (-sum(row[1].values()), row[0]))
        self.dirty = False

    def offer_redirect(self, reporter):
        if self.reports % 8 or len(self.history) < 4:
            return
        if self.dirty:
            self.rank_predictions()
        for job, predicted in self.ranked:
            if job in self.reserved:
                continue
            sector, block = job
            # Keep enough cells for the remaining home checkpoints, plus a shadow.
            taken = sum(1 for s, _ in self.reserved if s == sector)
            if self.layout.capacity - taken <= BUDGET - self.begun[sector] + 1:
                continue
            recipient = next((i for i in self.layout.priority if i != reporter and i != sector
                              and self.routes[i] != sector and i not in self.pending
                              and self.done[i] < self.begun[i] < BUDGET), None)
            if recipient is None:
                continue
            self.reserved.add(job)
            shadow = self.shadow_rng.randrange(self.layout.capacity)
            while (sector, shadow) in self.reserved:
                shadow = self.shadow_rng.randrange(self.layout.capacity)
            early = not self.multiple
            self.forecasts[job] = (set(predicted), (sector, shadow), early)
            self.metrics["before_first_issued"] += early
            self.metrics["issued"] += 1
            trace = None
            if len(self.trace) < 12:
                trace = dict(sent_after_report=self.reports, reporter=reporter, scout=recipient,
                             destination=list(job), predicted=sorted(predicted),
                             before_first_certificate=early)
                self.trace.append(trace)
                self.trace_for_job[job] = trace
            self.pending[recipient] = (job, trace)
            self.sent += 1
            return

    def finish(self, i, job, hits):
        self.history.extend((k, ((self.layout.n - 1) // x).bit_length()) for k, x in hits)
        self.dirty |= bool(hits)
        before = not self.multiple
        super().finish(i, job, hits)
        first = before and self.multiple
        if job in self.forecasts:
            predictions, _, early = self.forecasts[job]
            actual = predictions.intersection(k for k, _ in hits)
            confirmed = len(actual)
            if job in self.trace_for_job:
                self.trace_for_job[job]["confirmed_positions"] = sorted(actual)
            self.metrics.update(target_hits=len(hits), specific_guesses=len(predictions),
                                specific_confirmations=confirmed, first_in_diversion=int(first),
                                blocks_with_confirmation=int(confirmed > 0))
            if early:
                self.metrics.update(before_first_hits=len(hits), before_first_confirmations=confirmed)

    def evaluate(self, observe):
        assert len(self.forecasts) == self.applied
        for _, shadow, early in self.forecasts.values():
            count = len(observe(*shadow))
            self.metrics["shadow_hits"] += count
            if early:
                self.metrics["before_first_shadow_hits"] += count
        self.metrics["unique_distances_tested"] = len(self.distance_checks)
        self.metrics["verified_distances"] = sum(self.distance_checks.values())
        self.metrics["campaigns_with_forecast"] = int(bool(self.applied))
        self.metrics["first_or_censored"] = self.first_certificate or (self.layout.count * BUDGET + 1)
        return self.metrics


def benchmark(n):
    results = defaultdict(Counter)
    differences = []
    for trial in range(8):
        layout = Layout(n, trial)
        cache = {}
        def observe(sector, block):
            job = sector, block
            if job not in cache:
                cache[job] = scan(n, layout.threshold, layout.pieces(*job))
            return cache[job]

        fixed = replay(layout, False, observe)
        baseline = fixed.result()
        baseline["first_or_censored"] = fixed.first_certificate or layout.count * BUDGET + 1
        results["fixed"].update(baseline)
        pair = [baseline["hits"]]
        times = [fixed.first_certificate]
        for rule in ("spacing", "equal_length"):
            control = ForecastCoordinator(layout, trial, rule == "equal_length")
            run_clock(control, observe)
            counts = control.result()
            counts.update(control.evaluate(observe))
            results[rule].update(counts)
            pair.append(counts["hits"])
            times.append(control.first_certificate)
        differences.append(dict(hits=pair, first_repeat_report=times))
    return dict(modulus=n, totals=results, schedules=differences)


def summarize(rows):
    totals = defaultdict(Counter)
    for row in rows:
        for rule, counts in row["totals"].items():
            totals[rule].update(counts)
    rng = Random(16_777_259)
    intervals = {}
    for rule in ("spacing", "equal_length"):
        diffs = []
        for _ in range(4000):
            sample = rng.choices(rows, k=len(rows))
            base = sum(r["totals"]["fixed"]["hits"] for r in sample)
            treatment = sum(r["totals"][rule]["hits"] for r in sample)
            diffs.append(100 * (treatment / base - 1))
        diffs.sort()
        intervals[rule] = [diffs[99], diffs[3899]]
    return dict(totals=totals, paired_percent_intervals=intervals, moduli=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(14, os.cpu_count() or 1))
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("workers must be positive")
    fresh = {b[0].bit_length(): b for b in cohorts(fresh=True)}
    if args.live:
        layout = Layout(fresh[20][0], 0)
        coordinator = ForecastCoordinator(layout, 0, True)
        with ProcessPoolExecutor(args.workers, mp_context=mp.get_context("spawn")) as pool:
            result = asyncio.run(live(layout, pool, coordinator=coordinator))
        result["forecast_evaluation"] = coordinator.evaluate(
            lambda sector, block: scan(layout.n, layout.threshold, layout.pieces(sector, block)))
        result.update(modulus=layout.n, logical_scouts=layout.count, cpu_workers=args.workers, policy="equal_length")
        print(result["counts"])
    else:
        old = {b[0].bit_length(): b for b in cohorts()}
        assert set(old[24]).isdisjoint(fresh[24])
        result = {}
        with mp.get_context("spawn").Pool(args.workers) as pool:
            for name, band in (("20", fresh[20]), ("24", fresh[24]), ("24 replication", old[24])):
                result[name] = summarize(pool.map(benchmark, band))
                print(name, {r: c["hits"] for r, c in result[name]["totals"].items()}, flush=True)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
