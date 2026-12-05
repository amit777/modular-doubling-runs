"""Exact run-start parity and scanning for odd modular-doubling orbits."""

from functools import lru_cache

from locate_runs import packed_scan


def jacobi(x, n):
    """Return (x/n) for positive odd n by quadratic reciprocity."""
    sign = 1
    x %= n
    while x:
        while x % 2 == 0:
            x //= 2
            if n % 8 in (3, 5):
                sign = -sign
        if x % 4 == n % 4 == 3:
            sign = -sign
        x, n = n % x, x
    return sign if n == 1 else 0


def admissible_starts(n, threshold, include_one=True):
    """Yield an odd candidate and its required exponent parity, or None for either."""
    chi2 = jacobi(2, n)
    limit = (n - 1) >> (threshold - 1)
    for x in range(1 if include_one else 3, limit + 1, 2):
        sign = jacobi(x, n)
        if sign and (chi2 == -1 or sign == 1):
            yield x, int(sign == -1) if chi2 == -1 else None


@lru_cache(maxsize=512)
def possible_parities(n, threshold, include_one=True):
    limit = (n - 1) >> (threshold - 1)
    if include_one and limit and jacobi(2, n) == 1:
        return (0, 1)
    # A bounded setup can always fall back to complete scanning.
    if (limit + 1) // 2 > 4096:
        return (0, 1)
    found = set()
    for _, parity in admissible_starts(n, threshold, include_one):
        if parity is None:
            return (0, 1)
        found.add(parity)
        if len(found) == 2:
            return (0, 1)
    return tuple(sorted(found))


def scan_all(n, threshold, pieces, include_one=True):
    """Use the packed scanner on both exponent parities."""
    hits = []
    for start, length in pieces:
        for k in packed_scan(n, start, length, threshold):
            x = pow(2, k, n)
            if include_one or x != 1:
                hits.append((k, x))
    return hits


def scan(n, threshold, pieces, include_one=True, only_parity=None):
    """Find qualifying (exponent, remainder) pairs on the requested path."""
    parities = possible_parities(n, threshold, include_one)
    if only_parity is not None:
        if only_parity not in (0, 1):
            raise ValueError("exponent parity must be 0 or 1")
        parities = (only_parity,) if only_parity in parities else ()
    if len(parities) == 2:
        return scan_all(n, threshold, pieces, include_one)
    hits = []
    if not parities:
        return hits
    limit = (n - 1) >> (threshold - 1)
    for start, length in pieces:
        first = start + ((parities[0] - start) % 2)
        if first < start + length:
            x = pow(2, first, n)
            for k in range(first, start + length, 2):
                if x & 1 and x <= limit and (include_one or x != 1):
                    hits.append((k, x))
                x = (4 * x) % n
    return hits
