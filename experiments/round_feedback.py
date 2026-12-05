"""A coordinator reassigns persistent scouts after a barrier at the end of each round."""

import argparse
from bisect import bisect_left, insort
from collections import Counter, defaultdict
from contextlib import contextmanager
import json
import multiprocessing as mp
from pathlib import Path
from random import Random

from compare_run_matches import recover_factor
from partial_gap_search import read_block
from transfer_windows import WIDTH, cohorts, inverse_matches


ROUNDS = 4
POLICIES = ("frozen", "exploration", "full")


def free_window(start, reserved):
    """All intervals have width WIDTH and reserved starts are kept sorted."""
    j = bisect_left(reserved, start)
    return ((j == 0 or start - reserved[j - 1] >= WIDTH)
            and (j == len(reserved) or reserved[j] - start >= WIDTH))


def input_plan(n, trial, count):
    span = n**2
    rng = Random(10_000_019 * n + trial)
    starts = []
    seen = set()
    plan = []
    for epoch in range(ROUNDS + 1):
        jobs = []
        for _ in range(count):
            band = 5 if epoch else 4
            start = band * span + rng.randrange(span - WIDTH + 1)
            while not free_window(start, starts):
                start = band * span + rng.randrange(span - WIDTH + 1)
            insort(starts, start)
            exponents = []
            while len(exponents) < 4:
                k = rng.randrange(1, span)
                if k not in seen:
                    seen.add(k)
                    exponents.append(k)
            jobs.append((start, exponents))
        plan.append(jobs)
    return plan


def scout_loop(channel, scout_id):
    try:
        while True:
            job = channel.recv()
            if job is None:
                return
            epoch, n, start, exponents = job
            threshold = (n.bit_length() + 1) // 2
            limit = (n - 1) >> (threshold - 1)
            block = read_block(start, WIDTH, n)
            hits = [(k, x) for k, x in block if x & 1 and x <= limit]
            probes = [(k, pow(2, k, n)) for k in exponents]
            channel.send((scout_id, epoch, block if epoch == 0 else block[:1], hits, probes))
    finally:
        channel.close()


@contextmanager
def scouts(count):
    ctx = mp.get_context("spawn")
    processes, channels = [], []
    try:
        for i in range(count):
            parent, child = ctx.Pipe()
            process = ctx.Process(target=scout_loop, args=(child, i))
            process.start()
            child.close()
            processes.append(process)
            channels.append(parent)
        yield channels
        for channel in channels:
            channel.send(None)
        for process in processes:
            process.join()
            if process.exitcode:
                raise RuntimeError(f"Scout failed with exit code {process.exitcode}")
    finally:
        for channel in channels:
            channel.close()
        for process in processes:
            if process.is_alive():
                process.terminate()
            process.join()


def dispatch(channels, epoch, n, jobs):
    for channel, (start, powers) in zip(channels, jobs):
        channel.send((epoch, n, start, powers))
    reports = []
    for i, channel in enumerate(channels):
        source, completed, block, hits, probes = channel.recv()
        assert (source, completed) == (i, epoch)
        reports.append((block, hits, probes))
    return reports


class Relations:
    """Add previously untested pairs exactly once as reports arrive."""
    def __init__(self, modulus):
        self.modulus = modulus
        self.max_gap = modulus**2
        self.max_multiplier = 1 << ((modulus.bit_length() + 1) // 2 - 1)
        self.points = {}
        self.shifts = defaultdict(set)
        self.tests = 0

    def add(self, points):
        for k, x in points:
            if k in self.points:
                continue
            inverse = pow(x, -1, self.modulus)
            for j, (earlier, other_inverse) in self.points.items():
                h = abs(k - j)
                if not WIDTH <= h <= self.max_gap:
                    continue
                value = (x * other_inverse if k > j else earlier * inverse) % self.modulus
                self.tests += 1
                if value > self.modulus // 2:
                    value -= self.modulus
                if 3 <= abs(value) <= self.max_multiplier and value % 2:
                    self.shifts[value].add(h)
            self.points[k] = (x, inverse)

    def ordered(self):
        return [(m, sorted(self.shifts[m]))
                for m in sorted(self.shifts, key=lambda m: (abs(m), m < 0))]


def choose(reference, entries, fallback, shifts, reserved, modulus):
    best, expected = fallback, []
    alternatives = []
    for m, gaps in shifts:
        for h in gaps:
            start = reference - h
            if free_window(start, reserved) and free_window(start, alternatives):
                insort(alternatives, start)
                hits, _ = inverse_matches(entries, modulus, (modulus.bit_length() + 1) // 2, m)
                if len(hits) > len(expected):
                    best, expected = start, sorted(k - h for k in hits)
                break
        if len(alternatives) == 4:
            break
    return best, expected


def record_hits(modulus, hits, seen):
    factor = False
    for k, x in hits:
        previous = seen.setdefault(x, k)
        if previous != k:
            difference = abs(k - previous)
            assert pow(2, difference, modulus) == 1
            factor |= bool(recover_factor(modulus, difference))
    return factor


def campaign(n, channels, plan, pilot, policy):
    bank = Relations(n)
    bank.add([(0, 1)])
    templates = []
    seen = {1: 0}
    pilot_factor = False
    for block, hits, probes in pilot:
        bank.add(probes + block[:1] + hits)
        templates.append(sorted((x, k) for k, x in block))
        pilot_factor |= record_hits(n, hits, seen)

    reserved = sorted(start for start, _ in plan[0])
    discovered = set()
    factor = pilot_factor
    rounds = []
    trace = []
    for epoch in range(1, ROUNDS + 1):
        shifts = bank.ordered()
        jobs = list(plan[epoch])
        expected = {}
        # Rotate who gets first choice of a still-unassigned window.
        for j in range(len(channels)):
            i = (epoch - 1 + j) % len(channels)
            fallback, exponents = plan[epoch][i]
            start, match = choose(plan[0][i][0], templates[i], fallback, shifts, reserved, n)
            assert start > n**2 and free_window(start, reserved)
            insort(reserved, start)
            jobs[i] = (start, exponents)
            if match:
                expected[i] = match

        reports = dispatch(channels, epoch, n, jobs)
        count = 0
        next_points = []
        for i, (first, hits, probes) in enumerate(reports):
            if i in expected:
                assert expected[i] == [k for k, _ in hits]
            count += len(hits)
            discovered.update(x for _, x in hits)
            factor |= record_hits(n, hits, seen)
            if policy != "frozen":
                next_points.extend(probes)
            if policy == "full":
                next_points.extend(first + hits)
        rounds.append((count, len(expected)))
        trace.append([start for start, _ in jobs])
        if epoch < ROUNDS:
            bank.add(next_points)
    stats = Counter(hits=sum(row[0] for row in rounds), distinct=len(discovered),
                    targeted=sum(row[1] for row in rounds), ratio_tests=bank.tests,
                    pilot_factor=int(pilot_factor), new_factor=int(factor and not pilot_factor))
    return stats, rounds, trace


def experiment(inputs, trials, channels):
    totals = {p: Counter() for p in POLICIES}
    per_round = {p: [0] * ROUNDS for p in POLICIES}
    pairs = Counter()
    deltas = []
    example = None
    for n in inputs:
        delta = 0
        for trial in range(trials):
            plan = input_plan(n, trial, len(channels))
            pilot = dispatch(channels, 0, n, plan[0])
            outcomes = {}
            for policy in POLICIES:
                stats, rounds, trace = campaign(n, channels, plan, pilot, policy)
                totals[policy].update(stats)
                for i, (hits, _) in enumerate(rounds):
                    per_round[policy][i] += hits
                outcomes[policy] = stats, rounds, trace
            frozen, exploration, full = [outcomes[p] for p in POLICIES]
            assert frozen[2][0] == exploration[2][0] == full[2][0]
            assert frozen[1][0] == exploration[1][0] == full[1][0]
            gain = full[0]["hits"] - frozen[0]["hits"]
            delta += gain
            pairs["full wins" if gain > 0 else "frozen wins" if gain < 0 else "ties"] += 1
            pairs["changed later assignments"] += sum(
                a != b for fr, fu in zip(frozen[2][1:], full[2][1:]) for a, b in zip(fr, fu))
            if example is None and full[2] != frozen[2]:
                example = dict(modulus=n, trial=trial, kinds=list(POLICIES),
                               window_starts={p: outcomes[p][2] for p in POLICIES},
                               round_counts={p: outcomes[p][1] for p in POLICIES})
        deltas.append(delta)
    return dict(schedules=len(inputs)*trials, totals=totals, hits_by_round=per_round,
                paired=pairs, full_minus_frozen_by_modulus=list(zip(inputs, deltas)), example=example)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=14)
    parser.add_argument("--trials", type=int, default=4)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.workers <= 128 or args.trials < 1:
        parser.error("choose 1–128 scouts and at least one schedule per modulus")
    result = dict(workers=args.workers, trials_per_modulus=args.trials, rounds=ROUNDS)
    with scouts(args.workers) as channels:
        for band in cohorts(fresh=True):
            bits = band[0].bit_length()
            if bits in (20, 24):
                summary = experiment(band, args.trials, channels)
                result[bits] = summary
                print(bits, summary["hits_by_round"], summary["paired"], flush=True)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
