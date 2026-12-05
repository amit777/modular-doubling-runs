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
