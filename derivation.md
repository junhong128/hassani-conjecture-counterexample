# The upper bound at 3

[Return to the note](README.md) · [Input intervals](intervals.txt) · [Computational checks](method.md)

This proposed argument concerns $n=3$ in [Hassani’s Note 1, p. 298](https://www.math.nthu.edu.tw/~amen/2009/081129-1.pdf#page=2). The six integers between 9 and 16 are $10,11,12,13,14,15$. The even ones and 15 are composite. Neither 11 nor 13 is divisible by 2 or 3, so both are prime. Thus $F(3)=2$.

For $0<t<1$, integrate the finite geometric expansion of $2/(1-t^2)$ from zero to $t$. With $S_k(t)=2\sum_{j=0}^{k-1}t^{2j+1}/(2j+1)$ this gives

$$
S_k(t)<\log\frac{1+t}{1-t}
\le S_k(t)+\frac{2t^{2k+1}}{(2k+1)(1-t^2)}.
$$

At $t=1/2$ six terms suffice. The rational comparisons are

$$
1.098<S_6(1/2)<1.0986,\qquad
\frac{2(1/2)^{13}}{13(1-1/4)}<0.000026.
$$

Thus $1.098<\log3<1.099$. Also $\log4=2\log2>2S_3(1/3)=4(1/3+1/81+1/1215)>1.386$. Since $\log y\le y-1$ for $y>0$, we have $0<\log\log3<0.099$.

Substitution in the upper bound gives

$$
\begin{aligned}
U(3)&=\frac8{\log4}-\frac{9}{2\log3}+(\log3)^2\log\log3\\
&<\frac8{1.386}-\frac{4.5}{1.099}+1.099^2\cdot0.099\\
&<5.773-4.094+0.120<1.8<2.
\end{aligned}
$$

All terminating decimals here denote exact fractions. The journal inequality requires $F(3)<U(3)$.
