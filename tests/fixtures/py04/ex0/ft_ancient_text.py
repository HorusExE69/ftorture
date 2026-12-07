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


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <file>")
        return
    print("=== Cyber Archives Recovery ===")
    content = recover(sys.argv[1])
    if content is not None:
        show(sys.argv[1], content)


if __name__ == "__main__":
    main()
