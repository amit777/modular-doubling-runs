# A 14-process search on 600,851,475,143

Amit Gupta, with assistance from Codex · December 5, 2026

The public challenge asks for the largest prime factor of 600,851,475,143. The cluster recovered all four factors: **71 × 839 × 1,471 × 6,857**. Its verified base-two period is **87,975,335**. The program starts from the modulus and public experiment settings. It receives no prime factor or order as input. [Project Euler, problem 3](https://projecteuler.net/problem=3)

## Search performed on the host

The host reported 14 physical and 14 logical CPUs. The simulation spawned 14 separate Python processes and a coordinating parent. The OS scheduled the processes; no CPU affinity was assumed. This is shared-host parallelism. Timings include process startup, message transfer, search and result verification inside the program, with no network between workers.

1. Each worker started at a seeded, widely separated exponent, computed its first modular power and scanned 8,192 consecutive positions. The 40-bit modulus gives a ten-term threshold. The pilot visited 114,688 positions and reported 122 long-run starts. Together with the known start at 1, these supplied 123 distinct anchors.
2. The parent expanded each anchor backward by zero through 127 steps. The resulting table contained 14,505 distinct keys, after overlaps. It was broadcast to all workers. In a new absolute-exponent band each worker tested starts of adjacent 128-position blocks, advancing the residue by multiplication by 2¹²⁸ modulo the target. Each worker stopped at its first return or a limit of 262,144 blocks.
3. All 14 workers found a return. In total they tested 767,364 block starts. Their blocks represent 98,222,592 positions. Only the start of each probe block was looked up by this method. A direct scan with the same anchors, seeds, bands and stopping blocks examined 98,221,834 probe residues. Both methods produced the same complete factorization.

One actual report was residue 169,760,797 at pilot exponent 4,954,929,173,956,426,487,260,054. A probe beginning at 5,098,701,494,955,309,176,445,032 returned to it 52 positions later. The difference, 143,772,320,998,882,689,185,030, was verified by modular exponentiation before being used.

## How an odd period yielded factors

We checked each worker’s positive exponent difference *D* for 2ᴰ ≡ 1 modulo the target. We took the gcd of the 14 certificates and removed prime divisors up to 1,000 whenever the reduced exponent still gave 1. On this target the resulting exponent factors completely as

**87,975,335 = 5 × 7² × 419 × 857.**

For each distinct prime divisor *p* in that product, raising 2 to the exponent 87,975,335/*p* does not give 1 modulo the target. Together with 2⁸⁷⁹⁷⁵³³⁵ ≡ 1, these checks certify the exact order.

The order is odd. We therefore used gcds for divisions by odd prime powers instead of a single halfway step. For example, gcd(2²⁰⁹⁹⁶⁵ − 1, 600,851,475,143) = 716,151,937, and dividing the target by this gcd gives 839. Intersecting such gcd divisors split the target into four pieces. We verified each piece was prime by trial division through its square root and verified their product. The bounded divisor postprocessing need not split every odd composite. For the broader problem of factor recovery from order information, see [M. Ekerå, On completely factoring any integer efficiently in a single run of an order-finding algorithm](https://arxiv.org/abs/2007.10044).

## Timing and comparison

Five paired repetitions alternated which implementation ran first. The median elapsed time on this host was 0.153 seconds for backward lookup and 1.568 seconds for the direct scan. Lookup times in seconds were 0.158, 0.168, 0.144, 0.151 and 0.153. Scan times were 1.534, 1.568, 1.624, 1.575 and 1.551. Each run used the same 14-process schedule. The speed comparison applies to these two implementations of the same return search. The expanded table costs more memory and is copied to each worker. A separate ordinary trial-division check factored this particular input in 738 divisibility tests because it has small prime factors.

To reproduce on Python 3.9 or later (measured on CPython 3.13.12):

```sh
python3 experiments/cluster_factor.py --workers 14 --method lookup
python3 experiments/cluster_factor.py --workers 14 --method scan
```

Defaults select seed 20261205, pilot size 8,192 per worker, probe width 128, and cap 262,144 probes per worker. The program reports exhausted budgets and can return incompletely split pieces on other inputs. Use `--help` for the options. [What incomplete marker reports can establish](partial-gaps.md)

## Comparison with standard factoring and order finding

The same host factored the target ten times with each method. The clock covered a fresh command from launch to exit, including Python imports, multiprocessing and verification where performed. One warm-up per command was excluded. The command order rotated and reversed between rounds. The timings below are the original comparison on CPython 3.13.12 and GNU coreutils 9.12.

| Method | Output | Median ms | Minimum–maximum ms |
| --- | --- | ---: | ---: |
| GNU `factor` | All four primes | 3.581 | 3.298–4.647 |
| Python trial division | All four primes | 38.725 | 37.173–42.750 |
| Python baby-step giant-step | Exact order and all four primes | 41.561 | 40.465–165.562 |
| Python run search, 14 workers | Exact order and all four primes | 171.166 | 163.862–198.644 |

Baby-step giant-step stored 14,505 consecutive powers, matching the number of distinct keys in the run table. Its 6,066th giant probe gave the exact order. In giant step *j*, a hit at baby exponent *i* tests the difference *jK − i*, where *K* is the table size. These differences cover successive intervals of *K* positive integers, so the first interval with a hit gives the order when the order exceeds *K*. The two Python order methods used the same factor-extraction routine. Table cardinality was matched. The cluster copied its table to all workers and collected a certificate from each worker, so peak memory, CPU work and stopping criteria differed. The tiny trial-division timing includes the common Python imports. [Sutherland, *Order Computations in Generic Groups*](https://math.mit.edu/~drew/sutherland-phd.pdf)

This input has four small prime factors. For a large composite with a relatively small unknown prime factor, Pollard rho and the elliptic curve method can exploit the size of that factor. For large unstructured integers, the general number field sieve is the practical classical benchmark and has heuristic subexponential cost. Shor’s algorithm has polynomial cost in the bit length on a quantum computer. This single timing gives no extrapolation to those regimes. [NIST survey](https://dlmf.nist.gov/27.19) · [Shor’s paper](https://arxiv.org/abs/quant-ph/9508027)

Reproduce with `python3 experiments/benchmark_challenge.py`. The driver checks every factor list and includes GNU coreutils when installed. Wall times vary by host and run.
