# Separating employer information from insurer popularity

The ranking experiment was [fixed before loading test outcomes](https://github.com/ayushmath07/final-year-project/commit/d49afc6). The permutation expectation was specified there. The variance, information bounds and counterexample below are subsequent mathematical analyses. They describe the seven-carrier benchmark.

## When a tenfold result can carry no employer information

Let $Y$ be the binary vector of covered insurers for one employer drawn uniformly from $n$ employers. Represent a shortlist by a binary vector $A$ with at most $k$ ones. A review earns $A^\top Y$ verified links. If $A$ is independent of $Y$, then the expected number of hits is $\sum_j P(A_j=1)P(Y_j=1)$. The inclusion probabilities lie in the unit interval and sum to at most $k$. Moving weight from a less common to a more common carrier can only improve this sum. The maximum is attained by a single constant list of the $k$ most common carriers. This upper bound uses the empirical distribution of the test labels. A deployable frequency comparator uses older labels only.

Consequently, if the entire verifiable support consists of at most $k$ candidates, a constant list containing that support attains perfect covered recall regardless of the data-generating process. Extra names can fill the review budget. The market screen here has 468 candidates per employer. Only seven insurers can receive a verified label. Ten checks suffice to include all seven. Against a market Pearson count of 21, the resulting 554/21 = 26.38× requires no employer-specific evidence. This is a benchmark counterexample, **not** an achievement of a return-based algorithm. The carrier role itself comes from external records.

## Exact permutation reference

Keep every list fixed. Let $B_{ij}=A_i^\top Y_j$, where positions outside the seven carriers have zero covered value. Randomly permute complete employer label profiles, preserving each profile's set of co-occurring carriers. If $T=\sum_i B_{i,\pi(i)}$, then

$$
E[T]=\frac{1}{n}\sum_{ij}B_{ij},\qquad
\operatorname{Var}(T)=\frac{1}{n-1}\sum_{ij}(B_{ij}-B_{i\cdot}-B_{\cdot j}+B_{\cdot\cdot})^2.
$$

Dots denote arithmetic means. Subtracting row and column means and adding the grand mean produces a matrix $C$ with zero row and column sums. This changes the random total by a constant. Its diagonal second-moment terms contribute $\sum C_{ij}^2/n$. For two different rows the selected columns are distinct uniformly. Summing products over distinct rows and columns gives $\sum C_{ij}^2$ by cancellation of row and column totals. Dividing this cross term by $n(n-1)$ gives the stated variance after addition. No independence among insurers is assumed. The reference is descriptive because sponsor profiles can depend on sector, size and eligibility.

## How much information is necessary?

Consider the empirical distribution $p_y$ of the 58 distinct coverage profiles among 462 possible sponsors, including the all-zero profile. A hypothetical channel $W(a\mid y)$ may use the actual profile to generate a shortlist. For utility $u(y,a)=y^\top a$, minimize mutual information $I(Y;A)$ subject to $E[u]\ge h$. This is a finite rate-distortion problem with rewards. It asks how much information about the profile **must** survive in any decision achieving the target score. It does not estimate how much information stock returns contain. The [classical information-theoretic approach](https://doi.org/10.1109/TIT.1972.1054855) motivates the calculation.

For an action distribution $q$ and $\beta\ge0$, define

$$
F_\beta(q)=\sum_y p_y\log\sum_a q_a e^{\beta u(y,a)}.
$$

For any channel with action marginal $q$, nonnegative relative entropy against the tilted conditional law proportional to $q_a e^{\beta u(y,a)}$ implies $I(Y;A)\ge\beta h-F_\beta(q)$ in nats. To remove the unknown marginal we need an upper bound on the maximum of $F_\beta$. Concavity gives a computable bound at any trial $v$ on the simplex,

$$
\max_q F_\beta(q)\le F_\beta(v)+\max_a \nabla_a F_\beta(v)-v^\top\nabla F_\beta(v).
$$

The last two terms bound the numerical optimization error. A feasible tilted channel supplies the opposite bound from its actual mutual information. When its utility falls short, mix it with the deterministic best action separately available for each profile, using just enough of that channel to hit the target. The script searches over $\beta$, retains the strongest bounds and divides by $\log 2$ to obtain bits. These are numerical certificates subject to floating-point error. No convergence claim about a fitted optimizer is required for the tangent inequality.

| Checks per employer | Best constant total | Prior-relationship method | Necessary information per decision |
|---:|---:|---:|---:|
| 1 | 143 | 242 | 0.51227 bits |
| 3 | 358 | 477 | 0.58805 bits |

The [computed lower and upper values](information.csv) agree within 0.00001 bits. A score below the best constant has minimum required information zero. Such a score can still arise from an informative decision used poorly. For any additional observation $X$ on which the decision alone depends, $Y\to X\to A$ gives $I(Y;X)\ge I(Y;A)$ by data processing. This condition must include all side information available to the decision rule. It cannot be used to attribute information to prices when historical contracts are also supplied.

## Why the price score can detect zero linear association

Let the two residuals be $SM$ and $TM$, with independent fair signs $S,T$ and independent magnitude $M$ uniformly on 1 and 3. Both residuals have mean zero, and their covariance is $E[ST]E[M^2]=0$. Four fixed states separating the two signs and two magnitudes identify the common magnitude exactly. Each of eight occupied joint cells has probability $1/8$, versus $1/16$ under independence. The population log gain is $\log 2$ nats. This example uses thresholds separating the magnitudes. The empirical quantile thresholds used on actual prices need not separate every distribution. Shared magnitude can also reflect a common driver. Neither a positive log gain nor a high ranking establishes direct transmission.
