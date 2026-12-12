# When only a few managers keep the transferred shares

The [earlier conditional test](../allotments/THEORY.md) asks whether fine share counts align. Here we isolate the information limit for an idealized conversion. This model is deliberately favorable to measurement. The conversion ratio is one, post-transfer allocations are distinguishable, and everyone reports. The same observations go to Pearson and to the count rule.

## A sharp optimum for hidden unchanged allocations

Take $n$ managers with distinct positive source counts $x_i$. For each of $m$ candidate recipients we observe a permutation of this list as its incremental shares. Under the null, candidates are independent uniform permutations. Exactly one uniformly selected recipient instead has $h$ uniformly chosen managers retain their allotment. Their $h$ coordinates are fixed. The remaining $n-h$ are permuted uniformly and may have additional accidental matches. The investor identities of the $h$ witnesses are hidden. No aggregate totals or marginal distributions can reveal the answer.

Let $C_j$ count exact matches for candidate $j$. For a particular permutation with $c$ matches the probability under the alternative is

$$
\frac{\binom{c}{h}}{\binom{n}{h}(n-h)!}.
$$

There are exactly $\binom{c}{h}$ compatible witness sets. Dividing by $1/n!$ gives likelihood ratio $(c)_h=c!/(c-h)!$, defined as zero for $c<h$. Conditional on the observed panel the posterior probability for each candidate is proportional to this likelihood. Thus selecting the largest $K$ counts maximizes the chance of including the true link. Ties break uniformly. The ranking is optimal for every $h$, even without knowing it. A mixture over $h$ retains monotonicity. Symmetry gives equal success for every recipient index, so this rule also attains the minimax value over the unknown index for this law.

Here is a finite calculation of that value. Write $D_s$ for the number of permutations of $s$ items with no fixed points. Then $D_0=1$, $D_1=0$, and $D_s=(s-1)(D_{s-1}+D_{s-2})$ by separating whether the first item is in a two-cycle or a longer cycle. Under the null $P(C=c)=\binom nc D_{n-c}/n!$. Let $q_c=P(C\ge c)$ and $B_c=E[\min(K,\operatorname{Bin}(m,q_c))]$, with $B_{n+1}=0$. Under an all-null panel, $B_c-B_{c+1}$ is the expected number selected at count $c$. Changing measure from this panel to each possible planted candidate gives exact success probability

$$
P^*_K=\frac{1}{m}\sum_{c=h}^n(c)_h(B_c-B_{c+1}).
$$

A simpler lower bound is $1-(m-1)/(K h!)$, floored at zero. Under the uniform permutation law each size-$h$ set is fixed with probability $1/(n)_h$, so $E\binom{C}{h}=1/h!$. At least $K$ distractors must have $C\ge h$ for a miss. Markov's inequality gives the result.

## Why raw Pearson can fail on precisely the same panel

Consider counts $x=(1,2,\ldots,n-1,n^3)$ for $n\ge 4$. Shifting every count by a common constant to exceed a reporting floor has no effect on either ranking. Let $L=n^3$, $S=\sum_i x_i$ and $Q=\sum_i x_i^2$. The absolute Pearson score for permutation $\pi$ is

$$
\frac{|\sum_i x_i x_{\pi(i)} - S^2/n|}{Q-S^2/n}.
$$

The denominator is common. When the largest position matches itself the numerator is at least $L^2-S^2/n$. Otherwise it is at most $\max(S^2/n, 2nL+n^3)$, since the two products containing $L$ each have a partner below $n$. The former lower bound strictly exceeds the latter upper bound. Indeed $S<L+n^2/2$ implies $S^2/n < (1+1/(2n))^2 L^2/n < L^2/2$ and $2nL+n^3 < L^2/2$. Thus one large position has absolute priority over all possible matches of the other managers.

For $h<n$ the true candidate keeps that position with probability $h/n+(1-h/n)/(n-h)=(h+1)/n$. Each of the other candidates keeps it independently with probability $1/n$. The exact score ordering within those groups is immaterial to the following upper bound.

$$
P^{\mathrm{Pearson}}_K\le
\frac{h+1}{n}+
\left(1-\frac{h+1}{n}\right)P\!\left(\operatorname{Bin}(m-1,1/n)<K\right).
$$

This proves a separation on identical inputs. It concerns raw Pearson in a specified concentrated ledger. It does not imply failure of log transforms, that real trades permute uniformly, or that a score fitted with an unknown ratio attains the known-ratio optimum.

## Finite example

With 200 managers and 4,216 candidates, first-choice optimal power is 12.46% with four unchanged allocations, 66.93% with six, and 99.03% with eight. Even an oracle using this model cannot reach 95% success at seven. Adding one preserved allocation moves the optimum above 99%. These are exact-law calculations rounded for display. The manager count represents a hypothetical panel, independent of how many filing managers appear in the actual study.

At eight witnesses the first-choice Pearson ceiling for the concentrated example is 0.045000001 after rounding up. The optimal count rule is therefore more than 22 times as likely to recover the correct candidate. Even using only the conservative union bound on the numerator gives a ratio above 19. The 10-slot result exceeds 21 times using the exact calculation. Numerical output at machine precision can round a probability extremely close to one to 1.0.

## Does the concentration condition occur in filings?

There is a direct diagnostic that does not require $L=n^3$. Sort any observed vector of positive counts $x_1\le \cdots \le x_n$. Let $S=\sum x_i$, $Q=\sum x_i^2$ and $A=S^2/n$. Use three inner products

$$
d=\sum_{i=1}^n x_i x_{n+1-i},\qquad
u=Q-(x_n-x_{n-1})^2,\qquad
v=x_n^2+\sum_{i=1}^{n-1}x_i x_{n-i}.
$$

The minimum inner product over all permutations is $d$, by reversing the order. The minimum with the largest fixed is $v$ by reversing the remaining entries. For the maximum when the last index is moved, use $Q-\sum_i(x_i-x_{\pi(i)})^2/2$. At least two differences have magnitude at least the last gap, and swapping the two highest achieves equality. The maximum is therefore $u$. Thus $v-A>\max(|d-A|,|u-A|)$ guarantees every permutation fixing the largest position beats every permutation moving it on absolute Pearson. The test is sufficient, and it also works on vectors with repeated values. If the largest value is repeated this strict separation cannot hold.

An exploratory check used each exit's positive prior positions and each arrival's positive current positions from the matched managers. The strict separation held in **four of 27 exits and four of nine arrivals**. The median largest share of reported counts was 15.1%. This shows real concentration can force the ordering on permuted copies of these vectors. Actual recipient portfolios can have different marginal counts, duplicated quantities, missing positions and trading. The measured eight cases therefore do not establish the model's power or its 22-fold ratio on actual transactions.

[Calculation](../../../experiments/conversion_limit.py) · [All witness counts and budgets](ideal.csv) · [Observed concentration](concentration.csv) · [Small exhaustive check](../../../tests/test_conversions.py)
