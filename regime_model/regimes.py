"""Market regime detection and regime-specific lead-lag estimates."""

from typing import Tuple

import numpy as np
import pandas as pd
import yfinance as yf
from hmmlearn.hmm import GaussianHMM


def label_regimes(vix_close: pd.Series) -> pd.DataFrame:
    """
    Fit a 2-state Gaussian HMM to daily VIX closes and label each day.
    The state with the higher average VIX is 'Raining', the other is 'Sunny'.

    Labels use the whole series at once, so they describe past conditions.
    They are not real-time signals and should not be used in a backtest as is.
    """
    vix = vix_close.dropna().rename("Close").to_frame()
    if len(vix) < 30:
        return pd.DataFrame(columns=["Close", "Regime"])

    if vix.index.tz is not None:
        vix.index = vix.index.tz_localize(None)

    observations = vix["Close"].to_numpy().reshape(-1, 1)
    hmm = GaussianHMM(n_components=2, covariance_type="full", n_iter=200, random_state=42)
    states = hmm.fit(observations).predict(observations)

    raining_state = vix["Close"].groupby(states).mean().idxmax()
    vix["Regime"] = np.where(states == raining_state, "Raining", "Sunny")
    return vix


def detect_market_regimes(period: str = "3y") -> pd.DataFrame:
    """Download ^VIX closes and label each day 'Sunny' or 'Raining'."""
    vix_hist = yf.Ticker("^VIX").history(period=period)
    if vix_hist.empty or "Close" not in vix_hist.columns:
        return pd.DataFrame(columns=["Close", "Regime"])
    return label_regimes(vix_hist["Close"])


def _best_lag(lagged: pd.DataFrame, target: pd.Series) -> int:
    """Return the lag whose column has the strongest absolute correlation with target."""
    corr = lagged.corrwith(target).abs()
    return 1 if corr.isna().all() else int(corr.idxmax())


def compute_regime_specific_lags(
    target_returns: pd.Series,
    peer_returns: pd.Series,
    regimes: pd.DataFrame,
    max_lag: int = 5,
    min_days: int = 10,
) -> Tuple[int, int]:
    """
    Compute separate best lags for Sunny and Raining regimes.
    Returns (sunny_lag_time, raining_lag_time).

    Lags are taken on the full trading calendar before splitting by regime, so
    a 1-day lag always means the previous trading day, even when that day was
    in the other regime. A regime with fewer than min_days uses the overall lag.
    """
    prices = pd.concat(
        [target_returns.rename("target"), peer_returns.rename("peer")], axis=1
    ).sort_index()
    lagged = pd.DataFrame(
        {lag: prices["peer"].shift(lag) for lag in range(1, max_lag + 1)}
    )
    overall = _best_lag(lagged, prices["target"])
    if regimes.empty or "Regime" not in regimes.columns:
        return overall, overall

    labels = regimes["Regime"].reindex(prices.index)
    usable = prices["target"].notna() & lagged.notna().all(axis=1)

    lags = []
    for regime in ("Sunny", "Raining"):
        days = usable & (labels == regime)
        if days.sum() >= min_days:
            lags.append(_best_lag(lagged[days], prices.loc[days, "target"]))
        else:
            lags.append(overall)
    return lags[0], lags[1]
