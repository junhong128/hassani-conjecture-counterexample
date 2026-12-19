"""Run with Python 3.9+ (standard library only). Reads and writes no files.
Sieve the open intervals and enclose the conjectured upper bounds using
rational series with explicit tails. See method.md.
No novelty claim.
"""
from fractions import Fraction as Q
from math import isqrt

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")

EXAMPLES = (3, 23515)


def count(n):
    left, stop = n*n + 1, (n+1)**2
    base = [True]*(n+1)
    live = [True]*(stop-left)
    for p in range(2, n+1):
        if base[p]:
            if p <= isqrt(n):
                for j in range(p*p, n+1, p):
                    base[j] = False
            initial = ((left+p-1)//p)*p
            for j in range(initial, stop, p):
                live[j-left] = False
    return sum(live)


def series(x, terms=36):
    assert 1 <= x <= 2
    t = Q(x-1, x+1)
    power = t
    s = Q(0)
    for k in range(terms):
        s += 2*power/(2*k+1)
        power *= t*t
    return s, s + 2*power/((2*terms+1)*(1-t*t))


def log_bounds(x):
    # Outward truncation keeps the next logarithm inexpensive.
    assert x >= 1
    k = 0
    x = Q(x)
    while x > 2:
        x /= 2
        k += 1
    a, b = series(x)
    c, d = series(Q(2))
    scale = 10**30
    return (Q((a+k*c)*scale // 1, scale),
            Q(-((-(b+k*d)*scale) // 1), scale))


def evaluate(n):
    if type(n) is not int or n < 3:
        raise ValueError("need an integer in the journal range")
    a, b = log_bounds(n)
    c, d = log_bounds(n+1)
    assert 1 < a <= b < c <= d
    small = log_bounds(a)[0]
    large = log_bounds(b)[1]
    assert 0 < small <= large
    lo = ((n+1)**2/d - n*n/a)/2 + a*a*small
    hi = ((n+1)**2/c - n*n/b)/2 + b*b*large
    assert lo < hi
    return count(n), lo, hi


def display(x):
    whole, part = divmod(x, 10**11)
    return f"{whole}.{part:011d}"


if __name__ == "__main__":
    f, lower, upper = evaluate(5)
    assert f == 2 and 3 < lower < upper < 4
    for bad in (2, Q(7, 2)):
        try:
            evaluate(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("Control: F(5) = 2 and 3 < U(5) < 4.")
    expected = [(2, 178821457154), (2458, 245415331185155)]
    assert len(EXAMPLES) == len(expected)
    for (n, (target, floor)) in zip(EXAMPLES, expected):
        assert n >= 3
        if n != 3:
            assert n >= 5
        f, lo, hi = evaluate(n)
        bottom = lo*10**11 // 1
        assert bottom == floor and bottom < lo*10**11 < hi*10**11 < bottom+1
        assert f == target and f > hi
        where = "journal only" if n < 5 else "journal and preprint"
        print(f"n={n} ({where})  interval=({n*n}, {(n+1)**2})")
        print(f"Predicted F < U  {display(bottom)} < U < {display(bottom+1)}  counted F={f} > U")
