# Choosing a distant window from two earlier observations

Amit Gupta, with assistance from Codex · December 5, 2026

## Fixed comparison

The primary outcome is the number of qualifying run starts in one chosen 512-position window. The threshold is half the bit length rounded up. Sample 32 balanced semiprimes without replacement at each of 12, 16, 20 and 24 bits, with 16 schedules per modulus. The largest cohort is the transfer check. Give each schedule 128 distinct scout exponents drawn from 1 through *N*² and the known pair (0, 1). Use the same settings at every size.

Look for two scouts whose residues differ by a signed multiplier from ±3, ±5, ±7, ±11 or ±13. A match gives a displacement *h* with 2ʰ equal to the multiplier modulo *N*. Index a separate 512-position reference window by remainder and parity. Score up to four disjoint translated windows using this index. For each signed multiplier consider increasing positive displacements, select at most one and require a displacement of at least 512. Consider smaller absolute multipliers first, positive before negative. Choose the window with the most predicted starts, breaking ties by that order.

Compare the chosen count with the exact average over uniform choice from the same eligible windows and with one independent randomly placed distant window. When scouting offers no displacement, all rules use the independent window. Verify the complete predicted locations by direct enumeration after choosing. Report how many schedules had any choice, count the setup and ranking work, and distinguish schedules in which simple scout relations already certified a period multiple. The search receives the modulus alone. Known factors serve only to construct the benchmark cohort.

## Follow-up fixed after the first comparison

The forward rule offered a choice on 95 of 512 schedules at 16 bits, one at 20 bits and zero at 24 bits. Try the inverse direction with the same 128 scouts and 512-position reference window. For every pair of scouts compute the signed remainder *m* of their residue ratio. Admit an odd magnitude from 3 through 2<sup><i>t</i> − 1</sup>. Such a multiplier times any eligible starting remainder is smaller than *N*. This permits an exact inverse query in a single numeric interval with a divisibility test. Try up to four disjoint backward shifts, preferring the smallest absolute multipliers. This rule spends up to 8,256 ratio products per schedule to widen the set of available windows.

Compare both rules on 32 fresh moduli at each of 16, 20, 24 and 28 bits with 16 schedules each. Keep the outcomes, budgets and blind and independent controls from the first test. Count template records examined to score inverse queries. Record simple period certificates already present in the scout data. The blind control for each rule draws from that rule’s own candidate windows. The independent window is common to both rules. After the small study, run the identical budgets on the public RSA-100 modulus as a scale check.
