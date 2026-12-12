# A probability bound for a share ratio inferred from the same portfolios

Suppose $x_i$ shares were eligible for a conversion and $y_i$ shares were received or added to a portfolio. Managers trade, so only some rows might obey the same ratio. The [previous method](../allotments/THEORY.md) learned one ratio on half the rows and tested it on the others. Here each potential witness gets to propose one ratio and the remaining rows test it. The conditional bound accounts for the search. The counting argument builds on the classical [permutation hit problem and rook numbers](https://math.osu.edu/sites/default/files/perfect%20shuffle.pdf#page=2). No claim of priority for that mathematics is intended.

## The scan

For a fixed pair keep the $n$ rows having both counts at least 20. Given integer tick $t$ with denominator $D=10^6$, the row matches if $|t x_i-D y_i|\le D$. Its compatible ticks are a closed integer interval

$$
L_i=\left\lceil D(y_i-1)/x_i\right\rceil,\qquad
U_i=\min\{1000D,\left\lfloor D(y_i+1)/x_i\right\rfloor\}.
$$

Intervals with $L_i>U_i$ are empty. On this finite grid a positive maximum overlap always occurs at a start $L_i$. Counting starts at or before each start and subtracting ends strictly before it gives the exact maximum in $O(n\log n)$ time. This is the pooled count comparator. The statistical score scans only starts with at least four matches. A highly unusual pattern at an interior tick need not maximize overlap and can be missed. Ticks restrict precision for very large positions.

## Conditional assignments and a count bound

Fix the filtered rows, their $x_i$, the bin $b_i=\lfloor\log_2 y_i\rfloor$ for each, and each bin's multiset of y values. Under the reference null, independently permute the values uniformly within bins, labeling repeated values by their original row to count multiplicities. For each possible anchor $i$ condition additionally on its assigned value, remove that row and value, and fix $t=L_i$. Conditional on this information the remaining permutations are still uniform. A singleton bin elsewhere can contribute a certain match. It must be kept.

In a residual bin of size $s$, form a bipartite graph. A row admits a value if it matches that tick. Write $d$ for row degrees and $e$ for column degrees. Let $H_b$ be the number of matched rows in the permuted bin. For $j$ selected rows to match, their assigned columns must be distinct. There are $(s)_j$ ordered possible assignments to these rows, with $(s)_j=s!/(s-j)!$. Ignoring column collisions bounds the number of successful assignments by the product of their row degrees. Summing over row subsets and repeating with the graph transposed gives

$$
E\binom{H_b}{j}\le a_{bj}
=\frac{\min\{e_j(d),e_j(e)\}}{(s)_j},
$$

where $e_j(v)$ is the elementary symmetric polynomial, the coefficient of $z^j$ in $\prod_k(1+v_k z)$. The zeroth coefficient is one. Degrees can be computed by sorting values and searching the inclusive bounds for each row. Counting ranges by differences gives the column degrees. The implementation uses integer arithmetic with a common denominator $s!$ in each bin. For graphs consisting of disjoint edges, the inequality is exact.

Let $H=\sum_b H_b$ without the anchor. Independence across bins and the coefficient identity for $(1+z)^H$ imply

$$
P(H\ge h)\ \le\ E\binom{H}{h}\ \le\
B(h)=[z^h]\prod_b\left(\sum_{j=0}^{s_b}a_{bj}z^j\right).
$$

The upper bound can be loose when many pairs are compatible. A direct calculation at the observed count still gives a valid conservative p-value. For any level $u<1$, let $h_*$ be the smallest count for which $B(h_*)\le u$, if one exists. Then the event $B(H)\le u$ implies $H\ge h_*$ and has probability at most $B(h_*)\le u$. This works even if the bounds are nonmonotone. Setting the value to one at untested anchors or insufficient support can only reduce rejection. Removing the conditioning on the anchor value preserves this guarantee by averaging.

Finally multiply the smallest anchor bound by $n$ and cap at one. The union bound is valid despite dependence between anchors. The score is minus the natural log of this corrected bound. Selecting a small subset of anchor rows *after* seeing which ones match and charging only for those rows would be invalid. The implemented correction charges for every retained coholder. A second union bound over all candidate pairs gives the registered alert rule. It requires each true null to hold conditional on eligibility, including the case and candidate selection. Neither bound requires independence between securities.

## Scope

The null describes how fine share counts are assigned, conditional on coarse sizes. Same-mandate accounts, coordinated trading, shared ownership, rounding and reporting changes can violate the null without a legal transfer. Even a perfect ratio need not identify a direct link, as the [shared-ancestor example](../allotments/RESULTS.md) shows. A low bound is a reason to check a document. It is not the probability that a particular corporate relationship is false. The raw and logarithmic Pearson controls and the uncalibrated interval count are evaluated independently of this bound.

[Implementation](../../../src/witness.py) · [Exhaustive small cases](../../../tests/test_witness.py) · [Registered design](PROTOCOL.md)
