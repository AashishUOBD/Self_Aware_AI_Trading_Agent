"""Central configuration. All settings come from environment / .env (AURA_ prefix).

Secrets live here and only here so they never leak into prompts, logs, or the
strategy code (Section 10 of the proposal). Nothing in this module hard-codes a
key; absent keys just disable the feature that needs them.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="AURA_", extra="ignore"
    )

    # --- Storage ---
    data_dir: Path = Field(default=Path("data"))

    # --- History window (10+ years per O2) ---
    history_start: str = Field(default="2014-01-01")

    # --- LLM serving (endpoint is config, not code, so tiers swap in one line) ---
    ollama_base_url: str = Field(default="http://localhost:11434")

    # --- Market data / execution keys (optional; yfinance needs none) ---
    alpaca_api_key: str | None = None
    alpaca_secret_key: str | None = None
    alpaca_base_url: str = Field(default="https://paper-api.alpaca.markets")
    finnhub_api_key: str | None = None
    alpha_vantage_api_key: str | None = None

    @property
    def prices_dir(self) -> Path:
        d = self.data_dir / "prices"
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def has_alpaca(self) -> bool:
        return bool(self.alpaca_api_key and self.alpaca_secret_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
