# A Candidate Counterexample to Hassani’s Conjecture on Primes Between Consecutive Squares

**JunHong Ong** · [@junhong128](https://github.com/junhong128)  
Computer science undergraduate, Georgia Institute of Technology · Independent research

**v0.1.0 · Candidate counterexample · Independent human review pending**  
Example at 23,515 recorded 16 December 2026 · Note prepared 19 December 2026

At $n=23515$, within the range of both versions of Hassani’s conjecture, the [open interval between consecutive squares](intervals.txt) contains **2458 primes** against a proposed upper bound of **about 2454.15**. At $n=3$, the start of the journal’s reported check, the interval $(9,16)$ contains **2 primes**, 11 and 13, against a bound of **about 1.79**. The journal note reports a computer check from 3 through 10000.

## The upper bound

Write $F(n)$ for the number of primes strictly between $n^2$ and $(n+1)^2$. The proposed strict inequality is $F(n)<U(n)$, where

$$
U(n)=\frac12\left(\frac{(n+1)^2}{\log(n+1)}-\frac{n^2}{\log n}\right)
       +(\log n)^2\log\log n.
$$

This is the upper side of the two-sided conjecture in [Note 1, p. 298 of *Applied Mathematics E-Notes* 9 (2009), 297–299](https://www.math.nthu.edu.tw/~amen/2009/081129-1.pdf#page=2). The note suggests the inequality holds for all $n$. [Conjecture 1 of the 2006 preprint, version 1](https://arxiv.org/pdf/math/0607096v1#page=1) starts at $n=5$. The logarithms here are natural, as written explicitly in [the 2005 RGMIA text, Conjecture 1](https://rgmia.org/papers/v8n2/cp.pdf#page=1).

| $n$ | Open interval | Predicted $F(n)<U(n)$ implies | Primes counted |
|---:|---|---:|---:|
| 23515 | $(552955225,553002256)$ | $F(n)\le2454$ | **2458** |
| 3 | $(9,16)$ | $F(n)\le1$ | **2** |

The [hand calculation](derivation.md) gives $U(3)<1.8$. The programs enclose the larger bound between $2454.15331185155$ and $2454.15331185156$.

## How to check the result

- **By hand.** The [argument at 3](derivation.md) lists the primes and bounds the logarithms by rational numbers.
- **With Python.** Run `python3 check_primes.py` and compare the [expected output](check-output.txt). This sieves both intervals and bounds the logarithms by series with explicit remainders.
- **By trial division.** Run `python3 checks/check_trial.py` and compare the [expected output](checks/trial-output.txt). This checks each integer and encloses the logarithms using correctly rounded decimal arithmetic.
- **With the original calculation.** The [original verifier](checks/hassani_verify_b.py) with its [controls](checks/b_refs.txt) and [recorded output](checks/b_lucy.txt) computes the difference of two prime counts at $23515$.

All three programs use only the standard library, with Python 3.9 or later and assertions enabled. See [computational methods](method.md) for assumptions and reproduction details.

## Scope and review status

The failure at $3$ conflicts with the journal’s reported check. It lies outside the preprint’s range. The example at $23515$ exceeds both versions’ upper bound and lies beyond their reported checks. This note addresses only the upper inequality and makes no assertion about minimality in the preprint range or priority.

The wording was compared with the 2005 RGMIA text, arXiv version 1 and the 2009 journal text. The later checks were performed with the proposed result visible. Two searches for earlier results, the last on 19 December 2026, found none giving a counterexample to this bound. [Wilson, version 2, §4](https://arxiv.org/pdf/2012.00610v2#page=8), proposes a related upper bound using the floor of $U(n)$. Independent human review remains open.

## Use of AI

Claude Opus 5.5, Claude Mythos 5.2 and Codex (GPT-6) agents assisted with identifying the counterexample, computational verification, and developing the mathematical arguments.
