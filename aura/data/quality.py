"""Advisory data-quality report. Splits/dividends are already handled by
yfinance auto_adjust=True, so this focuses on integrity: NaNs, non-positive
prices, extreme jumps (possible unadjusted split), and long calendar gaps.
Returns a dict; never mutates the frame."""

from __future__ import annotations

import pandas as pd


def check(df: pd.DataFrame, symbol: str = "") -> dict:
    if df is None or df.empty:
        return {"symbol": symbol, "rows": 0, "ok": False, "issues": ["empty"]}

    issues: list[str] = []
    close = df["close"]

    nans = int(df.isna().sum().sum())
    if nans:
        issues.append(f"{nans} NaN cells")

    nonpos = int((close <= 0).sum())
    if nonpos:
        issues.append(f"{nonpos} non-positive closes")

    extreme = int((close.pct_change(fill_method=None).abs() > 0.5).sum())
    if extreme:
        issues.append(f"{extreme} daily moves >50% (check split adjustment)")

    bdays = pd.bdate_range(df.index.min(), df.index.max())
    missing = bdays.difference(df.index)
    long_gaps = [r for r in _runs(missing) if r >= 4]
    if long_gaps:
        issues.append(f"{len(long_gaps)} gaps >=4 business days")

    return {
        "symbol": symbol,
        "rows": len(df),
        "start": df.index.min().date().isoformat(),
        "end": df.index.max().date().isoformat(),
        "nans": nans,
        "issues": issues,
        "ok": not issues,
    }


def _runs(missing_index: pd.Index) -> list[int]:
    """Lengths of consecutive-missing-business-day runs. Single missing days are
    usually market holidays; only long runs signal a real gap. ponytail: heuristic."""
    if len(missing_index) == 0:
        return []
    days = pd.Series(pd.DatetimeIndex(missing_index)).sort_values().reset_index(drop=True)
    runs: list[int] = []
    run = 1
    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days <= 3:  # bridges a weekend
            run += 1
        else:
            runs.append(run)
            run = 1
    runs.append(run)
    return runs
