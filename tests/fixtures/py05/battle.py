"""Tests the factories."""
from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory


def test_factory(factory: CreatureFactory) -> None:
    print("Testing factory")
    for creature in (factory.create_base(), factory.create_evolved()):
        print(creature.describe())
        print(creature.attack())


def battle(first: CreatureFactory, second: CreatureFactory) -> None:
    print("Testing battle")
    one, two = first.create_base(), second.create_base()
    print(f"{one.describe()}\n vs.\n{two.describe()}\n fight!")
    print(one.attack())
    print(two.attack())


if __name__ == "__main__":
    flame, shift = FlameFactory(), TransformCreatureFactory()
    test_factory(flame)
    print()
    test_factory(shift)
    print()
    battle(flame, shift)
