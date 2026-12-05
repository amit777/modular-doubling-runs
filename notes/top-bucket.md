# Can shorter runs predict the height of the longest-run bucket?

Amit Gupta, with assistance from Codex · December 5, 2026

## Frozen test

Measure the frequency per sampled exponent of the start of a maximal increasing run of each exact length. For an *n*-bit odd modulus, test whether lower buckets forecast 1/*r*, the frequency of the unique *n*-term start in one base-two period *r*. Record both bucket *n* − 1 and the second-longest length that actually occurs. Withhold upper buckets from the curve fits.

Use 32 training and 32 disjoint test moduli at each of 16, 20 and 24 bits. Use 16 new schedules per modulus, with nested budgets of 128, 512, 2,048 and 8,192 independent random exponent samples drawn from 1 through *N*². The primary evaluation stops using a schedule once the scouts have seen a positive return to 1 or repeated the residue of a reported long-run start (at least half the bit length, rounded up). Evaluate the same condition on training and test data. Record the number of surviving schedules and distinct moduli at every budget.

Compare four forecasts. Use the training median of *N/r* as the family-only baseline. For a smooth extrapolation fit a common observation rate per admissible residue to exact-length buckets 2 through ⌈*n*/2⌉, then extrapolate to one admissible residue in the top bucket. For a shape-sensitive estimate, split each sample into two panels and correlate their deviations from the geometric bucket frequencies. Evaluate both a simple finite-population model and a learned version dividing the training roughness scores into four equal-frequency bins and using the median *N/r* in each bin. Measure median multiplicative period error, fraction within a factor of two and success of a 128-position window centered on the estimate in capturing a positive return to 1. Enumerate whole test orbits only for evaluation. Check structural exclusions for bucket *n* − 1 separately.

## Follow-up specified after the histogram fits

Can scouts locate the next-to-longest possible run using two lower-bucket reports? For the same 96 held-out moduli, sample schedules and stopping rules, keep the exponent and residue from starts of lengths 2 through ⌈*n*/2⌉. Where the size of *N* permits a run of length *n* − 1, search these retained reports for *y* ≡ 3*x* (mod *N*). Keep the first observed exponent per distinct residue. Score schedules with a witness, a positive predicted exponent, and two disjoint residue pairs giving different predicted exponents. Compare with directly sighting a run of length *n* − 1, and with detecting an ordinary equal-residue collision in the same retained lower buckets. Report conditional and all-schedule denominators. Verify each claimed witness and period multiple by modular exponentiation. This follow-up uses information the histogram discards.

## What the top two bars count

Let *k* be the first positive exponent with 2ᵏ ≡ 1 (mod *N*), and let *n* be the bit length of the odd integer *N* > 1. Choose an exponent uniformly from one period. Write *Cⱼ* for the number of maximal increasing runs of exactly *j* terms that start during that period. The probability of landing on such a start is *Cⱼ/k*. A histogram normalized using only the *R* run starts has a different denominator. Its final bar has height 1/*R*. Multiplying the mean run length *k/R* by the reciprocal of that height recovers *k*.

A maximal run starts at an odd remainder *s*. Its predecessor is (*s* + *N*)/2, which exceeds *s*. Its length is the largest *j* such that 2<sup><i>j</i> − 1</sup>*s* < *N*. An *n*-term run therefore needs *s* < *N*/2<sup><i>n</i> − 1</sup> < 2. The only candidate is 1, and it occurs exactly once per period. This proves Amit's proposed top-bar height of **1/*k***.

For an (*n* − 1)-term run the upper bound on *s* is less than 4. The start at 1 already belongs to the longer bucket, leaving only 3. Consequently the next bar is also **1/*k*** precisely when 3·2<sup><i>n</i> − 2</sup> < *N* and some power of 2 equals 3 modulo *N*. Otherwise it is zero. The second-longest length that actually occurs can be much shorter. For *N* = 33,499 the maximum is 16 terms, buckets 9 through 15 are empty, and bucket 8 occurs four times per 552 positions. [Worked histogram](scout-histograms.md)

One cheap filter uses the Jacobi symbols (*2/N*) and (*3/N*). If *N* is divisible by 3, the orbit cannot contain 3 as a nonzero remainder. If (*2/N*) = +1 and (*3/N*) = −1, every power of 2 has the wrong symbol. If (*2/N*) = −1, the sign of (*3/N*) fixes the parity of any exponent reaching 3, provided 3 is coprime to *N*. A coordinator can then discard half the exponents for this specific target. [Definition and multiplicativity of the Jacobi symbol](https://dlmf.nist.gov/27.9)

| Held-out moduli | Size permits length *n* − 1 from 3 | Further excluded by symbol | Actual orbits containing the qualifying run |
| --- | ---: | ---: | ---: |
| 32 at 16 bits | 7 | 1 | 0 |
| 32 at 20 bits | 21 | 8 | 4 |
| 32 at 24 bits | 14 | 3 | 2 |

The six occupied buckets describe these sampled semiprimes. They give no universal frequency of occurrence across moduli.

## Can the common bars forecast the unseen one?

Each scout sample was one random exponent. For *S* independent, exactly uniform cycle phases the probability of missing the maximum is (1 − 1/*k*)<sup>*S*</sup>. Our experiment sampled exponents from 1 through *N*², so the number of representatives per phase differs by at most one. Adding scouts increases the number of independent samples when each scout contributes new positions. Redistributing the same positions leaves the histogram unchanged.

For each lower bucket let *Dⱼ* be the number of admissible odd residues computed from *N*. The smooth fit extrapolates the observed frequency per admissible residue to the single residue in the final bucket. A difficulty arises even with abundant data. If the orbit occupies a fraction roughly *k*/(*N* − 1) of each common bucket, then its frequency per admissible residue is roughly 1/(*N* − 1). The top residue is guaranteed to belong to the orbit, giving frequency 1/*k*. Increasing the sample can make the first estimate more precise while leaving this difference intact.

The shape-sensitive fit tested whether reproducible bumps in the common bars reveal how small the orbit is. Let *qⱼ* = *Dⱼ*/(*N* − 1), and let *aⱼ*, *bⱼ* be fractions of exponents in exact bucket *j* in the two interleaved panels of a sample. We formed the score

```
T = sum[(a_j - q_j)(b_j - q_j)/q_j] / sum[1 - q_j]
h = 1/(N - 1) + (1 - 1/(N - 1)) T
```

Both sums cover lengths 2 through ⌈*n*/2⌉. Before conditioning, independence of the panels makes the cross-product estimate the square of the underlying deviation without a same-sample variance term. Conditioning on no certificate can change that expectation. We used *h* as an exploratory inverse-period estimate and, separately, learned the median *N/k* in each of four training bins of *Nh*. Each estimate of *k* was clipped to [*n*, *N* − 1]. Held-out moduli contributed no labels to the fit.

| Bits | Samples | Eligible searches / distinct moduli | Median fold error, family only | Smooth curve | Raw shape | Learned shape | 128-position window hits, family / learned |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 2,048 | 83 / 20 | 1.50 | 5.89 | 3.22 | 1.50 | 35 / 35 |
| 20 | 2,048 | 466 / 32 | 3.00 | 6.01 | 12.02 | 3.00 | 117 / 134 |
| 20 | 8,192 | 297 / 30 | 2.00 | 4.00 | 5.28 | 2.00 | 79 / 69 |
| 24 | 2,048 | 510 / 32 | 2.67 | 9.90 | 35.36 | 3.33 | 79 / 26 |
| 24 | 8,192 | 484 / 32 | 2.67 | 9.66 | 24.01 | 3.00 | 72 / 73 |

A fold error of three means the larger of the estimate and the true period is three times the smaller. A window hit means at least one positive period multiple lies in the proposed 128 positions. An unexpectedly high hit rate can come from a predicted multiple even when the period estimate itself is poor. The smooth curve scored zero window hits in all four 24-bit budgets. Training on shape gave some individual wins, but its advantage over the family baseline changed sign with budget. The 16-bit, 8,192-sample case left one test search and zero training searches. The repeated schedules for one modulus share its period.

![Full-cycle probabilities and held-out period forecast errors](../diagrams/top-bucket-forecasts.png)

The left panel shows the smallest and largest periods among the 32 held-out 16-bit moduli. Empty buckets have no point. At length 16 the probabilities differ by a factor of about 143. The right panel follows only the 484 24-bit searches that remained eligible through the last budget, using the forecast trained for each budget. The smaller bars gave little evidence for choosing a narrow return window on these inputs. [All budgets, fit metrics, survivor counts and full-cycle histograms](../results/top-bucket.json)

## Using two shorter runs to locate the unseen bar

Suppose scouts report *x* at exponent *a* and *y* at exponent *b*, with *y* ≡ 3*x* (mod *N*). Since *x* = 2ᵃ is invertible, **2<sup><i>b</i> − <i>a</i></sup> ≡ 3 (mod *N*)**. Where the size test passes, the coordinator now knows an exponent starting a run of exactly *n* − 1 terms. A positive difference can be assigned directly. A negative difference also proves membership because 2 is invertible. A second, different difference reaching 3 gives a nonzero period multiple by subtraction. This specializes the repository's [multiplier search](transfer-windows.md) to the only possible start in the adjacent bucket. For this fixed multiplier, looking up 3*x* in a table requires one lookup per stored residue.

The follow-up kept exponents and remainders from the **same samples and lower buckets** used in the histogram. At 8,192 samples the direct and inferred sightings were as follows. The column for an occupied bucket uses the full orbit only to score the outcome.

| Bits | All searches still eligible | Size permits | Bucket actually occupied | Sampled 3 directly | Pair proves membership | Pair gives positive exponent | Two disjoint pairs prove a multiple |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 20 | 297 | 223 | 56 | 2 | 56 | 56 | 56 |
| 24 | 484 | 210 | 31 | 0 | 26 | 22 | 17 |

At 20 bits the coordinator obtained a positive address the scouts had never visited in 54 searches. At 24 bits it did so in 22. For example, modulo 808,403, the lower-bucket reports at exponents 225,106,294,492 and 513,092,490,262 had remainders 19,035 and 57,105. Their difference, 287,986,195,770, starts a verified 19-term run at remainder 3. These exponents come from the random sample through *N*². A positive address can exceed the shorter [1, *N*) range used by the separate territory experiment.

Retaining shorter runs also makes ordinary collisions available. At 8,192 samples those alone produced period multiples in 297/297 eligible 20-bit searches and 453/484 eligible 24-bit searches. Across all budgets, every search that had a two-pair period certificate also had an ordinary lower-bucket collision by the same checkpoint. The gain demonstrated here is the ability to locate a particular long run from other scouts' observations. Earlier discovery of a usable period or faster general factorization remains open. [Per-modulus witness counts and verified examples](../results/runner-up-reports.json)

```sh
python3 experiments/top_bucket.py --workers 8 --output results/top-bucket.json
python3 experiments/runner_up_reports.py --workers 5 --output results/runner-up-reports.json
uv run --with matplotlib==3.11.2 python experiments/plot_top_bucket.py
```
