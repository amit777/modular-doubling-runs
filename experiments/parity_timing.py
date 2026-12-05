"""Time identical six-worker territory searches with the exponent parity rule on and off."""

import argparse
import json
import multiprocessing
import pickle
import platform
from pathlib import Path
from random import Random
from statistics import median, quantiles
from time import perf_counter

from run_parity import jacobi, scan_all
from territory_exclusion import Screen, regions, search, tile_count


CASES = (13_567_259, 8_602_453, 9_654_971)
MODES = ("compact", "exact")
METRICS = ("width", "setup_pairs", "filter_bytes", "positive_tiles", "screened_tiles")


def local_exact(repeats):
    """Build and query the same exact table in one process, without pool dispatch."""
    results = {}
    for n in CASES:
        expected = [k for k, _ in scan_all(n, 21, [(1, n - 1)])]
        territory = regions(1, n - 1, 100)
        samples = []
        sizes = {}
        for i in range(-1, repeats):
            pair = {}
            for enable in ((False, True) if i % 2 == 0 else (True, False)):
                label = "on" if enable else "off"
                start = perf_counter()
                screen = Screen(n, 21, True, n - 1, 100, "exact", use_parity=enable)
                hits = []
                for region in territory:
                    for _, _, matches in screen.tiles(region, 0, tile_count(region, screen.width)):
                        hits.extend(matches)
                pair[label] = perf_counter() - start
                assert hits == expected
                if i == -1:
                    sizes[label] = len(pickle.dumps(screen, protocol=4))
                del screen
            if i >= 0:
                samples.append(pair)
        results[str(n)] = {
            "serialized_table_bytes": sizes,
            "seconds": samples,
            "median_paired_time_saved_pct": median(100 * (1 - r["on"] / r["off"]) for r in samples),
        }
    return results


def cohort_setup_pairs():
    path = Path(__file__).resolve().parents[1] / "results/territory-exclusion.json"
    totals = {"moduli": 0, "eligible": 0, "on": 0, "off": 0}
    for cohort in json.loads(path.read_text()).values():
        for row in cohort["rows"]:
            eligible = jacobi(2, row["n"]) == -1
            on = row["targets"]["rare"]["pairs"]
            totals["moduli"] += 1
            totals["eligible"] += eligible
            totals["on"] += on
            totals["off"] += 2 * on if eligible else on
    return totals


def benchmark(repeats):
    output = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "workers": 6,
        "territories": 100,
        "threshold": 21,
        "paired_repeats": repeats,
        "cases": {},
    }
    expected = {n: scan_all(n, 21, [(1, n - 1)]) for n in CASES}
    pairs = [(n, mode) for n in CASES for mode in MODES]
    rng = Random(3121)
    for i in range(-1, repeats):
        rng.shuffle(pairs)
        for n, mode in pairs:
            case = output["cases"].setdefault(str(n), {})
            series = case.setdefault(mode, {"hits": len(expected[n]), "seconds": []})
            paired = {}
            off_first = (i + CASES.index(n) + MODES.index(mode)) % 2 == 0
            for enable in ((False, True) if off_first else (True, False)):
                row = search(n, 1, n - 1, 21, 100, 6, True, mode, use_parity=enable)
                assert row["hits"] == expected[n]
                label = "on" if enable else "off"
                counters = {k: row[k] for k in METRICS}
                assert series.setdefault(label, counters) == counters
                paired[label] = row["elapsed_seconds"]
                paired[label + "_setup"] = row["setup_seconds"]
            if i >= 0:
                paired["first"] = "off" if off_first else "on"
                series["seconds"].append(paired)
    for modes in output["cases"].values():
        for s in modes.values():
            rows = s["seconds"]
            savings = [100 * (1 - r["on"] / r["off"]) for r in rows]
            s["median_seconds"] = {k: median(r[k] for r in rows) for k in rows[0] if k != "first"}
            s["median_paired_time_saved_pct"] = median(savings)
            quartiles = quantiles(savings, n=4, method="inclusive")
            s["paired_time_saved_iqr_pct"] = [quartiles[0], quartiles[2]]
    output["start_method"] = multiprocessing.get_start_method()
    output["local_exact"] = local_exact(repeats)
    output["cohort_setup_pairs"] = cohort_setup_pairs()
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=16)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.repeats < 2 or args.repeats % 2:
        parser.error("use a positive even number of pairs of at least two")
    args.output.write_text(json.dumps(benchmark(args.repeats), indent=2) + "\n")
