import math

PROMPT = "Enter new coordinates as floats in format 'x,y,z': "


def get_player_pos() -> tuple[float, float, float]:
    while True:
        try:
            x, y, z = input(PROMPT).split(",")
        except ValueError:
            print("Invalid syntax")
            continue
        current = x
        try:
            first = float(x)
            current = y
            second = float(y)
            current = z
            third = float(z)
        except ValueError as error:
            print(f"Error on parameter '{current.strip()}': {error}")
            continue
        return (first, second, third)


def distance(a: tuple[float, float, float],
             b: tuple[float, float, float]) -> float:
    return round(math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
                           + (b[2] - a[2]) ** 2), 4)


def main() -> None:
    print("=== Game Coordinate System ===")
    print("")
    print("Get a first set of coordinates")
    first = get_player_pos()
    print(f"Got a first tuple: {first}")
    x, y, z = first
    print(f"It includes: X={x}, Y={y}, Z={z}")
    print(f"Distance to center: {distance((0.0, 0.0, 0.0), first)}")
    print("")
    print("Get a second set of coordinates")
    second = get_player_pos()
    print("Distance between the 2 sets of coordinates: "
          f"{distance(first, second)}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("")
