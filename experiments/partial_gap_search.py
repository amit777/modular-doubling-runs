"""Coverage from incomplete marker reports, tested against held-out window scans.

Run directly with Python 3.9+. Only the validation enumerates whole cycles.
"""

from collections import Counter
from random import Random

from compare_run_matches import moduli, recover_factor
from test_block_placement import BLOCK, TRIALS, larger_moduli
from worked_examples import runs


def backward_table(anchors, width, modulus):
    """Map each possible block-start residue to one implied start exponent."""
    table = {}
    for residue, exponent in anchors.items():
        for j in range(width):
            table.setdefault(residue, exponent - j)
            if j + 1 < width:
                residue = (residue + (modulus if residue % 2 else 0)) // 2
    return table


def read_block(start, width, modulus):
    value = pow(2, start, modulus)
    block = []
    for j in range(width):
        block.append((start + j, value))
        if j + 1 < width:
            value = 2 * value % modulus
    return block


def all_blocks(modulus, trial):
    # Disjoint absolute bands avoid trivial returns to the same exponent.
    # Every starting phase is accessible, including nonmultiples of 16.
    rng = Random(modulus * TRIALS + trial)
    span = modulus**2
    return [read_block(1 + band * (span + BLOCK) + rng.randrange(span), BLOCK, modulus)
            for band in range(8)]


def pilot_anchors(pilot, modulus, trial, threshold):
    positions = {}
    for block in pilot:
        for k, residue in block:
            positions.setdefault(residue, k)
    markers = {1: 0}
    for residue, k in positions.items():
        if residue % 2 and (residue << (threshold - 1)) < modulus:
            markers.setdefault(residue, k)
    # Both arms retain the known (1,0) plus the same number of distinct reports.
    pool = sorted(positions.keys() - {1})
    rng = Random(5_000_003 + TRIALS * modulus + trial)
    chosen = rng.sample(pool, len(markers) - 1)
    ordinary = {1: 0, **{s: positions[s] for s in chosen}}
    return markers, ordinary


def test_returns(modulus, anchors, width, future):
    table = backward_table(anchors, width, modulus)
    hit_blocks = 0
    certificate = 0
    for block in future:
        k, residue = block[0]
        implied = table.get(residue)
        # Direct scan is a validation oracle; the lookup only sees block[0].
        direct = next((pos - anchors[s] for pos, s in block[:width] if s in anchors), 0)
        assert (implied is not None) == bool(direct)
        if implied is not None:
            difference = k - implied
            assert difference > 0 and pow(2, difference, modulus) == 1
            assert bool(recover_factor(modulus, difference)) == bool(recover_factor(modulus, direct))
            hit_blocks += 1
            certificate = difference
    return len(table), hit_blocks, bool(recover_factor(modulus, certificate))


def check_gap_observability():
    """Exhaustively check the exposure of complete gaps inside one observed block."""
    checks = 0
    for modulus in [*range(3, 150, 2), 741, 777]:
        cycle = list(runs(modulus))
        period = sum(length for _, _, length in cycle)
        for threshold in range(1, modulus.bit_length() + 1):
            phases = [k for k, _, length in cycle if length >= threshold]
            phase_set = set(phases)
            gaps = Counter(b-a for a, b in zip(phases, phases[1:] + [phases[0]+period]))
            width = BLOCK
            observed = Counter()
            for start in range(period):
                offsets = [j for j in range(width) if (start+j) % period in phase_set]
                observed.update(b-a for a, b in zip(offsets, offsets[1:]))
            for gap in range(1, width):
                assert observed[gap] == (width-gap) * gaps[gap]
                checks += 1
            # Simulate missing reports by retaining just every other marker.
            anchors = {pow(2, k, modulus): k for k in phases[::2]}
            for w in (threshold, BLOCK):
                d = backward_table(anchors, w, modulus)
                covered = {(k-j) % period for k in anchors.values() for j in range(w)}
                assert len(d) == len(covered)
                assert d.keys() == {pow(2, k, modulus) for k in covered}
                if w <= threshold:
                    assert len(d) == w * len(anchors)
    return checks


def run_cohort(name, inputs):
    counts = Counter()
    for modulus in inputs:
        t = (modulus.bit_length() + 3) // 4
        for trial in range(TRIALS):
            blocks = all_blocks(modulus, trial)
            long, ordinary = pilot_anchors(blocks[:4], modulus, trial, t)
            counts["only seed"] += len(long) == 1
            for label, width in (("threshold", t), ("full", BLOCK)):
                counts[label, "maximum"] += width * len(long)
                outcomes = []
                for arm, anchors in (("runs", long), ("ordinary", ordinary)):
                    size, hits, factored = test_returns(modulus, anchors, width, blocks[4:])
                    counts[label, arm, "entries"] += size
                    counts[label, arm, "blocks"] += hits
                    counts[label, arm, "schedules"] += hits > 0
                    counts[label, arm, "factors"] += factored
                    outcomes.append(factored)
                    if arm == "runs" and width == t:
                        assert size == width * len(anchors)
                counts[label, "run only"] += outcomes == [True, False]
                counts[label, "ordinary only"] += outcomes == [False, True]
    schedules = len(inputs) * TRIALS
    print(f"{name}: {len(inputs)} moduli; {schedules} schedules; seed only={counts['only seed']}")
    for label in ("threshold", "full"):
        maximum = counts[label, "maximum"]
        for arm in ("runs", "ordinary"):
            entries = counts[label, arm, "entries"]
            print(f"  {label:10} {arm:8} entries={entries}/{maximum} "
                  f"({entries / maximum:.2%}); "
                  f"hit blocks={counts[label, arm, 'blocks']}/{4*schedules}; "
                  f"hit schedules={counts[label, arm, 'schedules']}; factors={counts[label, arm, 'factors']}")
        print(f"  paired factors, runs only / ordinary only: "
              f"{counts[label, 'run only']} / {counts[label, 'ordinary only']}")


if __name__ == "__main__":
    print("Verified exposure identities:", check_gap_observability())
    run_cohort("8–16 bits", list(moduli()))
    run_cohort("17–20 bits", larger_moduli())
