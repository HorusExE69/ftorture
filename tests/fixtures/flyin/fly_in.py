"""Fly-in reference: prioritised planning over a time-expanded graph."""

import heapq
import sys
from collections import Counter


class MapError(Exception):
    """A parsing error, with its line."""


class Zone:
    """A zone of the map."""

    def __init__(self, name: str, kind: str, capacity: int) -> None:
        """Store the zone."""
        self.name = name
        self.kind = kind
        self.capacity = capacity


class FlyMap:
    """The parsed map."""

    KINDS = ("normal", "blocked", "restricted", "priority")

    def __init__(self, path: str) -> None:
        """Parse the map file."""
        self.drones = 0
        self.zones: dict[str, Zone] = {}
        self.start = ""
        self.end = ""
        self.links: dict[frozenset[str], int] = {}
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        first = True
        for number, raw in enumerate(lines, 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            self.parse_line(number, line, first)
            first = False
        if not self.start or not self.end:
            raise MapError("the map needs one start_hub and one end_hub")

    @staticmethod
    def meta(number: int, text: str) -> dict[str, str]:
        """Read the [key=value ...] block."""
        if "[" not in text:
            return {}
        if not text.endswith("]") or text.count("[") != 1:
            raise MapError(f"line {number}: broken metadata")
        items = text[text.index("[") + 1:-1].split()
        if any("=" not in item for item in items):
            raise MapError(f"line {number}: broken metadata")
        return dict(item.split("=", 1) for item in items)

    @staticmethod
    def positive(number: int, value: str, what: str) -> int:
        """A positive integer, or a MapError."""
        if not value.isdigit() or int(value) <= 0:
            raise MapError(f"line {number}: {what} must be a positive integer")
        return int(value)

    def parse_line(self, number: int, line: str, first: bool) -> None:
        """One line of the map."""
        key, _, rest = line.partition(":")
        rest = rest.strip()
        if first != (key == "nb_drones"):
            raise MapError(f"line {number}: the first line must be nb_drones")
        if key == "nb_drones":
            self.drones = self.positive(number, rest, "nb_drones")
        elif key in ("start_hub", "end_hub", "hub"):
            self.parse_zone(number, key, rest)
        elif key == "connection":
            self.parse_link(number, rest)
        else:
            raise MapError(f"line {number}: unknown line {key!r}")

    def parse_zone(self, number: int, key: str, rest: str) -> None:
        """A zone line."""
        head, _, tail = rest.partition("[")
        parts = head.split()
        meta = self.meta(number, "[" + tail if tail else "")
        if len(parts) != 3 or "-" in parts[0]:
            raise MapError(f"line {number}: expected <name> <x> <y>, "
                           "no dash in names")
        name, x, y = parts
        if not x.lstrip("-").isdigit() or not y.lstrip("-").isdigit():
            raise MapError(f"line {number}: coordinates must be integers")
        if name in self.zones:
            raise MapError(f"line {number}: duplicate zone {name}")
        kind = meta.get("zone", "normal")
        if kind not in self.KINDS:
            raise MapError(f"line {number}: invalid zone type {kind}")
        capacity = self.positive(number, meta.get("max_drones", "1"),
                                 "max_drones")
        if key in ("start_hub", "end_hub"):
            if getattr(self, key[:-4] if key == "start_hub" else "end"):
                raise MapError(f"line {number}: more than one {key}")
            if key == "start_hub":
                self.start = name
            else:
                self.end = name
        self.zones[name] = Zone(name, kind, capacity)

    def parse_link(self, number: int, rest: str) -> None:
        """A connection line."""
        head, _, tail = rest.partition("[")
        meta = self.meta(number, "[" + tail if tail else "")
        ends = head.strip().split("-")
        if len(ends) != 2 or any(end not in self.zones for end in ends):
            raise MapError(f"line {number}: unknown zone in {head.strip()}")
        link = frozenset(ends)
        if link in self.links:
            raise MapError(f"line {number}: duplicate connection "
                           f"{head.strip()}")
        capacity = meta.get("max_link_capacity", "1")
        self.links[link] = self.positive(number, capacity,
                                         "max_link_capacity")

    def neighbours(self, zone: str) -> list[str]:
        """The zones next to a zone, never a blocked one."""
        found = [other for link in self.links if zone in link
                 for other in link if other != zone]
        return [z for z in found if self.zones[z].kind != "blocked"]


class Planner:
    """Each drone in turn takes the earliest path left free."""

    def __init__(self, fly: FlyMap) -> None:
        """Empty reservations."""
        self.fly = fly
        self.zone_use: Counter[tuple[str, int]] = Counter()
        self.link_use: Counter[tuple[frozenset[str], int]] = Counter()

    def free(self, zone: str, turn: int) -> bool:
        """Room left in a zone at the end of a turn."""
        if zone in (self.fly.start, self.fly.end):
            return True
        return self.zone_use[(zone, turn)] < self.fly.zones[zone].capacity

    def plan(self) -> list[list[str]]:
        """One list of moves per drone, then reserved."""
        paths = []
        for _ in range(self.fly.drones):
            path = self.search()
            if path is None:
                raise MapError("no path from start_hub to end_hub")
            paths.append(path)
        return paths

    def search(self) -> list[str] | None:
        """Earliest arrival, waiting allowed: (turn, steps) per state."""
        fly = self.fly
        horizon = 4 * (len(fly.zones) + fly.drones) + 10
        heap: list[tuple[int, int, str, list[str]]] = [(0, 0, fly.start, [])]
        seen: set[tuple[str, int]] = set()
        while heap:
            turn, bonus, zone, steps = heapq.heappop(heap)
            if zone == fly.end:
                self.reserve(steps)
                return steps
            if (zone, turn) in seen or turn > horizon:
                continue
            seen.add((zone, turn))
            if zone == fly.start or self.free(zone, turn + 1):
                heapq.heappush(heap, (turn + 1, bonus, zone, steps + [""]))
            for other in fly.neighbours(zone):
                link = frozenset((zone, other))
                if self.link_use[(link, turn + 1)] >= fly.links[link]:
                    continue
                if fly.zones[other].kind == "restricted":
                    if self.free(other, turn + 2):
                        moves = [f"{zone}-{other}", other]
                        heapq.heappush(heap, (turn + 2, bonus, other,
                                              steps + moves))
                elif self.free(other, turn + 1):
                    rank = bonus - (fly.zones[other].kind == "priority")
                    heapq.heappush(heap, (turn + 1, rank, other,
                                          steps + [other]))
        return None

    def reserve(self, steps: list[str]) -> None:
        """Book the zones and links a path uses."""
        zone = self.fly.start
        flying = False
        for turn, step in enumerate(steps, 1):
            if step == "":
                self.zone_use[(zone, turn)] += 1
                continue
            if "-" in step:
                a, b = step.split("-")
                self.link_use[(frozenset((a, b)), turn)] += 1
                flying = True
                continue
            if not flying:
                self.link_use[(frozenset((zone, step)), turn)] += 1
            flying = False
            zone = step
            self.zone_use[(zone, turn)] += 1


class Simulation:
    """Print the turns."""

    def __init__(self, fly: FlyMap) -> None:
        """Plan every drone."""
        self.paths = Planner(fly).plan()

    def lines(self) -> list[str]:
        """One line per turn, the moves of that turn."""
        longest = max((len(path) for path in self.paths), default=0)
        return [" ".join(f"D{index}-{path[turn]}"
                         for index, path in enumerate(self.paths, 1)
                         if turn < len(path) and path[turn])
                for turn in range(longest)]


def main() -> None:
    """Parse, plan, print."""
    if len(sys.argv) != 2:
        print("Usage: python3 fly_in.py <map>", file=sys.stderr)
        sys.exit(1)
    try:
        fly = FlyMap(sys.argv[1])
        for line in Simulation(fly).lines():
            print(line)
    except (MapError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
