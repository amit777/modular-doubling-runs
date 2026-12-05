# Can the observed histogram reveal the height of its unseen tallest-length bucket?

Amit Gupta, with assistance from Codex · December 5, 2026

## Frozen test

Measure the frequency per sampled exponent of the start of a maximal increasing run of each exact length. For an *n*-bit odd modulus, test whether lower buckets forecast 1/*r*, the frequency of the unique *n*-term start in one base-two period *r*. Record both bucket *n* − 1 and the second-longest length that actually occurs. Withhold upper buckets from the curve fits.

Use 32 training and 32 disjoint test moduli at each of 16, 20 and 24 bits. Use 16 new schedules per modulus, with nested budgets of 128, 512, 2,048 and 8,192 independent random exponent samples drawn from 1 through *N*². The primary evaluation stops using a schedule once the scouts have seen a positive return to 1 or repeated the residue of a reported long-run start (at least half the bit length, rounded up). Evaluate the same condition on training and test data. Record the number of surviving schedules and distinct moduli at every budget.

Compare four forecasts. Use the training median of *N/r* as the family-only baseline. For a smooth extrapolation fit a common observation rate per admissible residue to exact-length buckets 2 through ⌈*n*/2⌉, then extrapolate to one admissible residue in the top bucket. For a shape-sensitive estimate, split each sample into two panels and correlate their deviations from the geometric bucket frequencies. Evaluate both a simple finite-population model and a learned version dividing the training roughness scores into four equal-frequency bins and using the median *N/r* in each bin. Measure median multiplicative period error, fraction within a factor of two and success of a 128-position window centered on the estimate in capturing a positive return to 1. Enumerate whole test orbits only for evaluation. Check structural exclusions for bucket *n* − 1 separately.

## Follow-up specified after the histogram fits

Can scouts locate the next-to-longest possible run using two lower-bucket reports? For the same 96 held-out moduli, sample schedules and stopping rules, keep the exponent and residue from starts of lengths 2 through ⌈*n*/2⌉. Where the size of *N* permits a run of length *n* − 1, search these retained reports for *y* ≡ 3*x* (mod *N*). Keep the first observed exponent per distinct residue. Score schedules with a witness, a positive predicted exponent, and two disjoint residue pairs giving different predicted exponents. Compare with directly sighting a run of length *n* − 1, and with detecting an ordinary equal-residue collision in the same retained lower buckets. Report conditional and all-schedule denominators. Verify each claimed witness and period multiple by modular exponentiation. This follow-up uses information the histogram discards.
