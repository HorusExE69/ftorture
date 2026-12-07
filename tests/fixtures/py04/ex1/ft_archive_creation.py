import sys
import typing


def show(name: str, content: str) -> None:
    print("---\n")
    print(content, end="" if content.endswith("\n") else "\n")
    print("\n---")
    print(f"File '{name}' closed.")


def recover(name: str) -> str | None:
    print(f"Accessing file '{name}'")
    try:
        file: typing.IO[str] = open(name)
    except OSError as error:
        print(f"Error opening file '{name}': {error}")
        return None
    try:
        return file.read()
    except (OSError, UnicodeDecodeError) as error:
        print(f"Error reading file '{name}': {error}")
        return None
    finally:
        file.close()


def save(name: str, content: str) -> None:
    print(f"Saving data to '{name}'")
    try:
        file: typing.IO[str] = open(name, "w")
    except OSError as error:
        print(f"Error opening file '{name}': {error}")
        print("Data not saved.")
        return
    try:
        file.write(content)
        print(f"Data saved in file '{name}'.")
    except OSError as error:
        print(f"Error writing file '{name}': {error}")
    finally:
        file.close()


def ask() -> str:
    try:
        return input("Enter new file name (or empty): ")
    except EOFError:
        print()
        return ""


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <file>")
        return
    print("=== Cyber Archives Recovery & Preservation ===")
    content = recover(sys.argv[1])
    if content is None:
        return
    show(sys.argv[1], content)
    new = "".join(line + "#\n" for line in content.splitlines())
    print("\nTransform data:")
    print("---\n")
    print(new, end="")
    print("\n---")
    name = ask()
    if name:
        save(name, new)
    else:
        print("Not saving data.")


if __name__ == "__main__":
    main()
