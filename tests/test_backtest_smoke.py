"""Engine runs end-to-end on synthetic data (no network) and returns standard
metrics. Guards the M1 reproducible-backtest milestone."""

import numpy as np
import pandas as pd

from aura.backtest.engine import run_backtest
from aura.backtest.strategies.sma_crossover import SmaCrossover


def test_sma_backtest_runs():
    n = 300
    idx = pd.bdate_range("2020-01-01", periods=n)
    t = np.arange(n)
    price = 100 + 10 * np.sin(t / 15) + t * 0.05  # oscillates so crossovers fire
    df = pd.DataFrame(
        {
            "open": price,
            "high": price * 1.01,
            "low": price * 0.99,
            "close": price,
            "volume": 1_000_000,
        },
        index=idx,
    )
    res = run_backtest(df, SmaCrossover, params={"fast": 10, "slow": 30})
    assert len(res.equity_curve) > 0
    assert {"cagr", "sharpe", "max_drawdown", "win_rate"}.issubset(res.metrics)
