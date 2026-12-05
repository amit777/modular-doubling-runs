# Which territories can the scouts safely skip?

Amit Gupta, with assistance from Codex · December 5, 2026

## Test specified before measuring

Partition [1, N) into 100 contiguous territories. Test two groups with 16 balanced semiprimes each at 20 and 24 bits. Use the first 16 numbers after a seeded shuffle of each sorted, published bit-size list, with disjoint lists from the iterative-tail and replication cohorts. Use the same three targets on every input: at least half the bit length, within three terms of the maximum, and within three terms of the maximum after excluding remainder 1.

For the primary comparison, score each territory before visiting it. Divide territories into tiles. A shared reverse lookup table describes all possible starts inside a tile. Compare an exact lookup with a compact three-hash membership filter using twelve requested bits per candidate-offset pair, rounded up to a power of two. A negative lookup excludes a whole tile. Exclude a territory only when every tile tests negative. Select a surviving territory by its number of positive tiles, comparing with uniform choice among the same survivors and among all territories. Give ties their mean outcome. Ground truth comes from an independent packed scan of the full exponent range.

Separately sample one quarter of a territory's tiles uniformly without replacement, rounding up. Measure how many truly occupied territories would be discarded if an empty pilot were treated as conclusive. Report territories with exactly one occupied tile separately. Count setup pairs, tile queries, filter-positive tiles, certified-empty territories, discarded true starts and remaining verification work. Keep the exact Jacobi pruning identical for all ranking policies. Run the deployed coordinator locally and compare its complete hit list with direct enumeration. Report underlying costs and elapsed time for that example.

## How to prove a territory empty

Let *xₖ* = 2ᵏ mod *N*. A maximal run of at least *t* terms starts at an odd remainder *s* satisfying 2<sup>*t* − 1</sup>*s* < *N*. Suppose a scout's territory is divided into small consecutive intervals, called tiles. For a tile with even anchor *b* and width *w*, a start at *b* + *j* would require **xᵦ ≡ s · 2<sup>−j</sup> (mod N)**. The coordinator builds one shared table of these possible anchor values for offsets 0 ≤ *j* < *w*. The same table works across all territories. A single lookup can certify a whole tile empty, and a territory is empty if all its tiles are empty. This extends the project's [backward index](run-location.md) with parity pruning, compact rejection and territory-level dispatch.

The [Jacobi rule](character-routing.md) reduces the table before any scout leaves home. A candidate with symbol zero is unreachable. When the symbol of 2 is +1, a candidate with negative symbol is unreachable as well. When the symbol of 2 is −1, each candidate has a required exponent parity. Since each anchor is even, only offsets of the required parity enter the table for that candidate. First and last tiles are clipped to the half-open territory bounds. A marker at the boundary belongs to exactly one territory.

Two implementations are available. The **exact** lookup retains the offsets for each key, reports the matching exponents immediately and certifies every genuinely empty territory. The **compact** lookup sets three bits per key in a shared [Bloom filter](https://sigmod.org/publications/dblp/db/journals/cacm/Bloom70.html). A missing bit proves emptiness. A positive tile can reflect a real start, a hash collision, or a match outside a clipped tile edge. Scouts check every positive tile. If only one parity is possible, they advance by two exponents at a time. When both are possible and their candidate counts differ, the coordinator dispatches the more likely parity first and schedules the other pass for completeness.

The coordinator processes reports in chunks of up to 32 tiles. After a report arrives, a free worker can move to the territory with the most currently flagged tiles awaiting verification. It can do this while other territories are still being screened. Empty tiles receive no verification work. The territory benchmark below scores the fully screened ranking; the live search makes decisions with the reports available at each checkpoint. The earlier scout entry points also use the exact single-parity rule when applicable. Their half-length benchmark reproduced the existing output byte for byte.

## How much can be excluded?

Each group contains 32 moduli and 3,200 territories. A start within three terms of the maximum means length ≥ *n* − 3, where *n* is the bit length. The last two columns show what happens if a coordinator **wrongly** treats a quarter-sample of tiles with zero true hits as a certificate. We gave this shortcut perfect information about every sampled tile.

| Target | Group | Truly empty (exact lookup) | Certified empty, compact | Occupied territories the shortcut discards | True starts the shortcut loses |
| --- | --- | ---: | ---: | ---: | ---: |
| Half length or longer | First | 2 | 1 | 244 | 1,408 |
| Half length or longer | Replication | 0 | 0 | 223 | 1,360 |
| Within three of maximum | First | 2,246 | 1,891 | 585 | 777 |
| Within three of maximum | Replication | 2,418 | 1,905 | 559 | 626 |
| Same target, excluding remainder 1 | First | 3,013 | 2,473 | 148 | 148 |
| Same target, excluding remainder 1 | Replication | 3,000 | 2,453 | 130 | 142 |

For the near-maximum threshold the compact method cleared **3,796 of 6,400 territories**, with all 2,937 starts preserved. The cost included 216,882 reverse entries and 312,300 tile lookups across the 64 inputs. Its positive tiles covered 1.39% of the exponent positions. At the common half-length threshold, 6,398 of 6,400 territories genuinely contained a hit, so whole-territory exclusion had almost no room to help. Tile-level rejection still narrowed the span for detailed checking to 2.44%. These percentages exclude setup and screening work.

![Live territory map and fraction of territories that can be excluded by threshold](../diagrams/territory-exclusion.png)

If exactly *h* of a territory's *M* tiles contain hits, sampling *q* distinct tiles uniformly misses every occupied tile with probability C(*M* − *h*, *q*)/C(*M*, *q*). This is a probability **conditional on the number occupied**. It does not give the probability that a particular territory is empty after a negative sample without a model for *h*. With exactly one occupied tile, miss probability is 1 − *q/M*. At the near-maximum threshold, the quarter sample missed 1,001 of 1,367 such territories.

## Which survivor should be visited first?

After screening, rank the surviving territories by their number of flagged tiles. The table gives mean true starts in one selected territory, averaging over tied choices and giving each modulus equal weight. If all territories are empty all three methods score zero. No validation scan enters the ranking.

| Target, both groups pooled | Uniform among all 100 | Uniform among compact survivors | Most flagged tiles |
| --- | ---: | ---: | ---: |
| Half length or longer | 19.243 | 19.244 | 26.264 |
| Within three of maximum | 0.459 | 0.813 | 1.052 |
| Same target, excluding 1 | 0.064 | 0.253 | 0.357 |

For near-maximum runs, ranking against the same survivors gave 1.25 versus 1.00 in the first group and 0.85 versus 0.63 in the second. This is evidence gathered by screening the proposed territory itself. A large count in a previously visited neighboring territory is a different signal. The totals measure marker discovery; the experiment did not measure time to a factor.

## Live run and reproduction

The example modulus 13,567,259 was selected to demonstrate forced parity. All six admissible remainders for a 21-term start require even exponents. Six local processes searched all 13,567,258 positive exponents below the modulus across 100 territories. The compact filter stored 4,506 reverse entries in 8,192 bytes, checked 9,100 tiles and sent 93 tiles for detailed checking. It certified 33 territories empty. The exact lookup stored 4,506 distinct keys and certified 66 empty. Both versions returned the same 34 start addresses as a direct packed scan. On this run 80 compact verification batches finished before the last screen report. A full compact search took 123 ms, the exact search 118 ms, and a single-process packed scan had a median of 92 ms over seven runs. The parallel figures include setup and process overhead. The compact filter byte count is its payload, excluding Python and worker-process overhead.

```sh
python3 experiments/territory_scouts.py exclude --modulus 13567259 --threshold 21 --workers 6 --output results/territory-exclusion-live.json
python3 experiments/territory_scouts.py exclude --modulus 13567259 --threshold 21 --workers 6 --screen exact --output results/territory-exclusion-exact.json
python3 experiments/territory_exclusion.py --workers 8 --output results/territory-exclusion.json
python3 experiments/test_territory_exclusion.py
uv run --with matplotlib==3.11.2 python experiments/plot_territory_exclusion.py
```

Use `--start` and `--length` to search a bounded range and `--exclude-one` to omit the unique maximum-length starting remainder. Default search range is [1, *N*). Table setup grows with the number of candidate remainders times the tile width; a large modulus can still require substantial work. [All benchmark outcomes](../results/territory-exclusion.json) · [Compact live output](../results/territory-exclusion-live.json) · [Exact live output](../results/territory-exclusion-exact.json)

## How much did parity itself save?

On 13,567,259, the default compact search took **about 96 ms either way**. Using parity halved its reverse-lookup entries from 9,012 to 4,506, halved its filter from 16 KiB to 8 KiB, and reduced median setup time from 7.67 to 4.24 ms. Both searches still queried all 9,100 tiles. With its smaller filter, the parity version flagged 93 tiles for verification compared with 69 in the control. Both found the same 34 starts.

For each comparison, six processes on an Apple M4 Pro searched [1, *N*) across the same 100 territories for runs of at least 21 terms, including the start at 1. The control retained the same candidate remainders, tile widths and boundaries. It indexed every offset and used packed verification on both parities. Enabling parity used the existing parity-aware index and verification policy. Each configuration had one warm-up pair and 16 timed pairs in alternating order. Times include setup, worker startup, coordination and collection. Every hit address and remainder was checked against a full packed scan. The additional inputs are the smallest 24-bit moduli in the first territory cohort with equal and unequal nonzero candidate counts on the two exponent parities.

| Modulus | Candidate starts by parity (even / odd) | Lookup | Median off | Median on | Median paired time saved (middle 50% of pairs) |
| ---: | ---: | --- | ---: | ---: | ---: |
| 13,567,259 | 6 / 0 | Compact | 95.5 ms | 95.9 ms | 0.9% (−4.1% to +6.2%) |
| 13,567,259 | 6 / 0 | Exact | 198.7 ms | 86.2 ms | 56.4% (+55.6% to +58.7%) |
| 8,602,453 | 2 / 2 | Compact | 82.9 ms | 78.7 ms | 3.0% (+2.5% to +5.2%) |
| 8,602,453 | 2 / 2 | Exact | 78.7 ms | 76.3 ms | 3.1% (+0.7% to +4.7%) |
| 9,654,971 | 4 / 1 | Compact | 92.8 ms | 91.9 ms | 1.6% (−2.4% to +6.3%) |
| 9,654,971 | 4 / 1 | Exact | 198.2 ms | 84.3 ms | 55.7% (+53.5% to +57.4%) |

The last column computes the percentage within each pair before taking the median, so it can differ from the ratio of the two median times. Python 3.13.12 used the macOS `spawn` start method. A separate timing built and queried each exact table in one process. Removing pool dispatch and startup left median paired savings of 9.1%, 5.9% and 8.3%, respectively. On the first input, the serialized exact table shrank from 97,742 to 48,981 bytes. The end-to-end experiment does not isolate the cost of worker initialization from other multiprocessing overhead. The 56% result applies to that six-worker configuration.

Across all 64 moduli in the earlier territory experiment, 34 admitted exponent-parity pruning. Summed over the near-maximum target including 1, the number of candidate-offset pairs fell from 308,524 to 216,882, a **29.7% reduction**. Those counts are deterministic. Timing covered the three inputs above. The separate rare-run routing experiment measured hits per million probes, and the present timing measured completion of a whole interval. Neither measured time to factor a modulus. [Earlier routing experiment](character-routing.md)

```sh
python3 experiments/parity_timing.py --output results/parity-timing.json
```

[Paired timings and per-run counts](../results/parity-timing.json) · [Benchmark code](../experiments/parity_timing.py)
