# Directing scouts before the first repeated remainder

Amit Gupta, with assistance from Codex · December 5, 2026

## Protocol fixed before measuring the results

Train on the exact base-two periods of 32 balanced 20-bit semiprimes from the original cohort. Keep all target factors and periods out of the routers. Test on 32 balanced semiprimes each at 24, 28 and 36 bits, plus a separate 24-bit cohort where the larger prime is between 16 and 64 times the smaller. The last group tests sensitivity to the training family. Use eight paired schedules per target.

Keep 100 initial territories, six 128-position checkpoints per scout and the earlier asynchronous completion clock. A coordinator can send one other in-flight scout a diversion every eight completed reports before a verified repeat. Pending work finishes. The primary outcomes are campaigns with a nonzero verified period multiple and the report at which the first one arrives. Assign 601 to a search that exhausts its 600 reports. Count proper factors separately.

Compare seven policies on the same inputs and clocks:

1. Keep all workers on their home searches.
2. Spread 32 candidate periods across the full range, sampling one uniformly within each equal-width stratum.
3. Transfer each training period as a fraction of its training modulus.
4. Transfer each training period using the integer quotient and a square-root correction. For training modulus *M* and period *r*, keep *d* = ⌊*M* / *r*⌋ and *z* = (*M* − *dr*) / √*M*. Predict the nearest integer to (*N* − *z*√*N*) / *d* on a target *N*.
5. Use the same corrected training forecasts with only the known starting residue at exponent zero. This control disables feedback from the locations of newly observed runs.
6. Cover unseen positive exponents starting near 1, to test whether small periods alone explain a gain.
7. Sweep downward through even candidate exponents from *N* + 1 − 2⌈√*N*⌉, a control based on the totient formula for a product of two odd primes.

For policies 2–4, a hypothetical period predicts a repeat one displacement to either side of a reported long-run start. Use the eight most recent starts plus the known start at zero. A completed negative test eliminates that exact displacement; a reserved test suspends duplicate assignments until its answer arrives. Give one vote per training example or uniform hypothesis per candidate block. Dispatch the highest-weight unvisited block, with common seeded tie-breaking. The routing code must not test candidate periods by modular exponentiation before dispatch. Check all reported certificates and compare the semiprime control with ordinary difference-of-squares factoring. These are classical, small-input experiments.

## First verified returns

Each column uses 256 schedules on 32 held-out moduli. Each entry gives the searches that found a verified positive period multiple by report 600, followed in parentheses by the mean first-report number, counting misses as 601. Eight schedules on a given modulus share its arithmetic.

| Coordinator rule | Balanced 24 bits | Balanced 28 bits | Balanced 36 bits | Unequal primes, 24 bits |
| --- | ---: | ---: | ---: | ---: |
| Fixed home search | 122 (449.8) | 15 (583.5) | 0 (601.0) | 111 (476.4) |
| Uniform candidate periods | 121 (450.0) | 17 (581.1) | 0 (601.0) | 114 (474.1) |
| Training period as fraction of modulus | 124 (449.8) | 14 (584.1) | 0 (601.0) | 131 (439.0) |
| Square-root correction and scout reports | 223 (215.7) | 202 (282.1) | 41 (552.3) | 110 (476.3) |
| Same correction using exponent zero alone | 220 (218.3) | 204 (280.6) | 40 (553.3) | 109 (476.4) |
| Small positive exponents first | 124 (454.5) | 15 (583.8) | 0 (601.0) | 110 (477.7) |
| Totient sweep | 256 (161.1) | 256 (212.7) | 142 (494.1) | 125 (475.1) |

At 28 bits the corrected forecast produced certificates on 26 distinct moduli, versus seven under fixed coverage. Using only the known exponent zero produced a similar count. Including the locations of incoming scout reports moved the first repeat earlier on 26 schedules, left it unchanged on 207 and delayed it on 23. At 36 bits only one schedule's first-repeat outcome changed between these two versions.

The corrected forecast produced proper factors in 142, 146, 29 and 78 schedules in the four columns. The corresponding counts for fixed coverage were 88, 14, 0 and 79, and for the totient sweep were 168, 192, 94 and 91. Factors count any verified recovery within the full budget. A return may yield a multiple of the order with a trivial factor-extraction step.

## What the coordinator learned about these numbers

For *N* = *pq* with distinct odd primes, Euler's totient is φ(*N*) = (*p* − 1)(*q* − 1), a multiple of the base-two order *r*. Hence *N* = (*φ(N)/r*)*r* + (*p* + *q* − 1). Whenever *p* + *q* − 1 < *r*, the quotient and remainder on dividing *N* by *r* expose exactly that integer coefficient and that correction. For *p* < *q* < 2*p*, the ratio (*p* + *q*)/√*N* = √(*q/p*) + √(*p/q*) lies between 2 and 3/√2. A training example can therefore suggest an accurate position to test on a new balanced semiprime if the integer coefficient also transfers. The unequal-prime family violates the tight square-root range, and the early-return advantage disappeared there. [Totient product formula](https://dlmf.nist.gov/27.3.E3)

The direct sweep uses the same family structure more simply. For two distinct odd primes, *p* + *q* is even and at least 2⌈√*N*⌉. Visiting even exponents downward from *N* + 1 − 2⌈√*N*⌉ can reach φ(*N*) without knowing the primes. Each diversion searches a full block, and the scheduler can also find a different period multiple. The sweep had the highest certificate count on all three balanced cohorts. The downward sweep and ordinary Fermat factoring both exploit nearly equal factors. Fermat's method needed a median of 34, 305 and 3,552.5 square tests per balanced input, with maxima of 236, 870 and 15,219 respectively. On the unequal family its median rose to 6,892. One square test and one 128-position scout report have different costs. The experiment measures where to send a fixed number of scouts, and establishes no run-time advantage over conventional factoring.

The simulator gives all policies the same per-scout completion clocks. It charges each campaign for the same 76,800 sampled positions. The coordinator's forecast generation, lookup and training costs are additional. A single live run used 100 logical scouts on six local worker processes. On *N* = 8,845,153 the first applied diversion occurred after 58 initial reports, the first verified repeat arrived at report 140, and the campaign recovered a proper factor. Live completion order depends on the machine. [First-return results and all paired schedules](../results/first-return-routing.json) · [Live trace](../results/first-return-live.json)

```sh
python3 experiments/first_return_routing.py --workers 5 --output results/first-return-routing.json
python3 experiments/first_return_routing.py --workers 6 --live --output results/first-return-live.json
```
