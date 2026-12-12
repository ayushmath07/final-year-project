# When can fund prices identify the stocks inside?

A fund adds a measurement that stock prices alone do not supply. Under exact equal-dollar accounting, its growth must agree with the growth of the sum of its members' rebased prices. One ideal daily observation can uniquely determine a finite partition with probability one. That result depends on exact measurements. Even tiny errors can erase the distinction between two candidate portfolios. The size of the smallest change in the accounting equations determines stability.

This note derives the [frozen method](PROTOCOL.md) implemented in [basket_partition.py](../../../src/basket_partition.py) and [partition_rank.py](../../../experiments/partition_rank.py). The identification results apply to an idealized family of disjoint funds. They do not establish causal links between companies.

## 1. Conservation of invested value

Let $n$ issuers have positive adjusted levels $P_i(t)$ and let $K$ labeled funds have levels $F_k(t)$. An assignment $a$ gives every issuer exactly one label. Write $A_{ki}=1$ if $a_i=k$ and zero otherwise. We allow empty candidate groups and impose no size constraints. One matrix $A$ applies across both panels.

Within a panel let $b$ denote its price reference. Define $u_i(t)=P_i(t)/P_i(b)$. Investing equal amounts at reference prices gives relative share quantities proportional to $1/P_i(b)$. If these quantities are held through an interval $I=(s,t]$ of $\ell_I$ trading days, the ideal growth factor of a nonempty true basket is

$$
G_{kI}=\frac{F_k(t)}{F_k(s)}
=\frac{\sum_{i:a_i^*=k} u_i(t)}{\sum_{i:a_i^*=k} u_i(s)}.
$$

This follows by dividing ending invested value by starting invested value. An equal initial allocation allows weights to drift. The reference need not coincide with the first observed day of the panel. Cross-multiplying gives a linear test for the unknown indicators. Define the contribution tensor $c$, the linear map $C$, and the objective by

$$
c_{kiI}=\frac{100}{\sqrt{\ell_I}}\left[u_i(t)-G_{kI}u_i(s)\right],
\qquad
(CA)_{kI}=\sum_i A_{ki}c_{kiI},
\qquad
J(A)=\|CA\|=\frac{1}{T}\sum_{k,I}|(CA)_{kI}|.
$$

Here $T$ counts intervals. The absolute value comes **after** adding the signed changes within each fund. Under ideal accounting $CA^*=0$. An empty candidate group has zero residual by definition. Assigning its stocks elsewhere can still incur a cost in their destination groups. The loss sums across funds without normalizing for fund size.

The study uses 1-, 5- and 15-session windows, split at the September 19, 2025 close, with June 11 and September 10 references respectively. The 84 daily windows generate $T=216$ windows across all three lengths. Dividing by the square root of length is a scale convention. Overlapping windows reuse the same observations and do not provide 216 independent draws.

## 2. A lower bound that can be checked independently

For any array $z$ with $|z_{kI}|\le 1$, define issuer prices and a witness value

$$
p_{ki}(z)=\frac1T\sum_I z_{kI}c_{kiI},
\qquad
d(z)=\sum_i\min_k p_{ki}(z).
$$

Since $|x|\ge zx$ for $|z|\le1$, every assignment obeys

$$
J(A)\ge \frac1T\sum_{k,I}z_{kI}(CA)_{kI}
=\sum_i p_{a_i i}(z)\ge d(z).
$$

Thus $L=\max(0,d(z))$ and the cost $U$ of any feasible assignment bracket the integer optimum $J_{\rm opt}$. The returned assignment's excess cost is at most $U-L$. This is a statement about the accounting objective. A small cost gap alone gives no bound on the number of misassigned stocks.

For the fractional relaxation, replace each indicator column by nonnegative weights summing to one. Maximizing the bilinear expression above over $z$ gives $J(A)$ by taking the sign of each residual. Both feasible sets are compact convex polytopes. Bilinear minimax permits exchanging minimum and maximum. Minimizing each column at fixed $z$ selects its cheapest label, proving that the **fractional** optimum equals $\max_z d(z)$. Integer solutions can cost more.

### Smoothing and search

At temperature $\tau>0$ replace each minimum by

$$
s_i(z)=-\tau\log\sum_k e^{-p_{ki}(z)/\tau},
\qquad D_\tau(z)=\sum_i s_i(z).
$$

Factor out the largest exponential. The remaining sum lies between 1 and $K$, so

$$
d(z)-n\tau\log K\le D_\tau(z)\le d(z).
$$

The same two-sided comparison holds for the maxima over the box. The bound controls smoothing only. A stopped optimizer can have additional error. Differentiating gives

$$
w_{ki}=\frac{e^{-p_{ki}/\tau}}{\sum_h e^{-p_{hi}/\tau}},
\qquad
\frac{\partial D_\tau}{\partial z_{kI}}=\frac1T\sum_i w_{ki}c_{kiI}.
$$

The implementation minimizes $-D_\tau$ with box-constrained L-BFGS-B, beginning at zero and reusing the last iterate at temperatures 0.05, 0.01 and 0.002. The lower bound uses the unsmoothed $d$ at the final feasible iterate. Its validity requires no convergence assumption. Floating-point replay checks numerical agreement without providing directed-rounding guarantees.

The final $w$ supplies one modal start and 12 sampled assignments using seed 20251031. These weights are search aids with no calibrated probability interpretation. For each issuer in random order, remove its contribution and call the remaining residual $R$. Inserting it into group $k$ changes the unscaled total by

$$
\Delta_{ki}=\sum_I\left(|R_{kI}+c_{kiI}|-|R_{kI}|\right).
$$

Move to the cheapest group only if it improves on reinsertion into the current group by more than $10^{-9}$ before division by $T$. Stop after a sweep without a move or after 50 sweeps. Keep the cheapest assignment seen, including the original mode. Even a complete sweep without a move allows a profitable exchange involving multiple stocks.

## 3. What can one witness say about one issuer?

Define the nonnegative reduced cost $r_{ki}=p_{ki}-\min_h p_{hi}$. Keeping the terms dropped in the lower bound gives

$$
J(A)\ge d(z)+\sum_i r_{a_i i}.
$$

For a specified tolerance $B$ on total cost, label $k$ is impossible for issuer $i$ whenever $d(z)+r_{ki}>B$. Equality leaves the label possible under this test. If at least one assignment has cost at most $B$ and exactly one label survives for an issuer, that label is forced throughout this set. Several surviving labels need not each have a feasible completion. Use the raw value $d(z)$ in this sum. Replacing a negative $d(z)$ by zero before adding the reduced cost can invalidate the test.

Taking $B=U+\varepsilon$ covers every assignment within $\varepsilon\ge0$ of the optimum. A statement about the actual portfolio requires the separate assumption $J(A^*)\le B$. In particular, a low-cost but misspecified model can exclude a genuine member. The test can also exclude nothing.

### Bounding many changes at once

Let $a$ be the returned labels. For each issuer define $b_i=\min_{k\ne a_i}r_{ki}$ and sort these costs from smallest to largest. Any assignment differing from $a$ in at least $h$ places must spend at least $\sum_{j=1}^h b_{(j)}$ in reduced cost. This holds because each changed column contributes at least its own minimum alternative cost and the unchanged columns contribute nonnegative costs. Thus if this sum exceeds $B-d(z)$, every assignment costing at most $B$ agrees with $a$ on at least $n-h+1$ columns. This can constrain collective changes even when no individual label is forced. The [implementation](../../../src/basket_partition.py) adds a numerical tolerance to the budget. An agreement bound on alternative fits is meaningful for actual holdings only when the true assignment satisfies the budget.

## 4. Finite errors and signed changes

Fix a target partition $A^*$. A reassignment adds stocks to some groups and removes them from others. For each fund its residual changes by

$$
[C(A-A^*)]_{kI}
=\sum_{i:a_i=k,\ a_i^*\ne k} c_{kiI}
-\sum_{i:a_i^*=k,\ a_i\ne k} c_{kiI}.
$$

Define the separation $\gamma=\min_{A\ne A^*}\|C(A-A^*)\|$ over integer candidates. This minimum tests entire rearrangements because many individually large changes may cancel.

**Stability.** Suppose $J(A^*)\le\eta$. The reverse triangle inequality gives $J(A)\ge\gamma-\eta$ for each wrong assignment. Since $J_{\rm opt}\le\eta$, the condition $\gamma>2\eta+\varepsilon$ forces every $\varepsilon$-optimal assignment to equal $A^*$. In particular one can use $\varepsilon=U-L$ for the search output. Verifying the gap alone does not verify the separation or the model error.

A second version separates ideal and observed measurements. Let $C_0A^*=0$ and suppose $\sup_A\|(C-C_0)A\|\le\eta$. For example, an absolute error at most $\rho$ per tensor entry implies this bound with $\eta=n\rho$, since each issuer contributes to exactly one fund per interval. Write $\gamma_0=\min_{A\ne A^*}\|C_0(A-A^*)\|$. The observed target costs at most $\eta$, and every wrong candidate costs at least $\gamma_0-\eta$. Thus $\gamma_0>2\eta+\varepsilon$ suffices again. Both conditions are sufficient. Computing either separation generally requires the unknown target and a search over alternatives.

## 5. Exact identification and the chance of a near coincidence

Fix the roster, labels, references, true nonempty baskets and observation schedule in advance. Assume ideal accounting. Consider one daily interval with stock simple returns $x_i=P_i(t)/P_i(s)-1$. Use decimal returns. The true fund return $y_k=G_{kI}-1$ is the average of its members' returns weighted in proportion to $u_j(s)$.

Fix a wrong candidate before observing returns. It assigns some issuer $i$ to a group $k$ that does not truly contain it. Choose one such pair deterministically. Conditional on the past and **all other current stock returns**, $y_k$ is known because the true basket $k$ excludes $i$. The candidate's residual in this group is

$$
H_I=(C_0A)_{kI}
=100\sum_{j:a_j=k}u_j(s)(x_j-y_k)
=100u_i(s)x_i+b_I,
$$

where $b_I$ is fixed under this conditioning. Conditioning also on the contemporaneous return of the issuer's true fund could reveal $x_i$ and spoil the argument.

**One exact day.** If each stock's conditional return distribution has no atoms and $u_i(s)>0$, the chance that $H_I=0$ is zero. Only one value of $x_i$ can solve this equation. There are at most $K^n-1$ wrong assignments, so their union still has probability zero. The true assignment is almost surely the unique zero-cost integer solution, even when empty candidate groups are allowed. This argument says nothing about how quickly the solution can be found or the number of digits required to distinguish it.

**Several days with tolerance.** Choose $q$ distinct one-day windows in time order, in advance. At each step assume the prior relative level is at least $m>0$ almost surely and the conditional simple-return density given the past and other current stocks is bounded by $M$. Assume these bounds for every stock that could be chosen above. For each fixed alternative use the same moved stock and destination on all days. The slope in the last equation is at least $100m$, so the conditional density of $H_I$ is at most $D=M/(100m)$. Hence

$$
\Pr\left(\exists A\ne A^*:\ |H_{I_j}(A)|\le\delta\ \text{for every } j\right)
\le\min\left\{1,(K^n-1)\left[\min(1,2D\delta)\right]^q\right\}.
$$

Indeed, each step has conditional probability at most $\min(1,2D\delta)$. Integrating out the other current returns preserves this bound given the past. Earlier events are known by then, so repeated conditional expectation gives the product for a fixed alternative. A union bound covers all fixed alternatives, including whichever one a search later selects. No independence across days is needed. Conditioning on future observations, or counting the longer overlapping windows as extra days, would require a different proof.

**From daily tolerances to the actual loss.** The global requirement $\|C_0A\|\le h$ implies $\sum_{j=1}^q|H_{I_j}(A)|\le Th$. It does not require every daily residual to be at most $h$. The conditional density bound persists when conditioning just on previous selected residuals, by averaging over the richer histories. Iterating it bounds their joint density by $D^q$. The region with sum of absolute coordinates at most $Th$ has volume $2^q(Th)^q/q!$, from one simplex in each orthant. Since $C_0A^*=0$, another union bound yields

$$
\Pr(\gamma_0\le h)
\le \min\left\{1,(K^n-1)\frac{(2DTh)^q}{q!}\right\}.
$$

Setting $h=2\eta+\varepsilon$ bounds the probability of insufficient ideal separation under these assumptions for fixed error and optimization budgets. The bound can easily equal one given the enormous candidate count. Rounded observations may have atoms. Highly predictable returns can make $M$ large. A retrospectively selected complete-case roster would need its own conditional assumptions. These formulas supply no empirical confidence level for the frozen search.

## 6. An ambiguity that more observations cannot remove

Suppose two issuers in different groups have identical rebased paths at every reference and observation, for example because their price paths are proportional. Swapping their labels preserves every group's sum at every time and every candidate residual. The two ideal portfolios generate identical observable prices. With an equal prior on these two possibilities, any estimator using only these observations succeeds at exact assignment with probability at most one half. Extending the observation period leaves this ambiguity intact for as long as the paths remain proportional. Near equality can produce very small signed changes even when exact uniqueness holds.

## 7. From assignments to the frozen rankings

For Invesco, let $g_i$ be the October 31 level divided by the September 10 level. The score $A_{ki}+g_i/(1+g_i)$ places members first, ordered by growth since the reference. This ordering follows the ideal equal-dollar model. For Fidelity the known fund pairing selects the inferred group. Within that group the method fits nonnegative weights summing to at most one to minimize mean absolute daily tracking error. Members receive one plus their fitted weight and outsiders receive zero. Scores are rounded to ten decimals with ticker ties resolved alphabetically.

Neither the membership bound nor exact identification certifies a top-ten ranking or the transferred Fidelity weights. Missing holdings, additional share classes, changes in membership, fees, fund price deviations and imperfect price adjustment can all break the accounting identity. Real holdings must therefore be checked independently. Even perfect reconstruction here would identify a fund's exposures under a specific accounting rule. It would leave supplier relationships and the direction of economic shocks unresolved.
