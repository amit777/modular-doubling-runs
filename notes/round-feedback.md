# Updating the scouts after each round

Amit Gupta, with assistance from Codex · December 5, 2026

## Comparison fixed before measurement

Use one coordinator and 14 persistent local scout processes. Compare three policies on the same pilot, exploratory exponents and fallback windows. In the frozen policy, all search locations can be determined from the pilot alone. The exploration-only policy adds the independent scout samples from each completed round. The full-feedback policy also adds the first residue and every qualifying start from every assigned search window. The coordinator waits for every report from round *j* before assigning disjoint ranges for round *j* + 1.

Each scout supplies four independent exploratory exponents and searches one 512-position window per round. Start with a common pilot, then dispatch four search rounds. The minimum run length is half the modulus bit length rounded up. Keep one reference window per scout from the pilot. Score up to four unused distant windows reachable by the inverse-multiplier rule. Send the scout to the highest scoring option if it contains any qualifying starts. Otherwise use its prespecified fresh fallback. Each policy sees only observations it has earned at the time of the update.

Use the 32 previously studied balanced semiprimes at each of 20 and 24 bits from the fresh cohort, four new schedules per modulus. Count starts found in the four dispatched rounds, distinct starting residues, verified factors from repeated qualifying residues, and the coordinator's ratio tests. The first dispatched round must agree across policies. Ground-truth checks compare predicted offsets with the scout's actual observations. The primary comparison is full feedback against the frozen pilot at equal scout work.

## What each scout receives

The original factorer has one pilot-to-search broadcast. The separate scout-pair and histogram studies pool observations for a single choice. This experiment keeps a dedicated process and two-way channel for each scout across all rounds. The coordinator sends each process its own next absolute starting exponent and four exploratory exponents. Each worker searches 512 consecutive positions, returns its first residue, every qualifying start and its four exploratory residues, then waits. Reports include both the worker identity and round number. The coordinator issues the next assignments only after all workers have replied. Updates are triggered by round completion. [Original cluster program](../experiments/cluster_factor.py) · [Repeated-update program](../experiments/round_feedback.py)

Every worker supplies its complete reference window in the pilot so the coordinator can index it. After that the full-feedback policy inserts the reported points from all workers into a shared table. When a new point arrives, the coordinator tests previously unexamined pairs involving it. An eligible pair yields a displacement *h* such that 2ʰ mod *N* is a small signed odd integer. This lets the coordinator predict all qualifying offsets in a window *h* positions behind a scout’s reference window. The first four eligible nonoverlapping alternatives are considered in order of increasing absolute multiplier. The busiest positive prediction determines the next assignment, with a fresh fallback when all considered alternatives are empty. No two assigned windows overlap in absolute exponent, even across scouts or rounds. Actual visits may reach the same residue again after one or more periods. [Inverse-window identity](transfer-windows.md)

The setup gives each policy the same pilot and exactly the same exploratory exponents and fallback options in every round. A scout’s own search window can diverge after the first round. The frozen policy still collects the subsequent reports for evaluation. Its pilot relationships determine its assignments for the entire campaign. The exploration-only policy learns from all scouts’ new exploratory residues. Full feedback also uses the results of dispatched searches, including the first residue in a window that returned no qualifying starts. A small-window run may be deliberately rediscovered at a different exponent; counting distinct residues helps identify this effect.

## Measured results

These are sums over 128 paired campaigns at each bit length. Each policy issued 7,168 search-window assignments per size after the common pilot. The thresholds were 10 terms for 20-bit inputs and 12 terms for 24-bit inputs. Every candidate-directed dispatch returned exactly the predicted list of offsets.

| Modulus bits | Policy | Run starts found | Distinct start residues¹ | Windows sent to a predicted hit | Coordinator ratio tests | Additional campaigns yielding a factor² |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 20 | Frozen pilot | 4,408 | 3,334 | 922 | 231,251 | 66 |
| 20 | Exploration only | 7,391 | 4,792 | 4,541 | 3,252,563 | 75 |
| 20 | Full feedback | 7,770 | 4,859 | 4,764 | 3,769,712 | 74 |
| 24 | Frozen pilot | 967 | 928 | 43 | 218,844 | 20 |
| 24 | Exploration only | 1,673 | 1,565 | 803 | 3,240,156 | 34 |
| 24 | Full feedback | 1,707 | 1,588 | 838 | 3,429,435 | 34 |

¹ Count distinct residues in the four dispatched rounds within each campaign, then sum across campaigns.

² The diagnostic checks repeated qualifying residues, including the known residue 1, verifies their nonzero exponent difference by modular exponentiation, and tries the base-two half-period factor extraction. In addition, the common pilot already yielded a factor on 37 campaigns at 20 bits and 2 at 24 bits. Factor outcomes do not influence scheduling. These small balanced semiprimes are easy to factor by standard methods.

All 14 first-round assignments agreed across policies for every campaign. Relative to the frozen policy, full feedback changed 4,029 of 5,376 later assignments on the 20-bit cohort and 795 of 5,376 on the 24-bit cohort. It found more run starts in all 128 paired campaigns at 20 bits and in 118 of 128 at 24 bits, tying on the other 10. Most of the gain came from updating with the independent exploratory reports. Adding the search-window reports raised counts another 5.1% at 20 bits and 2.0% at 24 bits. It gave no additional aggregate factor successes over exploration only in these cohorts.

The comparisons equalize the number of scouts, exploratory positions and dispatched positions. Full feedback used about sixteen times as many coordinator ratio tests as the frozen policy. Timing, network traffic and the cost of waiting for a slow scout were not benchmarked. This experiment supports a gain in run starts per assigned window on these inputs. Overall factoring efficiency remains unestablished.

## Reproduction

Run from the repository root with Python 3.9 or later. The recorded run used 14 persistent scout processes plus the coordinator on one host. The output includes per-round totals, per-modulus paired differences and assignment-level traces for the first campaign on each cohort where the full and frozen policies diverged. [Raw results](../results/round-feedback.json)

```sh
python3 experiments/round_feedback.py --workers 14 --trials 4 --output results/round-feedback.json
```
