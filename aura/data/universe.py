"""Default focus universe: liquid US large-caps across sectors plus two index
ETFs used as buy-and-hold baselines. Small (20-30 tickers) and cached, per
Section 7.1. Market-agnostic: swap this list for another market's tickers."""

UNIVERSE = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA", "AMD", "INTC", "NFLX",
    "JPM", "BAC", "GS", "V", "MA", "JNJ", "PFE", "UNH", "XOM", "CVX",
    "WMT", "KO", "PG", "DIS", "BA", "CAT",
    "SPY", "QQQ",  # baselines
]
