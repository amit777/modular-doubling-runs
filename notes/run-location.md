# Locating every long run in a prescribed exponent range

Amit Gupta, with assistance from Codex · December 5, 2026

## The experiment

The output is every exponent in a specified interval at which a maximal increasing run starts and has at least *t* terms. An empty interval of hits is a valid result. Each algorithm receives only the odd modulus, interval and threshold. Prime factors, the period and previously located runs are unavailable to the search.

Use the published 40-bit challenge 600,851,475,143 and a second 40-bit input formed by multiplying 1,000,003 and 1,000,033. Fix the first exponent at *N*² + 12,345 and the interval length at 2²³ for both inputs. Test thresholds 10, 20, 32, 36 and 40. Compare a direct modular scan, a 4,096-bit binary long-division search, and an index built backward from all possible run starts. Cap index construction at 65,536 target/offset pairs before copying it to the workers. Count algebraic work and results separately from wall time. Run each feasible method three times on 14 local worker processes, rotate the method order and include startup, indexing, transfer and result collection. Verify exact equality of the complete exponent lists and check each reported start independently. Use small exhaustive tests for arbitrary interval boundaries.

## Which blocks can the cluster skip?

Write *xₖ* = 2ᵏ mod *N* for the least nonnegative remainder. A maximal increasing run begins at *k* precisely when *xₖ* is odd. Its predecessor is then (*xₖ* + *N*)/2, which is larger. When *xₖ* is even the predecessor is *xₖ*/2. Once a run begins, it contains at least *t* terms exactly when its first *t* − 1 doublings do not wrap around *N*. Thus every possible starting residue belongs to the explicit set

**T = {odd s ≥ 1 with 2<sup><i>t</i> − 1</sup> s < N}.**

Put *B* = ⌊(*N* − 1)/2<sup><i>t</i> − 1</sup>⌋ and *M* = ⌊(*B* + 1)/2⌋. There are *M* candidate residues, some of which may never occur among the powers of two. The algorithm includes them all. It requires no test of reachability and no estimate of their frequency.

1. The coordinator chooses a block width *w*. For each *s* in *T* and offset *j* from 0 through *w* − 1, store *j* under key *s*·2⁻ʲ mod *N*. Successive keys require one modular halving each. Keep all offsets at a key.
2. The workers take disjoint ranges of blocks. Each computes the residue at its first block start by modular exponentiation, then advances by multiplying by 2ʷ mod *N*. One lookup at each block start yields all qualifying offsets. Discard offsets past the right endpoint of the last block.
3. A missing key certifies an entire block empty. A hit identifies the exact exponents inside. Indeed, *xₖ₊ⱼ* = *s* if and only if *xₖ* = *s*·2⁻ʲ mod *N*. For example, with *N* = 35 and a two-term minimum, the block of exponents 4 through 7 is empty. The block 8 through 11 has two starts, at 8 and 10, with remainders 11 and 9.

For an interval of *L* exponents the construction inserts *Mw* target/offset pairs and the workers make ⌈*L/w*⌉ block lookups. The unconstrained width near √(*L/M*) balances these counts when *M* ≤ *L*. The resulting search takes O(√(*LM*)) table operations, plus initialization, worker transfer and output handling. Arithmetic on larger integers costs more. A single index serves additional ranges with the same modulus, threshold and width. The timings below charge it anew each run and copy it to the workers. With the 65,536-pair cap, the program minimizes the count near the continuous optimum among feasible widths. When even width one exceeds the cap, the table is omitted.

The construction extends the earlier backward lookup from observed starts to every admissible odd start. It is a multiple-target application of classical baby-step giant-step. At the bit-length threshold the sole target is 1. Searching successive larger intervals from exponent 1 for its first return then gives the usual square-root order-search scale with an unrestricted table. This connection limits the factoring claim even when many exponents can be skipped. [Prior lookup with incomplete reports](partial-gaps.md) · [Sutherland, §3.2](https://math.mit.edu/~drew/sutherland-phd.pdf#page=49)

## A second method when the list of starting residues is large

Binary long division gives the workers an inexpensive ordered pattern to look for. Write a 1 for a doubling that wraps around *N* and a 0 for a doubling that rises. A run of at least *t* terms starts just after the 1 in the word consisting of a 1 followed by *t* − 1 zeroes. For a current remainder *u*, the quotient of 2ᵇ*u* divided by *N*, written with exactly *b* binary digits, gives the next *b* wrap decisions in order. The remainder continues the stream. This follows by iterating 2*u* = *N*·(wrap digit) + (next remainder). [Korobov, digit patterns in periodic fractions](https://www.mathnet.ru/eng/sm3253)

Each worker begins one step before its assigned interval and reads far enough beyond its end to decide the final candidate. It searches 4,096 digits per division and retains up to *t* − 1 trailing digits across internal chunks. A match crossing a chunk or worker boundary is reported exactly once. This method processes digits throughout the interval. It avoids a Python modular doubling and comparison at every exponent. Its time still grows with the number of digits processed.

## Results in the two fixed ranges

Each row searches 8,388,608 exponents. Times are median seconds across three full runs. The index column counts lookups after construction. A dash means the candidate list alone exceeded the index budget. The packed and direct methods ran at every threshold. All methods that ran returned identical ordered exponent lists.

| Modulus | Minimum terms | Runs | Index lookups | Direct s | Packed s | Index s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 600,851,475,143 | 10 | 8,281 | — | 0.1756 | 0.0762 | — |
| 600,851,475,143 | 20 | 7 | — | 0.1702 | 0.0807 | — |
| 600,851,475,143 | 32 | 0 | 34,380 | 0.1763 | 0.0775 | 0.6782 |
| 600,851,475,143 | 36 | 0 | 8,693 | 0.1955 | 0.0878 | 0.3912 |
| 600,851,475,143 | 40 | 0 | 2,897 | 0.1762 | 0.0791 | 0.0706 |
| 1,000,036,000,099 | 10 | 8,069 | — | 0.1693 | 0.0796 | — |
| 1,000,036,000,099 | 20 | 3 | — | 0.1873 | 0.0765 | — |
| 1,000,036,000,099 | 32 | 0 | 44,151 | 0.1879 | 0.0820 | 0.7155 |
| 1,000,036,000,099 | 36 | 0 | 11,230 | 0.1837 | 0.0784 | 0.5355 |
| 1,000,036,000,099 | 40 | 0 | 2,897 | 0.1718 | 0.0816 | 0.0661 |

At forty terms each index took 2,896 entries to construct. On each input, 2,897 lookups certified the interval empty. At 32 terms the index took 34,160 or 44,270 entries, depending on the input. Building and distributing it made it slower than direct scanning on both inputs despite the smaller probe count. The packed method beat the direct scan on every row. The timing includes a fresh worker pool per search on this 14-core host and excludes cross-method result checking. These two inputs and three timing repetitions establish correctness examples and local timings.

## A range with rare runs in it

The six fixed-range searches at 32 terms or above all found zero runs. We therefore extended the first interval to 268,435,456 exponents for a positive check, after seeing those results. Its width was chosen to span several previously measured periods. The search code still received only the modulus, first exponent, interval width and threshold.

| Minimum terms | Index entries built | Blocks probed | Blocks with hits | Direct s | Packed s | Index s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 36 | 49,149 | 49,156 | 3 | 2.9909 | 0.3035 | 0.7725 |
| 40 | 16,384 | 16,384 | 3 | 2.9160 | 0.3013 | 0.6179 |

The 40-term hits lay 87,023,301, 174,998,636 and 262,973,971 positions from the first exponent. With one lookup per block, workers discarded 16,381 entire blocks and located the exact offset within each of the remaining three. Each hit had starting residue 1. The two gaps both equal **87,975,335**. Since the search covers every exponent and 1 is the only eligible start at this threshold, a gap between consecutive hits certifies the exact period. All three methods agreed on the three exponents at both thresholds.

The packed search was fastest on the extended range. The backward index used only 32,768 table insertions and lookups combined at threshold 40, but paid the cost of creating and copying a Python dictionary of offset lists. Timing and operation counts answer different questions. The cluster skipped most individual exponents even where another implementation finished sooner.

## Choosing a remote exponent from a worker’s report

There is also a direct way to propose a new location when the cluster is free to choose the interval. If a worker reports a small odd remainder *s* at exponent *i*, every integer *h* ≥ 2 with *s*<sup>*h*</sup> ≤ *B* gives a guaranteed qualifying start at exponent *hi*. The proof is the modular power identity together with the odd-start criterion. Two different reports can also be combined by adding their exponents whenever the product of their odd remainders is ≤ *B*.

For example, an observation of remainder 3 at exponent 85 modulo 437 directs a worker to exponents 170 and 255. Their remainders are 9 and 27. They begin runs of six and five terms, respectively. The search can jump directly to both positions without scanning between them. For *s* > 1 there are at most ⌊log(*B*)/log(*s*)⌋ possible positive exponents *h* in this no-wrap construction. The generated reports are algebraically dependent on the pilot observation. An independent match can supply a period multiple, as in the [worked example](../experiments/worked_examples.py). The range timings above exclude these constructed predictions.

## Conclusion

Workers can narrow an assigned range exactly for sufficiently rare runs using the known arithmetic of a run start. Counts from a pilot are unnecessary for that task. The strength of the narrowing depends on the number of admissible remainders, the interval width and the cost of distributing the table. For a range comparable in length to *N* and an *n*-bit modulus, *M* has size on the order of 2<sup><i>n</i> − <i>t</i></sup>. The balanced table-operation count grows on the order of 2<sup><i>n</i> − <i>t</i>/2</sup>. Even the single-target case gives square-root-scale classical work under this model. These results give a reproducible way to locate runs and a limit on this construction’s factoring claim. Whether partial observations can identify a distant interval unusually rich in useful repeats before evaluating it remains open.

The [same-host factoring benchmark](cluster-challenge.md#comparison-with-standard-factoring-and-order-finding) answers the separate end-to-end question. Classical baby-step giant-step recovered the order and factors of the challenge faster than the tested run-marker factorer.

## Reproduction

The code uses the standard library. All measurements used CPython 3.13.12 on a 14-core Mac. The script checks 1,005 small interval/threshold cases against the step-by-step definition, with several internal chunk and index widths for each case. The recorded runs also compare complete lists from independent implementations. The fixed protocol was posted [before measurement](https://github.com/amit777/modular-doubling-runs/commit/b4bd03b). [Fixed-range measurements](../results/run-location-fixed.txt) · [Extended-range measurements](../results/run-location-extended.txt)

```sh
python3 experiments/locate_runs.py --workers 14
python3 experiments/locate_runs.py --workers 14 --modulus 600851475143 --length 268435456 --threshold 36 --threshold 40
```

To list actual exponents using only the chosen search method, supply a modulus, start, length and threshold. The example prints 8 and 10.

```sh
python3 experiments/locate_runs.py --modulus 35 --start 8 --length 4 --threshold 2 --workers 2 --method index
```
