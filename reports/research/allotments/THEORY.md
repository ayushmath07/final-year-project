# Recovering a proportional distribution from two share ledgers

Suppose a candidate security has reported counts $x_i$ and a recently listed one has counts $y_i$ for filing managers $i$. A proportional distribution with ratio $r$ can create $y_i=\lfloor r x_i\rfloor$ for a manager who holds through the event, receives one rounded allocation and does not trade. This idealization need not hold when accounts are aggregated. Shared management style can generate a great deal of dependence in holdings even without a distribution. The narrower question is whether a *specific count law* learned on some filings predicts single-share intervals on other filings.

[Prior work on institutional rebalancing after spinoffs](https://rpc.cfainstitute.org/research/financial-analysts-journal/1993/institutional-demand-and-security-price-pressure-the-case-of-corporate-spinoffs) motivates caution about the duration of this signal. The algorithm uses interval consensus, rational reconstruction and sequential likelihood betting. We make no priority claim for these tools. The precise combination and its assumptions are tested here.

## Training and a deterministic robustness condition

For each coholder with both counts at least 20 define $I_i=[(y_i-1)/x_i,(y_i+1)/x_i]$. Fit the ratio by maximizing the number of intervals covering a point. Ties choose the earliest maximizing left endpoint. The intersection of the intervals covering that endpoint is a closed interval $J$. Choose a fraction of smallest denominator inside $J$. The maximum occurs at a left endpoint because the count only increases at starts, with coincident ends counted inclusively. To find the fraction, binary search the denominator cap. The closest bounded-denominator approximation to the midpoint belongs to $J$ exactly when some allowed fraction belongs to $J$, since membership is a distance test from the midpoint.

**Sufficient condition.** Suppose $s$ of the $N$ training rows obey $|y_i-rx_i|\le1$, with $s>N/2$, and on these rows $x_i\ge L$. Write $r=a/b$ in lowest terms. If $L>2b^2$, the estimate equals $r$ whenever the maximizing intersection contains $r$. For exact recovery under *arbitrary* contamination one more condition is needed. Every point with count at least $s$ must either cover no contaminated intervals or be covered only by contaminated intervals that also contain $r$ in addition to the clean rows covering that point.

To see this, every maximizing point lies in at least one clean interval since fewer than $s$ rows can be contaminated. That interval is within $2/L$ of $r$ throughout. A different fraction $c/d$ with $d\le b$ is at least $1/(bd)\ge1/b^2$ away. Thus whenever $r\in J$ it is the unique minimum-denominator solution. The additional condition ensures $r\in J$. A simpler sufficient version is that every contaminated interval is disjoint from the $2/L$ neighborhood of $r$. Without this separation, majority support still gives error at most $2/L$ but need not give exact recovery. This distinguishes a robustness guarantee from a guess that a majority alone is sufficient.

## Testing a fitted ratio without using correlation

Train on one fixed half of the managers and test on the other. Conditional on the training observations, all validation $x_i$, validation bin labels $\lfloor\log_2 y_i\rfloor$, and the multiset of validation counts in each bin, assume uniform random allocation within each bin, independently across bins. This null permits arbitrary differences in portfolio scale between bins. It forbids systematic fine count matching within bins.

Process validation managers in a fixed order. Given past reveals, let $p_i$ be the proportion of remaining values in that manager's bin satisfying $|y-\widehat r x_i|\le1$, counting duplicates. Write $H_i$ for the observed match. At a fixed betting fraction $\lambda$ use

$$
B_i =
\begin{cases}
1-\lambda+\lambda H_i/p_i & p_i>0,\\
1 & p_i=0 .
\end{cases}
$$

The conditional expectation of each factor is one by sampling without replacement. Thus the product has expectation one by iterated conditioning. A fitted ratio is valid here because it was fixed using the other half. Repeat with halves swapped. Average the products across both orientations and three fixed betting fractions. If the null holds in each direction this nonnegative average $E$ has expectation one, even though its six terms are dependent. A training half of size below three contributes ones. The implementation uses log sums and integer interval endpoints.

## When one check is enough

For a correct pair in one orientation suppose at least $h$ validating matches had conditional probabilities no larger than $u>0$ and at most $l$ rows were misses with positive probability. Other factors are at least one. For any one of the three fixed rates,

$$
E_{\rm true}\ge \frac{(1-\lambda+\lambda/u)^h(1-\lambda)^l}{6}.
$$

Let $M$ be the number of incorrect candidates. Under their respective conditional permutation nulls, the expected number with $E\ge T$ is at most $M/T$ by Markov's inequality and linearity. If the displayed lower bound is at least $T$, a failure of top-$K$ inclusion requires at least $K$ incorrect scores at least $T$. Thus the **joint** probability of meeting the sufficient condition and failing is at most $M/(KT)$. If the condition itself fails with probability at most $\delta$, total failure probability is at most $\delta+M/(KT)$. Independence across candidates is unnecessary. For data-dependent eligibility this statement requires the null to hold conditional on eligibility and the candidate set.

Even one correct ratio can be common among funds following related mandates. In real filings, round lots, multi-manager duplication and indexed positions can all violate the random allocation null. The bound does not turn real ranks into calibrated probabilities of a corporate relationship. An independent issuer document supplies the link and terms. If trades erase the share-count constraint, this method has no general recovery guarantee.

## Why even exact ratios can leave the parent unknown

Consider a fixed root, a known chronological order of $n$ issuers, positive rational factors $a_j$ with $a_1=1$, and a manager-specific root quantity $z_i$. In an ideal model without trading or rounding, any earlier issuer $k$ can distribute issuer $j$ at ratio $a_j/a_k$ while keeping its own share count unchanged. Choose each $z_i$ to be a multiple of all factor denominators. Induction along any such tree gives exactly the same final integer ledger $x_{ij}=z_i a_j$. For every pair, the observed ratio is $a_j/a_k$ whether or not there is a direct edge.

There are $(n-1)!$ possible trees because issuer $j$ can choose any one of $j-1$ earlier parents. With independent uniform choices of these parents, the common ledger leaves every choice equally likely. Even observing all manager counts, at most $\min(1,K/(j-1))$ success probability is possible on average for $K$ guesses for issuer $j$. Uniform guesses attain this bound for every tree. This is an exact minimax statement in this family. Manager-specific departures from perfect proportionality or external restrictions on feasible ratios can break the equivalence. The [observed sibling matches](RESULTS.md) illustrate the ambiguity. They do not show that the actual data follow the uniform tree model.
