"""Regression checks for parity paths, clipped tiles and full-interval dispatch."""

import unittest

from locate_runs import direct_scan
from run_parity import scan
from territory_exclusion import Screen, regions, search, tile_count


class TerritoryExclusionTests(unittest.TestCase):
    def test_each_phase_and_each_tile_edge(self):
        for n in range(3, 80, 2):
            for threshold in range(1, n.bit_length() + 2):
                for include_one in (True, False):
                    start, length = n % 7, 2 * n + 3
                    expected = [
                        (k, pow(2, k, n))
                        for k in direct_scan(n, start, length, threshold)
                        if include_one or pow(2, k, n) != 1
                    ]
                    self.assertEqual(scan(n, threshold, [(start, length)], include_one), expected)
                    for p in (0, 1):
                        self.assertEqual(
                            scan(n, threshold, [(start, length)], include_one, p),
                            [entry for entry in expected if entry[0] % 2 == p],
                        )
                    screen = Screen(n, threshold, include_one, length, 5, "compare")
                    recovered = []
                    for region in regions(start, length, 5):
                        for _, maybe, matches in screen.tiles(
                            region, 0, tile_count(region, screen.width)
                        ):
                            self.assertTrue(maybe or not matches)
                            recovered.extend(matches)
                    self.assertEqual(sorted(recovered), [k for k, _ in expected])

    def test_complete_coordinator_with_both_parity_passes(self):
        # 77 at threshold 2 has admissible residues of both signs in unequal counts.
        n, start, length, threshold = 77, 7, 631, 2
        expected = [(k, pow(2, k, n)) for k in direct_scan(n, start, length, threshold)]
        for mode in ("compact", "exact"):
            result = search(n, start, length, threshold, 9, 2, True, mode)
            self.assertIsNotNone(result["preferred_verification_parity"])
            self.assertEqual(result["hits"], expected)
            baseline = search(n, start, length, threshold, 9, 2, True, mode, use_parity=False)
            self.assertIsNone(baseline["preferred_verification_parity"])
            self.assertEqual(baseline["width"], result["width"])
            self.assertEqual(baseline["setup_pairs"], 2 * result["setup_pairs"])
            self.assertEqual(baseline["hits"], expected)
            if mode == "exact":
                self.assertEqual(result["verified_tiles"], 0)


if __name__ == "__main__":
    unittest.main()
