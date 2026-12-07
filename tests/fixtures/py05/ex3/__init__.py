"""Only the factories (and the abstract types) are exposed."""
from .creature import (CreatureFactory, FlameFactory,
                       TransformCreatureFactory)

__all__ = ["CreatureFactory", "FlameFactory", "TransformCreatureFactory"]
