"""Count by trial division and enclose the bound using decimal logarithms.
Python 3.9+, standard library only. See method.md.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from math import isqrt

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")


def prime(x):
    if x < 2 or x % 2 == 0:
        return x == 2
    return all(x % d for d in range(3, isqrt(x)+1, 2))


def logarithm(x):
    # The adjacent representable numbers enclose a correctly rounded ln.
    v = x.ln()
    return v.next_minus(), v.next_plus()


def check(n):
    with localcontext() as ctx:
        ctx.prec = 50
        left, right = logarithm(Decimal(n))
        llo = Q(logarithm(left)[0])
        lhi = Q(logarithm(right)[1])
        a, b = Q(left), Q(right)
        c, d = map(Q, logarithm(Decimal(n+1)))
    assert 1 < a < b < c < d and 0 < llo < lhi
    lo = Q((n+1)**2, 2)/d - Q(n*n, 2)/a + a*a*llo
    hi = Q((n+1)**2, 2)/c - Q(n*n, 2)/b + b*b*lhi
    found = [x for x in range(n*n+1, (n+1)**2) if prime(x)]
    places = 10**11
    v = lo*places // 1
    assert v < lo*places < hi*places < v+1
    print(f"n={n}  trial count={len(found)}  floor(10^11 U)={v}")
    if n == 3:
        print("Primes:", found)
    return len(found), lo, hi


if __name__ == "__main__":
    assert not prime(1) and prime(2) and not prime(49)
    f, low, high = check(5)
    assert f == 2 and f < low
    for n in (3, 23515):
        f, low, high = check(n)
        assert f > high
