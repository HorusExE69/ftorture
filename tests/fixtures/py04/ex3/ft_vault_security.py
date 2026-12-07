def secure_archive(name: str, action: str = "r",
                   content: str = "") -> tuple[bool, str]:
    """Read (action "r") or write (action "w") a file safely."""
    try:
        if action == "w":
            with open(name, "w") as file:
                file.write(content)
            return (True, "Content successfully written to file")
        with open(name) as file:
            return (True, file.read())
    except (OSError, UnicodeDecodeError) as error:
        return (False, str(error))


def main() -> None:
    print("=== Cyber Archives Security ===")
    print("\nUsing 'secure_archive' to read from a nonexistent file:")
    print(secure_archive("/not/existing/file"))
    print("\nUsing 'secure_archive' to read from an inaccessible file:")
    print(secure_archive("/etc/shadow"))
    print("\nUsing 'secure_archive' to read from a regular file:")
    result = secure_archive("ancient_fragment.txt")
    print(result)
    print("\nUsing 'secure_archive' to write previous content to a new file:")
    print(secure_archive("new_archive.txt", "w", result[1]))


if __name__ == "__main__":
    main()
