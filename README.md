# AURA-Trade

Local-first, privacy-preserving multi-agent AI platform for systematic trading
research (paper trading / backtesting only — no real-money execution). See
`AURA-Trade_Project_Proposal.md` for the full design.

## Phase 0 status (this commit)

Foundation for the data pipeline and backtest engine:

- `aura/config.py` — Pydantic settings, all config/secrets via `.env` (`AURA_` prefix).
- `aura/data/` — unified daily-bar interface (`market_data.py`, yfinance primary +
  optional Alpaca), Parquet cache with exponential backoff (`cache.py`), quality
  checks (`quality.py`), and the default ticker universe (`universe.py`).
- `aura/backtest/` — standardized metrics (`metrics.py`: CAGR, Sharpe, max
  drawdown, win rate), a Backtrader runner (`engine.py`), and the SMA-crossover
  reference strategy (`strategies/`).
- `scripts/ingest.py` — pull 10+ years for the universe and print a quality report.
- `tests/` — metric fixtures and an end-to-end backtest smoke test.

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # edit if/when you add API keys
```

## Use

```bash
python -m scripts.ingest    # ingest + quality report (needs network, no keys)
pytest -q                   # run tests
```
