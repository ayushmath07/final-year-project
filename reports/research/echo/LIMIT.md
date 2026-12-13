# What if only a few unusual days are genuine responses?

The [six-response construction](THEORY.md) is highly informative. The [tested rule](PROTOCOL.md) allows weaker links and even zero generated responses. How much can any procedure extract if that weaker model is exactly true?

Assume a uniform single responder among $n$ candidates. Condition on the source calendar. The two halves are independent given a shared sign tendency $p$ sampled uniformly from $\{0,1/2,1\}$. Draw the number of responses in each half independently and uniformly from $\{0,1,2,3\}$. Every other candidate independently follows the uniform background. Give the analyst both marked target calendars of each candidate and the source calendar. Do not supply return sizes or other features.

## Counting collisions of two possible explanations

In one half, a fixed set of $j$ specified signed responses occurs under the null with probability

$$
f_j=\binom{q}{j}\big/\left(2^j\binom{T}{j}\right).
$$

Conditional on the planted dates and signs, the remaining events have exactly the null distribution conditioned on those marks. The likelihood ratio for that explanation is its occurrence indicator divided by $f_j$.

To compute the second moment, draw two explanations independently, with counts $j,k$ and sign tendencies $p,r$. Their source subsets share $D$ windows with probability $\binom jd\binom{m-j}{k-d}/\binom mk$ for $D=d$. The number $H$ of identical forced dates given $D$ is binomial with $D$ trials and probability $\sum_h w_h^2=0.54$. This uses disjoint windows. On each identical date the two signs agree with probability $b=pr+(1-p)(1-r)$. A disagreement is impossible for a single target to realize. Otherwise the union requires exactly $j+k-H$ marked days. The resulting cross moment of the count mixtures is

$$
C_T(p,r)=\frac1{16}\sum_{j,k=0}^3
\mathbb E_{D,H}\left[
b^H\frac{f_{j+k-H}}{f_j f_k}
\right].
$$

For the full-year likelihood ratio $L$, the same $p,r$ apply in each half before marginalization. Hence its background variance is

$$
V=\frac19\sum_{p,r} C_{T_1}(p,r)C_{T_2}(p,r)-1.
$$

## Upper bound for any choice of ten names

Write $I_i$ for the inclusion indicator of a rule selecting exactly $K$ candidates, $a=K/n$ and $\bar L$ for the sample mean of their $n$ likelihood ratios. The uniform prior and change of measure give success probability

$$
\frac{1}{n}\mathbb E_0\sum_i I_iL_i
=a+\frac1n\mathbb E_0\sum_i (I_i-a)(L_i-\bar L)
\le a+\sqrt{a(1-a)(1-1/n)V}.
$$

The inequality follows from Cauchy–Schwarz, since $\sum_i(I_i-a)^2=na(1-a)$ and $\mathbb E_0\sum_i(L_i-\bar L)^2=(n-1)V$ by independence. Randomization independent of the unknown identity does not change this argument. Reviewing fewer names cannot help.

| Session count | Candidates | Null variance | Upper bound for ten checks, rounded up |
|---:|---:|---:|---:|
| 244 | 1,818 | 11.16364 | 25.26% |
| 244 | 3,013 | 11.16364 | 19.55% |
| 243 | 3,732 | 11.02326 | 17.43% |
| 242 | 4,536 | 10.88457 | 15.70% |

Run `python -m experiments.echo_bound` to reproduce the second moments with rational arithmetic. Only the final square root and printed decimals use floating point.

The table uses the panel sizes to make the model concrete. These are upper bounds under the stated law, not measured hit rates. Multiple documented links, unequal prior odds, shared news, missing dates, complete return histories or a different response law change the experiment. The bound does not exclude tenfold improvement over a sufficiently weak comparator. It quantifies what is lost if the only surviving evidence consists of these sparse calendars.
