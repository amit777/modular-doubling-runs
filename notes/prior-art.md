# What the literature search located

Amit Gupta, with assistance from Codex · December 5, 2026

The proposed search observes maximal increasing runs of consecutive powers of two modulo a fixed odd composite. Workers report the starting residue and exponent. The speculative step is to use the run frequencies, lengths, or observed spacing to choose later exponent blocks where an independent match is more likely.

## Closest precedents

| Publication | Overlap with the proposal | Scope of the result |
| --- | --- | --- |
| N. M. Korobov (1972), [On the distribution of digits in periodic fractions](https://www.mathnet.ru/eng/sm3253) | An increasing run of length L corresponds to a 1, followed by L−1 zero digits and another 1 in binary long division of 1/N. | Studies prescribed blocks in a period or part of a period for rational expansions in a coprime base. This includes composite odd denominators in base two. |
| I. E. Shparlinski and W. Steiner (2012), [On digit patterns in expansions of rational numbers with prime denominator](https://arxiv.org/abs/1205.5673) | Estimates on which digit strings occur in rational expansions. | The principal theorem concerns almost all primes. It does not establish search costs for a chosen composite. |
| P. C. van Oorschot and M. J. Wiener (1994), [Parallel collision search](https://doi.org/10.1145/191177.191231) | Workers send distinguished points to a common table. A second visit detects a collision. One example selects outputs with leading zero bits. | Their walks and collision model differ from consecutive doubling, which is a permutation for odd N. |
| A. V. Sutherland (2007), [Order Computations in Generic Groups](https://math.mit.edu/~drew/sutherland-phd.pdf#page=43), ch. 3 | Uses the parallel distinguished-point method for finding orders. Stores exponents and discusses progressively tightening the reporting predicate. | This is a closer precedent than generic collision search alone. The predicate is based on a hash and iteration count, and the walk takes pseudorandom group steps. |
| K. E. Stange (2022, revised 2023), [Factoring using multiplicative relations modulo n](https://arxiv.org/abs/2211.06821) | Modular multiplicative relations can provide information about an order and lead to factoring. Reports with residues 3 and 27 illustrate an elementary instance. | The paper treats systems of relations. It does not prescribe choosing exponent blocks from observed lengths of increasing runs. |
| P. W. Shor (1997), [Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer](https://arxiv.org/abs/quant-ph/9508027), §5 | Reduction from factoring to finding an order. | The quantum algorithm supplies order information. Our question concerns the total classical work needed to obtain useful information by sampling. |

An informal article on MathPages also considers sampling widely separated powers modulo N and using their frequencies to investigate factoring. It describes a Fourier approach. Its discussion provides a precedent for sparse classical sampling as a general idea. [A Method of Factoring Based on 1/N](https://www.mathpages.com/home/kmath222/kmath222.htm)

## Search scope and conclusion

Searches of publicly indexed research and references used variations of these phrases:

- “multiplicative order” and “distinguished points,” with “parallel,” “adaptive” and “interval”
- “digit blocks” or “distribution of digits” in “periodic fractions,” including incomplete periods and composite denominators
- “increasing runs,” “runs up,” “modular doubling,” “small residues,” and “powers of two” with “factoring” and “order finding”
- “classical period finding,” “statistical sampling,” “binary expansion of reciprocal,” and “exponent intervals”
- “multiplicative relations modulo n” and “factoring”

No located source used the empirical distribution of maximal increasing runs of base-two modular powers on a given odd composite to schedule later exponent blocks for factor recovery. This is a bounded finding about public sources. Priority is unestablished. The elementary identities, digit-block interpretation, distributed collision tables, and general relation-collection principle have clear antecedents. The first experiment kept worker positions fixed. A follow-up tested one pilot-frequency schedule and found no consistent advantage over random placement. Whether another rule can lower total work remains open. [Adaptive block-placement study](block-placement.md)
