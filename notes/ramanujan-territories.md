# What can Ramanujan sums tell a scout?

Amit Gupta, with assistance from Codex · December 5, 2026

The ordinary sum of the first *m* positive integers is *m*(*m* + 1)/2 and grows without bound. The value −1/12 is the value ζ(−1) obtained by analytic continuation. To see how it can occur as a finite correction, put a weight exp(−*εk*) on each positive integer *k*. Then Σ *k* exp(−*εk*) = exp(−*ε*)/(1 − exp(−*ε*))² = 1/*ε*² − 1/12 + O(*ε*²) as *ε* tends to zero from above. The constant has no dependence on the searched modulus, exponent or target bucket. Every territory would get the same change in score. [NIST values of the zeta function at negative integers](https://dlmf.nist.gov/25.11.E14)

## Finite Ramanujan sums and the unknown period

The finite sum *c_q(h)* adds exp(2π*i ah/q*) over the residue classes *a* relatively prime to *q*. It measures periodic structure in an exponent sequence. For example, *c₂(h)* is +1 at even exponents and −1 at odd exponents. Averaging *c_d(e − a)* over all divisors *d* of *q*, with the sum divided by *q*, gives 1 when *e* is congruent to *a* modulo *q* and zero otherwise. This follows by grouping all *q*th roots of unity by their exact order. A proven congruence can therefore exclude a path. Using the unknown modular order for *q* would require the information the scouts are trying to discover. [Ramanujan's 1918 paper](https://ramanujan.sirinudi.org/Volumes/published/ram21.pdf) · [NIST finite Fourier series and Ramanujan sums](https://dlmf.nist.gov/27.10)

There is a specific connection to order finding. Let *f(e)* be any run-start indicator with period *r*. Average *f(e)c_q(e − a)* over a full joint period lcm(*q*, *r*). For *q* > 1, a nonzero average implies *q* divides *r*. Indeed, group exponents by their phase modulo *r*. Each primitive *q*th root is then summed over a geometric progression of ratio exp(2π*i br/q*) with gcd(*b*, *q*) = 1. The progression sums to zero unless *q* divides *r*. The converse can fail through cancellation, and a noisy nonzero sample average does not establish divisibility. For scouting, this suggests testing small candidate periods rather than guessing an order from −1/12.

Every shifted *c_q* for *q* > 1 sums to zero over any complete block of *q* consecutive exponents. For a window length *W* = *mq* + *u*, only the final *u* positions distinguish starting phases. More generally, any nonnegative *q*-periodic rate with total *S* over one period predicts between *mS* and (*m* + 1)*S* hits for any width-*W* window. With *m* ≥ 1 and *S* > 0, the possible ratio between two predicted totals is at most 1 + 1/*m*. A short-period model can matter on interleaved paths while having little leverage over whole, long contiguous territories. Independently justified bounds on actual hits would be needed for a safe exclusion.

## Blind routing check

Use q = 2, 3, 4, 5, 7 and 8. Fit from 8,192 pilot probes per search and score four disjoint, equal-width unvisited windows per choice inside [1, *N*). The independent pilot exponents lie outside that absolute range. Test two separate 96-modulus cohorts with eight schedules per modulus. Compare widths 128, 840 and floor((*N* − 1)/100). Width 840 contains a whole number of periods for every tested *q* and supplies an exact cancellation control.

There is a second way the proposed clue could lose all location information. If we apply the finite sum at the search modulus itself, *c_N*(2ᵉ mod *N*) equals the Möbius function μ(*N*) for every exponent, since powers of 2 are coprime to odd *N*. On products of two distinct odd primes its value is always +1. The divisor formula gives this identity directly. [NIST divisor formula](https://dlmf.nist.gov/27.10.E5)

An exponential average of the actual indicator also clarifies what a limiting argument retains. For 0 < *z* < 1, summing by cycles gives (1 − *z*) Σ<sub>*j*≥0</sub> *f(a+j) zʲ* = (1 − *z*) Σ<sub>0≤*j*≤*r*−1</sub> *f(a+j) zʲ* / (1 − *zʳ*). As *z* tends to 1, the limit is the fraction of occupied phases in one period, independent of the starting exponent *a*. Local variation can survive at finite *z*; estimating it still needs local observations or a model.

### Held-out results

For each pilot probe at exponent *e*, the label is 1 if an odd remainder starts a run of at least half the bit length, rounded up. Center the labels by the pilot mean. For each tested *q*, sum each centered observation times the shifted kernel *c_q(k − e)* to obtain a score for a future position *k*. Sum the six scores across each candidate interval and choose the largest, giving tied windows equal weight. All four validation windows receive the same exposure. Only the model needs the 8,192 pilot modular powers. The blind control is the mean actual outcome across the same four windows.

| Candidate width | First group, gain over blind (95% interval) | Replication, gain over blind (95% interval) |
| --- | ---: | ---: |
| One territory | −0.24% (−1.63% to +1.21%) | −0.22% (−1.45% to +1.05%) |
| 128 positions | −8.35% (−20.33% to +4.54%) | +9.74% (−0.13% to +19.70%) |
| 840 positions | Exactly zero | Exactly zero |

Over 768 choices per group, the model could distinguish some whole-territory scores 732 and 738 times respectively, yet did not select better windows on average. The 840-position scores tied for all 1,536 choices, as required by the finite-period identity. Intervals use 2,000 paired bootstrap samples of complete moduli within bit size. The period and factors were withheld. Disjoint absolute pilot and test positions can still share a cycle phase. This experiment addresses the specified small harmonics, not every possible period model.

```sh
python3 experiments/ramanujan_routing.py --workers 8 --output results/ramanujan-routing.json
```

[Experiment code](../experiments/ramanujan_routing.py) · [Counts and paired results](../results/ramanujan-routing.json) · [Territory exclusion with guaranteed negatives](territory-exclusion.md)

## Can the reports reveal a small divisor before the first repeat?

We tested a second use for the finite sums. If long-run starts favor one exponent class modulo 3, 5 or 7, can a scout guess which of those primes divide the hidden order? For a prime *q*, the kernel is *q* − 1 at multiples of *q* and −1 elsewhere. Its shifted scores depend entirely on the counts of reported exponents in the *q* classes. This gives a direct way to test how much information those counts carry. [NIST divisor formula](https://dlmf.nist.gov/27.10.E5)

For each of the two separate 96-modulus cohorts, we ran eight independent schedules per modulus. Each drew up to 8,192 exponents uniformly from 1 through the largest multiple of 105 at most *N*², giving all classes equal exposure in expectation. Scouts reported an odd remainder beginning a run of at least half the bit length, rounded up. A schedule stopped on a report of 1 or a qualifying remainder seen at two different exponents. Either event gives a verified multiple of the period. We discarded that last report before scoring and counted a repeat visit to the very same exponent only once. A coordinator storing every remainder could obtain a certificate sooner.

Let *H* be the number of retained reports and *hⱼ* their counts by exponent class modulo *q*. We scored excess pairs landing in the same class. For *H* ≥ 2 the score is

$$
\frac{q\sum_j h_j(h_j-1) - H(H-1)}{\sqrt{2(q-1)H(H-1)}}.
$$

Under independent uniform phases, the numerator has mean zero and its standard deviation is the denominator. Fewer than two reports received a neutral score. Known orders entered only for evaluation. For each prime we compared same-bit-length moduli on the same schedule index, giving ties half credit and averaging equally over 16, 20 and 24 bits. A score of 0.50 in the table means a random choice ranks the two moduli just as well. The intervals are 95% bootstrap intervals, resampling whole moduli within bit size and divisibility class.

| Candidate divisor | First cohort, ranking rate (95% interval) | Independent cohort, ranking rate (95% interval) |
| --- | ---: | ---: |
| 3 | 0.490 (0.450–0.531) | 0.478 (0.435–0.520) |
| 5 | 0.471 (0.424–0.514) | 0.490 (0.450–0.532) |
| 7 | 0.490 (0.446–0.536) | 0.522 (0.469–0.573) |

The median schedule supplied only three reports in each group. Across both groups, 387 of 1,536 schedules supplied fewer than two, and 753 reached a certificate within the budget. Even on the strongest replication result, for 7, the first cohort ranked below chance. The evidence supports closing this approach to dispatch with sparse long-run reports. A denser source of observations or an arithmetic condition that selects specific exponent classes would pose a different test.

```sh
python3 experiments/ramanujan_divisors.py --output results/ramanujan-divisors.json
```

[Pilot scores and uncertainty by divisor](../results/ramanujan-divisors.json) · [Experiment code](../experiments/ramanujan_divisors.py)
