# Can a character from number theory direct modular-doubling scouts?

Amit Gupta, with assistance from Codex · December 5, 2026

## Fixed test

Use the 96 previously selected 16-, 20- and 24-bit balanced semiprimes in the [iterative histogram experiment](iterative-tail.md). Compare two interleaved paths through the same exponent region, one visiting even exponents and the other odd exponents. Each path gets the same number of modular probes. The outcome is the expected number of qualifying maximal-run starts per probe for a uniformly placed pair of paths. Obtain the exact expectation by enumerating the full cycle only for scoring.

For a threshold *t*, list the positive odd starts *s* with 2<sup>*t* − 1</sup>*s* < *N*, discarding nonunits. If the Jacobi symbol of 2 modulo *N* is −1, count how many candidates have each sign. Route to the parity with the larger count, randomizing ties. Otherwise choose uniformly between the paths. Compare with blind allocation and with always choosing even when the parity filter applies. Test the ordinary threshold ⌈*n*/2⌉ and the rare threshold *n* − 3, where *n* is the bit length. Repeat with remainder 1 removed from both forecasts and scoring. Use threshold *n* with remainder 1 included as an exact sanity check.

Also draw 4,096 independent uniform exponents from 1 through *N*² in each of eight seeded pilot schedules per modulus. Update the candidate sign shares using four pseudo-observations split in proportion to the candidate counts, then add the qualifying pilot hits of each parity. Route to the resulting majority. Compare with the pilot majority alone. Report the cost of these observations separately. No pilot gets the period or target factors. Average the per-probe rates giving each modulus equal weight. Use paired bootstrap intervals by modulus within bit sizes. The comparison addresses hit yield on small inputs. A parity score by itself assigns identical scores to contiguous windows of the same even width.
