# Can a character from number theory direct modular-doubling scouts?

Amit Gupta, with assistance from Codex · December 5, 2026

## Fixed test

Use the 96 previously selected 16-, 20- and 24-bit balanced semiprimes in the [iterative histogram experiment](iterative-tail.md). Compare two interleaved paths through the same exponent region, one visiting even exponents and the other odd exponents. Each path gets the same number of modular probes. The outcome is the expected number of qualifying maximal-run starts per probe for a uniformly placed pair of paths. Obtain the exact expectation by enumerating the full cycle only for scoring.

For a threshold *t*, list the positive odd starts *s* with 2<sup>*t* − 1</sup>*s* < *N*, discarding nonunits. If the Jacobi symbol of 2 modulo *N* is −1, count how many candidates have each sign. Route to the parity with the larger count, randomizing ties. Otherwise choose uniformly between the paths. Compare with blind allocation and with always choosing even when the parity filter applies. Test the ordinary threshold ⌈*n*/2⌉ and the rare threshold *n* − 3, where *n* is the bit length. Repeat with remainder 1 removed from both forecasts and scoring. Use threshold *n* with remainder 1 included as an exact sanity check.

Also draw 4,096 independent uniform exponents from 1 through *N*² in each of eight seeded pilot schedules per modulus. Update the candidate sign shares using four pseudo-observations split in proportion to the candidate counts, then add the qualifying pilot hits of each parity. Route to the resulting majority. Compare with the pilot majority alone. Report the cost of these observations separately. No pilot gets the period or target factors. Average the per-probe rates giving each modulus equal weight. Use paired bootstrap intervals by modulus within bit sizes. The comparison addresses hit yield on small inputs. A parity score by itself assigns identical scores to contiguous windows of the same even width.

## How the Riemann hypothesis enters the question

Levent Alpöge announced the Claude-assisted formalization on November 20, 2026. The Lean FRO and Mathlib Initiative subsequently certified the Riemann hypothesis statement and its proof. The development also covers the generalized hypothesis for Dirichlet L-functions. Michael Rubinstein's exposition describes the role of weighted prime-power sums and estimates for Dirichlet characters. Those estimates concern the distribution of primes. A scout needs the count of exponents *e* in its particular window for which 2ᵉ modulo a fixed composite *N* lies in a small set. Even though 2ᵉ is a prime power, the prime-power sums in the proof aggregate many bases, and supply no local estimate for that fixed-base sequence in the accounts we examined. [Alpöge's announcement](https://alpo.ge/remark.pdf) · [Independent verification statement](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/) · [Rubinstein's guides and checks](https://math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/)

A related tool does distinguish two search paths. Write χ(*x*) for the Jacobi symbol of *x* modulo *N*. Multiplicativity gives **χ(2ᵉ mod *N*) = χ(2)ᵉ**. For *N* congruent to 3 or 5 modulo 8, χ(2) = −1, so sign +1 identifies even exponents and sign −1 identifies odd exponents. Otherwise χ(2) = +1 and every orbit member has sign +1. The symbols are computable from *N* by quadratic reciprocity without knowing its factors or the period. This classical identity works independently of RH. It extends the [filter for the adjacent bucket](top-bucket.md) to a routing comparison across all candidates for a threshold. [NIST definition and identities for the Jacobi symbol](https://dlmf.nist.gov/27.9)

For example, modulo 141 a run of at least five terms must start at an odd remainder below 141/16. The candidates are 1, 3, 5 and 7. The remainder 3 is a nonunit. The others all have symbol +1, while 2 has symbol −1. Therefore every qualifying run starts at an even exponent. The actual orbit reaches 7 at exponent 12. The sign rule also admits 5, which is absent from the orbit. If candidates occur on both sides, the **prediction** is that the side with more candidates will produce more hits. The parity for each individual candidate is exact, but orbit membership and the relative sizes of the two occupied lists can differ from that prediction.

## Expected hits per million modular probes

Of the 96 moduli, 46 admitted the parity split (21 at 16 bits, 11 at 20 bits and 14 at 24 bits). The rates include the other 50 moduli with blind assignment. Each modulus gets equal weight. The reference even policy always chooses even on the same 46 moduli. One probe samples one exponent along the selected path. The following are exact expectations over starting phase for each fixed path, with the feedback policies additionally averaged over eight finite pilot campaigns.

| Target | Blind | Even control | Candidate sign counts | Pilot alone | Sign counts plus pilot |
| --- | ---: | ---: | ---: | ---: | ---: |
| At least half the bit length | 1,835.36 | 1,913.63 | 1,905.36 | 1,911.67 | 1,919.09 |
| Within three terms of the maximum (length ≥ *n* − 3) | 148.19 | 217.07 | 194.04 | 203.09 | 212.56 |
| Half length or longer, excluding the start at 1 | 1,717.72 | 1,735.61 | 1,752.72 | 1,779.90 | 1,783.41 |
| Length ≥ *n* − 3, excluding the start at 1 | 30.55 | 39.05 | 42.70 | 38.36 | 42.80 |
| Maximum length | 117.64 | 178.02 | 178.02 | 164.13 | 178.02 |

For the rare target excluding 1, sign counting gained **39.8%** over blind assignment (paired 95% bootstrap interval +11.1% to +64.0%). That is about **12 extra hits per million probes** in this small-input mixture. The respective gains were +44.6%, +1.0% and +13.5% at 16, 20 and 24 bits. At the usual half-length threshold the gain was 3.8% including 1, or 2.0% excluding 1 (interval −1.2% to +5.2% for the latter). Including 1 in the rare target favored the even control, which exceeded the candidate-count and updated policies. The maximum-length row checks the exact doubling of hit probability on each of the eligible moduli, where the period is even.

For feedback, a report contributes the parity of each qualifying start. Four prior counts in total are split according to the sizes of the two candidate lists. The coordinator adds the new observations and chooses the larger resulting count. A tie assigns each path probability one half. Rare hits provide little opportunity to revise this forecast in a 4,096-probe pilot. In the rare, non-1 case the updated result rose only from 42.70 to 42.80. The pilot probes are additional work unless these reports have already been collected.

Two 128-position contiguous windows each contain exactly 64 exponents of each parity. A parity-only model therefore gives them equal scores. To use the result, scouts traverse every other exponent in a territory, advancing their residues by multiplying by four modulo *N*. The model chooses a path, and still leaves the territory's absolute location undetermined.

The upper bound on candidate setup is eight Jacobi evaluations for the *n* − 3 threshold, since every candidate is odd and below 16. At the half-length threshold the list can grow on the order of √*N*. Encountering a nonunit can itself expose a divisor by a gcd. The yield comparison gives no timing credit for factoring and excludes setup cost. We measured marker discovery rather than time to a first repeat or a factor.

## Independent modulus check

After scoring the original comparison, we applied the same five policies and cutoffs to 96 different previously published balanced semiprimes, using the repository's second window-transfer cohort. The lists are disjoint. Forty-nine inputs admitted the parity rule. For runs of length ≥ *n* − 3 excluding 1, the expected hits per million were **26.89 blind, 32.75 even, 32.95 by candidate sign, and 32.95 after updating**. The sign rule's gain over blind choice was 22.5%, with a 95% bootstrap interval of −8.2% to +53.3%. At the ordinary half-length threshold excluding 1, the gain changed from +2.0% in the first group to −0.5% here. The replication gives little evidence that enumerating the signs beats the cheap even-path control across this family. The single-target parity restriction remains exact wherever it applies.

```sh
python3 experiments/character_routing.py --workers 8 --output results/character-routing.json
```

The output includes candidate counts by sign, true orbit counts by exponent parity, average routing decisions and per-modulus yields for all five targets. Confidence intervals resample whole moduli 2,000 times, stratified by bit length. The schedules reuse the published modulus lists with independent pilot seeds. [Results](../results/character-routing.json) · [Experiment code](../experiments/character_routing.py)
