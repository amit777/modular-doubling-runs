# Can a coordinator learn the hidden tail as scout reports arrive?

Amit Gupta, with assistance from Codex · December 5, 2026

## Design fixed before running the experiment

Use 32 training moduli and 32 new held-out moduli at each of 16, 20 and 24 bits, all products of two distinct odd primes within a factor of two. Exclude both previously used histogram cohorts when choosing the new moduli. Use eight seeded searches per held-out number. Define the hidden tail as all maximal run lengths at least half the bit length, rounded up. Run length means number of terms.

1. **Predict a hidden shape from shorter bars.** At 128, 512, 2,048, 8,192 and 32,768 random exponent probes, expose only start counts for lengths 2 through the last visible length, plus total probes. Use an equal-weight library of full training histograms, updating the model weights with each new batch. Compare with a fixed family average, a model frozen after 128 probes, and the same updates with training bodies and tails deliberately mispaired. Apply the same target-modulus feasibility mask to all four forecasts. Score the full distribution of lengths conditional on a tail start, the total tail-start rate and the height of the final bar against the held-out complete orbits. The primary comparison is the paired conditional-shape error at the final checkpoint. Use whole-modulus resampling for uncertainty.
2. **Preserve short reports from individual search blocks.** A report contains the span of complete runs and counts for lengths below the threshold. Subtract their total length from the span. Test how many hidden starts and which lengths can be reconstructed exactly from this difference. Use consecutive reports about 128 positions long and track how the distribution of decoded lengths predicts the full-cycle shape. Also compare progressively updated local forecasts for choosing among four unvisited 1,024-position windows with equal-probability choice. Use independent schedules for the block test, with no test-window outcomes fed to the forecasts. Check whether choosing a window with a favorable local histogram increases its actual run yield.
3. **Measure a tail using the same random probes.** Determine the length of the run containing each probe from its remainder. A length-*j* run covers *j* positions. Divide the number of covering observations by *j* and by the exposure to estimate its start frequency. Compare the resulting shape and detection of the maximum with recording only starts at those same probes. This measurement uses information withheld from the first experiment.

All methods use classical arithmetic. The tests concern predicting or measuring a histogram and selecting a window. They do not benchmark the time to factor.

## Exploratory additions after the first scores

The library improved conditional-shape error at 16 and 20 bits, with little change at 24. Test a second curve model on the same 96 numbers. Compare the latest two visible bars to the preceding two to estimate the change in slope relative to the training-family curve. Smooth counts using 2,048 equivalent prior positions and cap the slope adjustment at a factor of √2 per length. Separately, use the two longest visible bars as a rehearsal. Score their frequencies in the next batch under predictions issued at the preceding checkpoint, updating the mixture weights of the family and slope models. Apply those weights when predicting the still-hidden tail. These analyses reuse a test set whose first results have already been seen.

The first block decoder cannot distinguish one run of length 2*t* from two of length *t*. Test whether one additional integer in each scout message, the total number of complete runs, resolves the ambiguity. If the message implies exactly one hidden run, recover its length from the residual span. If all hidden runs must have the minimum length or all must have the maximum length, recover those as well. Score individual reconstructed starts against the scout's withheld labels.

## What the shorter bars predicted

Each of 768 searches began with 32 reference histograms from independent training numbers of the same bit length. After each batch, the coordinator gave more weight to references whose **shorter** bars explained the observations. Their weighted longer bars became its forecast. The coordinator never received a target count at or above the cutoff. An exponent landing outside the visible categories was recorded simply as “other,” combining even remainders, length-one starts and the hidden tail. Scoring used the exact complete orbit of each target. Every search ran to its budget, including searches that happened to revisit a phase.

The primary error measures the fraction of predicted tail probability that would have to move between length buckets to match the true tail. For example, a 12% error means moving 12% of the long-run probability among buckets would correct the forecast. This is total variation distance between the two distributions **conditional on a long run starting**. Whether the forecast also gets the overall frequency of long runs right is a separate question.

| Bits | Fixed family shape | Learned at 128 probes | At 2,048 | At 32,768 | Mispaired references at 32,768 | Gain over fixed family, percentage points (95% interval) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 20.31% | 20.66% | 18.20% | 17.72% | 23.52% | +2.60 (+0.17 to +4.87) |
| 20 | 15.05% | 15.08% | 13.18% | 12.36% | 17.17% | +2.69 (+1.44 to +3.77) |
| 24 | 13.75% | 13.76% | 13.80% | 13.79% | 13.95% | −0.04 (−0.48 to +0.54) |

The comparison with mispaired references keeps the shorter bars, their weights and the collection of available tails. Only the assignment of tails to reference bodies changes. Correct pairing improved on both this control and the fixed family forecast at 16 and 20 bits. We found no measurable advantage at 24 bits. More samples need not improve each checkpoint. At 16 bits the best measured shape error was 17.55% at 8,192 probes.

Absolute rate errors also matter. At 32,768 probes, the mean absolute relative errors for the *total* tail-start probability were 13.8%, 11.3% and 11.2% under the fixed family forecast, versus 17.3%, 10.5% and 9.0% after updating. At 24 bits the relative error on the *single final bar* averaged 783% after updating. Learning something about the distribution of long runs still left the reciprocal-period estimate imprecise.

![Two similar lower histograms diverge in their tails, and online forecasts improve on two of three bit-size cohorts](../diagrams/iterative-tail.png)

The left panel shows a deliberately selected pair of balanced 20-bit numbers. For 951,877 and 642,989 every start frequency from length 1 through 9 agrees within 0.331% relative to the larger frequency. Lengths 15 through 19 occur respectively 9, 5, 2, 2 and 1 times per period in the first orbit, and zero times in the second. Their periods are 474,950 and 45,810. Both reach length 20 exactly once per period. Empty buckets have no point in the figure. An exact example among general odd composites is 10,115 and 11,271. Both periods are 408, and both orbits have exactly 99, 50, 25, 13 and 8 starts of lengths 1 through 5, but length 7 occurs twice in the first orbit and is absent from the second. Knowing several lower probabilities, even perfectly, can leave upper probabilities undetermined.

### How to reproduce the forecast

Let *t* equal half the bit length, rounded up. At exposure *S*, each reference receives a weight proportional to the product of its category probabilities raised to their cumulative observed counts. A new batch multiplies the old weight by its likelihood. The program computes the identical result using cumulative log likelihoods. For positive probabilities in the visible categories we mix 90% of the individual reference profile, 9% of the family mean and 1% of the frequency among all nonzero target residues. Each reference tail is masked to remove lengths with no admissible odd starting remainder and cases where the Jacobi test excludes the adjacent bucket. The unchanged family average uses exactly the same masks. [Bucket definitions and the adjacent-bucket test](top-bucket.md)

We used uniform independent exponents in 1 through *N*². The number of representatives of two phases in this finite range differs by at most one. The eight mispairings are eight fixed nonidentity rotations of a seeded random ordering of the reference library. We average their errors. The intervals use 3,000 paired bootstrap samples of complete held-out moduli within a bit size. They hold the training library fixed and describe these small balanced-semiprime cohorts.

For the exploratory slope estimate, the coordinator compared the two longest visible bars with the preceding two and tilted the reference curve accordingly. A second version changed how much it trusted the tilt according to its advance forecasts for the next batch's two longest *visible* bars. Their final shape errors were respectively 20.00% and 20.03% at 16 bits, 18.18% and 15.55% at 20 bits, and 16.28% and 14.39% at 24 bits. The correctly paired library achieved lower error at all three sizes. A change in slope among a few visible bars was a poor guide to the gaps farther out.

## Information a scout can recover without fitting a curve

Let *pⱼ* be the frequency per exponent of starts of exact length *j*. The runs partition the cycle, so **Σ *j pⱼ* = 1**. If the shorter probabilities are known, the fraction of all exponents covered by hidden runs is *H* = 1 − Σ<sub>*j* &lt; *t*</sub> *j pⱼ*. The unknown total **start** rate lies in [*H/n*, *H/t*], where *n* is the bit length. Each hidden run occupies between *t* and *n* positions. With *t* near *n*/2 this interval spans at most a factor of two. The individual bar heights are still free to vary. When lower rates are estimated from sparse probes, subtracting from one can leave substantial relative uncertainty in *H*.

**A block of complete runs makes the subtraction exact.** The scout reports its actual span and its short-run counts. If the block spans 130 positions and the short runs account for 113, there are 17 positions to explain. With a 12-term threshold that must be one hidden 17-term run. A residual of 24 could mean two 12-term runs or one 24-term run. One additional integer, the number of complete runs in the block, distinguishes those cases. This method reconstructs runs inside the scanned block. The scout can also report upper counts directly when those counts are available to the coordinator.

| Bits | True hidden starts in all blocks | Decoded from span and short counts | With total run count | Maximum-length starts recovered with that count |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 8,866 | 4,957 | 6,422 | 405 / 645 |
| 20 | 2,173 | 1,844 | 1,969 | 61 / 61 |
| 24 | 554 | 485 | 541 | 54 / 54 |

These are exact labels from 16 blocks in each of four regions per search. Every inference was checked against the privately retained run lengths. The original decoder requires a positive residual below twice the threshold. With the even bit sizes in this study, the maximum falls exactly at twice the threshold, so that decoder alone cannot identify it. The unresolved blocks can have a different mix of lengths. Simply histogramming the decoded subset gives a biased sample of the overall tail.

**A random probe can also land inside a long run.** For the remainder *x* at exponent *e*, write *x* = 2<sup>*h*</sup>*s* with *s* odd. The run began at *e* − *h* with remainder *s*. Its full length is the bit length of ⌊(*N* − 1)/*s*⌋. There are *j* chances to land inside each length-*j* run, so the fraction of probes inside length-*j* runs, divided by *j*, estimates the start probability *pⱼ*. For independent uniform phases its variance at *S* probes is *pⱼ*(1 − *j pⱼ*)/(*j S*). The start-only estimator has variance *pⱼ*(1 − *pⱼ*)/*S*. The general sampling principle is length bias. [UC Berkeley EE126 notes on random incidence, p. 10](https://www-inst.cs.berkeley.edu/~ee126/fa22/notes/pp.pdf#page=10)

At 32,768 probes on the 24-bit inputs, the same list of remainders revealed a maximum-length run in **132/256** searches when scouts recognized any position inside it, versus **43/256** when they recognized only its start. Conditional-shape error was 7.04% with the coverage correction and 25.09% with direct start counts. If a sampled remainder is a power of two, *e* − *h* gives the start of the maximum run and, if positive, a verified period multiple. This is direct evidence from the sampled remainder. The lower-bar forecast received none of it.

## Did learning the shape locate a better future window?

Each of four widely separated regions supplied 1, 4, 8 and then 16 consecutive reports. A report ended at the first run boundary at least 128 exponents from its start. Each region had a fixed 1,024-position test window beyond the farthest possible scout report. At each checkpoint the coordinator scored all four regions using their past reports only. Blind selection is the expected count when each of the same four windows is equally likely. We evaluated the choices against all four outcomes so every rule faced the same windows. These are simulated routing decisions with one-way feedback from pilot reports. The batch counts from contiguous blocks are dependent, so the independent-probe likelihood is a heuristic for this local use.

| Bits | Long-run starts in 256 chosen windows, learned histogram | Blind expected | Paired gain per window (95% interval) |
| ---: | ---: | ---: | ---: |
| 16 | 1,059 | 1,112 | −0.207 (−0.442 to +0.034) |
| 20 | 261 | 269 | −0.031 (−0.145 to +0.083) |
| 24 | 54 | 64 | −0.039 (−0.093 to +0.016) |

The final-checkpoint point estimates all favored blind selection. Ranking by the local residual mass or the local decoded-start rate also failed to improve the final yield. A single global histogram assigns equal expected counts to equal-length windows unless extra location information is supplied. Here the local reports supplied that information, but their rankings did not yield a reproducible advantage.

```sh
python3 experiments/iterative_tail.py --workers 8 --output results/iterative-tail.json
uv run --with matplotlib==3.11.2 python experiments/plot_iterative_tail.py
```

The JSON includes the training and held-out modulus lists, every checkpoint's cohort and per-modulus scores, paired intervals, reconstruction counts by bucket for the original decoder, and routing totals. [Results](../results/iterative-tail.json) · [Experiment code](../experiments/iterative_tail.py)
