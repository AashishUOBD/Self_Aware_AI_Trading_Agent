"""Parquet-per-ticker local cache + exponential backoff for flaky free APIs.

One Parquet file per symbol under settings.prices_dir. save() merges new bars
with existing and de-dupes on the date index, so re-ingesting is idempotent.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Callable, TypeVar

import pandas as pd

T = TypeVar("T")


def with_backoff(fn: Callable[[], T], *, retries: int = 5, base: float = 1.5) -> T:
    """Retry fn with exponential backoff. Free data APIs (yfinance, Alpaca) rate-
    limit and flake; this is the single choke point for that."""
    last: Exception | None = None
    for i in range(retries):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - free APIs raise many types
            last = exc
            if i == retries - 1:
                break
            time.sleep(base ** i)
    assert last is not None
    raise last


def _path(cache_dir: Path, symbol: str) -> Path:
    return cache_dir / f"{symbol.upper()}.parquet"


def load(cache_dir: Path, symbol: str) -> pd.DataFrame | None:
    p = _path(cache_dir, symbol)
    if not p.exists():
        return None
    return pd.read_parquet(p)


def save(cache_dir: Path, symbol: str, df: pd.DataFrame) -> None:
    existing = load(cache_dir, symbol)
    if existing is not None and not existing.empty:
        df = pd.concat([existing, df])
        df = df[~df.index.duplicated(keep="last")].sort_index()
    df.to_parquet(_path(cache_dir, symbol))
