# What can repeated share ratios identify?

## Observable

Use an exit as the example. Manager i reports xᵢ old shares and a signed change yᵢ in the candidate. Only xᵢ and yᵢ at least 20 enter the ratio scan. For an arrival use current continuing and entrant shares instead. Set G = 1,000,000. A manager supports exactly the integer interval

    Iᵢ = [ceil(G(yᵢ−1)/xᵢ), floor(G(yᵢ+1)/xᵢ)] ∩ [1, 1000G].

Construct a graph on managers using only later continuing holdings other than the candidate. Join two managers if, among positions with at least 20 shares each, at least 25 ratios of their counts fit in some interval [a, 1.001a] with a positive. Reversing the manager order leaves the test unchanged. A common scalar portfolio with multiplicative errors of magnitude at most ε satisfies this test on 25 qualifying positions whenever ((1+ε)/(1−ε))² ≤ 1.001. This follows by bounding the largest and smallest possible errors in each quotient. There is no converse. Two portfolios can share a block for many reasons.

For tick t let S(t) be the managers covering t and α the independence number of the induced graph. Set D = maxₜ α(S(t)). Report zero below four, otherwise the score D and the smallest maximizing tick. Nonadjacent managers are dissimilar by this criterion only. No probabilistic independence is assumed.

## Exact search

Take any feasible nonempty subset of managers. The greatest lower endpoint among them is itself covered by everyone in that subset, since it cannot exceed the common tick. Thus only left endpoints can first achieve an optimum. The number of covering rows bounds the feasible size from above. A connected component containing vertex v has optimum equal to the larger of the optimum without v and one plus the optimum after removing v and its neighbors. These are the exhaustive cases v excluded and v included. Disconnected component optima add. This proves the pruning and recurrence in [the scorer](../../../src/distinct.py), including the need to retain earlier ties. Worst-case graph search is exponential.

The [audit](../../../experiments/distinct_check.py) uses a separate event sweep and enumerates maximal cliques of the complement with rational arithmetic for portfolio comparisons. The largest such clique is the largest set of mutually nonconflicting managers. Both implementations reuse the same input holdings and security universe.

## Sufficient separation and sharpness

Assume that for every unsupported pair and every tick its supporting managers can be covered by at most B mutually similar groups plus at most e exceptional rows. Here each group must form a clique internally, with no condition on edges between groups. At most one member of each group and all e exceptions can be selected. Thus D ≤ B+e. If every genuine pair has at least s mutually nonconflicting managers at one tick, with s ≥ 4 and s > B+e, every genuine pair strictly outranks all unsupported pairs. For a unique rate also require all competing ticks to have smaller support. A single-share tolerance can leave several maximizing ticks.

The bound is attained by disjoint cliques plus isolated rows covering one tick. They can be realized by assigning each group its own 25 proportional control holdings and giving the exceptions no shared controls. Other managers can supply reporting coverage. At equality, an unrelated pair can tie a genuine one. A true transfer with only identical portfolios can also collapse to a single witness. The assumptions do not follow from the observed scores.

Holding the universe fixed, changing r complete manager rows changes the **unthresholded** D by at most r. Delete those rows in both datasets. The unchanged induced subproblem has the same optimum in each. Either optimum can exceed that common value by at most r. Thus a gap exceeding 2r survives such changes if the winner stays above the reporting floor. Changing the reporting universe can change every conflict test and is outside the claim.

## Exact zero Pearson example with arbitrarily many competitors

Construct 25 blocks of eight exiting holders. In each block x = (100, 200, …, 800) and the candidate's signed change is y = (100, 200, …, 700, −400). Start the candidate at 1,000 shares per manager. The last holder in each block can receive 800 shares and sell 1,200. The within-block means are 450 and 300, and the mean product is 135,000. Hence covariance is zero. Add 100 managers with x = 0 and y = 300. The conditional means of y are identical across the two groups, preserving zero covariance in the full population.

Give each of arbitrarily many other continuing securities a positive initial position and a positive increase only among the 100 nonholders, with zero holdings among all exiting holders. Each meets the 100-manager requirement. Its signed change has strictly negative covariance with x because the product is always zero and both means are positive. Absolute Pearson therefore ranks all these candidates above the genuine one. None has qualifying coholders. The genuine candidate has 175 mutually nonconflicting supporters at rate one, no shared controls among them and D = 175. This construction meets the 200-holder exit rule. The [executable example](../../../tests/test_distinct.py) checks 1,000 competitors. It is a conditional possibility proof, independent of the historical scores.

## Fundamental ambiguity

Even exact agreement does not establish that a transaction caused the changes. For an exit with unobserved net trades u, write y = rx + u. For any other rate q, choosing u′ = u + (r−q)x gives exactly the same y. In the integer example, both r = 1 with sales and q = 0 with unrelated purchases and sales produce feasible identical quarter-end inventories. A cash acquisition plus those trades can mimic a stock acquisition. No rule using only these snapshots distinguishes the two worlds uniformly. With a uniform prior on L observationally identical possible recipients and one true recipient, a list of k distinct guesses succeeds with probability min(k,L)/L, attained by any fixed list of that size. Restrictions on trades or independent documents are essential.

These results concern a particular observable and a conditional separation model. They do not identify suppliers from returns, certify independence of managers, or rule out better methods under stronger assumptions.
