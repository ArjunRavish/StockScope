"""Market regime detection and regime-specific lead-lag estimates."""

from typing import Tuple

import numpy as np
import pandas as pd
import yfinance as yf
from hmmlearn.hmm import GaussianHMM


def detect_market_regimes(period: str = "3y") -> pd.DataFrame:
    """
    Detect market regimes using ^VIX and a 2-state Gaussian HMM.
    Higher-average-VIX state is labeled 'Raining', lower-average-VIX state is 'Sunny'.
    Returns dataframe with index aligned to dates and columns: Close, Regime.
    """
    try:
        vix_hist = yf.Ticker("^VIX").history(period=period)
        if vix_hist.empty or "Close" not in vix_hist.columns:
            return pd.DataFrame(columns=["Close", "Regime"])

        vix = vix_hist[["Close"]].dropna().copy()

        if vix.index.tz is not None:
            vix.index = vix.index.tz_localize(None)

        observations = vix["Close"].values.reshape(-1, 1)

        if len(observations) < 30:
            return pd.DataFrame(columns=["Close", "Regime"], index=vix.index)

        hmm = GaussianHMM(
            n_components=2,
            covariance_type="full",
            n_iter=200,
            random_state=42
        )
        hmm.fit(observations)
        hidden_states = hmm.predict(observations)

        vix["state"] = hidden_states
        state_means = vix.groupby("state")["Close"].mean().to_dict()

        raining_state = max(state_means, key=state_means.get)
        vix["Regime"] = np.where(vix["state"] == raining_state, "Raining", "Sunny")

        return vix[["Close", "Regime"]]
    except Exception:
        return pd.DataFrame(columns=["Close", "Regime"])


def compute_best_lag(lead_series: pd.Series, lag_series: pd.Series, max_lag: int = 5) -> Tuple[int, float]:
    """
    Compute best lag where lead_series shifted by lag best correlates with lag_series.
    Returns (best_lag, abs_correlation).
    """
    best_lag = 1
    max_corr = -1.0

    for lag_days in range(1, max_lag + 1):
        corr = lag_series.corr(lead_series.shift(lag_days))
        if corr is not None and not pd.isna(corr) and abs(corr) > max_corr:
            max_corr = abs(corr)
            best_lag = lag_days

    if max_corr < 0:
        max_corr = 0.0

    return best_lag, max_corr


def compute_regime_specific_lags(
    target_returns: pd.Series,
    peer_returns: pd.Series,
    regimes: pd.DataFrame,
    max_lag: int = 5
) -> Tuple[int, int]:
    """
    Compute separate best lags for Sunny and Raining regimes.
    Returns (sunny_lag_time, raining_lag_time).
    """
    if regimes.empty or "Regime" not in regimes.columns:
        default_lag, _ = compute_best_lag(peer_returns, target_returns, max_lag=max_lag)
        return default_lag, default_lag

    combined = pd.concat(
        [
            target_returns.rename("target"),
            peer_returns.rename("peer"),
            regimes["Regime"].rename("Regime"),
        ],
        axis=1
    ).dropna()

    if combined.empty:
        default_lag, _ = compute_best_lag(peer_returns, target_returns, max_lag=max_lag)
        return default_lag, default_lag

    sunny_slice = combined[combined["Regime"] == "Sunny"]
    raining_slice = combined[combined["Regime"] == "Raining"]

    sunny_lag_time = None
    raining_lag_time = None

    if len(sunny_slice) >= 10:
        sunny_lag_time, _ = compute_best_lag(
            sunny_slice["peer"],
            sunny_slice["target"],
            max_lag=max_lag
        )

    if len(raining_slice) >= 10:
        raining_lag_time, _ = compute_best_lag(
            raining_slice["peer"],
            raining_slice["target"],
            max_lag=max_lag
        )

    fallback_lag, _ = compute_best_lag(peer_returns, target_returns, max_lag=max_lag)

    if sunny_lag_time is None:
        sunny_lag_time = fallback_lag
    if raining_lag_time is None:
        raining_lag_time = fallback_lag

    return sunny_lag_time, raining_lag_time
