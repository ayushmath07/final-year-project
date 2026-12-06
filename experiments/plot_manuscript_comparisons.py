"""Draw the manuscript comparison of shock scores against correlation."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiments.large_network import OUT


def main():
    heldout = pd.read_csv(OUT / "heldout_summary.csv").set_index(["cohort", "method"])
    index = heldout.loc[("index", "selected_minus_correlation")]
    other = heldout.loc[("other_suppliers", "selected_minus_correlation")]
    earnings = pd.read_csv(OUT / "earnings_replication_summary.csv").set_index("metric")
    earnings = earnings.loc["earnings_minus_correlation"]
    intraday = pd.read_csv(OUT / "overnight_fy2026.csv")
    by_customer = intraday.groupby(["customer", "method"]).win.mean().unstack()
    differences = (by_customer.blend - by_customer.correlation).to_numpy()
    draws = np.random.default_rng(38).integers(len(differences), size=(10000, len(differences)))
    lower, upper = np.quantile(differences[draws].mean(axis=1), [.025, .975])
    estimates = np.array([
        index[["mean", "low", "high"]].to_numpy(),
        other[["mean", "low", "high"]].to_numpy(),
        [differences.mean(), lower, upper],
        earnings[["mean", "low", "high"]].to_numpy(),
    ], dtype=float) * 100
    labels = [
        "Index stocks, delayed shocks\n19 links, 11 customers",
        "Non-index supplier blend\n79 links, 54 customers",
        "FY2026 overnight blend\n33 links, 16 customers",
        "Delayed earnings response\n71 links, 51 customers",
    ]
    point, low, high = estimates.T
    positions = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(9, 3.65), layout="constrained")
    ax.axvline(0, color="#505660", linewidth=1, linestyle="--")
    ax.errorbar(point, positions, xerr=[point - low, high - point], fmt="o",
                color="#1a5570", capsize=4, linewidth=1.6, markersize=5)
    ax.set(yticks=positions, yticklabels=labels, xlim=(-65, 14),
           xlabel="Matched win-rate difference versus correlation (percentage points)")
    ax.margins(y=.15)
    ax.invert_yaxis()
    ax.grid(axis="x", color="#dddddd", linewidth=.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=10)
    ax.spines[["left", "right", "top"]].set_visible(False)
    fig.savefig(OUT / "manuscript_comparisons.png", dpi=240, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
