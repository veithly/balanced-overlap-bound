"""Exact overlap-based lower certificates for constrained two-color table cuts."""

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class OverlapCertificate:
    """A certified lower bound, not necessarily the exact optimal cut."""

    total: int
    max_column: int
    cross_pair_floor: int
    threshold: int
    deficit: int
    mismatch_floor: int


def _prepare(rows: Iterable[Iterable[int]], lo: int, hi: int | None):
    a = tuple(tuple(r) for r in rows)
    n = len(a)
    if not a or not a[0] or any(len(r) != len(a[0]) for r in a):
        raise ValueError("supply a nonempty rectangle")
    if any(type(w) is not int or w < 0 for r in a for w in r):
        raise ValueError("weights must be nonnegative built-in integers")
    if hi is None:
        hi = n - lo if type(lo) is int else None
    if type(lo) is not int or type(hi) is not int or not 0 <= lo <= hi <= n:
        raise ValueError("require integer bounds 0 <= lo <= hi <= rows")
    size = min(lo * (n - lo), hi * (n - hi))
    columns = [sum(col) for col in zip(*a)]
    overlap = [sum(x*y for x, y in zip(r, s)) for i, r in enumerate(a) for s in a[:i]]
    return sum(columns), max(columns), size, overlap


def _bound(total, cap, count, overlap, tau):
    deficit = sum(max(0, tau - d) for d in overlap)
    lower = max(0, tau * count - deficit)
    mismatch = (lower + cap - 1) // cap if cap else 0
    return OverlapCertificate(total, cap, count, tau, deficit, mismatch)


def certify(rows: Iterable[Iterable[int]], lo: int, hi: int | None = None) -> OverlapCertificate:
    """Certify a lower bound for every allowed row and every column coloring.

    Between lo and hi rows are colored 1. All other rows are colored 0.
    Each column can choose either color independently. The cost adds the
    integer weights of cells whose two colors differ. If hi is None, use
    rows-lo. This algorithm never enumerates colorings.
    """
    total, cap, count, overlap = _prepare(rows, lo, hi)
    tau = sorted(overlap)[count - 1] if count else 0
    return _bound(total, cap, count, overlap, tau)


def verify(rows: Iterable[Iterable[int]], lo: int, hi: int | None,
           cert: OverlapCertificate) -> bool:
    """Recompute a claimed threshold certificate without sorting or searching."""
    if type(cert) is not OverlapCertificate or any(
        type(x) is not int or x < 0 for x in (
            cert.total, cert.max_column, cert.cross_pair_floor, cert.threshold,
            cert.deficit, cert.mismatch_floor,
        )
    ):
        return False
    total, cap, count, overlap = _prepare(rows, lo, hi)
    return cert == _bound(total, cap, count, overlap, cert.threshold)
