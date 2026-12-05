# What can be learned when some runs go unobserved?

Amit Gupta, with assistance from Codex · December 5, 2026

A worker that samples only a few blocks can miss entire increasing runs. There are two questions it can still answer. It can recognize a future return to any start it has already seen, and it can estimate the frequencies of short gaps using pairs it saw inside uninterrupted blocks. Inferring the full gap distribution or the period has a greater information requirement.

## Predicting a return to an observed start

Let the modulus be odd, let *r* be the order of 2, and let *S* be any nonempty subset of previously reported start residues. Fix a future block width *w*. For each reported pair (start residue *s*, absolute exponent *i*), put the following entries in a lookup table for *j* = 0 through *w* − 1:

- Key: the residue of *s* · 2⁻ʲ modulo *N*.
- Value: the implied exponent *i* − *j*.

The preceding residue is easy to calculate. Halve an even residue. For an odd residue, add *N* and then halve. A block starting at exponent *k* will contain a member of *S* exactly when its first residue occurs in this table. Indeed, a match implies that the residue at *k* + *j* equals *s*. Conversely, any visit to *s* within the block implies the corresponding table match. If *k* differs from the stored exponent, the absolute difference is a nonzero multiple of *r*. Our experiments use disjoint bands with every probe strictly later than every pilot observation. One stored exponent per key then suffices.

This decision is exact even if every run outside the pilot blocks was missed. On a uniform random starting phase its probability of success is the number of distinct table keys divided by *r*. Building the table takes at most (*w* − 1)|*S*| modular halvings and stores at most *w*|*S*| keys. Testing a proposed block still costs the computation or update of its initial residue and a lookup. This evaluation considers returns to the frozen pilot set. It deliberately misses opportunities to discover new anchors or matches solely between two future blocks.

The arithmetic resembles the stored shifts and larger steps in classical baby-step giant-step methods. The analysis below concerns how runs select the anchors. [A. V. Sutherland, lecture 9, baby-step giant-step](https://ocw.mit.edu/courses/18-783-elliptic-curves-fall-2025/mit18_783_f25_lec09.pdf)

## Why the longest runs help short blocks

If a run contains at least *t* terms, another run cannot start during its first *t* − 1 transitions. This holds cyclically. Every pair of successive retained starts is therefore separated by at least *t* positions, however many eligible runs were missed. For one retained start, the period is itself at least *t*.

Consequently, when *w* ≤ *t*, the backward windows of distinct retained starts are disjoint. With *m* distinct such starts, the lookup table has **exactly wm keys**. This is the maximum possible for any *m* anchors. For *w* > *t*, the exact key count still works and automatically subtracts overlap. The guarantee concerns coverage per stored anchor. Finding long runs takes work, and the result alone gives no asymptotic factoring speedup.

For example, modulo 35 retain only residues 1 and 9 from runs of length at least two. The qualifying run that starts at 11 was missed. For a two-step probe the four possible starting residues are 1, 18, 9, and 22. For a three-step probe the table contains five distinct residues, since 9 occurs in both backward windows. This predicts returns to either retained marker without discovering the full cycle.

## What the gaps inside a sampled block tell us

Let *A(g)* be the number of true cyclic gaps of length *g* between all qualifying markers in one period. Suppose a worker starts at a uniform phase and records **all** qualifying starts in a window of *W* consecutive exponents. For 1 ≤ *g* < *W*, count consecutive reports exactly *g* apart within that same window. The expected count is

**(*W* − *g*) · *A(g)* / *r*.**

Each occurrence of a true gap has *W* − *g* ways for its two ends to lie in the sampled window, counting placements with multiplicity if the window spans a period. The interior was observed, so no intermediate marker was skipped. Over *B* uniform windows, divide the total count by *B*(*W* − *g*) to estimate *A(g)/r*. This accounts for long gaps having fewer chances to fit. Pairs taken across unobserved stretches are excluded. Lengths at least *W* have zero exposure in this estimator. We checked the identity exhaustively for all thresholds and short gap sizes on odd moduli 3 through 149 and on 741 and 777 (7,380 equalities).

## Testing the choice of anchors

The pilot and four subsequent 16-position blocks use independent pseudorandom starts in disjoint absolute-exponent bands. Each band samples one integer uniformly from *N*² consecutive possibilities. All phase classes are reachable. Since *r* need not divide *N*², the phase distribution is only approximately uniform. Its total variation distance from uniform is at most *r*/(4*N*²). Within a block the positions are consecutive. These draws differ from the aligned blocks in the previous study.

At the quarter-bit-length threshold *t* (rounded up), retain the distinct eligible pilot residues plus the known 1. The control retains 1 plus the same count of distinct non-1 residues drawn uniformly without replacement from the same pilot. Freeze both sets before observing the four probe blocks. Count factors obtained solely from pilot-to-probe returns. The code also checks every indexed hit or miss against an actual scan and verifies every reported period multiple.

| Modulus size | Probe width | Distinct keys / possible entries, runs vs control¹ | Verified factor schedules, runs vs control² |
| --- | --- | ---: | ---: |
| 8–16 bits | *t* | 100.00% / 93.63% | 862 / 852 |
| 8–16 bits | 16 | 84.29% / 77.61% | 2,095 / 2,026 |
| 17–20 bits | *t* | 100.00% / 96.92% | 23 / 21 |
| 17–20 bits | 16 | 95.85% / 91.72% | 89 / 85 |

¹ Each percentage divides the sum of distinct table sizes by the sum of *wm* across schedules. It measures overlap of backward windows. It is distinct from the chance of hitting a marker, which also depends on the period.

² The cohorts comprise 12,624 schedules on 789 moduli and 4,096 schedules on 256 moduli, respectively. Each modulus is reused in 16 schedules. With width 16, the smaller cohort yielded 412 run-only successes and 343 control-only successes. In the larger cohort the corresponding counts were 27 and 23. These descriptive comparisons give limited evidence about how often a coverage advantage yields a factor on larger inputs.

Run `python3 experiments/partial_gap_search.py` to reproduce the checks, schedules and counts. The [14-worker challenge](cluster-challenge.md) applies the same lookup to a 40-bit input.
