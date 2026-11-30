import sys


def parse(arguments: list[str]) -> dict[str, int]:
    inventory: dict[str, int] = {}
    for argument in arguments:
        parts = argument.split(":")
        if len(parts) != 2 or parts[0] == "":
            print(f"Error - invalid parameter '{argument}'")
            continue
        name = parts[0]
        if name in inventory.keys():
            print(f"Redundant item '{name}' - discarding")
            continue
        try:
            inventory.update({name: int(parts[1])})
        except ValueError as error:
            print(f"Quantity error for '{name}': {error}")
    return inventory


def main() -> None:
    print("=== Inventory System Analysis ===")
    inventory = parse(sys.argv[1:])
    print(f"Got inventory: {inventory}")
    items = list(inventory.keys())
    print(f"Item list: {items}")
    total = sum(inventory.values())
    print(f"Total quantity of the {len(items)} items: {total}")
    if total > 0:
        for name in items:
            share = round(inventory[name] / total * 100, 1)
            print(f"Item {name} represents {share}%")
    if len(items) > 0:
        most = items[0]
        least = items[0]
        for name in items:
            if inventory[name] > inventory[most]:
                most = name
            if inventory[name] < inventory[least]:
                least = name
        print(f"Item most abundant: {most} with quantity {inventory[most]}")
        print(f"Item least abundant: {least} with quantity "
              f"{inventory[least]}")
    inventory.update({"magic_item": 1})
    print(f"Updated inventory: {inventory}")


if __name__ == "__main__":
    main()
