# Choosing a distant window from two earlier observations

Amit Gupta, with assistance from Codex · December 5, 2026

## Fixed comparison

The primary outcome is the number of qualifying run starts in one chosen 512-position window. The threshold is half the bit length rounded up. Sample 32 balanced semiprimes without replacement at each of 12, 16, 20 and 24 bits, with 16 schedules per modulus. The largest cohort is the transfer check. Give each schedule 128 distinct scout exponents drawn from 1 through *N*² and the known pair (0, 1). Use the same settings at every size.

Look for two scouts whose residues differ by a signed multiplier from ±3, ±5, ±7, ±11 or ±13. A match gives a displacement *h* with 2ʰ equal to the multiplier modulo *N*. Index a separate 512-position reference window by remainder and parity. Score up to four disjoint translated windows using this index. For each signed multiplier consider increasing positive displacements, select at most one and require a displacement of at least 512. Consider smaller absolute multipliers first, positive before negative. Choose the window with the most predicted starts, breaking ties by that order.

Compare the chosen count with the exact average over uniform choice from the same eligible windows and with one independent randomly placed distant window. When scouting offers no displacement, all rules use the independent window. Verify the complete predicted locations by direct enumeration after choosing. Report how many schedules had any choice, count the setup and ranking work, and distinguish schedules in which simple scout relations already certified a period multiple. The search receives the modulus alone. Known factors serve only to construct the benchmark cohort.

## Follow-up fixed after the first comparison

The forward rule offered a choice on 95 of 512 schedules at 16 bits, one at 20 bits and zero at 24 bits. Try the inverse direction with the same 128 scouts and 512-position reference window. For every pair of scouts compute the signed remainder *m* of their residue ratio. Admit an odd magnitude from 3 through 2<sup><i>t</i> − 1</sup>. Such a multiplier times any eligible starting remainder is smaller than *N*. This permits an exact inverse query in a single numeric interval with a divisibility test. Try up to four disjoint backward shifts, preferring the smallest absolute multipliers. This rule spends up to 8,256 ratio products per schedule to widen the set of available windows.

Compare both rules on 32 fresh moduli at each of 16, 20, 24 and 28 bits with 16 schedules each. Keep the outcomes, budgets and blind and independent controls from the first test. Count template records examined to score inverse queries. Record simple period certificates already present in the scout data. The blind control for each rule draws from that rule’s own candidate windows. The independent window is common to both rules. After the small study, run the identical budgets on the public RSA-100 modulus as a scale check.

## How a scout pair identifies a distant window

Let *xₖ* = 2ᵏ mod *N* and *B* = ⌊(*N* − 1)/2<sup><i>t</i> − 1</sup>⌋. A run of at least *t* terms begins exactly at an odd residue between 1 and *B*. If scouts find *xᵢ* = *m xⱼ* mod *N*, the displacement *h* = *i* − *j* satisfies 2ʰ = *m* mod *N*. The same multiplier relates every position of an observed reference window to the corresponding position *h* steps ahead. It also relates that reference window to the one *h* steps behind. This identity permits an exact forecast before any worker visits a candidate window. [Run-start proof](run-location.md)

**Forward search.** For positive odd *m*, a reference residue *x* predicts a run whenever *mx* falls between *qN* + 1 and *qN* + *B*, and *x* has parity opposite to *q*. There are *m* possible quotient bands. For negative *m*, the corresponding intervals for |*m*|*x* run from *qN* − *B* to *qN* − 1. Two binary searches per band in parity-sorted reference lists count the matches. For example, at *N* = 48,151, the reference at 10,706,090,866 predicted one eight-term-or-longer start in the window 477,772,463 positions ahead, and four in the window 814,466,882 positions ahead. The corresponding multipliers were 7 and 13. Direct enumeration of both windows confirmed every offset. The diagnostic for a period certificate was negative on this pilot.

**Inverse search.** Take the signed residue *m* of 2ʰ mod *N* and write *a* = |*m*|. If *aB* < *N*, a qualifying earlier residue *y* cannot wrap when multiplied by *a*. For a positive multiplier the reference residue must be *x* = *ay*. The search checks only the sorted reference entries in [*a*, *aB*], keeping those with *x* ≡ *a* mod 2*a*. For a negative multiplier check [*N* − *aB*, *N* − *a*] and use *N* − *x* in the same congruence. Each retained entry predicts the corresponding exponent *h* steps back. Conversely, every qualifying earlier residue satisfies these tests. The implementation allows odd magnitudes from 3 up to 2<sup><i>t</i> − 1</sup>. This larger set made many more scout matches usable.

Example from the fresh 20-bit cohort: modulo 617,581, scouts found signed multipliers −55 and −309. From the same reference starting at 1,612,909,121,883 they predicted **two** qualifying starts in a window 337,317,766,111 steps back and **zero** in one 74,385,080,947 steps back. This was the first unequal choice without a detected scout certificate in the 32-scout scaling run. Both absolute windows were disjoint from all scouts and from the reference.

## Results on fresh moduli

Each row has 512 schedules and 128 scouts per schedule. A choice means at least two eligible disjoint windows. The selected column counts starts in the one window the inverse rule chose. The blind column is the expected count from picking a window uniformly from the same options. Fractional totals are expected. When the method had no options, both rules used the same independent window. Ground-truth scans matched every predicted start and every predicted empty window.

| Bits | Forward offered choice | Inverse offered choice | Inverse selected | Blind on inverse options | Independent window |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 55 | 384 | 1,761 | 1,293 | 1,232 |
| 20 | 2 | 475 | 584 | 273.92 | 268 |
| 24 | 0 | 200 | 99 | 63.42 | 62 |
| 28 | 0 | 26 | 18 | 17 | 11 |

At 20 bits, 307 inverse schedules offered a choice before the implemented scout checks had found a period certificate, and 249 of those offered unequal counts. The corresponding numbers at 24 bits were 184 and 53. The diagnostic checks equal or opposite scout residues and different shifts realizing equal or opposite versions of the same detected multiplier. These checks need not exhaust relations an alternative algorithm might find. The selection rules never use their output. Run counts include all starting lengths at or above the threshold. The histogram study separately tests exact lengths. [Original forward results](../results/transfer-windows.txt) · [Fresh paired results](../results/transfer-fresh.txt)

## What additional scouts buy

The same schedules used nested scouts. Supplying *S* scout residues plus the known residue 1 gives *S*(*S* + 1)/2 forward-in-time ratio tests in the inverse rule. That is the total work performed by the coordinator in ratio products, in addition to *S* startup powers, *S* modular inversions, reference sampling, sorting, and testing the candidate records. It grows faster than the scout count. Reusing a known set of multipliers with several reference windows can spread the setup cost across searches.

| Scouts | Ratio tests per schedule | 20-bit schedules with a choice | 24-bit schedules with a choice | 28-bit schedules with a choice | 24-bit selected / blind starts |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | 528 | 10 | 1 | 0 | 60 / 60 |
| 64 | 2,080 | 184 | 22 | 0 | 65 / 63.83 |
| 128 | 8,256 | 475 | 200 | 26 | 99 / 63.42 |
| 256 | 32,896 | 512 | 495 | 207 | 208 / 69.42 |

Each choice column is out of 512 schedules. At 24 bits the 256-scout rule identified windows containing about three times as many starts as blind selection from its options. This measures yield per dispatched window. For perspective, visiting four 512-position windows directly costs 2,048 exponent positions, whereas finding the inverse candidates at this budget already costs 32,896 ratio products and 256 startup powers. A ratio product, a modular power, a binary search and a doubling have different costs. Total computation savings remain unestablished. Fourteen host processes ran the schedules. A scout is one logical observation regardless of which process supplied it. [Complete scaling counts](../results/transfer-scaling.txt)

Under an independent uniform-phase model with orbit length *r*, each particular reachable multiplier appears with probability 1/*r* for a pair of scouts. Thus the expected number of pair matches scales with the number of pairs and the number of reachable eligible multipliers. Pairs sharing a scout are dependent. Extra scouts need not double independent information, and an eligible multiplier outside the orbit can never be found.

## RSA-100 scale check

RSA-100 has 100 decimal digits and 330 bits. Its published checksum modulo 991,889 is 294,805. The search received its public challenge modulus. Neither predictor supplied an eligible distant window in 16 schedules of 128 scouts. Their fallback windows contained no runs at the half-bit threshold of 165. A separate packed search across 67,108,864 positions found 1,023 starts with at least 16 terms. All 1,023 starting residues differed. The longest observed run had 25 terms. An exact index for residue 1 used 65,536 entries and 1,048,576 block lookups to exclude every positive exponent through 68,719,476,736 as a return. This certifies a lower bound on the order. These runs recovered no factor or period. [Archived RSA Challenge List](https://www.ontko.com/pub/rayo/primes/rsa_fact.html) · [Scout output](../results/transfer-rsa.txt) · [Run counts and certified bound](../results/rsa100-windows.txt)

```sh
python3 experiments/transfer_windows.py
python3 experiments/transfer_windows.py --fresh
python3 experiments/transfer_windows.py --scaling
python3 experiments/transfer_windows.py --rsa100
python3 experiments/rsa100_windows.py
```
