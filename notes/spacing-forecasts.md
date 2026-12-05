# Forecasting a long-run location from repeated spacings

Amit Gupta, with assistance from Codex · December 5, 2026

## Protocol fixed before measuring forecasts

Use the same initial 100 territories, 128-position checkpoints, thresholds, paired event clocks, moduli, seeds and 76,800-position budget as the asynchronous territorial study. Start all scouts in their own territory. Every eight completed reports, fit two separate policies to the most recent 64 qualifying starts. One policy counts the positive distances of at least 128 between pairs of observed starts. The second uses a pair only when its two starts have the same exact run length. Require at least two pairs with four distinct endpoints supporting a distance. Retain up to four distances by decreasing support, breaking ties with the shorter distance.

Each retained distance projects a possible future hit that far before or after each observed start. Vote for unseen checkpoint blocks containing those positions, weighting a vote by the support of its distance. Send at most one other in-flight scout a one-block diversion per update. Reserve the chosen block immediately. The recipient reads the command at its own next checkpoint and then resumes its home search after the diversion. Messages and decisions are asynchronous. Use only exponents and exact lengths for ranking. The arithmetic period, modulus factors and actual outcomes at candidate locations remain unavailable to the policy.

Compare each policy with uniform home coverage. For each diversion, select a blind block from the same territory that was also unvisited when the prediction was made. Record the shadow block's outcome after the search. Count verified hits at specific predicted exponents, checkpoint yield, distinct starting residues, forecasts sent before the first repeated-residue certificate, campaigns obtaining a certificate or proper factor and checkpoint of first certificate. A repeated starting residue at different exponents certifies a period multiple. Check nominated distances by modular exponentiation only as an evaluation diagnostic. Retain empty and failed predictions. Report the two different 24-bit cohorts separately.
