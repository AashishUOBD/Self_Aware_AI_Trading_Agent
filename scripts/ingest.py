"""Ingest 10+ years of daily bars for the universe and print a quality report
(Section 8, Day 3). Run from the repo root:  python -m scripts.ingest"""

from __future__ import annotations

from aura.config import get_settings
from aura.data.market_data import MarketData
from aura.data.quality import check
from aura.data.universe import UNIVERSE


def main() -> None:
    s = get_settings()
    md = MarketData(s)
    print(f"Ingesting {len(UNIVERSE)} tickers from {s.history_start} -> {s.prices_dir}")
    problems = 0
    for sym in UNIVERSE:
        try:
            df = md.daily(sym)
        except Exception as exc:  # noqa: BLE001
            print(f"  {sym:6s} FETCH FAILED: {exc}")
            problems += 1
            continue
        rep = check(df, sym)
        flag = "ok" if rep["ok"] else "ISSUES: " + "; ".join(rep["issues"])
        print(
            f"  {sym:6s} {rep['rows']:5d} rows "
            f"{rep.get('start', '?')}..{rep.get('end', '?')}  {flag}"
        )
        if not rep["ok"]:
            problems += 1
    print(f"Done. {problems} ticker(s) with issues.")


if __name__ == "__main__":
    main()
