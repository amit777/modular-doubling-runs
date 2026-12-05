# What can Ramanujan sums tell a scout?

Amit Gupta, with assistance from Codex · December 5, 2026

The ordinary sum of the first *m* positive integers is *m*(*m* + 1)/2 and grows without bound. The value −1/12 is the value ζ(−1) obtained by analytic continuation. To see how it can occur as a finite correction, put a weight exp(−*εk*) on each positive integer *k*. Then Σ *k* exp(−*εk*) = exp(−*ε*)/(1 − exp(−*ε*))² = 1/*ε*² − 1/12 + O(*ε*²) as *ε* tends to zero from above. The constant has no dependence on the searched modulus, exponent or target bucket. Every territory would get the same change in score. [NIST values of the zeta function at negative integers](https://dlmf.nist.gov/25.6.E3)

## Finite Ramanujan sums and the unknown period

The finite sum *c_q(h)* adds exp(2π*i ah/q*) over the residue classes *a* relatively prime to *q*. It measures periodic structure in an exponent sequence. For example, *c₂(h)* is +1 at even exponents and −1 at odd exponents. Averaging *c_d(e − a)* over all divisors *d* of *q*, with the sum divided by *q*, gives 1 when *e* is congruent to *a* modulo *q* and zero otherwise. This follows by grouping all *q*th roots of unity by their exact order. A proven congruence can therefore exclude a path. Using the unknown modular order for *q* would require the information the scouts are trying to discover. [Ramanujan's 1918 paper](https://ramanujan.sirinudi.org/Volumes/published/ram21.pdf) · [NIST finite Fourier series and Ramanujan sums](https://dlmf.nist.gov/27.10)

There is a specific connection to order finding. Let *f(e)* be any run-start indicator with period *r*. Average *f(e)c_q(e − a)* over a full joint period lcm(*q*, *r*). For *q* > 1, a nonzero average implies *q* divides *r*. Indeed, group exponents by their phase modulo *r*. Each primitive *q*th root is then summed over a geometric progression of ratio exp(2π*i br/q*) with gcd(*b*, *q*) = 1. The progression sums to zero unless *q* divides *r*. The converse can fail through cancellation, and a noisy nonzero sample average does not establish divisibility. For scouting, this suggests testing small candidate periods rather than guessing an order from −1/12.

Every shifted *c_q* for *q* > 1 sums to zero over any complete block of *q* consecutive exponents. For a window length *W* = *mq* + *u*, only the final *u* positions distinguish starting phases. More generally, any nonnegative *q*-periodic rate with total *S* over one period predicts between *mS* and (*m* + 1)*S* hits for any width-*W* window. With *m* ≥ 1 and *S* > 0, the possible ratio between two predicted totals is at most 1 + 1/*m*. A short-period model can matter on interleaved paths while having little leverage over whole, long contiguous territories. Independently justified bounds on actual hits would be needed for a safe exclusion.

## Blind routing check

Use q = 2, 3, 4, 5, 7 and 8. Fit from 8,192 pilot probes per search and score four disjoint, equal-width unvisited windows per choice inside [1, *N*). The independent pilot exponents lie outside that absolute range. Test two separate 96-modulus cohorts with eight schedules per modulus. Compare widths 128, 840 and floor((*N* − 1)/100). Width 840 contains a whole number of periods for every tested *q* and supplies an exact cancellation control.
