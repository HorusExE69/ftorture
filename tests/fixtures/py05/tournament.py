"""A tournament of strategies."""
from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex4 import (AggressiveStrategy, BattleStrategy, NormalStrategy,
                 StrategyError)


def battle(opponents: list[tuple[CreatureFactory, BattleStrategy]]) -> None:
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")
    fighters = [(f.create_base(), s) for f, s in opponents]
    try:
        for i, (one, first) in enumerate(fighters):
            for two, second in fighters[i + 1:]:
                print("\n* Battle *")
                print(f"{one.describe()}\n vs.\n{two.describe()}")
                print(" now fight!")
                first.act(one)
                second.act(two)
    except StrategyError as error:
        print(f"Battle error, aborting tournament: {error}")


if __name__ == "__main__":
    flame, shift = FlameFactory(), TransformCreatureFactory()
    print("Tournament 0 (basic)")
    battle([(flame, NormalStrategy()), (shift, AggressiveStrategy())])
    print("\nTournament 1 (error)")
    battle([(shift, AggressiveStrategy()), (flame, AggressiveStrategy())])
