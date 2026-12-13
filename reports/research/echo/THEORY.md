# When do recurring price surprises identify a partner?

A source has several unusual trading days. For each candidate, ask how many **different** source events could have elicited a response within two sessions. A single highly volatile week can put several candidate events near one source event. We allow several explanations of that week but assign at most one response to any selected source event.

The calculation below gives an exact likelihood under a specified calendar model. It also gives a finite example where the population covariance vanishes at every lag and ordinary absolute Pearson ranking misses the link. The assumptions that yield these results need separate scrutiny on financial data.

## 1. A conditional model of event dates and signs

Fix a calendar of $T$ sessions and a source with $m$ events. Its event dates $t_i$ are at least three sessions apart and at most $T-2$, using one-based indexing. Its signs are $s_i\in\{-1,1\}$. The windows $W_i=\{t_i,t_i+1,t_i+2\}$ are disjoint. The target has $q$ distinct marked days $Y$ with signs $v_t$. Target days need no minimum separation. Condition on the source calendar, its signs and the target count throughout.

Under the background model, choose a uniform $q$-element subset of the $T$ sessions and give each selected day an independent fair sign. Every marked target calendar has probability

$$
P_0(Y,v)=\binom{T}{q}^{-1}2^{-q}.
$$

Under the response model, choose $j$ different source events uniformly, with $1\le j\le\min(m,q)$. Each generates one response with delay $h=0,1,2$ of probability $w_h$, respectively. Use $w=(0.7,0.2,0.1)$ for the worked example. The sign agrees with the source with probability $p$ and opposes it with probability $1-p$. Draw these delays and signs independently across selected events. Complete the calendar with $q-j$ uniform additional days from the $T-j$ unoccupied sessions, with independent fair signs. These additional days can fall inside source windows.

For each source event, sum the weights of all compatible observed responses,

$$
a_i(p)=\sum_{h=0}^2 w_h\,\mathbf 1_{\{t_i+h\in Y\}}
\,2\left[p\,\mathbf 1_{\{v_{t_i+h}=s_i\}}+
(1-p)\,\mathbf 1_{\{v_{t_i+h}\ne s_i\}}\right].
$$

Terms for missing target dates are zero. A fair copy sign ($p=1/2$) makes this a timing-only quantity.

## 2. Summing over assignments

Write $e_j(a)=\sum_{|S|=j}\prod_{i\in S}a_i$ for the elementary symmetric polynomial. The likelihood ratio is

$$
L_{j,p}=\frac{P_{j,p}(Y,v)}{P_0(Y,v)}
=\frac{\binom Tj}{\binom qj}
  \frac{e_j(a(p))}{\binom mj}.
$$

**Proof.** For a fixed subset $S$ of the source events, choosing one compatible marked day per window gives a valid assignment. No target day can be used twice because the windows are disjoint. Summing the assignment probabilities therefore gives $\prod_{i\in S}(a_i/2)$. The remaining observed days and signs have probability $\binom{T-j}{q-j}^{-1}2^{-(q-j)}$ for every such choice. Average over $S$ and divide by $P_0$. The signs contribute $2^j$, which cancels the factors $1/2$. The ratio of calendar counts is $\binom{T}{q}/\binom{T-j}{q-j}=\binom{T}{j}/\binom{q}{j}$. This proves the formula. If windows overlap, the product can count a single target day twice. That case requires an explicit sum over injective assignments and a collision rule in the generating model.

The coefficient of $z^j$ in $\prod_i(1+a_i z)$ equals $e_j$. Start at $e_0=1$ and all other coefficients zero. For each window, update $e_r\gets e_r+a_i e_{r-1}$ in descending order through the largest desired degree. This takes $O(mj)$ operations and $O(j)$ storage and uses only nonnegative terms. Equivalently, with $P_\ell=\sum_i a_i^\ell$, logarithmic differentiation of the product gives Newton's identities

$$
r e_r=\sum_{\ell=1}^r(-1)^{\ell-1} e_{r-\ell}P_\ell.
$$

The second formula can accelerate block computations. Cancellation can leave small numerical traces where the exact answer is zero. Fewer than $j$ positive windows always implies $e_j=0$.

A mixture with fixed nonnegative probabilities $\pi_{j,p}$ summing to one has likelihood ratio $L=\sum_{j,p}\pi_{j,p}L_{j,p}$. This chooses one event count and sign parameter for the whole candidate. Mixing the sign parameters separately at each event describes a different law. A zero-response component, if desired, has $L_0=1$. Under the stated background, each likelihood ratio and the fixed mixture have expectation one. Consequently $P_0(L\ge u)\le1/u$ for $u>0$. A maximum over parameters chosen after seeing the target has no such automatic calibration.

## 3. Exact optimal review budget under the model

Suppose exactly one of $n$ candidates responds, with a uniform prior on its identity. Conditional on that identity, the candidates are independent. One follows the specified alternative and the other $n-1$ follow their respective backgrounds. The responding candidate's posterior probability of being candidate $i$ is $L_i/\sum_rL_r$ whenever the sum is positive. Thus the optimal use of $K$ distinct checks is to select the $K$ largest likelihood ratios. All choices within the cutoff tie have the same posterior success probability. If all likelihoods vanish, the observation has probability zero under the assumed one-responder model.

Let $L_{(1)}\ge\cdots\ge L_{(n)}$. The **exact maximum average success probability** is

$$
\frac1n\,\mathbb E_{0,\ldots,0}\left[\sum_{i=1}^K L_{(i)}\right].
$$

Indeed, the joint density relative to the all-background law is $\sum_iL_i/n$. Multiplying it by the posterior success probability cancels the denominator. No rule observing just these calendars can improve this average. With identical background and response laws across candidates and uniform tie resolution, permutation symmetry equalizes conditional success across true identities. The same rule is then minimax because the worst success cannot exceed the optimum uniform-prior average.

If the alternative equals the background, the expression reduces to $K/n$. In particular a single proposed partner cannot be identified merely by presuming one exists. Real networks can have many responders or none, and selected companies can have unequal prior odds.

## 4. A finite bound from occupied windows

Let $R$ count the number of source windows containing one or more target days. Write $[x^q y^r]$ for coefficient extraction. Under the uniform fixed-count background,

$$
\Pr_0(R=r)=
\frac{[x^q y^r](1+x)^{T-3m}
\left(1+y\big((1+x)^3-1\big)\right)^m}{\binom Tq}.
$$

Each outside day can be absent or present. Each window can be empty or contribute any nonempty subset of its three days, marked once by $y$. This counts configurations exactly. Distinct windows are generally **dependent** when $q$ is fixed. A simpler upper bound for $u_j=\Pr_0(R\ge j)$ is

$$
u_j\le\min\left(1,\binom mj 3^j\frac{\binom qj}{\binom Tj}\right).
$$

Choose $j$ windows and one day in each, then use the probability that a random target contains those $j$ particular days. The union bound can count a busy window several times.

For fixed $j$, the planted target has $L_{j,p}>0$ almost surely under its own model. Every candidate with positive score must occupy at least $j$ windows. With common $q$ and independent backgrounds, at most $Z\sim\mathrm{Binomial}(n-1,u_j)$ background candidates can compete, where $Z$ counts those occupying enough windows. In particular,

$$
\Pr(\text{top-}K\ \text{success})\ge \Pr(Z\le K-1).
$$

This support argument also applies to any planted law guaranteeing a positive score under the fixed rule. For a mixture the direct support bound uses its smallest admissible $j$. Under the exact mixture law one can also average the fixed-$j$ bounds using $\pi_{j,p}$ as a lower bound on the mixture optimum. To see why, rank by $R$ alone. Given a planting of size $j$, this common rule succeeds whenever fewer than $K$ competitors occupy $j$ or more windows. The Bayes mixture rule cannot do worse on average. This latter statement need not hold separately for each component.

Date crowding sets a limit. As $q$ increases, more unrelated firms meet the window requirement. With $q=T$ and $p=1/2$ every date is present and all signs are fair. The response law then coincides with the background, and the optimal probability is exactly $K/n$. No number of planted dates can improve it in this case.

## 5. Zero covariance and a finite separation from absolute Pearson

To isolate timing, let signed returns equal the event sign on selected days and zero elsewhere. Under the original planting model with $p=1/2$, conditional on the entire source and on target event dates, each target sign has mean zero. Consequently every source–target cross-covariance vanishes, including at nonzero lags. Event magnitudes can still convey the relationship. This alone does **not** make the sample absolute correlation uninformative. A chance alignment of signs can give a large coefficient.

The next example strengthens the cancellation assumption to obtain a finite comparison with the sample ranking. It is a **different planting law**. Take $T=240$, $m=q=12$, $j=6$, $n=2{,}000$ candidates and $K=10$ checks.

* Give the source twelve separated event dates, six positive and six negative. Choose six of the dates uniformly to elicit immediate responses. Of these responses choose exactly three uniformly to copy the source sign and invert the other three.
* Draw the remaining six target events uniformly from days outside the twelve source dates, with independent fair signs. Each other candidate follows the uniform twelve-event background independently.

Every target sign still has conditional mean zero by symmetry, but the six response signs are dependent given the source. The source sum is zero. The sample cross-product with the responding target is $3-3=0$, so its sample Pearson coefficient is exactly zero in every realization. Both series have nonzero variance.

Use the **fixed** $L_{6,1/2}$ with the positive delay weights above. Its score is positive for the responder because six windows contain immediate responses. The exact coefficient formula gives $u_6\approx0.0014014900734$. Therefore the probability of retrieving the true responder in ten checks is at least

$$
\sum_{h=0}^{9}\binom{1999}h u_6^h(1-u_6)^{1999-h}
\approx0.99934481.
$$

For absolute sample Pearson, a competitor sharing exactly one source date always has a strictly positive score. The probability of this event is

$$
v=\frac{12\binom{228}{11}}{\binom{240}{12}}\approx0.35325328.
$$

If $B$ counts these competitors, success requires $B\le9$. Applying Markov's inequality to $\exp(-B)$ gives

$$
\Pr(\text{Pearson success})\le\Pr(B\le9)
\le e^9(1-v+v/e)^{1999}<10^{-215}.
$$

The separation concerns a deliberately sparse, exactly balanced construction and a fixed timing rule. Counting occupied windows alone also achieves the stated lower bound. Correlation of absolute returns can capture timing dependence. This example establishes a mechanism for separation from absolute Pearson on signed returns, with no claim that financial data exhibit exact cancellation.

## 6. Interpretation on observed prices

An observed calendar can have day-specific event rates, persistent volatility, exchange closures, suspensions, asymmetric signs and shared industry news. Selecting extreme returns from a common panel can couple the calendars even before ranking. Conditioning only on event counts does not remove these effects. In that setting the likelihood is a ranking statistic until its background law has been tested. A common driver producing a delayed response in another company can reproduce the same marked calendars as a direct transmission channel. An immediate match supplies no arrow of causation.

If calendars are constructed using a complete year, they describe historical evidence available at year-end. They cannot be interpreted as estimates available on each individual event date. A review budget comparison needs identical eligible pairs, cutoffs fixed before checking outcomes, and separate documentary evidence. The theoretical retrieval probabilities concern a known one-responder experiment and supply no empirical confidence level for a business network.
