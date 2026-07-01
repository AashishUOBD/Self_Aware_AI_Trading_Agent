"""Strategy library + the registry the Analysis agent calls (O3).

REGISTRY maps a stable string name to a Backtrader strategy class.
strategy_schemas() exposes each strategy's tunable params and defaults — that is
the tool surface an LLM agent selects and parameterizes against."""

from .macd import MacdCross
from .mean_reversion import MeanReversion
from .momentum import Momentum
from .rsi import RsiReversion
from .sma_crossover import SmaCrossover

REGISTRY = {
    "sma_crossover": SmaCrossover,
    "momentum": Momentum,
    "mean_reversion": MeanReversion,
    "rsi": RsiReversion,
    "macd": MacdCross,
}


def get_strategy(name: str):
    try:
        return REGISTRY[name]
    except KeyError:
        raise KeyError(f"unknown strategy {name!r}; choose from {sorted(REGISTRY)}")


def strategy_schemas() -> dict[str, dict]:
    """name -> {param: default}. Fed to the agent as the strategy-selection tool."""
    return {name: dict(cls.params._getpairs()) for name, cls in REGISTRY.items()}


__all__ = ["REGISTRY", "get_strategy", "strategy_schemas",
           "SmaCrossover", "Momentum", "MeanReversion", "RsiReversion", "MacdCross"]
