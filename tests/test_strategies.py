"""Every registered strategy runs end-to-end and the registry/schema stays
consistent. Guards the 5-strategy library (Days 5-6)."""

import numpy as np
import pandas as pd

from aura.backtest.engine import run_backtest, sweep
from aura.backtest.strategies import REGISTRY, get_strategy, strategy_schemas


def _synth(n=400):
    idx = pd.bdate_range("2019-01-01", periods=n)
    t = np.arange(n)
    price = 100 + 15 * np.sin(t / 20) + t * 0.03
    return pd.DataFrame(
        {"open": price, "high": price * 1.01, "low": price * 0.99,
         "close": price, "volume": 1_000_000},
        index=idx,
    )


def test_every_strategy_runs():
    df = _synth()
    for name, cls in REGISTRY.items():
        res = run_backtest(df, cls)
        assert {"cagr", "sharpe", "max_drawdown", "win_rate"}.issubset(res.metrics), name


def test_schemas_match_registry():
    schemas = strategy_schemas()
    assert set(schemas) == set(REGISTRY)
    assert schemas["rsi"]["oversold"] == 30  # defaults surfaced correctly


def test_get_strategy_unknown_raises():
    try:
        get_strategy("nope")
    except KeyError:
        return
    raise AssertionError("expected KeyError for unknown strategy")


def test_sweep_sorted_by_sharpe():
    out = sweep(_synth(), get_strategy("sma_crossover"), {"fast": [10, 20], "slow": [40, 60]})
    assert len(out) == 4
    sharpes = [m["sharpe"] for _, m in out]
    assert sharpes == sorted(sharpes, reverse=True)
