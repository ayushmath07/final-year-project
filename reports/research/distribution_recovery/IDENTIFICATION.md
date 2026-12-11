# What stock returns can identify about a hidden network

## Observational equivalence at any network size

Let there be $m$ origins and $n$ destinations. At each session draw independent standard normal origin innovations $U_{it}$ and destination innovations $E_{j,t+1}$. Let $g(u)=1\{|u|>c\}$ for $c>0$. Fix positive coefficients $b_{ij}$ for every origin–destination pair, and let $G$ be any subset of those pairs. Consider this structural family.

$$
X_{it}=U_{it},\qquad
Y_{j,t+1}=E_{j,t+1}\left(1+
\sum_{i:(i,j)\in G} b_{ij}g(X_{it})+
\sum_{i:(i,j)\notin G} b_{ij}g(U_{it})\right).
$$

An arrow from $X_i$ to $Y_j$ exists exactly when $(i,j)\in G$. Else the latent innovation drives both observed returns. Substitution of $X=U$ shows that the joint law of every observed return path is the same for every $G$. The argument applies with arbitrary history length, measured lag, and perfect knowledge of the price distribution. There is no reverse transmission in the construction.

Suppose each origin has exactly $d$ direct edges, where $1\le d<n$, and an investigator can report $K$ candidates per origin. Under a uniform prior on the $\binom nd^m$ equally compatible graphs, the observation is independent of $G$. Each selected pair has probability $d/n$ of being a direct edge, including when the candidate selection is randomized. Consequently every method has average $mKd/n$ verified edges across these models, and its worst-case expectation is at most that value. Uniform candidate selection attains the bound for every graph. Exact recovery with no verified pairs has prior-average probability at most $1/\binom nd^m$. Pairwise return dependence can be abundant even when no direct arrows exist, as represented by $G=\varnothing$.

The same construction allows an arbitrary set of observationally suspicious pairs by setting the other coefficients to zero. In the simulation, that set contains 240 pairs. The same prices are obtained when all 240 effects are direct and when all 240 effects are latent. This proves failure of identification over a specified model class. It leaves open performance under additional restrictions and under commercial records or interventions. A commercial tie may also exist without moving prices, which makes identifiability of the entire contract network even more demanding.

## Exactly zero correlation and a nonzero distribution response

In this family $E_{j,t+1}$ has conditional mean zero given the origins. Hence $\operatorname{Cov}(X_{it},Y_{j,t+1})=0$ for every pair, even when $b_{ij}>0$. Conditional on all other shocks, if $g(X_i)$ changes from zero to one the destination's Gaussian scale increases from $s>0$ to $s+b_{ij}$. For a fixed cutoff $q>0$, $\Phi(q/(s+b_{ij}))<\Phi(q/s)$. The inequality reverses for $q<0$. Averaging over other independent shocks preserves the strict inequality. A signed CDF cutoff away from zero therefore captures an effect that disappears from conditional means.

For a source, define low and high magnitude groups from a calibration window. At each fixed candidate cutoff $q_d$, estimate $\delta_d=P(Y\le q_d\mid\mathrm{high})-P(Y\le q_d\mid\mathrm{low})$. Let $\widehat\delta_A$ and $\widehat\delta_B$ be estimates from two chronological blocks. The score is $D^{-1}\widehat\delta_A^\top\widehat\delta_B$ with $D$ cutoffs. For independent identically distributed pairs and fixed nonzero group counts in each block, the within-block means are unbiased. Conditional on those counts, independence gives expected score $D^{-1}\lVert\delta\rVert_2^2$. Cross-block consistency has no positive squared-noise term in that model. Short samples, persistence, changing mechanisms and few extreme source moves can still impair performance. The finite grid captures distribution differences at its selected cutoffs. Changes exclusively between those cutoffs are invisible.

The inner product is a cross-sample quadratic statistic in the same family as sample-split maximum mean discrepancy. Directed distribution or information comparisons have longstanding precedents. Here the features are lagged CDF contrasts after magnitude-based exposures, with cutoff selection entirely in the calibration year. [Shekhar, Kim and Ramdas on cross-MMD](https://arxiv.org/abs/2211.14908) · [Schreiber on transfer entropy](https://arxiv.org/abs/nlin/0001042)

### A sufficient sample condition in the ideal model

For $M$ tested pairs and $D$ cutoffs, assume the blocks contain independent session pairs and at least $r$ observations in each conditional group. Condition on the groups and their counts for each pair as needed. Each conditional CDF entry is a bounded sample mean. Hoeffding's inequality and a union bound give simultaneous coordinate error at most $\epsilon=2\sqrt{\log(8MD/\alpha)/(2r)}$ for both blocks' contrast vectors, with probability at least $1-\alpha$. Independence across different tested pairs is unnecessary for the union bound.

A null pair then has score at most $\epsilon^2$. For an alternative with $s=\lVert\delta\rVert_2/\sqrt D$, Cauchy–Schwarz gives a lower bound of $s^2-2s\epsilon-\epsilon^2$. Thus all alternatives outrank all nulls whenever the smallest alternative satisfies $s>(1+\sqrt3)\epsilon$. This is a conservative sufficient condition for separating distribution responses under the model. Stock sessions need not be independent and a distribution response can come from a latent common cause.

## What additional evidence changes the problem

In the structural counterexample, randomize $X_i$ independently of $U_i$, leaving every other equation unchanged. An edge in $G$ now changes the interventional destination distribution, and a latent-only relation leaves it invariant. This follows directly from the strict CDF inequality above. The randomized intervention identifies $G$ in that family. For market news used in place of randomization, the corresponding claims require a reason the information date moves the origin, an account of other channels into the candidate, and coverage of responses. Even a valid shock may identify an indirect total effect through intermediate firms. Direct contract evidence addresses a different part of the claim.

At a fixed review budget, maximizing expected confirmed links amounts to ranking by the conditional probability of verification given the admissible information, if candidate reviews have equal cost and one review's outcome does not change the other choices. This follows from linearity of expectation and swapping any selected lower-probability pair with an excluded higher-probability pair. Price data, independently dated events and commercial records constrain different aspects of this probability. An arbitrary returns-only ranker has no universal advantage in the observationally equivalent class.

The finite benchmark also limits the 10× claim. If list $i$ contains $L_i$ covered documented ties, even an oracle can count at most $\sum_i\min(K,L_i)$ hits. With $H_P>0$ Pearson hits, dividing that ceiling by $H_P$ gives the largest observable improvement on those labels. A benchmark can have insufficient headroom regardless of the algorithm. Missing documentary labels leave broader commercial recovery unresolved.
