import numpy as np
import pandas as pd

from regime_model.regimes import compute_regime_specific_lags, detect_market_regimes, label_regimes
from regime_model.run import build_edges


def synthetic(n=400, block=7):
    """Target follows its peer by 1 day when Sunny and 3 days when Raining."""
    rng = np.random.default_rng(0)
    days = pd.bdate_range("2024-01-01", periods=n)
    raining = (np.arange(n) // block) % 2 == 1
    peer = pd.Series(rng.normal(size=n), index=days)
    target = pd.Series(np.where(raining, peer.shift(3), peer.shift(1)), index=days)
    regimes = pd.DataFrame({"Regime": np.where(raining, "Raining", "Sunny")}, index=days)
    return target + rng.normal(scale=0.1, size=n), peer, regimes


def test_high_vix_days_are_raining():
    rng = np.random.default_rng(0)
    values = np.concatenate([rng.normal(14, 1, 200), rng.normal(32, 3, 100)])
    vix = pd.Series(values, index=pd.bdate_range("2024-01-01", periods=300))
    labels = label_regimes(vix)["Regime"]
    assert (labels.iloc[:200] == "Sunny").all()
    assert (labels.iloc[200:] == "Raining").all()


def test_too_little_vix_data_returns_no_regimes():
    assert label_regimes(pd.Series(range(10), index=pd.bdate_range("2024-01-01", periods=10))).empty


def test_recovers_a_different_lag_in_each_regime():
    assert compute_regime_specific_lags(*synthetic()) == (1, 3)


def test_lags_count_trading_days_when_regimes_alternate_quickly():
    assert compute_regime_specific_lags(*synthetic(block=2)) == (1, 3)


def test_download_with_timezone_matches_plain_dates(monkeypatch):
    days = pd.bdate_range("2024-01-01", periods=60, tz="America/Chicago")
    history = pd.DataFrame({"Close": [14.0, 15.0] * 15 + [30.0, 33.0] * 15}, index=days)
    monkeypatch.setattr(
        "regime_model.regimes.yf.Ticker",
        lambda symbol: type("FakeTicker", (), {"history": lambda self, period: history})(),
    )
    regimes = detect_market_regimes()
    assert regimes.index.tz is None
    assert regimes.loc["2024-01-01", "Regime"] == "Sunny"


def test_short_regime_uses_overall_lag():
    target, peer, regimes = synthetic()
    regimes["Regime"] = "Sunny"
    sunny, raining = compute_regime_specific_lags(target, peer, regimes)
    assert sunny == raining


def test_build_edges():
    target, peer, regimes = synthetic()
    prices = pd.concat([
        pd.DataFrame({"ticker": t, "date": s.index, "log_return": s.values})
        for t, s in [("AAA", peer), ("BBB", target)]
    ])
    network = pd.DataFrame([{"lead_ticker": "AAA", "lag_ticker": "BBB", "confidence_score": 90}])
    (edge,) = build_edges(prices, network, regimes)
    assert (edge.sunny_lag_time, edge.raining_lag_time, edge.confidence_score) == (1, 3, 0.9)
