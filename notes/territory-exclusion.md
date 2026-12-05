# Which territories can the scouts safely skip?

Amit Gupta, with assistance from Codex · December 5, 2026

## Test specified before measuring

Partition [1, N) into 100 contiguous territories. Test two groups with 16 balanced semiprimes each at 20 and 24 bits. Use the first 16 numbers after a seeded shuffle of each sorted, published bit-size list, with disjoint lists from the iterative-tail and replication cohorts. Use the same three targets on every input: at least half the bit length, within three terms of the maximum, and within three terms of the maximum after excluding remainder 1.

For the primary comparison, score each territory before visiting it. Divide territories into tiles. A shared reverse lookup table describes all possible starts inside a tile. Compare an exact lookup with a compact three-hash membership filter using twelve requested bits per candidate-offset pair, rounded up to a power of two. A negative lookup excludes a whole tile. Exclude a territory only when every tile tests negative. Select a surviving territory by its number of positive tiles, comparing with uniform choice among the same survivors and among all territories. Give ties their mean outcome. Ground truth comes from an independent packed scan of the full exponent range.

Separately sample one quarter of a territory's tiles uniformly without replacement, rounding up. Measure how many truly occupied territories would be discarded if an empty pilot were treated as conclusive. Report territories with exactly one occupied tile separately. Count setup pairs, tile queries, filter-positive tiles, certified-empty territories, discarded true starts and remaining verification work. Keep the exact Jacobi pruning identical for all ranking policies. Run the deployed coordinator locally and compare its complete hit list with direct enumeration. Report underlying costs and elapsed time for that example.
