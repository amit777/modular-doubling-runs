# Can the scouts estimate a missing run-length bucket?

Amit Gupta, with assistance from Codex · December 5, 2026

## Frozen design

Count maximal increasing runs by exact number of terms. A run belongs to the window containing its start even if it extends beyond that window. Use exact length 10 as the missing bucket and lengths 7, 8 and 9 as its donors. Evaluate 32 balanced semiprimes per size at 12, 16, 20 and 24 bits, 16 new schedules per modulus, with seeds separate from the window-transfer experiment.

Each schedule has four disjoint candidate regions. In the 4,096 positions immediately preceding each candidate’s 1,024-position test window, choose 16 distinct aligned pilot blocks of 32 positions in randomized order. Compare the first one, four and sixteen pilot blocks per region, corresponding to four, sixteen and sixty-four scouts. The samples are nested. All arms share the unvisited test windows. The primary missing-bucket comparison uses the same schedules at every scout count, restricted to schedules with zero length-ten starts in the full 2,048-position pilot.

Predict the total number in the 4,096 test positions by extrapolating the donor counts using the exact widths of the odd-residue buckets. Compare with predicting zero and with using the fraction of all nonzero residues in the length-ten bucket without a pilot. Report totals, root mean squared error, and the number of distinct moduli represented. For location, rank the four windows by the estimate from their respective pilot blocks. Break ties by their randomized assignment to region labels. Compare with the exact average of blind choice among those same four windows and the best count visible to an oracle after testing. Save the raw pilot and test histograms and a worked example. The work of a scout is one 32-position block. Repartitioning identical blocks among a different number of processes preserves their aggregate histogram.

Separately, rerun the inverse-multiplier predictor with nested sets of 32, 64, 128 and 256 scouts on the fresh 20-, 24- and 28-bit inputs. Count which budgets produce a choice and how many qualifying starts each policy recovers. Each scout in this second design supplies one modular power at a widely separated exponent.
