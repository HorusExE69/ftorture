import random

ACHIEVEMENTS = ["Crafting Genius", "World Savior", "Master Explorer",
                "Collector Supreme", "Untouchable", "Boss Slayer",
                "Strategist", "Unstoppable", "Speed Runner", "Survivor",
                "Treasure Hunter", "First Steps", "Sharp Mind",
                "Hidden Path Finder"]


def gen_player_achievements() -> set[str]:
    count = random.randint(3, 9)
    return set(random.sample(ACHIEVEMENTS, count))


def main() -> None:
    print("=== Achievement Tracker System ===")
    print("")
    players = {"Alice": gen_player_achievements(),
               "Bob": gen_player_achievements(),
               "Charlie": gen_player_achievements(),
               "Dylan": gen_player_achievements()}
    for name in players:
        print(f"Player {name}: {players[name]}")
    print("")
    every: set[str] = set()
    for owned in players.values():
        every = every.union(owned)
    print(f"All distinct achievements: {every}")
    print("")
    common = set(ACHIEVEMENTS)
    for owned in players.values():
        common = common.intersection(owned)
    print(f"Common achievements: {common}")
    print("")
    for name in players:
        alone = players[name]
        for other in players:
            if other != name:
                alone = alone.difference(players[other])
        print(f"Only {name} has: {alone}")
    print("")
    for name in players:
        missing = set(ACHIEVEMENTS).difference(players[name])
        print(f"{name} is missing: {missing}")


if __name__ == "__main__":
    main()
