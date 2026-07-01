"""Unified daily-bar interface (Section 4.4 market-data core).

yfinance is the keyless primary source; Alpaca is an optional path behind the
same shape (needs keys). Everything is cached to Parquet and served from disk on
the next call. Columns are always lowercase OHLCV with a tz-naive DatetimeIndex
named "date".
"""

from __future__ import annotations

from datetime import date

import pandas as pd

from ..config import Settings, get_settings
from .cache import load, save, with_backoff

_COLUMNS = ["open", "high", "low", "close", "volume"]


class MarketData:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def daily(
        self,
        symbol: str,
        start: str | None = None,
        end: str | None = None,
        refresh: bool = False,
    ) -> pd.DataFrame:
        symbol = symbol.upper()
        start = start or self.settings.history_start
        end = end or date.today().isoformat()
        cache_dir = self.settings.prices_dir

        cached = None if refresh else load(cache_dir, symbol)
        if cached is not None and self._covers(cached, start, end):
            return self._slice(cached, start, end)

        fresh = self._download_yf(symbol, start, end)
        if not fresh.empty:
            save(cache_dir, symbol, fresh)
        merged = load(cache_dir, symbol)
        if merged is None or merged.empty:
            return fresh
        return self._slice(merged, start, end)

    # --- sources -------------------------------------------------------------
    def _download_yf(self, symbol: str, start: str, end: str) -> pd.DataFrame:
        import yfinance as yf

        def _dl() -> pd.DataFrame:
            df = yf.download(
                symbol, start=start, end=end, auto_adjust=True,
                progress=False, threads=False,
            )
            if df is None or df.empty:
                raise RuntimeError(f"yfinance returned no data for {symbol}")
            return df

        return self._normalize(with_backoff(_dl))

    def alpaca_bars(
        self, symbol: str, start: str | None = None, end: str | None = None,
        daily: bool = True,
    ) -> pd.DataFrame:
        """Optional Alpaca bars, same shape as daily(). Requires keys.
        ponytail: minimal wiring, untested without keys; upgrade if it becomes
        the primary live source."""
        if not self.settings.has_alpaca:
            raise RuntimeError(
                "Alpaca keys not set (AURA_ALPACA_API_KEY / AURA_ALPACA_SECRET_KEY)."
            )
        from alpaca.data.historical import StockHistoricalDataClient
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

        client = StockHistoricalDataClient(
            self.settings.alpaca_api_key, self.settings.alpaca_secret_key
        )
        tf = TimeFrame.Day if daily else TimeFrame(1, TimeFrameUnit.Minute)
        req = StockBarsRequest(
            symbol_or_symbols=symbol.upper(),
            timeframe=tf,
            start=pd.Timestamp(start or self.settings.history_start),
            end=pd.Timestamp(end) if end else None,
        )
        bars = with_backoff(lambda: client.get_stock_bars(req).df)
        if bars is None or bars.empty:
            return pd.DataFrame(columns=_COLUMNS)
        df = bars.reset_index().set_index("timestamp")
        return self._normalize(df)

    # --- helpers -------------------------------------------------------------
    @staticmethod
    def _normalize(df: pd.DataFrame) -> pd.DataFrame:
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.rename(columns=str.lower)
        df = df[[c for c in _COLUMNS if c in df.columns]].copy()
        idx = pd.to_datetime(df.index)
        if getattr(idx, "tz", None) is not None:
            idx = idx.tz_localize(None)
        df.index = idx
        df.index.name = "date"
        return df

    @staticmethod
    def _covers(df: pd.DataFrame, start: str, end: str) -> bool:
        # 5-day slack absorbs weekends/holidays near `end`. ponytail: cache can
        # go stale between ingests; call daily(refresh=True) or re-run ingest.
        return (
            df.index.min() <= pd.Timestamp(start)
            and df.index.max() >= pd.Timestamp(end) - pd.Timedelta(days=5)
        )

    @staticmethod
    def _slice(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
        return df.loc[pd.Timestamp(start):pd.Timestamp(end)]
