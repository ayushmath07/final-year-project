"""Rank potential counterparties from a wide adjusted-close price CSV."""
import argparse

import pandas as pd

from src.link_screen import price_residuals, rank_candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prices", help="CSV with Date and adjusted-close ticker columns")
    parser.add_argument("origin")
    parser.add_argument("--market", default="SPY")
    parser.add_argument("--sector-etfs",nargs="+",default=[],help="sector ETF columns for pre-period factor selection")
    parser.add_argument("--method", choices=["pearson", "spearman", "blend", "event"],
                        default="pearson", help="daily ranking method (default: pearson)")
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--output", help="optional path for all candidate ranks")
    args = parser.parse_args()
    prices = pd.read_csv(args.prices,index_col="Date",parse_dates=["Date"])
    sample = price_residuals(prices,args.market,args.start,args.end,args.sector_etfs)
    result = rank_candidates(sample,args.origin,args.method)
    if args.output:
        result.to_csv(args.output)
    print(result.head(10).round(4).to_string())


if __name__ == "__main__":
    main()
