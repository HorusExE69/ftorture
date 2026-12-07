"""Battle strategies."""
from abc import ABC, abstractmethod
from typing import Any


class StrategyError(Exception):
    """An entity that does not fit the strategy."""


class BattleStrategy(ABC):
    @abstractmethod
    def is_valid(self, creature: Any) -> bool:
        """Whether this strategy suits the entity."""

    @abstractmethod
    def act(self, creature: Any) -> None:
        """Play the entity's turn."""


class NormalStrategy(BattleStrategy):
    def is_valid(self, creature: Any) -> bool:
        return hasattr(creature, "attack")

    def act(self, creature: Any) -> None:
        if not self.is_valid(creature):
            raise StrategyError("Invalid Creature for this normal strategy")
        print(creature.attack())


class AggressiveStrategy(BattleStrategy):
    def is_valid(self, creature: Any) -> bool:
        from ex3.creature import TransformCapability
        return isinstance(creature, TransformCapability)

    def act(self, creature: Any) -> None:
        if not self.is_valid(creature):
            raise StrategyError(f"Invalid Creature '{creature.name}' for "
                                "this aggressive strategy")
        print(creature.transform())
        print(creature.attack())
        print(creature.revert())
