# Can the scouts estimate a missing run-length bucket?

Amit Gupta, with assistance from Codex · December 5, 2026

## Frozen design

Count maximal increasing runs by exact number of terms. A run belongs to the window containing its start even if it extends beyond that window. Use exact length 10 as the missing bucket and lengths 7, 8 and 9 as its donors. Evaluate 32 balanced semiprimes per size at 12, 16, 20 and 24 bits, 16 new schedules per modulus, with seeds separate from the window-transfer experiment.

Each schedule has four disjoint candidate regions. In the 4,096 positions immediately preceding each candidate’s 1,024-position test window, choose 16 distinct aligned pilot blocks of 32 positions in randomized order. Compare the first one, four and sixteen pilot blocks per region, corresponding to four, sixteen and sixty-four scouts. The samples are nested. All arms share the unvisited test windows. The primary missing-bucket comparison uses the same schedules at every scout count, restricted to schedules with zero length-ten starts in the full 2,048-position pilot.

Predict the total number in the 4,096 test positions by extrapolating the donor counts using the exact widths of the odd-residue buckets. Compare with predicting zero and with using the fraction of all nonzero residues in the length-ten bucket without a pilot. Report totals, root mean squared error, and the number of distinct moduli represented. For location, rank the four windows by the estimate from their respective pilot blocks. Break ties by their randomized assignment to region labels. Compare with the exact average of blind choice among those same four windows and the best count visible to an oracle after testing. Save the raw pilot and test histograms and a worked example. The work of a scout is one 32-position block. Repartitioning identical blocks among a different number of processes preserves their aggregate histogram.

Separately, rerun the inverse-multiplier predictor with nested sets of 32, 64, 128 and 256 scouts on the fresh 20-, 24- and 28-bit inputs. Count which budgets produce a choice and how many qualifying starts each policy recovers. Each scout in this second design supplies one modular power at a widely separated exponent.

## Estimating a bucket the scouts have never seen

Let *Aⱼ* be the number of odd positive integers *s* satisfying 2<sup><i>j</i> − 1</sup>*s* < *N*. There are *Dⱼ* = *Aⱼ* − *Aⱼ₊₁* admissible residues that would start a run of exactly *j* terms. This count is computable from *N*. Only some residues belong to the doubling orbit starting at 1. The statistical assumption is that bucket 10 has roughly the same observation rate per admissible residue as the three neighboring buckets.

If the scouts observe *C₇*, *C₈* and *C₉* runs over *P* positions, their estimated number of ten-term starts in *H* future positions is

**(*H* / *P*) · (*C₇* + *C₈* + *C₉*) · *D₁₀* / (*D₇* + *D₈* + *D₉*).**

This estimates a count for a specified exposure *H*. Estimating a count over an entire unknown period also requires the period length or independent information about orbit membership. The geometry-only comparator uses *H D₁₀* / (*N* − 1). It treats the phase as a uniform nonzero residue, an approximation whose bias can depend on the modulus.

![Frequency of all exact lengths in scout and test observations, and tail counts in a complete orbit with an empty ten-term bucket](../diagrams/scout-histograms.png)

The left panel pools all schedules and divides by positions inspected. Short buckets decline roughly by half per extra term in this pooled sample. The concentrations at lengths 12, 16, 20 and 24 include runs starting at 1, whose length is exactly the bit length of each modulus. Pooling masks differences between individual orbits.

## How well did it predict unseen counts?

Among 2,048 schedules on 128 moduli, **1,025 schedules on 126 moduli** never saw a ten-term run in any of their 64 pilot blocks. Their four test windows contained a combined **1,126** ten-term starts. The comparison below uses this same subset at every budget. RMSE is root mean squared error per schedule, in starts across 4,096 test positions.

| Scouts | Positions sampled | Predicted starts, summed | Observed | Pilot RMSE | Starts in guided window, summed | Blind expected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 128 | 1,923.6 | 1,126 | 2.645 | 288 | 281.5 |
| 16 | 512 | 1,864.3 | 1,126 | 1.956 | 271 | 281.5 |
| 64 | 2,048 | 1,864.8 | 1,126 | 1.774 | 304 | 281.5 |

More scouts reduced the error of the donor estimate. A bias persisted because some moduli have an empty bucket throughout their orbit. Predicting zero gave RMSE 1.859. The geometric estimate gave 1.745. A whole-cycle audit of the small inputs found that 22 of 32 twelve-bit moduli and 7 of 32 sixteen-bit moduli have no ten-term run anywhere in the base-two cycle. Selection on seeing zero in a large pilot enriches the sample for these moduli. [All-budget results, including unrestricted schedules](../results/scout-histogram-summary.json)

The first qualifying sixteen-bit example was *N* = 33,499. The full pilot found 8, 13 and 0 runs in buckets 7, 8 and 9, respectively, and 0 in bucket 10. The estimated count in the 4,096 test positions was 3.12. The observed count was zero. Enumeration of the 552-position cycle found two seven-term starts, four eight-term starts, zero starts in buckets 9 through 15, and one sixteen-term start. This is one reason the longest observed run cannot safely be used to fill all the intervening histogram buckets.

## Can the count estimate direct the next worker?

A single pooled histogram gives the same rate for every proposed window of equal length. To test a location rule, we gave each of four candidate windows its own nearby scout histogram. At 64 scouts the selected windows produced 304 exact ten-term starts against 281.5 for blind selection. An oracle choosing after seeing all four outcomes could have obtained 647. At 16 scouts the estimated-best windows instead yielded 271. An exploratory stratified bootstrap resampling whole moduli gave a 95% percentile interval from −0.003 to +0.047 extra starts per chosen window at 64 scouts. The observed mean gain was 0.022. These data leave a small location effect unresolved. The interval pertains to this sampled family and rule.

## Correcting the count after an empty pilot

After seeing the overprediction, we estimated one correction factor per bit length from the original missing-bucket schedules. It equals observed divided by predicted total. We applied these fixed factors to **96 different moduli**, with 16 schedules each, and scored the same missing-bucket condition. This is an exploratory follow-up. A single correction common to all four windows on a modulus preserves their ranking.

| Bits | Fresh missing schedules | Raw total | Adjusted total | Observed | RMSE, raw → adjusted |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 318 | 565.2 | 328.0 | 218 | 1.812 → 1.259 |
| 20 | 174 | 347.6 | 295.3 | 316 | 1.422 → 1.406 |
| 24 | 191 | 382.4 | 377.6 | 366 | 1.464 → 1.460 |

At 16 bits the correction materially reduced error while still overestimating the total. At 24 bits the raw prediction was already close. These factors describe our balanced-semiprime cohorts and this pilot design.

## Cluster size and reproduction

With the work per scout fixed, increasing the number of scouts from 4 to 64 covers sixteen times as many pilot positions. If the positions are fixed instead, adding processors can distribute the workload without changing the histogram. The code checks identical counts when all 64 blocks are reassigned to four logical workers. We did not measure wall-clock scaling. Disjoint absolute exponent windows can still revisit the same cycle phase. Nearby observations within a window are dependent.

The [scout-pair experiment](transfer-windows.md) measures an additional benefit: pooling residues allows cross-scout comparisons. The number of such comparisons grows quadratically with the scout count, and the arithmetic relations they uncover can determine the exact locations of runs in selected distant windows.

```sh
python3 experiments/scout_histograms.py --workers 14
uv run --with matplotlib==3.11.2 python experiments/plot_scout_histograms.py
```

The search and analyses use the Python standard library. The second command regenerates the plotted figure. The compressed JSON files contain every per-region pilot histogram at each budget, each test histogram and its starting exponent. Index *j* in a histogram is the exact number of terms, and index zero is unused. [Original observations](../results/scout-histograms.json.gz) · [Fresh calibration observations](../results/scout-histograms-calibration.json.gz) · [Numerical summary](../results/scout-histogram-summary.json)
