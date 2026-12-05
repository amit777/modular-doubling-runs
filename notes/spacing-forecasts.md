# Forecasting a long-run location from repeated spacings

Amit Gupta, with assistance from Codex · December 5, 2026

## Protocol fixed before measuring forecasts

Use the same initial 100 territories, 128-position checkpoints, thresholds, paired event clocks, moduli, seeds and 76,800-position budget as the asynchronous territorial study. Start all scouts in their own territory. Every eight completed reports, fit two separate policies to the most recent 64 qualifying starts. One policy counts the positive distances of at least 128 between pairs of observed starts. The second uses a pair only when its two starts have the same exact run length. Require at least two pairs with four distinct endpoints supporting a distance. Retain up to four distances by decreasing support, breaking ties with the shorter distance.

Each retained distance projects a possible future hit that far before or after each observed start. Vote for unseen checkpoint blocks containing those positions, weighting a vote by the support of its distance. Send at most one other in-flight scout a one-block diversion per update. Reserve the chosen block immediately. The recipient reads the command at its own next checkpoint and then resumes its home search after the diversion. Messages and decisions are asynchronous. Use only exponents and exact lengths for ranking. The arithmetic period, modulus factors and actual outcomes at candidate locations remain unavailable to the policy.

Compare each policy with uniform home coverage. For each diversion, select a blind block from the same territory that was also unvisited when the prediction was made. Record the shadow block's outcome after the search. Count verified hits at specific predicted exponents, checkpoint yield, distinct starting residues, forecasts sent before the first repeated-residue certificate, campaigns obtaining a certificate or proper factor and checkpoint of first certificate. A repeated starting residue at different exponents certifies a period multiple. Check nominated distances by modular exponentiation only as an evaluation diagnostic. Retain empty and failed predictions. Report the two different 24-bit cohorts separately.

## From a statistic to a search assignment

Suppose several scouts return long-run starts, and two distinct pairs are 800 exponents apart. There are four different observed endpoints. The spacing rule treats 800 as a candidate displacement. Each observed start at *k* now votes for *k* − 800 and *k* + 800, provided the prediction lies in the declared range. The length-matched version additionally requires equal run lengths at the two ends of each supporting pair. The evidence is a repeated pattern. A vote does not guarantee a hit.

The coordinator sums the votes within unvisited 128-position blocks and reserves the winning block for a different scout. A single-slot mailbox lets that scout interrupt its home search at the next checkpoint. After this one-block diversion it resumes at its home territory’s next unclaimed block. The coordinator fits after every eight individually completed reports if new qualifying starts have arrived. It can reuse current votes between fits. All 100 scouts are eligible to receive an assignment, including while others have outstanding reports. A fit considers at most 2,016 pairs among the 64 most recently reported starts.

For equal vote totals we choose the lower territory and block indices. A diversion requires another in-flight scout with a subsequent checkpoint and sufficient free blocks in its destination. Previously scanned or reserved blocks cannot be chosen again. The randomly placed shadow comparator draws from other available full blocks of the same territory at issue time; it is scored after the campaign. The verification code counts an exact-position confirmation only when the worker reports a qualifying start at that precise exponent.

## Location forecast results

Each column totals 256 paired campaigns over 32 moduli. The two 24-bit cohorts are disjoint. Each campaign inspects 76,800 exponent positions in every policy. The first observation is a real benefit in finding long-run starts per position searched. On the first 24-bit cohort, only 19 of 256 campaigns produced a length-matched diversion at all. On the separate cohort, 32 did. Thus a substantial part of the aggregate improvement came from a minority of inputs and schedules.

| Routing policy | 20-bit starts | 24-bit starts | Separate 24-bit starts |
| --- | ---: | ---: | ---: |
| Fixed home territories | 19,902 | 4,969 | 5,209 |
| Territorial long-run rate, all scouts interruptible | 19,693 | 4,983 | 5,139 |
| Recurrent spacings | 27,691 | 5,167 | 5,596 |
| Recurrent spacings with equal-length endpoints | **28,663** | **5,225** | **5,750** |

Compared with fixed coverage, the gains for length-matched spacing were 44.0%, 5.2% and 10.4%. Approximate 95% paired bootstrap intervals were [36.5%, 51.2%], [1.3%, 10.3%] and [2.5%, 20.6%], respectively, resampling whole moduli. These percentages measure run yield under a fixed scout-position budget. Coordinator work is additional. The length-matched policy considered 14,712,482 position pairs across the 256 20-bit campaigns, 390,638 in the first 24-bit cohort and 708,496 in the separate cohort. The lower counts on larger inputs reflect the scarcity of reported long runs. [Earlier territorial comparison](territory-scouts.md)

| Length-matched forecast measure | 20 bits | 24 bits | Separate 24 bits |
| --- | ---: | ---: | ---: |
| Blocks sent to predicted locations | 9,180 | 325 | 660 |
| Starts in those blocks | 10,142 | 262 | 586 |
| Starts in matched blind shadow blocks | 1,173 | 9 | 35 |
| Specific exponent predictions | 12,744 | 345 | 694 |
| Exact-position confirmations | 9,922 | 256 | 585 |
| Blocks sent before the first repeated-residue certificate | 192 | 15 | 0 |
| Exact-position confirmations among those early dispatches | 7 | 0 | 0 |

## Does it help discover the cycle?

Most predictions came after the accumulated reports already contained a period multiple. There is a mathematical reason. If a reported separation *d* is itself a multiple of the period, the remainders at the two observed endpoints are equal. A coordinator collecting starting remainders could already certify that multiple at the first such pair, even before a second pair supplies the statistical evidence required here. Other separations can still predict runs, and could in principle expose a first repeat.

We measured the first report at which the exact matcher certified a positive period multiple, using 601 for a campaign that exhausted its 600 checkpoints. On the 20-bit cohort, the length-matched policy obtained that certificate earlier once, later twice and at the same checkpoint (or exhaustion) in the other 253 schedules. **On both 24-bit cohorts it reached exactly the same first-certificate checkpoint as fixed coverage in every paired schedule**, including the cases that never found one. Factor recovery likewise gave 88 versus 88 and 114 versus 114 successful campaigns at 24 bits. At 20 bits the counts were 221 versus 222.

Distinct qualifying residues also reveal what the extra runs represent. At 20 bits, fixed coverage found 12,850 distinct starting residues, summed within campaigns. Length-matched spacing found 12,572 despite its higher total number of starts. At 24 bits the corresponding counts were 4,541 versus 4,541 and 4,468 versus 4,457. This makes location forecasting an experimentally demonstrated use of the scout reports. The tests gave no reliable advantage for finding the first cycle certificate or a factor. The results concern balanced semiprimes, one threshold per bit size and one set of forecast parameters.

## Reproduction

Use the Python standard library. The numerical comparison replays the same per-scout service times under every policy. A separate live run uses the same spacing policy with 100 asynchronous logical scouts and 14 local CPU processes. In ordinary live runs report order depends on the operating system. In the data, per-schedule arrays are ordered as fixed, unmarked spacing and equal-length spacing. A null first-repeat report denotes budget exhaustion. [Source](../experiments/spacing_forecasts.py) · [Paired results](../results/spacing-forecasts.json) · [Live example with predicted and confirmed exponents](../results/spacing-forecasts-live.json)

```sh
python3 experiments/spacing_forecasts.py --output results/spacing-forecasts.json
python3 experiments/spacing_forecasts.py --live --output results/spacing-forecasts-live.json
```
