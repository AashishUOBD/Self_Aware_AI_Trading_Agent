"""Backtrader runner (Section 8 M1). Feeds a normalized OHLCV frame into
Backtrader, runs one strategy, and returns the equity curve, closed-trade PnLs,
and standardized metrics. Metrics are computed by aura.backtest.metrics, not by
Backtrader's analyzers, so the same numbers are reproducible outside the engine."""

from __future__ import annotations

from dataclasses import dataclass

import backtrader as bt
import pandas as pd

from . import metrics


@dataclass
class BacktestResult:
    equity_curve: pd.Series
    trades: list[float]
    metrics: dict


class _EquityCurve(bt.Analyzer):
    def start(self):
        self.dates: list = []
        self.values: list = []

    def next(self):
        self.dates.append(self.strategy.datetime.datetime(0))
        self.values.append(self.strategy.broker.getvalue())

    def get_analysis(self):
        return pd.Series(self.values, index=pd.DatetimeIndex(self.dates), dtype=float)


class _Trades(bt.Analyzer):
    def start(self):
        self.pnls: list[float] = []

    def notify_trade(self, trade):
        if trade.isclosed:
            self.pnls.append(float(trade.pnlcomm))

    def get_analysis(self):
        return self.pnls


def run_backtest(
    price_df: pd.DataFrame,
    strategy,
    params: dict | None = None,
    cash: float = 100_000.0,
    commission: float = 0.0,
    percent: float = 95.0,
) -> BacktestResult:
    cerebro = bt.Cerebro()
    cerebro.broker.setcash(cash)
    cerebro.broker.setcommission(commission=commission)
    # Size each entry as a % of equity; Backtrader's default is 1 share, which
    # makes backtests on a large account meaningless. Live position sizing is the
    # Risk service's job (Phase 3); this is just backtest capital allocation.
    cerebro.addsizer(bt.sizers.PercentSizer, percents=percent)
    cerebro.adddata(bt.feeds.PandasData(dataname=_prep(price_df)))
    cerebro.addstrategy(strategy, **(params or {}))
    cerebro.addanalyzer(_EquityCurve, _name="equity")
    cerebro.addanalyzer(_Trades, _name="trades")

    strat = cerebro.run()[0]
    equity = strat.analyzers.equity.get_analysis()
    trades = strat.analyzers.trades.get_analysis()
    return BacktestResult(equity, trades, metrics.summarize(equity, trades))


def _prep(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.lower() for c in df.columns]
    if "openinterest" not in df.columns:
        df["openinterest"] = 0
    return df


def sweep(price_df, strategy, grid: dict, **kw) -> list[tuple[dict, dict]]:
    """Run `strategy` across a param grid; return (params, metrics) pairs sorted
    by Sharpe descending. ponytail: sequential Backtrader loop, not VectorBT —
    fine for a 28-ticker universe and small grids; add VectorBT if sweeps get slow."""
    from itertools import product

    keys = list(grid)
    out: list[tuple[dict, dict]] = []
    for combo in product(*grid.values()):
        params = dict(zip(keys, combo))
        out.append((params, run_backtest(price_df, strategy, params=params, **kw).metrics))
    out.sort(key=lambda pm: pm[1]["sharpe"], reverse=True)
    return out
