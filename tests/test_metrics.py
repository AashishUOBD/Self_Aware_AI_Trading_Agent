"""Hand-computed fixtures for the metric math (the money path)."""

import pandas as pd

from aura.backtest import metrics


def _series(values, start="2020-01-01"):
    idx = pd.date_range(start, periods=len(values), freq="D")
    return pd.Series(values, index=idx, dtype=float)


def test_max_drawdown():
    # peak 120 -> trough 90 = -25%
    assert abs(metrics.max_drawdown(_series([100, 120, 90, 150])) - (-0.25)) < 1e-9


def test_win_rate():
    assert metrics.win_rate([10, -5, 20, -1]) == 0.5
    assert metrics.win_rate([]) == 0.0


def test_sharpe_zero_volatility():
    assert metrics.sharpe(_series([100, 100, 100])) == 0.0


def test_cagr_doubling_in_one_year():
    idx = pd.DatetimeIndex([pd.Timestamp("2020-01-01"), pd.Timestamp("2021-01-01")])
    eq = pd.Series([100.0, 200.0], index=idx)
    assert abs(metrics.cagr(eq) - 1.0) < 0.02


def test_summarize_has_standard_keys():
    out = metrics.summarize(_series([100, 110, 121]), [1.0, -1.0])
    assert {"cagr", "sharpe", "max_drawdown", "win_rate"}.issubset(out)
