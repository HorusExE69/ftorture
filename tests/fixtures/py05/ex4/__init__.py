"""The strategies."""
from .strategy import (AggressiveStrategy, BattleStrategy, NormalStrategy,
                       StrategyError)

__all__ = ["AggressiveStrategy", "BattleStrategy", "NormalStrategy",
           "StrategyError"]
