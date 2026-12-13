# When event weighting becomes uniform

Let a response row at time t get weight 1+b if any recorded source has an event in the preceding L sessions, and 1 otherwise, with finite b > 0. Use weighted **mean** half-squared prediction loss plus a fixed penalty. The model, candidate set and penalty must be identical in the comparison.

**Proposition.** Suppose M irrelevant event streams are added to the calendar only. Each stream fires independently across streams and dates with probability q in (0,1). Across T response rows the chance that the weighted and unweighted objectives differ anywhere is at most

$$\min\{1, T(1-q)^{ML}\}.$$

Consequently, the absolute difference in expected average precision between the two fits is bounded by the same expression for a deterministic common fitting and tie rule. The conclusion also holds for any metric taking values in [0,1]. The probability is over the added calendars, conditional on the original prices, graph and calendar.

**Proof.** A particular row can remain unflagged only if all ML potential additional events are absent. The probability is at most $(1-q)^{ML}$. Sum over rows by the union bound. The windows may overlap. If every row is flagged, normalization divides out the common factor 1+b. The objectives then agree pointwise, hence the same selection rule gives the same answer. Off this event the metric can change by at most one. Taking expectations proves the bound. For failure probability at most $\delta$, it suffices that $M \ge \log(T/\delta)/[-L\log(1-q)]$.

With T=398, L=2, q=.02 and M=500 the bound is below one in a million. With a fixed **unnormalized** penalty and summed loss, constant weights instead change the effective penalty. Such a difference could be reproduced by tuning regularization alone.

## What can be said without independence?

Let f be the observed fraction of flagged rows. The total variation distance of normalized weights from uniform is exactly

$$\mathrm{TV} = \frac{bf(1-f)}{1+bf}.$$

Indeed, the flagged rows hold mass $f(1+b)/(1+bf)$, an excess of TV over f. The remaining rows lose the same mass. The change in the weighted mean of any fixed loss vector is at most TV times its range. This is a deterministic fixed-model statement. A very influential observation or near-tied coefficients can still change a fitted ranking.

The stock panels permit measurement of f directly. Independence of stock shocks is unnecessary for that calculation. Source-specific windows bypass the union across M sources, but they can emphasize only a few days or the wrong dates. This calculation gives no guarantee of commercial discovery, no causal interpretation and no novelty claim.
