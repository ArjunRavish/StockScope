"""
Add regime-specific lags to the relationships found by the lead-lag engine.

Reads daily_prices and network_edges, and writes ml_propagation_edges.
Run from the repository root:

    python -m regime_model.run
"""

import argparse
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from .models import Base, MLPropagationEdge
from .regimes import compute_regime_specific_lags, detect_market_regimes, label_regimes

DEFAULT_DB = f"sqlite:///{Path(__file__).resolve().parent.parent / 'leadlag.db'}"


def build_edges(prices: pd.DataFrame, network: pd.DataFrame, regimes: pd.DataFrame) -> list:
    """Compute one MLPropagationEdge for each relationship in network."""
    returns = prices.pivot(index="date", columns="ticker", values="log_return").sort_index()
    edges = []
    for row in network.itertuples():
        sunny, raining = compute_regime_specific_lags(
            returns[row.lag_ticker], returns[row.lead_ticker], regimes
        )
        edges.append(MLPropagationEdge(
            lead_ticker=row.lead_ticker,
            lag_ticker=row.lag_ticker,
            sunny_lag_time=sunny,
            raining_lag_time=raining,
            confidence_score=float(row.confidence_score) / 100,
        ))
    return edges


def main():
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--source", default=DEFAULT_DB, help="database written by the lead-lag engine")
    parser.add_argument("--output", default="sqlite:///regime_edges.db", help="database to write to")
    parser.add_argument("--vix-csv", help="CSV of date and VIX close, to use instead of downloading")
    args = parser.parse_args()

    source = create_engine(args.source)
    prices = pd.read_sql("SELECT ticker, date, log_return FROM daily_prices", source, parse_dates=["date"])
    network = pd.read_sql("SELECT lead_ticker, lag_ticker, confidence_score FROM network_edges", source)

    if args.vix_csv:
        regimes = label_regimes(pd.read_csv(args.vix_csv, index_col=0, parse_dates=True).iloc[:, 0])
    else:
        regimes = detect_market_regimes()
    if regimes.empty:
        raise SystemExit("No VIX data, so regimes could not be labeled.")

    edges = build_edges(prices, network, regimes)
    differ = sum(e.sunny_lag_time != e.raining_lag_time for e in edges)

    output = create_engine(args.output)
    Base.metadata.create_all(output)
    with Session(output) as session:
        session.query(MLPropagationEdge).delete()
        session.add_all(edges)
        session.commit()

    summary = regimes.groupby("Regime")["Close"].agg(days="count", average_vix="mean").round(1)
    print(summary.to_string())
    print(f"Saved {len(edges)} relationships; {differ} have a different lag in each regime.")


if __name__ == "__main__":
    main()
