# Scoring the loss of an explanation

Each mine has a collection of assays from other plants. For assay $x$ from a target boiler and mine $j$, use the mine's tonnage-weighted mean of the radial kernel

$$
k(x,y)=\exp\left(-\tfrac12\sum_d((x_d-y_d)/h_d)^2\right).
$$

Multiply that mean by $(T_j/\operatorname{median}(T))^\gamma$ to obtain $a_j(x)$, using all valid reference tons at the eligible mines for this fold. A fixed background contribution $b=0.05$ allows unmatched fuel. Define the score as the boiler-tonnage-weighted mean over $x$ of

$$
\log\frac{b+\sum_\ell a_\ell(x)}{b+\sum_{\ell\ne j}a_\ell(x)}.
$$

The sum covers the eligible candidates for this plant. It measures how much of the local explanation disappears if one source is removed, with no redistribution to other sources. The score uses no pairwise correlation. It is a difference of log intensities with fixed normalization, not a probability of a delivery or a normalized likelihood ratio between two fully refitted mixtures. Kernel mixtures and deletion diagnostics are established ideas. No priority claim is made.

For fixed evidence $a_j$, raising any other contribution reduces the loss because its derivative is $1/(b+\sum a)-1/(b+\sum a-a_j)\le0$. A fingerprint that many other mines can supply counts less. If $r$ suppliers have identical contributions, the removal of one costs at most $\log(r/(r-1))$ at that observation for $r>1$. When members of a group are indistinguishable in all admissible observations and exactly one is the true source with a uniform prior, any $K$ checks among that group recover it with probability at most $\min(K/r,1)$ by symmetry. Equality is attainable. This is conditional on exchangeability, which differences in volume or access to a previous supplier list can break.

## Fixed settings for 2025

We chose the highest first-place hit count in the [2022 development grid](development.csv). Widths of (0.6 MMBtu/ton, 0.15 sulfur percentage points, 1.2 ash percentage points) were multiplied by 1, 0.6 or 0.3. External tonnage exponents were 0.25, 0.5, 0.75 and 1. The selected scale was 0.3 with exponent 0.5, yielding 127 first-place hits. The original equal-mine score at scale 1 yielded 94. These figures are development results.

The main comparisons include the following checks, all using the [same eligible pairs](PROTOCOL.md).

* Separate the benefit of competition from size and chemistry using the weighted mean of $a_j(x)$ at the selected settings. Also retain unweighted mean kernel similarity and Euclidean distance between weighted centroids in original width units.
* Compare absolute Pearson on 12 quarters of independently measured production and consumption. Also compare absolute Pearson of tonnage histograms on a common three-dimensional grid spanning the admissible chemistry ranges from zero, using the original width units and floor binning. Include a separate version multiplying that correlation by the same square-root supply weight. These are controls only.
* Rank by external tons alone. A privileged historical control ranks by total identified heat for this exact pair in the three input years, breaking zero ties by mine ID.
* Resample plants with replacement 10,000 times with fixed seed 6512. For each comparator report a paired interval for the difference in hits per plant, and for the tenfold contrast (new hits minus ten times baseline hits per plant). Report a ratio only for positive observed denominators. Check sensitivity after dropping hits from the most frequently recovered mine pooled across methods without refilling slots. This is descriptive given repeated suppliers and plant ownership.

A forecast of a 2025 delivery is a test of time transfer on this survey, with earlier labels used to evaluate development. The source samples are other buyers' records and may reflect how they report or combine shipments. Boiler stocks can be blended, and a plant may source a similar grade from a different mine. The method cannot verify a legal contract or identify a shock from stock returns.
