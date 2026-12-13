# How much independent support does a missing pair have?

For each absent buyer–vendor pair, ask whether two potential routes between the firms would survive the loss of a single intermediary. Here “independent” means disjoint interior vertices in a bipartite graph. It makes no assumption that firms behave independently. A registered entity in two roles has two vertices. A failure of an entire legal entity could remove both at once.

## Counting without enumerating pairs of paths

Let $A$ be the binary matrix of input-year contracts. For buyer $i$ and vendor $j$ with $A_{ij}=0$, create a local bipartite graph $H$ between vendors $u$ used by $i$ and buyers $b$ using $j$. An edge $(u,b)$ exists if $A_{bu}=1$. Every such edge specifies one route $i,u,b,j$. Two edges of $H$ that have no shared endpoint specify two routes with disjoint interiors.

Write $L=AA^\top$ and $R=A^\top A$. Then $P=(LA)_{ij}$ counts all routes. For each buyer $b$ using $j$, $L_{ib}$ routes go through $b$. For each vendor $u$ used by $i$, $R_{uj}$ go through $u$. Start with $\binom P2$ unordered pairs. Subtract pairs sharing an internal buyer and those sharing an internal vendor. Two distinct routes cannot share both. Each list of intermediary degrees sums to $P$. Expanding the binomials therefore gives the exact number $D$ of size-two matchings in $H$,

$$
2D=P(P+1)-\big[(L\circ L)A\big]_{ij}-\big[A(R\circ R)\big]_{ij},
$$

where $\circ$ denotes elementwise multiplication. These products compute the counts for all candidate pairs together. Only missing pairs are ranked. The [integer implementation](../../../src/bridge_pairs.py) and [exhaustive small-graph test](../../../tests/test_partner_prediction.py) permit direct checks.

## What the counts certify

**Single-intermediary failure.** For $P>0$, every possible single interior vertex deletion leaves a route if and only if $D>0$. Two disjoint routes suffice. Conversely, if all pairs of edges in $H$ intersect, take two distinct edges meeting at a vertex. Any third edge avoiding that vertex would have to join their other endpoints. Those endpoints are in the same part of the bipartition. Hence a common vertex lies on every edge. With only one edge the assertion is immediate.

Write $\Delta$ for the maximum degree in $H$. The minimum surviving count is $P-\Delta$. Since all pairs from the largest star collide, $\binom{\Delta}{2}\le\binom P2-D$. This bounds the minimum surviving count below by

$$
P-\left\lfloor\frac{1+\sqrt{1+8(\binom P2-D)}}{2}\right\rfloor.
$$

The bound is attained when $H$ consists of one star and isolated edges. A large $P$ alone provides no such guarantee because all routes can go through a single vertex.

**Independent edge omissions.** Suppose a fixed true graph is observed by independently retaining each edge with probability $p>0$. Condition on the candidate edge being absent from the sample, when this event has positive probability. Each true three-edge route survives with probability $p^3$. Each disjoint pair survives with probability $p^6$, as the six edges are different. By linearity, the expected observed counts equal $p^3 P_{\rm true}$ and $p^6 D_{\rm true}$, where paths are counted with the candidate itself removed. The counts can be debiased under that law even though different witnesses overlap. The top-dollar sampling in this experiment need not follow this law. Missing information can suppress the two-route count especially severely.

## Why a route can be invisible to contemporaneous correlation

Take three buyers $i,b,c$ and vendors $u,v,j$. Over four days use these unit awards.

| Day | Awards |
|---|---|
| 1 | $i\to u$ |
| 2 | $i\to v$, $b\to j$, $c\to v$ |
| 3 | $b\to u$, $c\to j$ |
| 4 | None |

Buyer $i$ has totals $(1,1,0,0)$ and vendor $j$ has $(0,1,1,0)$. Their centered dot product is zero and both have nonzero variance. Nevertheless $P=2$ and $D=1$. Reassign $c\to v$ to $b\to v$ while retaining both $b\to j$ and $c\to j$. The two endpoint series and their degrees stay fixed and $P$ stays two, but $D$ drops to zero. The second case loses both routes if buyer $b$ disappears. These are **indirect routes**. There is no direct award between $i$ and $j$ in either history.

A conditional propagation interpretation is possible. Take an alternating, bidirectional, unit-delay linear diffusion with off-diagonal blocks $A$ and $A^\top$. A unit impulse at $i$ yields exactly $P$ units at $j$ after three steps, since the corresponding block of the cubed operator is $AA^\top A$. With positive edge gains bounded below by $g$, each surviving route contributes at least $g^3$. For $D>0$ a single intermediary deletion cannot remove that entire three-step response. This is a property of the stipulated dynamics. Observed awards alone do not identify gains, delays, signs, feedback or return propagation.

## What if identifiers are unreliable?

**Cloning can create apparent backups.** Start with a single route. Replace its middle buyer by $m$ registered copies and its middle vendor by $n$ copies, each with the original neighbors. The middle graph becomes $K_{m,n}$. Now $P=mn$ and $D=2\binom m2\binom n2$. Each choice of two buyers and two vendors gives two matchings. Counts can grow without bound even if a single actual company failure would still break the route. Normalization by the number of contacts cannot by itself determine which registrations belong together.

**A sharp interval under uncertain identity.** Fix broad groups of registrations using only historical names. Drop edges within such a group. Define the unit of review to be a missing ordered pair of different broad groups. Consider any resolution of identities between treating every registration separately and treating each broad group as one entity. Keep the broad groups fixed as reporting units at every resolution. Intermediate contacts can be joined when the two registrations are considered identical at the chosen resolution.

For endpoint groups $I,J$, form a set of **ordered intermediate group pairs** $(U,B)$. Include one if a route from some registration in $I$ to some registration in $J$ exists through vendor group $U$ and buyer group $B$. Require both joins of this route to be valid at the chosen resolution. Count each $(U,B)$ once, however many registrations support it. Let $H_-$ require exact registration joins and $H_+$ allow any within-group joins.

For every admissible identity resolution $\pi$,

$$
H_-\subseteq H_\pi\subseteq H_+,\qquad
P_-\le P_\pi\le P_+,\qquad
D_-\le D_\pi\le D_+.
$$

Relaxing an equality constraint can only add routes. Projection to the fixed group labels preserves set inclusion, so it can only add distinct middle edges. Every matching in a subgraph survives in its supergraph. Both endpoints of the interval are attained by the two extreme resolutions, simultaneously for every candidate pair. This proves sharp bounds under this particular model of identity uncertainty. Counting registrations without projection could reverse the inequality by duplicating a single witness.

The exploratory lower score keeps **group** degrees fixed and uses $P_-,D_-$ in the formula below. Its value is the minimum score over the stated resolutions because the formula is increasing in both counts. A route requiring a switch between registrations gets no credit. The score does not minimize worst-case rank or guarantee the correctness of the broad groups. A route counted by the lower score can still disappear under a different definition of admissible groups.

## Why different activity dates do not mean zero Pearson

For two nonzero, nonconstant activity series $x,y$ on $T$ dates with no simultaneous activity, $x^\top y=0$. After centering, absolute Pearson is

$$
|r|=\frac{\sum x}{\sqrt{T\sum x^2-(\sum x)^2}}\,
     \frac{\sum y}{\sqrt{T\sum y^2-(\sum y)^2}}.
$$

This follows directly by subtracting the product of the means from the mean of the product. It is positive and factors into one number per endpoint. Among such candidates it cannot distinguish calendars with the same endpoint sums and squared sums. This explains why we keep the exact-zero example separate from the real no-overlap diagnostic.

## Prediction is a separate assumption

Our rule scores a candidate with input degrees $d_i,e_j$ by

$$
s_{ij}=(d_i e_j)^{1/4}\log(1+P+D).
$$

The logarithm counts empty, one-route and two-disjoint-route choices on a compressed scale. The degree term favors entities with more observed opportunities. This functional form is empirical. The resilience theorem does not imply that the firms will sign a contract. Three-step paths, matchings, their counting identities and common-neighbor methods have established mathematical precedents. This test evaluates the specific score and its ablations. Establishing a broad novelty claim would require more evidence.

**Limit without a future formation law.** Fix every observed record to date. Let $N$ candidate pairs be unobserved. Suppose exactly $m$ of them will be documented and the review budget is $k\le N$. An adversary can assign the $m$ successes to any subset with the same history. For any randomized rule selecting $k$ distinct pairs, inclusion probabilities sum to $k$. Choosing the $m$ smallest probabilities bounds worst-case expected hits by $km/N$. Uniform selection attains that bound for every such future. Thus no procedure can guarantee a universal multiplicative advantage over random selection from that history. If a comparator names $k$ pairs, a future containing $\min(k,m)$ of those pairs already saturates the possible count. A universal tenfold guarantee against that comparator is impossible. These results leave distribution-specific improvements entirely open.
