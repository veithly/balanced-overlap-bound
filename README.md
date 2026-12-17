# Balanced Overlap Bound

Certify a lower bound for weighted disagreement in an integer table. A
coloring chooses between `lo` and `hi` rows of color 1; each column can
freely pick its own color. The cost is the sum of weights in cells where
the row and column colors differ. This exact arithmetic certificate audits
all colorings without enumerating them. It is a lower bound, not an exact
solver for the balanced cut problem.

    >>> from balanced_overlap_bound import certify, verify
    >>> rows = [(3, 2), (3, 2), (3, 2), (3, 2)]
    >>> result = certify(rows, lo=2, hi=2)
    >>> result.mismatch_floor
    5
    >>> verify(rows, 2, 2, result)
    True

For any two rows, their overlap is the dot product. Every permitted row
partition has at least Q crossing row pairs, where Q is the smaller of
`lo * (rows - lo)` and `hi * (rows - hi)`. For any integer threshold T,
the total crossing overlap is at least
`T * Q - sum(max(0, T - overlap))`, where the sum charges each unordered
row pair at most once. Dividing by the maximum column mass and rounding up
gives the disagreement lower bound. The Q-th smallest overlap chooses an
optimal threshold for this bound when Q is positive. The verifier checks
the threshold and arithmetic without sorting. Repeated rows are indexed
separately. Zero-weight tables return zero.

Time O(rows²·columns + rows²·log(rows)), memory O(rows² + rows·columns)
for certificate construction, disregarding integer bit complexity. Python
3.10+, standard library only. Test with `python -B -m unittest` and
`python -B -m doctest README.md`. MIT.
