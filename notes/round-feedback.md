# Updating the scouts after each round

Amit Gupta, with assistance from Codex · December 5, 2026

## Comparison fixed before measurement

Use one coordinator and 14 persistent local scout processes. Compare three policies on the same pilot, exploratory exponents and fallback windows. In the frozen policy, all search locations can be determined from the pilot alone. The exploration-only policy adds the independent scout samples from each completed round. The full-feedback policy also adds the first residue and every qualifying start from every assigned search window. The coordinator waits for every report from round *j* before assigning disjoint ranges for round *j* + 1.

Each scout supplies four independent exploratory exponents and searches one 512-position window per round. Start with a common pilot, then dispatch four search rounds. The minimum run length is half the modulus bit length rounded up. Keep one reference window per scout from the pilot. Score up to four unused distant windows reachable by the inverse-multiplier rule. Send the scout to the highest scoring option if it contains any qualifying starts. Otherwise use its prespecified fresh fallback. Each policy sees only observations it has earned at the time of the update.

Use the 32 previously studied balanced semiprimes at each of 20 and 24 bits from the fresh cohort, four new schedules per modulus. Count starts found in the four dispatched rounds, distinct starting residues, verified factors from repeated qualifying residues, and the coordinator's ratio tests. The first dispatched round must agree across policies. Ground-truth checks compare predicted offsets with the scout's actual observations. The primary comparison is full feedback against the frozen pilot at equal scout work.
