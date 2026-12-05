# Increasing runs in modular doubling

**Amit Gupta**, with assistance from Codex · December 5, 2026

Amit Gupta’s proposal was inspired by the way Shor’s quantum order-finding algorithm finds the cycle length of modular exponentiation. Repeatedly double 1, keeping only the remainder modulo an odd number. The rising stretches have a simple structure. Can observations of their lengths tell another computer which exponents to search for a useful repeat? This repository documents the proposal, the elementary proofs, and experiments on small composites and the public RSA-100 challenge number.

## Can the cluster narrow its search?

**Yes, for a specified exponent range.** To find a rising run of at least *t* terms, workers need only consider starts whose remainder is odd and smaller than *N*/2<sup><i>t</i> − 1</sup>. The coordinator can work backward from those candidates and tell, from one lookup, exactly which offsets in a block contain a qualifying start. An empty lookup eliminates the whole block. When the candidate list is large, workers can instead locate starts by searching chunks of binary long division.

On a range of **268,435,456 exponents**, the 14-worker index built 16,384 entries and tested 16,384 blocks. Only three contained a forty-term run. Their spacing gave the exact period **87,975,335**. Direct scanning confirmed every hit. In elapsed time, the packed-digit search took **0.301 s**, the index **0.618 s**, and direct scanning **2.916 s**. At the maximum run length there is one admissible remainder and the index specializes to classical baby-step giant-step. The evidence supports precise run location and reduced reporting. A faster general factorization algorithm remains unestablished. [Proof, complete results and reproduction commands](notes/run-location.md)

## Which distant window should a scout visit?

The coordinator can first rule out entire territories. For runs within three terms of the modulus's bit length, a compact reverse lookup certified **3,796 of 6,400 territories empty**, preserving every qualifying start. The exact lookup cleared all 4,664 empty territories. Sampling a quarter of each territory and treating silence as an exclusion would have lost 1,403 of 2,937 starts. Among territories retained by the compact screen, visiting the one with the most flagged tiles first found 1.05 starts on average versus 0.81 under blind choice. The normal scout command now supports this search. [Proof, live territory map, timings and commands](notes/territory-exclusion.md)

Finite Ramanujan sums provide a separate statistical test for repeating exponent patterns. Across 1,536 held-out choices they gave no measurable improvement in ranking contiguous territories. For windows spanning complete periods of all tested sums, every score tied exactly. [The −1/12 question, finite sums and routing results](notes/ramanujan-territories.md)

We also tested the direction in which the Riemann zeta function passes through its first eight zeros on the critical line. Using the crossing angles and feedback from 20 pilot territories changed ordinary long-run yield by −0.08% on 96 moduli and +0.07% on 96 more. Shuffling the angles gave comparable results. [Crossing geometry, paired controls and code](notes/zeta-directions.md)

In a follow-up with 1,536 scout schedules, early long-run reports also ranked candidate divisors 3, 5 and 7 near chance. Parity has a measurable benefit where arithmetic fixes an exponent class. Across 64 inputs it saved 29.7% of reverse-lookup entries. On our published six-worker example the compact search took about 96 ms with or without parity, while the exact lookup fell from 199 to 86 ms. [Divisor test](notes/ramanujan-territories.md#can-the-reports-reveal-a-small-divisor-before-the-first-repeat) · [Parity timings and controls](notes/territory-exclusion.md#how-much-did-parity-itself-save)

An arithmetic rule can sometimes direct a scout to every other exponent in a territory. For runs within three terms of maximum length, excluding the start at 1, selecting the parity with more candidate remainders raised expected hits per million probes from 30.55 to 42.70 on 96 moduli. On 96 more it raised expected hits from 26.89 to 32.95, close to 32.75 for a simple even-exponent control. Equal-width contiguous windows receive identical parity scores. [Connection to the AI-assisted Riemann hypothesis proof, parity experiment and controls](notes/character-routing.md)

Scouts can use a relation between two sampled remainders to score several unvisited windows exactly. On fresh 20-bit inputs, 128 scouts offered a choice in 475 of 512 schedules. Dispatching a worker to the richest available window gave 584 long runs in total, versus 273.92 expected from blind choice among the same options. On 24-bit inputs, increasing the scout count from 32 to 256 raised the number of schedules with a choice from 1 to 495. The coordinator paid for 32,896 pair tests per schedule at the larger budget. [Arithmetic rule, scout scaling and RSA-100](notes/transfer-windows.md)

The multi-round prototype waits for every scout’s report, updates the shared relationships, and sends each scout a fresh disjoint search window. On 24-bit inputs, four rounds with 14 scouts found 1,707 long-run starts under full feedback, 1,673 using only fresh exploratory reports for updates, and 967 with the plan frozen after the pilot. Full feedback used about sixteen times the coordinator ratio tests of the frozen plan. [Update protocol, controls and results](notes/round-feedback.md)

We also split the entire candidate period range into 100 equal territories and let the coordinator interrupt scouts at 128-position checkpoints. A live test withheld one scout’s first report until another scout had switched territories. Directing scouts toward territories with high observed long-run rates changed yield by −1.05%, +0.28% and −1.34% across three cohorts. Uniform coverage remains a sensible default when territorial counts are the only signal. [Asynchronous territory experiment and interruption traces](notes/territory-scouts.md)

Repeated spacings gave a more informative statistical signal. Scouts returned the positions and lengths of long runs. When two disjoint pairs of equal-length runs had the same spacing, the coordinator used it to forecast specific unvisited exponents. This raised run yield by 44.0% at 20 bits, 5.2% at 24 bits and 10.4% on a separate 24-bit cohort. On both 24-bit cohorts, the first verified cycle repeat still occurred at exactly the same checkpoint as under fixed coverage in every campaign. [Forecast method, shadow controls and first-repeat results](notes/spacing-forecasts.md)

A separate experiment asked whether shorter runs predict an unseen histogram bucket. Sixty-four scouts reduced count-estimation error, though the ten-term bucket was absent from some entire cycles. Selecting a window from its neighboring histogram gave 304 ten-term starts versus 281.5 expected by blind choice. The estimated location advantage was small and uncertain. [Histogram, held-out predictions and raw observations](notes/scout-histograms.md)

**Can the histogram reveal the period?** Amit observed that the longest run starts exactly once per period, so its frequency per exponent is the reciprocal of the period. The bucket one term shorter can only start at remainder 3, giving it exactly the same frequency whenever it exists. Across 96 held-out moduli that bucket was present six times. Fitting the shorter bars gave unreliable estimates of the period. Keeping the individual remainders gave the coordinator a way to locate the rare run. In 22 of 31 eligible searches on the two 24-bit inputs where the bucket existed, two shorter-run reports located a positive exponent reaching 3. Direct sampling found it in zero of those searches. [Proof, histogram figure, controls and reproducible results](notes/top-bucket.md)

**Does the shape emerge as the scouts report?** On 96 additional held-out inputs, the coordinator updated a library of candidate tails using only shorter-run counts. At 20 bits, after 32,768 probes the average share of long-run probability assigned to the wrong lengths fell from 15.05% for the fixed forecast to 12.36%. The updates also helped at 16 bits. At 24 bits the error stayed near 13.8%, and local forecasts gave no reliable advantage in choosing the next window. Keeping each block's span, short counts and total run count gave a different benefit. At 24 bits those reports reconstructed 541 of the 554 long runs inside scanned blocks exactly. [Iterative forecasts, figure and scout experiments](notes/iterative-tail.md)

A separate first-return experiment compared seven rules for interrupting 100 scouts. On balanced 28-bit semiprimes, a period forecast trained on smaller numbers found a verified return in 202 of 256 searches, compared with 15 under fixed coverage. The same forecast using only the known starting exponent succeeded 204 times. A direct search near Euler's totient succeeded in all 256. The trained rule's advantage disappeared on 24-bit inputs with more unequal prime factors. [First-return comparisons and live interrupt trace](notes/first-return-routing.md)

![Exact run lengths in scout and test windows, with a complete-cycle example](diagrams/scout-histograms.png)

## Papers

| Audience | Paper | Editable source |
| --- | --- | --- |
| General readers | [Can a run of rising numbers help us find a factor?](output/pdf/rising-remainders.pdf) | [Standalone HTML](output/papers/rising-remainders.html) |
| Mathematicians | [Increasing runs in modular doubling as markers for classical order finding](output/pdf/modular-doubling-order-finding.pdf) | [Standalone HTML](output/papers/modular-doubling-order-finding.html) |

The HTML files can be edited in a text editor and printed to US Letter PDF from a browser. The PDF editions are dated research notes.

![One complete cycle of doubling modulo 35, with rising and falling steps distinguished](diagrams/cycle-35.svg)

## What was tested

Workers visited eight blocks of 16 exponents per schedule. All rules saw the same positions. For the quarter-bit-length threshold, recognizing small perfect powers yielded 2,999 verified factorizations, compared with 2,933 from matching equal residues. The unfiltered exact matcher yielded 3,757 and sent about 14.5 times as many reports. Each count is out of 12,624 schedules on 789 distinct small semiprimes. A follow-up tested a frequency-based rule for choosing later blocks. It yielded 2,874 verified factors compared with 2,933 under random placement on the original schedules, and 155 compared with 157 on a separate 17–20-bit sample. Whether another scheduling rule can reduce total work remains open. [Study design, controls, and an exact formula for block coverage](notes/block-placement.md)

## Reproduce the results

From the repository root, run the following with Python 3.9 or later. The programs use only the standard library. The reported counts were reproduced with CPython 3.13.12.

```sh
python3 experiments/worked_examples.py
python3 experiments/compare_run_matches.py
python3 experiments/test_block_placement.py
```

| Reported positions and match rule | Full-budget reports | Schedules with a period multiple | Schedules with a factor |
| --- | ---: | ---: | ---: |
| Every position, exact | 1,615,872 | 5,237 | 3,757 |
| Half-length, exact | 12,418 | 2,137 | 1,522 |
| Half-length, powers | 12,418 | 2,169 | 1,544 |
| Quarter-length, exact | 111,722 | 4,076 | 2,933 |
| Quarter-length, powers | 111,722 | 4,170 | 2,999 |

Thresholds are rounded up. A schedule can yield a valid multiple of the period while the base-two factor extraction gives a trivial divisor. Every counted factor was checked by division.

## Working notes and figures

- [Prior-art investigation and its limits](notes/prior-art.md)
- [Original working note](output/pdf/increasing-runs.pdf)
- [One cycle for 35](diagrams/cycle-35.svg)
- [Two reports give a factor of 437](diagrams/two-reports-437.svg)

![Two workers report residues 3 and 27 modulo 437, yielding an exponent difference of 198 and a factor of 23](diagrams/two-reports-437.svg)

## Partial observations and a cluster challenge

With some runs missing, a coordinator can still recognize a return to any retained run from the first residue of a proposed block. For block widths no greater than the run-length threshold, each distinct retained start covers a disjoint set of starting phases. [Proof, short-gap estimator, and paired experiments](notes/partial-gaps.md)

A 14-process run recovered the exact period 87,975,335 for the Project Euler target 600,851,475,143 and verified its factorization as 71 × 839 × 1,471 × 6,857. The ordinary half-period step was unavailable for this odd order. [Certificate, divisor checks, and timing comparison](notes/cluster-challenge.md)

```sh
python3 experiments/partial_gap_search.py
python3 experiments/cluster_factor.py --workers 14 --method lookup
python3 experiments/cluster_factor.py --workers 14 --method scan
```

The [same-host comparison with trial division, GNU factor and baby-step giant-step](notes/cluster-challenge.md#comparison-with-standard-factoring-and-order-finding) times complete factorizations. The closest order-finding control recovered the period and factors in 41.6 ms using 14,505 distinct table keys. The 14-worker search took 171.2 ms.
