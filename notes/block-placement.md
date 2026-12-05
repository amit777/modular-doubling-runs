# Can the first few runs guide the next search block?

Amit Gupta, with assistance from Codex · December 5, 2026

Shor’s quantum order-finding step seeks the period of modular exponentiation. It inspired the question investigated here. Can a classical worker use the lengths of early increasing runs in powers of two to pick more productive exponent ranges? [Shor, §5](https://arxiv.org/abs/quant-ph/9508027)

## A paired test of one frequency rule

Each search begins with four random blocks of 16 consecutive exponents. A worker reports an odd starting residue and exponent if its increasing run has at least one quarter of the modulus’s bit length, rounded up. All arms use exact residue matching, the known entry (1, 0), and four more blocks of 16. Absolute exponent positions are distinct within each schedule. A verified factor is the primary outcome.

The frequency rule is one implementation of the original proposal. Its constants are exploratory choices. It has no access to the factors or the order. The steps below specify it completely.

1. If the pilot has fewer than four qualifying reports, use the original four random follow-up blocks. Otherwise let *t* be the fourth-largest reported length, retaining all ties.
2. Let *h* count pilot starts of length at least *t* and estimate their per-position frequency by *h*/64. Let *d* count their distinct residues, including the known residue 1. Set *C* equal to the number of odd positive integers at most floor((*N* − 1)/2⁽ᵗ⁻¹⁾). The true number of markers lies between *d* and *C*.
3. The paper proves that the number of markers divided by their true frequency equals the period. Substituting the pilot frequency gives candidate endpoints 64*d*/*h* and 64*C*/*h*, capped at *N* − 1. The substitution makes this a heuristic range. Four points equally spaced on a logarithmic scale between those endpoints, including the endpoints, give target exponents.
4. Choose the aligned 16-exponent block containing each rounded target, with minimum block start 16. Advance an occupied block to the next free block. Apply the same reporting rule and factor extraction in every arm.

This test changes where workers look for a return near the known marker at exponent zero. It keeps the comparison rule fixed. Pilot positions within a block are correlated. Selecting the threshold from the same sample also affects the frequency estimate, so the endpoints have no confidence-interval interpretation.

| Factor-recovery outcome | Original 8–16 bits | Additional 17–20 bits |
| --- | ---: | ---: |
| Moduli / paired schedules | 789 / 12,624 | 256 / 4,096 |
| Pilot supplied four reports | 8,103 | 467 |
| Four more random blocks | 2,933 | 157 |
| Blocks chosen from this pilot | 2,874 | 155 |
| Plan from another modulus of the same bit length | 2,840 | 164 |
| Plan from another pilot of this modulus | 2,828 | 150 |

On the original inputs, 465 schedules produced a factor only with the guided rule and 524 only with random follow-up. On the additional inputs those counts were 4 and 6. Most larger-input schedules used the fallback. The data give no evidence of a consistent gain for this rule on these inputs. The small differences on the additional sample cannot resolve whether a modest effect exists. Each modulus appears in 16 schedules, so treating all schedules as independently sampled moduli would overstate precision.

The random arm and guided arm share their pilot and fallback. The permutation controls reuse complete plans, including fallbacks, offline. They test what happens when the link between a pilot and its plan is broken. They are diagnostic controls. The same-modulus donor, for example, carries information about that modulus. The original cohort and random schedules reproduce the earlier benchmark. The additional cohort takes 64 distinct balanced semiprimes per bit length, drawn without replacement using seed 73729 plus bit length. Each schedule visits 128 positions, with eight startup modular exponentiations. No wall-time claim follows from the counts.

## An exact role for the spacing of reports

Consider a nonempty set of known marker positions in a cycle of length *r*. Let the circular gaps between successive positions be *g*₁, …, *g*ₘ, with sum *r*. For a block of *w* consecutive exponents whose starting phase is uniform, the probability of reaching at least one of these markers is

**(min(*w*, *g*₁) + ⋯ + min(*w*, *g*ₘ)) / *r*.**

To see this, assign each possible starting phase to the next marker, counting a marker at the starting phase itself. A gap of length *g* contributes exactly min(*g*, *w*) successful starts. In particular, the chance of returning to one specified marker is min(*w*, *r*)/*r*, independent of how long its run is. A fresh block at different absolute exponents is needed for a nonzero order certificate.

For threshold five, 741 and 777 have identical run-length histograms and period 36. Their marker gaps are (13, 23) and (21, 15). A block of 16 reaches a qualifying start in 29 of 36 phases for 741 and 31 of 36 for 777. The formula explains what information spacing can add. An algorithm would still need to infer useful gap information without first traversing a whole period. The gaps between hits that workers happened to report can skip unobserved markers.

## A limit at the highest thresholds

At threshold one less than the bit length, the only eligible starts are 1 and possibly 3. Given the initial (1, 0), two reports at distinct positive exponents guarantee a period multiple. If either report is 1 it already matches the initial value. Otherwise both are 3 and they match each other. In general, if there are *M* eligible starts including 1, at most *M* such reports suffice by the same counting argument. By the time there are several rare reports to estimate their frequency, an exact match may already have answered the order-multiple question.

## Why these benchmarks are easy to factor

For the chosen input family, *N* = *pq* with odd primes *p* < *q* < 2*p*. Fermat’s classical difference-of-squares method tests integers *a* from ⌈√*N*⌉ until *a*² − *N* is a square. It succeeds by *a* = (*p* + *q*)/2. Writing *z* = *q*/*p* shows that *a*/√*N* = (√*z* + 1/√*z*)/2 < 3/(2√2). The method therefore needs at most floor(3√*N*/(2√2)) − ⌈√*N*⌉ + 1 square tests for this family. Running it on every benchmark modulus gave a maximum of 16 tests in the original cohort and 59 in the additional cohort. This is an input-family control, with a different unit of work from a modular doubling. It shows why factorization of these small balanced examples cannot establish competitive factoring performance. [Fermat’s factoring method, University of Minnesota Duluth notes](https://www.d.umn.edu/~jgreene/Number_Theory/Notes/Factoring_methods.pdf)

## Reproduction

Run both commands from the repository root with Python 3.9 or later. The reported results were checked with CPython 3.13.12.

```sh
python3 experiments/worked_examples.py
python3 experiments/test_block_placement.py
```
