#!/usr/bin/env python3
"""Independent second verification (method B) for Hassani's Conjecture 1.

Written separately from hassani_check.py; shares no code with it.

Counting:
  * pi(x) by the Lucy_Hedgehog / Legendre-type recursion over the values
    floor(x/k) (combinatorial prime counting; no interval sieve). Then
    F(n) = pi((n+1)^2 - 1) - pi(n^2).
  * For large n (where pi(x) is too slow in pure Python) an interval count with
    the Baillie-PSW test (strong base-2 test + strong Lucas test with Selfridge
    parameters). BPSW has no pseudoprimes below 2^64 (exhaustive verification
    reported in the literature), so it is exact for the integers used here
    (< 2^41).
Right-hand side:
  * R(n) = (1/2)((n+1)^2/ln(n+1) - n^2/ln n) + ln(n)^2 * ln(ln n) is enclosed with
    the decimal module: Decimal.ln is correctly rounded (documented), each ln is
    widened by 2 ulps, and every later operation uses ROUND_FLOOR or
    ROUND_CEILING in the direction that keeps the bound valid.

Usage:
  python3 -I -B checks/hassani_verify_b.py refs
  python3 -I -B checks/hassani_verify_b.py lucy N [N ...]       (F(n) via pi(x))
  python3 -I -B checks/hassani_verify_b.py bpsw N [N ...]       (F(n) via BPSW)
  python3 -I -B checks/hassani_verify_b.py least NMAX           (all 5<=n<=NMAX)
No randomness; no seeds.
"""
import sys
import time
from decimal import Decimal, Context, ROUND_FLOOR, ROUND_CEILING, ROUND_HALF_EVEN

PREC = 45

# ------------------------------------------------------------ pi(x)

def isqrt(x):
    if x < 0:
        raise ValueError
    if x == 0:
        return 0
    r = int(x ** 0.5)
    while r * r > x:
        r -= 1
    while (r + 1) * (r + 1) <= x:
        r += 1
    return r


def lucy_pi(x):
    """pi(x) via Lucy_Hedgehog's method (counts of primes over floor(x/k))."""
    if x < 2:
        return 0
    r = isqrt(x)
    V = [x // i for i in range(1, r + 1)]
    V += list(range(V[-1] - 1, 0, -1))
    S = {v: v - 1 for v in V}
    for p in range(2, r + 1):
        if S[p] > S[p - 1]:  # p is prime
            sp = S[p - 1]
            p2 = p * p
            for v in V:
                if v < p2:
                    break
                S[v] -= S[v // p] - sp
    return S[x]


def F_lucy(n):
    return lucy_pi((n + 1) * (n + 1) - 1) - lucy_pi(n * n)

# ------------------------------------------------------------ BPSW

SMALL = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def strong_prp_base2(n):
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    x = pow(2, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def jacobi(a, n):
    a %= n
    result = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0


def is_square(n):
    r = isqrt(n)
    return r * r == n


def strong_lucas_prp(n):
    # Selfridge method A: D in 5, -7, 9, -11, ... with jacobi(D, n) = -1
    D = 5
    while True:
        j = jacobi(D, n)
        if j == -1:
            break
        if j == 0 and abs(D) != n:
            return False
        D = -D - 2 if D > 0 else -D + 2
    P, Q = 1, (1 - D) // 4
    d, s = n + 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    # compute U_d, V_d, Q^d mod n by binary method
    U, V, Qk = 0, 2, 1  # U_0, V_0, Q^0
    inv2 = (n + 1) // 2
    for bit in bin(d)[2:]:
        # doubling: k -> 2k
        U = U * V % n
        V = (V * V - 2 * Qk) % n
        Qk = Qk * Qk % n
        if bit == "1":
            # k -> k+1
            U, V = (P * U + V) * inv2 % n, (D * U + P * V) * inv2 % n
            Qk = Qk * Q % n
    if U == 0 or V == 0:
        return True
    for _ in range(s - 1):
        V = (V * V - 2 * Qk) % n
        Qk = Qk * Qk % n
        if V == 0:
            return True
    return False


def is_prime_bpsw(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    for p in SMALL:
        if n % p == 0:
            return n == p
    if n < 49 * 49 and n > 47:
        # no factor <= 47 and n < 2401 -> need check up to 48; all such n prime
        return True
    if not strong_prp_base2(n):
        return False
    if is_square(n):
        return False
    return strong_lucas_prp(n)


def F_bpsw(n):
    lo, hi = n * n, (n + 1) * (n + 1)
    c = 0
    x = lo + 1
    while x < hi:
        if is_prime_bpsw(x):
            c += 1
        x += 1
    return c

# ------------------------------------------------ decimal enclosure of R(n)

C_N = Context(prec=PREC, rounding=ROUND_HALF_EVEN)
C_D = Context(prec=PREC, rounding=ROUND_FLOOR)
C_U = Context(prec=PREC, rounding=ROUND_CEILING)


def ln_bounds(x):
    """[lo, hi] for ln(x), x a positive Decimal; Decimal.ln is correctly rounded."""
    v = C_N.ln(x)
    ulp = Decimal(1).scaleb(v.adjusted() - PREC + 1)
    return C_D.subtract(v, 2 * ulp), C_U.add(v, 2 * ulp)


def R_bounds(n):
    if n < 5:
        raise ValueError("stated for n >= 5")
    A = Decimal((n + 1) * (n + 1))
    B = Decimal(n * n)
    l1_lo, l1_hi = ln_bounds(Decimal(n + 1))
    l_lo, l_hi = ln_bounds(Decimal(n))
    ll_lo = ln_bounds(l_lo)[0]
    ll_hi = ln_bounds(l_hi)[1]
    # upper bound
    t1u = C_U.divide(A, l1_lo)
    t2d = C_D.divide(B, l_hi)
    main_u = C_U.divide(C_U.subtract(t1u, t2d), 2)
    err_u = C_U.multiply(C_U.multiply(l_hi, l_hi), ll_hi)
    hi = C_U.add(main_u, err_u)
    # lower bound
    t1d = C_D.divide(A, l1_hi)
    t2u = C_U.divide(B, l_lo)
    main_d = C_D.divide(C_D.subtract(t1d, t2u), 2)
    err_d = C_D.multiply(C_D.multiply(l_lo, l_lo), ll_lo)
    lo = C_D.add(main_d, err_d)
    return lo, hi

# ------------------------------------------------------------ commands

def cmd_refs():
    # Reference values of pi(x) (standard published values) as controls
    refs = {10: 4, 100: 25, 1000: 168, 10**4: 1229, 10**5: 9592, 10**6: 78498,
            10**7: 664579, 10**8: 5761455, 10**9: 50847534}
    ok = True
    for x, v in refs.items():
        got = lucy_pi(x)
        print(f"pi({x}) = {got} (reference {v}) {'ok' if got == v else 'MISMATCH'}")
        ok &= (got == v)
    # BPSW vs trial division on 2..20000 and on known Carmichael/strong pseudoprimes
    def td(m):
        if m < 2:
            return False
        i = 2
        while i * i <= m:
            if m % i == 0:
                return False
            i += 1
        return True
    bad = [m for m in range(0, 20001) if is_prime_bpsw(m) != td(m)]
    print(f"BPSW vs trial division on 0..20000: mismatches {len(bad)} {bad[:10]}")
    ok &= not bad
    psp = [2047, 3277, 4033, 4681, 8321, 561, 1105, 1729, 2465, 2821, 6601, 8911,
           3215031751, 2152302898747, 3474749660383, 341550071728321, 3825123056546413051]
    flagged = [m for m in psp if is_prime_bpsw(m)]
    print(f"BPSW on known base-2 strong pseudoprimes / Carmichael numbers: wrongly prime = {flagged}")
    ok &= not flagged
    # small F(n) against a hand list
    hand = {1: 2, 2: 2, 3: 2, 4: 3, 5: 2, 6: 4, 7: 3, 8: 4, 9: 3, 10: 5}
    for n, v in hand.items():
        a, b = F_lucy(n), F_bpsw(n)
        if not (a == b == v):
            ok = False
            print(f"F({n}): lucy={a} bpsw={b} hand={v} MISMATCH")
    print("F(1..10) lucy == bpsw == hand list: checked")
    # R(n) enclosure sanity vs float
    import math
    for n in (5, 6, 10000, 23515, 10**5, 10**6):
        lo, hi = R_bounds(n)
        L = math.log(n)
        f = 0.5 * ((n + 1) ** 2 / math.log(n + 1) - n * n / L) + L * L * math.log(L)
        print(f"R({n}) in [{lo:.12f}, {hi:.12f}] width {hi - lo:.2e}; float {f:.6f}")
    try:
        R_bounds(4)
        print("R(4) NOT rejected")
        ok = False
    except ValueError:
        print("R(4) rejected (outside n >= 5)")
    print("REFS", "PASS" if ok else "FAIL")


def cmd_lucy(ns):
    for n in ns:
        t0 = time.time()
        Fv = F_lucy(n)
        lo, hi = R_bounds(n)
        verdict = "VIOLATION" if Decimal(Fv) >= hi else ("holds" if Decimal(Fv) < lo else "undecided")
        print(f"n={n}: F(n) via pi(x) = {Fv}; R(n) in [{lo:.9f}, {hi:.9f}]; F-R_hi = {Decimal(Fv) - hi:.6f}; {verdict}; {time.time()-t0:.1f}s")


def cmd_bpsw(ns):
    for n in ns:
        t0 = time.time()
        Fv = F_bpsw(n)
        lo, hi = R_bounds(n)
        verdict = "VIOLATION" if Decimal(Fv) >= hi else ("holds" if Decimal(Fv) < lo else "undecided")
        print(f"n={n}: F(n) via BPSW = {Fv}; R(n) in [{lo:.9f}, {hi:.9f}]; F-R_hi = {Decimal(Fv) - hi:.6f}; {verdict}; {time.time()-t0:.1f}s")


def cmd_least(nmax):
    """For every 5 <= n <= nmax: exact F(n) from a simple (non-segmented per n)
    block sieve written here, compared with R(n) enclosures. Reports every n with
    F(n) >= R_lo (i.e. not certified to hold) and every certified violation."""
    t0 = time.time()
    top = (nmax + 1) * (nmax + 1)
    r = isqrt(top) + 1
    # base primes by plain sieve
    base = bytearray(b"\x01") * (r + 1)
    base[0:2] = b"\x00\x00"
    for i in range(2, isqrt(r) + 1):
        if base[i]:
            base[i * i::i] = bytearray(len(range(i * i, r + 1, i)))
    bprimes = [i for i in range(2, r + 1) if base[i]]
    # walk the integers in blocks of size BLK, accumulating prime counts per n
    BLK = 1 << 22
    counts = {}
    n = 1
    boundary = (n + 1) * (n + 1)  # current interval is (n^2, (n+1)^2)
    cur = 0
    start = 0
    while start < top:
        end = min(start + BLK, top)  # block covers [start, end)
        blk = bytearray(b"\x01") * (end - start)
        for p in bprimes:
            if p * p >= end:
                break
            s = max(p * p, ((start + p - 1) // p) * p)
            if s >= end:
                continue
            blk[s - start::p] = bytearray(len(range(s - start, end - start, p)))
        if start == 0:
            blk[0] = 0
            if end > 1:
                blk[1] = 0
        # count primes per interval (n^2, (n+1)^2) intersected with block
        pos = start
        while pos < end:
            seg_end = min(end, boundary)
            cur += blk.count(1, pos - start, seg_end - start)
            pos = seg_end
            if pos == boundary:
                # pos = (n+1)^2 is a square, never prime; interval n is complete
                counts[n] = cur
                n += 1
                cur = 0
                boundary = (n + 1) * (n + 1)
                pos += 0
        start = end
    # note: the square (n+1)^2 itself is counted in the next interval's range start;
    # squares are never prime, so this does not change counts.
    print(f"sieve done to {top} in {time.time()-t0:.1f}s; intervals counted: {len(counts)}")
    tot = sum(counts.values())
    ref = lucy_pi(top - 1)
    print(f"consistency: sum of interval counts n=1..{nmax} = {tot}; pi({top - 1}) by Lucy = {ref}; "
          f"{'ok' if tot == ref else 'MISMATCH'}")
    not_certified = []
    violations = []
    for k in range(5, nmax + 1):
        Fk = counts[k]
        lo, hi = R_bounds(k)
        if Decimal(Fk) >= hi:
            violations.append(k)
        elif Decimal(Fk) >= lo:
            not_certified.append(k)
    print(f"checked 5..{nmax}: certified violations at n = {violations[:20]} (total {len(violations)}); "
          f"undecided n = {not_certified}")
    print(f"F(23515) from this sieve = {counts.get(23515)}")
    print(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    c = sys.argv[1]
    if c == "refs":
        cmd_refs()
    elif c == "lucy":
        cmd_lucy([int(a) for a in sys.argv[2:]])
    elif c == "bpsw":
        cmd_bpsw([int(a) for a in sys.argv[2:]])
    elif c == "least":
        cmd_least(int(sys.argv[2]))
    else:
        print(__doc__)
        sys.exit(1)
