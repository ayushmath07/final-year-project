# Which parts of a basket does its price path force?

## An identified set

Use T daily simple returns in basis points. The columns xᵢ of X are stock paths and y is the fund path. Let W consist of nonnegative weights with sum at most one. Cash has zero return. Define L(w) = ‖y−Xw‖₁/T. At discrepancy budget b the identified set is all w in W with L(w) ≤ b. An empty set rejects the model at that budget. The model assumes constant weights over the window. It need not describe a fund's actual operations.

Let D be the smallest feasible discrepancy. Let Dⱼ denote the corresponding minimum after deleting j. Both minima exist by compactness. For any b ≥ D, every compatible basket has positive weight on j **if and only if** b < Dⱼ. At equality a minimizing basket without j is feasible. This is a sharp decision even when the full fit is nonunique.

## A checkable bound

Write [a,b] for the mean of componentwise products. For any vector z of date weights with |zₜ| ≤ 1 define

    h = max(0, max_{i≠j} [z,xᵢ])
    s = [z,xⱼ] − h
    g = [z,y] − h.

For every w in W,

    L(w) ≥ [z,y−Xw] ≥ g − s wⱼ.

Indeed, each non-j stock contributes at most h times its weight and their total weight cannot exceed 1−wⱼ. When g > b and the set is nonempty, s must be positive and wⱼ ≥ (g−b)/s. Anyone can check this inequality using the price panel and z alone. It applies to every feasible basket, even if the chosen vector is suboptimal. The computation is a linear functional on dates, with no covariance estimate or correlation rank entering the proposed rule.

Maximizing g over the cube gives Dⱼ. To see this, write the restricted fit as the minimum over its weight simplex of the maximum over the cube of [z,y−Xw]. Finite-dimensional linear-program duality interchanges min and max for these compact polytopes. Maximizing the value of the restricted portfolio for fixed z puts its unit budget on the maximizing stock or cash. The resulting value is h. The unrestricted problem likewise gives D. A restricted dual optimizer zⱼ therefore supplies a lower bound at any budget b ≥ D. At b = D our score is the positive gap divided by s. We use the explicitly feasible unrestricted portfolio's loss as an upper bound on D in numerical computations. A gap at most 10⁻⁷ basis points is set to zero. Any optimum omitting a candidate witnesses a zero deletion gap without another optimization.

The precise smallest weight may exceed the displayed bound. In fact, whenever the identified set is nonempty,

    min wⱼ = max(0, sup_{|zₜ|≤1, s>0} (g−b)/s),

where the minimum on the left ranges over compatible portfolios. For a proof, fix a proposed mass m in [0,1]. The attainable paths are m xⱼ plus 1−m times the restricted convex hull, enlarged by the mean absolute error ball of radius b. This is a closed convex polytope. By separation it contains y exactly when g−s m ≤ b for every direction in the cube. Directions with s>0 give all lower bounds, s<0 give upper bounds and s=0 give feasibility constraints. Feasibility guarantees their intersection. An empty set of lower bounds leaves zero. Our cheaper single-direction score uses the optimizer of the deletion problem and can depend on the optimizer in a tie. It makes no claim of mathematical priority over existing convex identification methods.

## Stability, exact fit and a limit

If every stock path changes by at most η in mean absolute distance and the fund path by at most ξ, every feasible portfolio loss changes by at most η+ξ. This follows by the triangle inequality and the bound on total invested mass. Both minima change by at most η+ξ. Hence a deletion gap larger than 2(η+ξ) remains positive. This does not guarantee that the particular ordering of the bounds survives perturbation.

When two stock paths are identical, any weight on one can be moved to the other without affecting the fit. Neither individual stock is required at any feasible budget. More generally a stock in the convex hull of its alternatives and cash can be removed by redistributing its mass. Even a perfect fit gives no universal guarantee. For one true name drawn uniformly from L indistinguishable alternatives, any k-name list hits with probability at most min(k,L)/L. The bound is attained by distinct guesses. Independent measurements can break this symmetry.

## Zero-correlation example

Take three centered mutually orthogonal four-date paths a = (1,1,−1,−1), u = (1,−1,1,−1), v = (1,−1,−1,1). The first two stocks are a and −2a+u. Add 1,000 stocks u+cᵢv with distinct strictly positive cᵢ. A portfolio with weights 1/2 and 1/4 on the first two and 1/4 cash gives y = u/4. Its correlation with the first stock is exactly zero and all 1,001 competitors have positive correlation. Since every extra stock contributes strictly positive v exposure, nonnegativity rules them out of an exact fit. Matching the u and a coefficients then forces the two real weights. The [test](../../../tests/test_fund_recovery.py) verifies both positive bounds. This construction establishes possibility under the basket model. It does not assert that any historical holding had exactly zero population correlation.
