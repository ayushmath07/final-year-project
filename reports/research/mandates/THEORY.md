# When a sign-changing response is detectable

The [frozen score](PROTOCOL.md) asks a two-day question. Knowing which day the candidate moved sharply, can we identify which of two observed manager returns belonged to that day? A response can help with that assignment even when its average signed effect vanishes.

## A conditional likelihood for paired days

Pair the largest and smallest absolute candidate moves within a block, then the next largest and smallest, and continue without reusing sessions. Let $(a,b)$ be the candidate returns and $(u,v)$ the outcome returns in the observed order. Conditional on the candidate and on the **unordered** outcome pair, the probability of the observed assignment under independent conditional densities $f$ is

$$
p_f=\frac{f(u\mid a)f(v\mid b)}
{f(u\mid a)f(v\mid b)+f(v\mid a)f(u\mid b)}.
$$

A tie contributes $1/2$. Use the unit-scale Laplace density $L(z)=\exp(-|z|)/2$. At each of two fixed slopes $c\in\{0.1,0.3\}$ use both $f_+(y\mid x)=L(y-cx)$ and $f_\pm(y\mid x)=[L(y-cx)+L(y+cx)]/2$. The score for a candidate is

$$
\log E = \log\left(\frac14\sum_f\prod_{\text{pairs}}2p_f\right).
$$

The path average commits each component to the same model across the entire record. Choosing a different winning model after looking at every pair would forfeit the calibration. No correlation is used to select the pairs or combine the paths. Conditional likelihoods and likelihood-ratio tests have a long history. The result below concerns this pairing, response family and discovery budget. There is no claim of historical priority.

**Null property.** Suppose, conditional on the candidate path and the unordered outcome pairs, all assignments within pairs are independent fair flips. Then $E$ has expectation one. For each pair the two assignments contribute $2p_f$ and $2(1-p_f)$, averaging to one. Conditional independence gives the product statement and linearity gives the path average. This applies in particular to an independent candidate and an iid outcome. Fairness of each flip alone would not justify multiplying across dependent pairs. Market regimes, common events, serial dependence, data selection and estimation can break the condition. The real scores are rankings without a claimed market false-positive rate.

## A bound for a fixed investigation budget

Consider one true driver among $n$ candidates. Let its evidence be $E_*$. For threshold $h>0$, the expected number of nulls scoring at least $h$ is at most $(n-1)/h$ by Markov's inequality. Another application gives

$$
P(\text{true driver in top }K)\ \ge\ P(E_*\ge h)-\frac{n-1}{Kh}.
$$

Indeed, if the true evidence clears the threshold and fewer than $K$ nulls clear it, selection is guaranteed even under adverse tie breaking. No independence across candidates or between the two events is needed. The first term is the power to clear the threshold. Calibration alone does not guarantee it.

## A model with zero correlation and consistent recovery

For each session draw independent Gaussian candidate moves $X_1,\ldots,X_n$ with mean zero and variance one. Independently draw a fair sign $S$ and standard Laplace noise $\epsilon$. Let

$$
Y=b S X_*+\epsilon,\qquad b=0.3.
$$

Use independent sessions. The model represents a changing response sign, not a claim about how an actual manager values its holdings. All population Pearson correlations are zero because $E[S]=0$. Yet $E[Y^2\mid X_*]=2+b^2X_*^2$. Conditioning on a large absolute driver move increases outcome dispersion.

Use blocks of 20 sessions. The true folded path is in the mixture. Given the driver and unordered pairs, the expected log factor for each pair equals the relative entropy of a Bernoulli assignment with probability $p_f$ from a fair flip. It is nonnegative and positive in expectation. To see strictness, two different absolute driver values give different conditional second moments, hence different densities. Positive densities with a nonconstant ratio give unequal assignment probabilities on a set of positive probability. The paired magnitudes are almost surely different. Log factors have finite absolute expectation, since the Laplace log density is Lipschitz in its shift and the Gaussian magnitudes have finite means. Blocks are iid, so the law of large numbers gives positive limiting log growth per block for the true path. The mixture loses at most $\log 4$ relative to that path. Taking $h$ exponentially increasing at any smaller positive block rate in the bound proves that recovery probability tends to one for fixed $n$ and $K$. The same conclusion holds when $\log((n-1)/K)$ grows more slowly than that log evidence.

**What Pearson can do in this same model.** Zero population correlation does not imply a uniform finite-sample ranking. Let $r_j$ be sample Pearson. With fixed $n$, the multivariate central limit theorem applied to $X_jY$, followed by consistency of the sample scales, gives independent normal limits for $\sqrt{T}r_j$ as sessions $T$ grow. The centering product of sample means is negligible on this scale. Cross terms vanish by independence and centering of the null drivers. Each null variance is one, whereas the true limiting variance is

$$
s^2=\frac{E[X_*^2Y^2]}{E[Y^2]}=\frac{2+3b^2}{2+b^2}.
$$

The limit has no ties. Replace the true normal by a standard normal temporarily. Its absolute rank is then uniform, so the top-$K$ event has probability $K/n$. On $|z|\le c$ the true-to-standard density ratio is bounded above by $\exp(c^2(1-s^{-2})/2)/s$. Adding the remaining true tail gives

$$
\lim_{T\to\infty}P(\text{Pearson hit})\le
\frac{K}{ns}\exp\left(\frac{c^2}{2}(1-s^{-2})\right)+2\Phi(-c/s).
$$

For $c=3$, $n=489$ and $K=10$, this is at most 0.032031. Thus the limiting ratio of hit probabilities is **at least 31.22** in this model. This is an asymptotic theorem, independent of the simulation. It gives no finite-session market guarantee.

If the full conditional family, slope and a uniform single-driver prior are known, the exact finite-sample optimal list ranks full-path likelihoods $\prod_t f_\pm(Y_t\mid X_{jt})$. Bayes' rule makes those proportional to the posterior driver probabilities, whose largest $K$ maximize the conditional hit probability. Conditioning on unordered pairs sacrifices some of that information in return for a null argument that does not require fitting the marginal outcome density. The proposed method is not asserted to be optimal under arbitrary misspecification.

## Independent finite-sample check

The [confirmation settings](CONFIRM.md) were committed at [5380821](https://github.com/ayushmath07/final-year-project/commit/5380821) after exploratory runs and before this simulation. Draw 10,000 independent true-driver and outcome panels with 4,000 sessions each. For the paired method, $h=976$ makes the null penalty exactly $488/(10\cdot976)=0.05$. In 7,115 panels the true evidence reached that threshold.

For Pearson, condition on the true driver and outcome. Centering each independent Gaussian distractor leaves an isotropic normal in the $(T-1)$-dimensional subspace orthogonal to the constant vector. Its normalized direction is uniform on the sphere. Its squared projection onto the unit centered outcome has a beta distribution with parameters $1/2,(T-2)/2$, by the ratio of independent chi-squared coordinates to their sum. This does not require the outcome itself to be Gaussian. If $p$ is that distribution's upper tail at $r_*^2$, the conditional chance of a Pearson hit is $P(\operatorname{Binomial}(488,p)\le9)$. Averaging this quantity integrates out the distractors. The result was 0.022304.

Both trial quantities lie in $[0,1]$. For each of the two one-sided bounds, Hoeffding's inequality gives error at most 0.025 using radius $\sqrt{\log(40)/(2\cdot10000)}=0.013581$. By a union bound, with at least 95% simulation confidence,

* paired top-ten probability is at least $0.7115-0.013581-0.05$, approximately 0.64792,
* Pearson top-ten probability is at most $0.022304+0.013581$, approximately 0.03588,
* the probability ratio is at least **18.05×**, rounded down from the unrounded bounds.

This is a lower confidence bound under the specified generator, assuming independent simulation draws. It is not a measured 18-fold improvement in shares or real holdings. The construction cannot distinguish an intervention from a common cause without assumptions on the origin of the shock. [Calculation](certificate.json) · [Trial quantities](certificate_trials.csv) · [Earlier identification counterexample](../distribution_recovery/IDENTIFICATION.md)
