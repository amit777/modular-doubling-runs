# One territory per scout, with asynchronous statistical feedback

Amit Gupta, with assistance from Codex · December 5, 2026

## Protocol fixed before measuring the outcome

For each odd composite *N*, give 100 logical scouts equal shares of the exponent interval from 1 through *N* − 1, with at most one position of size difference between territories. This interval includes the first positive return to 1. Each scout begins inside its own territory. Start the scans at seeded random offsets to avoid favoring the special exponent 0. A territory has a single shared cursor. Scouts advance through its unseen positions, wrapping once within its boundaries as needed.

A scout reports after every 128 positions and can pick up a new territory then, including one recommended while its current scan is in progress. Each scout gets six checkpoints. The coordinator never waits for a round or for every scout's first report. A positive report triggers an immediate routing decision. Every eighth report also triggers one, so empty scans can affect routing. The threshold is half the modulus bit length rounded up. Only long-run counts and completed exposure by territory may enter the estimates.

The estimated rate for a territory is its observed count plus 256 positions' worth of the pooled rate, divided by its observed positions plus 256. A destination must already have produced a hit. Keep 50 scouts exploring their home territories. At most three scouts may be assigned to any one territory. At a routing decision the coordinator may message one other scout currently scanning. Direct it from a lower estimated rate to a higher one, favoring the largest improvement. A scout finishes its in-flight checkpoint, then switches. No more than one pending message per scout.

Compare the feedback policy with permanent equal allocation. Also score the same final allocation of effort rotated around the territorial map, averaging over all 99 nonidentity rotations. The rotation is an offline control for concentrating effort independent of the intended territory labels. All arms inspect 76,800 positions per campaign. Count starts, distinct residues, and verified period multiples and proper factors from equal starting residues. Run eight paired schedules per modulus on the two 32-modulus cohorts of 20- and 24-bit balanced semiprimes used in the earlier inverse-window experiment. Replicate without tuning on the separate 32-modulus 24-bit cohort. Use a seeded, uneven stream of completion times for paired comparisons. Run the same decision logic with live CPU workers as a separate check of interruption and message handling.

## What happens during a live search

The initial territory with index *j* begins at 1 + ⌊*j*(*N* − 1)/100⌋ and ends immediately before territory *j* + 1. All 100 scouts start with their own territory. They share a cursor for each territory so that, if two scouts work there later, each gets a different block. A scout reports every qualifying start in its block. Routing uses the number of starts and the number of positions inspected. Residues are retained separately for verification.

The coordinator reads completed reports as they arrive. It can put a new territory into a different scout’s mailbox while that scout has a checkpoint in flight. The recipient finishes at most the remainder of those 128 positions before reading the message and changing course. It has no obligation to finish its territory or wait for any peer. A cap of three accounts for both active assignments and incoming reservations. The statistical rule can also leave everyone on their current paths. Every campaign stopped after 600 reports, with disjoint positions and no territory exhaustion.

As a follow-up to the fixed comparison, we also made **all 100 scouts eligible for interruption**. This removes the 50 permanent home scouts while retaining the cap of three per territory. The live implementation uses this version. It multiplexes 100 logical scout tasks on a pool of 14 local CPU processes. The quantitative comparisons use reproducible completion events with independent service times of 80 through 160 clock units per checkpoint. The fixed and redirected versions of a campaign share those times, starting offsets and tie-breaking order. The learning and message-handling code is the same in both modes. The development used new schedules on previously studied moduli; the two 24-bit cohorts contain different moduli.

### A deliberately delayed scout

We withheld scout 99’s first report until a different scout had actually switched territories. On the recorded live run, after the fifth report (from scout 4), the coordinator sent scout 0 from territory 0 to territory 4 while its second checkpoint was in flight. Scout 0 switched after finishing that checkpoint. At that instant only 99 of the 100 scouts had reported even once. The held report was then released. The run finished with 109 switches. The test fails if the first report must arrive before a switch can take effect. The separate ordinary live trace ran without a held report. Operating-system timing can change the recipients and event counts on replay. [Delayed-scout trace](../results/territory-scouts-interrupt.json) · [Ordinary live trace](../results/territory-scouts-live.json)

## Does a territory with a high observed rate deserve another scout?

Each cohort contains 256 paired campaigns on 32 moduli. The counts below sum qualifying starts over the same 76,800 inspected positions per policy per campaign. Scouts sought runs of at least 10 terms on the 20-bit inputs and at least 12 terms on the 24-bit inputs. The rotation control preserves the exact final number of checkpoints allocated to each territory, rotates those allocations around the map, then averages across rotations. The control has no effect on the live decisions.

| Cohort | Fixed territories | 50 eligible to move | All 100 eligible | Rotated control, all eligible | All eligible vs fixed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 bits | 19,902 | 19,653 | 19,693 | 19,941.5 | −1.05% |
| 24 bits | 4,969 | 4,978 | 4,983 | 4,983.5 | +0.28% |
| Separate 24-bit cohort | 5,209 | 5,127 | 5,139 | 5,183.5 | −1.34% |

The respective 95% paired bootstrap intervals for the fully interruptible policy’s percentage change were [−2.78%, +0.84%], [−1.40%, +1.81%], and [−2.65%, −0.08%]. Each bootstrap draw kept the eight schedules for each sampled modulus together. These intervals describe the sampled balanced-semiprime families. They do not give a bound for arbitrary inputs or other routing policies.

In the paired replay, the all-eligible version changed assignments 23,578, 9,407, and 9,613 times across the three cohorts, respectively. More movement did not produce a consistent increase in long runs. The fully interruptible and fixed variants yielded a verified proper factor in 221 versus 222, 90 versus 88, and 115 versus 114 campaigns respectively. The factor check uses repeated starting residues, including a positive return to 1, verifies the period multiple by modular exponentiation and applies the basic half-period divisor check. The routing decisions have no access to those certificates. We did not benchmark elapsed-time speedups.

One diagnostic helps explain the outcome. Under fixed allocation, compare the next five checkpoints of a territory whose initial sample contained a long run with the next five in territories whose initial sample was empty. Pair the groups within the same campaign. Averaging over campaigns with both groups, the differences per 128 future positions were −0.0080, −0.0003 and −0.0028 starts across the three cohorts. The first hit gave little evidence that the adjacent unvisited stretch was richer. Also, mathematically, every interval spanning exactly one full period has the same run histogram. Territorial differences at equal lengths can only come from the remaining partial period.

**Assessment.** Equal initial territories provide simple, disjoint coverage. Checkpoint messages let a scout act on a discovery without waiting for the rest of the cluster. These tests support keeping uniform coverage as the default for a policy that only knows territorial counts. The earlier [arithmetic window predictor](transfer-windows.md) uses stronger evidence about a particular location. The results leave other statistical signals, including evidence about the spacing of reported starts, open.

## Reproduce

The paired benchmark was recorded with CPython 3.13.12. In replay mode `--workers` controls how many independent moduli are evaluated in parallel. In live mode it controls the local CPU pool. Set `--scouts` to change the number of logical scouts and equal initial territories together; the published default is 100. The JSON contains totals and paired counts for every modulus and schedule. [Source code](../experiments/territory_scouts.py) · [Benchmark data](../results/territory-scouts.json)

```sh
python3 experiments/territory_scouts.py --workers 14 --output results/territory-scouts.json
python3 experiments/territory_scouts.py --live --workers 14
python3 experiments/territory_scouts.py --live --workers 14 --hold-report
```
