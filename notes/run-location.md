# Locating every long run in a prescribed exponent range

Amit Gupta, with assistance from Codex · December 5, 2026

## The experiment

The output is every exponent in a specified interval at which a maximal increasing run starts and has at least *t* terms. An empty interval of hits is a valid result. Each algorithm receives only the odd modulus, interval and threshold. Prime factors, the period and previously located runs are unavailable to the search.

Use the published 40-bit challenge 600,851,475,143 and a second 40-bit input formed by multiplying 1,000,003 and 1,000,033. Fix the first exponent at *N*² + 12,345 and the interval length at 2²³ for both inputs. Test thresholds 10, 20, 32, 36 and 40. Compare a direct modular scan, a 4,096-bit binary long-division search, and an index built backward from all possible run starts. Cap index construction at 65,536 target/offset pairs before copying it to the workers. Count algebraic work and results separately from wall time. Run each feasible method three times on 14 local worker processes, rotate the method order and include startup, indexing, transfer and result collection. Verify exact equality of the complete exponent lists and check each reported start independently. Use small exhaustive tests for arbitrary interval boundaries.
