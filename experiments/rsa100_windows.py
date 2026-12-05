"""Bounded run-location check on the public RSA-100 challenge number."""

from collections import Counter
from math import gcd

from locate_runs import choose_width, parallel_search, target_count
from transfer_windows import RSA100


if __name__ == "__main__":
    n = RSA100
    assert n.bit_length() == 330 and n % 991889 == 294805
    workers = 14
    start = n**2 + 12345
    length = 2**26
    minimum = 16
    positions, _ = parallel_search("packed", n, start, length, minimum, workers, None)
    histogram = Counter()
    seen = {1: 0}
    certificates = []
    reported = set()
    for k in positions:
        x = pow(2, k, n)
        terms = ((n - 1) // x).bit_length()
        assert x % 2 and terms >= minimum
        histogram[terms] += 1
        reported.add(x)
        prior = seen.setdefault(x, k)
        if prior != k:
            assert pow(2, k - prior, n) == 1
            certificates.append(k - prior)
    print(f"RSA-100, {n.bit_length()} bits; start=N^2+12345; positions={length}")
    print("Exact lengths of every run with at least 16 terms:", sorted(histogram.items()))
    print(f"Run starts={len(positions)}, distinct starting residues={len(reported)}, "
          f"repeat certificates={len(certificates)}")
    bound = 2**36
    width = choose_width(bound, target_count(n, n.bit_length()))
    returns, keys = parallel_search("index", n, 1, bound, n.bit_length(), workers, width)
    print(f"Residue 1 search in [1, {bound}]: keys={keys}, probes={(bound + width - 1) // width}, "
          f"returns={returns}")
    if not returns:
        print(f"Certified base-two order greater than {bound}.")
    else:
        order = returns[0]
        assert pow(2, order, n) == 1
        factor = gcd(pow(2, order // 2, n) - 1, n) if not order % 2 else 1
        print(f"Order={order}, nontrivial halfway divisor={factor if 1 < factor < n else None}")
