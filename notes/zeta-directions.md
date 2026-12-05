# Can the direction at a zeta zero tell a scout where to search?

Amit Gupta, with assistance from Codex · December 5, 2026

At the first eight zeros above the real axis, the curve traced by the Riemann zeta function passes through the origin heading upward every time. We tested whether the precise angles can help a coordinator choose the richest of four unvisited exponent territories. With feedback from earlier territories, ordinary long-run yield changed by −0.08% on the first 96 moduli and +0.07% on 96 different moduli. The angles offered no reproducible advantage over shuffling them among the zeros. [Numerical results](../results/zeta-directions.json)

## What crosses, and in what direction?

The input moves up the critical line as $s=1/2+it$. Its image traces a curve in the complex plane. At a simple zero $\rho=1/2+i\gamma$, that curve passes through the origin with velocity $i\zeta'(\rho)$. We measured the angle of that velocity counterclockwise from the positive real axis. At the first eight zeros the angles are approximately 99°, 77°, 109°, 59°, 123°, 73°, 78° and 127°. [LMFDB zero data](https://www.lmfdb.org/zeros/zeta/) · [Computed heights and angles](../results/zeta-directions.json)

There is also an up-or-down crossing in a real graph. Hardy's real-valued function satisfies $Z(t)=e^{i\theta(t)}\zeta(1/2+it)$. Differentiating at a zero gives $i\zeta'(\rho)=e^{-i\theta(\gamma)}Z'(\gamma)$. The height therefore determines the tangent line through the origin, and the sign of the real slope selects a direction along it. Through consecutive simple zeros, the real slopes alternate in sign. Neither the height nor the slope uses the modulus a scout is searching. [NIST definition of Hardy's function](https://dlmf.nist.gov/25.10.E1)

Two small semiprimes illustrate why the modulus matters. Look for a maximal rising run of at least four terms starting at an exponent in 1–16 or 17–32. Modulo 143, only the second territory contains a start, at exponent 28 with remainders 3, 6, 12, 24. Modulo 247, only the first territory contains a start, at exponent 8 with remainders 9, 18, 36, 72. Both moduli have eight bits and are congruent to 7 modulo 8. A rule using only the crossing angles and those exponent coordinates assigns the same rankings to both examples.

## How we turned an angle into a territory score

The classical explicit formula for weighted prime counts contains terms proportional to $x^\rho/\rho$, whose oscillation uses $\gamma\log x$. Substituting the scout's unreduced value $x=2^e$ gives frequency $\omega=\gamma\log 2$ per exponent. We used the crossing angle as a proposed phase shift and chose the following bounded score. This introduces a modeling assumption. The classical formula counts prime powers across bases and does not give this score for a modular orbit. [KTH notes on the explicit formula, Lecture 8](https://www.math.kth.se/math/GRU/2008.2009/SF2724/primenumbers.pdf)

$$
S(I)=\sum_{j=1}^{8}\frac{1}{|\rho_j|}
      \sum_{e\in I}\cos\!\big(e\gamma_j\log 2+\arg(i\zeta'(\rho_j))\big).
$$

Each modulus supplied 100 consecutive territories of equal width $W=\lfloor(N-1)/100\rfloor$, starting at exponent 1. We omitted the remaining fewer than 100 positions at the far end. Each of eight seeded schedules used the counts from 20 randomly chosen pilot territories, then divided the other 80 into groups of four. Each policy chose a territory from each group. There were 15,360 held-out choices per cohort. Territories recur across schedules. Within each schedule pilot and evaluation exponents are disjoint, though they can share an unknown cycle phase. Factors and orders were withheld.

The fixed policy always selected the largest score. The feedback policy measured the sign of the association between pilot scores and observed counts, then selected high or low scores accordingly. Zero association or tied scores received the expected yield of a uniform tie break. Two controls received the same pilot feedback and the same zero heights and weights. One set every angle to zero. The other permuted the eight angles with a fixed random seed. Blind selection gives the mean true count of the four candidates. The outcomes measure yield in the selected territories, excluding the cost of scanning the pilot.

## Results

The primary target was a run of at least half the modulus bit length, rounded up. A second test sought runs within three terms of maximum length. Both included the starting remainder 1. Percentages compare total found starts. The 95% intervals use 2,000 paired bootstrap draws of entire moduli within bit size, keeping all schedules for each modulus together.

| Comparison | Target | First cohort, gain (95% interval) | Replication, gain (95% interval) |
| --- | --- | ---: | ---: |
| Fixed angles vs blind | Half length | −0.11% (−0.67%, +0.44%) | +0.27% (−0.24%, +0.84%) |
| Angles with feedback vs blind | Half length | −0.08% (−0.55%, +0.43%) | +0.07% (−0.32%, +0.45%) |
| Angles with feedback vs shuffled angles with feedback | Half length | +0.11% (−0.29%, +0.55%) | −0.10% (−0.45%, +0.22%) |
| Fixed angles vs blind | Near maximum | +0.62% (−0.53%, +3.77%) | +0.48% (−2.09%, +3.13%) |
| Angles with feedback vs blind | Near maximum | +0.25% (−0.82%, +2.57%) | −0.30% (−2.25%, +1.73%) |

There was room to improve. At half length, choosing the actual richest territory after seeing all four counts would have gained about 21% and 20% on the two cohorts. The saved results include every policy and both controls. [Per-modulus totals and paired comparisons](../results/zeta-directions.json)

## What could make a frequency useful?

Two cancellations clarify what a future predictor would need to capture. First, a unit-amplitude wave with frequency $\omega$ has mean over a whole territory bounded in magnitude by $1/(W|\sin(\omega/2)|)$ whenever $\omega$ is not a multiple of $2\pi$. This follows from the geometric series for $\exp(i\omega e)$ and holds for every crossing angle. For these eight waves, dividing the territory score by $W$ and the sum of the weights gives an absolute bound of $1.276/W$. Small score differences can still rank territories correctly, which is why we measured observed yield directly.

Second, a qualifying start reappears after the unknown order $r$. Its successive occurrences contribute phases $1,e^{ir\omega},e^{2ir\omega},\ldots$ relative to the first. Over $K$ cycles their average has magnitude at most $1/(K|\sin(r\omega/2)|)$ when the denominator is nonzero. A wave can stay aligned over many repeats if its frequency is close to a multiple of $2\pi/r$. Changing its crossing angle rotates every term by the same amount and leaves their alignment unchanged. A productive follow-up would need evidence, available before routing, that a frequency tracks the orbit of the particular modulus. The exact exponent-parity rule demonstrates such a connection in the cases where it applies. [Parity rule and measurements](character-routing.md)

The experiment covers the first eight zeros, this mapping onto exponents, and these territory widths. Reproduction uses Python with mpmath 1.3.0. [Experiment code](../experiments/zeta_directions.py)

~~~sh
uv run --with mpmath==1.3.0 python experiments/zeta_directions.py --output results/zeta-directions.json
~~~
