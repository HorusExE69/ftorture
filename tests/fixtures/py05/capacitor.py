"""Tests the transform capability."""
from ex3 import TransformCreatureFactory


def main() -> None:
    print("Testing Creature with transform capability")
    factory = TransformCreatureFactory()
    for label, creature in ((" base:", factory.create_base()),
                            (" evolved:", factory.create_evolved())):
        print(label)
        print(creature.describe())
        print(creature.attack())
        print(getattr(creature, "transform")())
        print(creature.attack())
        print(getattr(creature, "revert")())


if __name__ == "__main__":
    main()
