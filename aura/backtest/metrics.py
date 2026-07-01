"""Standardized backtest metrics: CAGR, Sharpe, max drawdown, win rate (O3).

Pure functions over an equity curve (pd.Series indexed by date) and a list of
trade PnLs. Kept independent of Backtrader so they are reusable and testable
against hand-computed fixtures. Risk-free rate defaults to 0 (documented)."""

from __future__ import annotations

import math

import pandas as pd


def cagr(equity: pd.Series) -> float:
    if len(equity) < 2 or equity.iloc[0] <= 0:
        return 0.0
    days = (equity.index[-1] - equity.index[0]).days
    if days <= 0:
        return 0.0
    years = days / 365.25
    return float((equity.iloc[-1] / equity.iloc[0]) ** (1 / years) - 1)


def sharpe(equity: pd.Series, periods_per_year: int = 252, rf: float = 0.0) -> float:
    rets = equity.pct_change(fill_method=None).dropna()
    if rets.empty:
        return 0.0
    excess = rets - rf / periods_per_year
    std = excess.std()
    if std == 0 or math.isnan(std):
        return 0.0
    return float((excess.mean() / std) * math.sqrt(periods_per_year))


def max_drawdown(equity: pd.Series) -> float:
    if equity.empty:
        return 0.0
    dd = equity / equity.cummax() - 1.0
    return float(dd.min())


def win_rate(trade_pnls) -> float:
    pnls = list(trade_pnls)
    if not pnls:
        return 0.0
    return sum(1 for p in pnls if p > 0) / len(pnls)


def summarize(equity: pd.Series, trade_pnls) -> dict:
    pnls = list(trade_pnls)
    return {
        "cagr": cagr(equity),
        "sharpe": sharpe(equity),
        "max_drawdown": max_drawdown(equity),
        "win_rate": win_rate(pnls),
        "n_trades": len(pnls),
        "final_equity": float(equity.iloc[-1]) if len(equity) else 0.0,
    }
