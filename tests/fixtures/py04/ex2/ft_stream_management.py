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
    except OSError as err:
        error(f"Error opening file '{name}': {err}")
        return None
    try:
        return file.read()
    except (OSError, UnicodeDecodeError) as err:
        error(f"Error reading file '{name}': {err}")
        return None
    finally:
        file.close()


def save(name: str, content: str) -> None:
    print(f"Saving data to '{name}'")
    try:
        file: typing.IO[str] = open(name, "w")
    except OSError as err:
        error(f"Error opening file '{name}': {err}")
        print("Data not saved.")
        return
    try:
        file.write(content)
        print(f"Data saved in file '{name}'.")
    except OSError as err:
        error(f"Error writing file '{name}': {err}")
    finally:
        file.close()


def error(message: str) -> None:
    sys.stderr.write(f"[STDERR] {message}\n")
    sys.stderr.flush()


def ask() -> str:
    sys.stdout.write("Enter new file name (or empty): ")
    sys.stdout.flush()
    return sys.stdin.readline().strip()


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
