# Computational checks

[Return to the note](README.md) · [Written derivation](derivation.md) · [Input intervals](intervals.txt)

The checks share the open intervals, the formula for $U$ and the natural-logarithm convention. The proposed values were known during preparation of this note. The two later programs use different prime counts and different ways of enclosing logarithms.

The two expected outputs were transcribed from earlier calculations. On 19 December 2026, both scripts reproduced their respective outputs byte for byte under Python 3.12.16 with assertions enabled.

## 1. Sieving and rational series

Run `python3 check_primes.py` with Python 3.9 or later and assertions enabled. Compare the [expected output](check-output.txt).

The [script](check_primes.py) accepts integer indices starting at $3$ and distinguishes the preprint range beginning at $5$. At $5$ it checks $F(5)=2$ and $3<U(5)<4$. It rejects $2$ and a nonintegral input.

A sieve through $n$ supplies every prime $p\le n$. The program crosses out multiples of each such prime beginning at $p\lceil(n^2+1)/p\rceil$ and stopping before $(n+1)^2$. Every composite in the interval has a prime divisor at most $n$, and every crossed-out number exceeds its divisor.

For $1\le x\le2$ put $t=(x-1)/(x+1)$. Integrating the geometric series for $2/(1-t^2)$ gives

$$
0\le\log x-2\sum_{k=0}^{K-1}\frac{t^{2k+1}}{2k+1}
\le\frac{2t^{2K+1}}{(2K+1)(1-t^2)}.
$$

The right side replaces every remaining denominator by the smallest one. The program takes $K=36$ and reduces larger arguments by powers of two, adding the corresponding multiple of $\log 2$. All series operations are rational. Bounds are rounded outward to multiples of $10^{-30}$ before use. Applying the same procedure to the lower and upper endpoints of $\log n$ encloses $\log\log n$ by monotonicity.

For the upper bound on $U$, use the lower endpoint of $\log(n+1)$, the upper endpoint of $\log n$ and the upper endpoint of $\log\log n$. All three are positive. Reversing these choices gives the lower bound. The script checks that the enclosure fits strictly between two consecutive multiples of $10^{-11}$ before printing them.

## 2. Trial division and decimal logarithms

Run `python3 checks/check_trial.py` and compare the [expected output](checks/trial-output.txt).

The [second program](checks/check_trial.py) tests each odd integer for divisibility by every odd candidate up to its integer square root, stopping at a divisor. A composite has at least one factor in that range. It treats even numbers separately.

The standard library’s `Decimal.ln` is correctly rounded. At precision 50 the representable numbers immediately below and above its result enclose the true value. The calculation repeats this at both endpoints for the nested logarithm, converts the decimal bounds to exact fractions and propagates them as above. The output reports the common floor after scaling by $10^{11}$.

## 3. Original verification

Run `python3 checks/hassani_verify_b.py refs` and compare the [recorded output](checks/b_refs.txt). This [program](checks/hassani_verify_b.py) uses the preprint cutoff for its bound. It checks small prime counts against a hand list, including $F(3)=2$, and encloses $U(23515)$ under the name $R$. Its printed endpoints are rounded for display. The floating-point column is a diagnostic and supplies no evidence for the comparison.

Run `python3 checks/hassani_verify_b.py lucy 23515 100000` to reproduce the [original pair of counts](checks/b_lucy.txt). The elapsed times can vary. The program subtracts $\pi(n^2)$ from $\pi((n+1)^2-1)$. For a given upper limit $x$, the routine starts with the counts of integers from 2 through $v$ for distinct $v=\lfloor x/k\rfloor$. At each surviving prime $p$ it removes the products $pj$ where $p\le j\le v/p$ and $j$ has survived smaller primes. Descending order preserves the needed earlier counts. Each composite is removed by its least prime factor. Integer square-root estimates are corrected by integer comparisons. The verifier uses directed decimal rounding for its bound. The other primality test included in its controls is unnecessary for either interval.
