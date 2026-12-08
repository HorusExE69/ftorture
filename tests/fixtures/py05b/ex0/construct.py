import os
import site
import sys


def in_venv() -> bool:
    return sys.prefix != sys.base_prefix


def site_path() -> str:
    paths = site.getsitepackages()
    return paths[0] if paths else "unknown"


def outside() -> None:
    print("LABORATORY STATUS: You are working in the open")
    print()
    print(f"Current Python: {sys.executable}")
    print("Virtual Environment: None detected")
    print()
    print("WARNING: You are in the global environment!")
    print("Every reagent you install here leaks into the whole system.")
    print()
    print(f"Global package path: {site_path()}")
    print()
    print("To seal the laboratory, run:")
    print("python3 -m venv lab_env")
    print("source lab_env/bin/activate # On Unix")
    print("lab_env\\Scripts\\activate # On Windows")
    print()
    print("Then run this program again.")


def inside() -> None:
    print("LABORATORY STATUS: The laboratory is sealed")
    print()
    print(f"Current Python: {sys.executable}")
    print(f"Virtual Environment: {os.path.basename(sys.prefix)}")
    print(f"Environment Path: {sys.prefix}")
    print()
    print("SUCCESS: You are working in an isolated environment!")
    print("Safe to install reagents without affecting")
    print("the global system.")
    print()
    print("Reagent installation path:")
    print(site_path())
    print(f"Global installation (untouched): {sys.base_prefix}")


if __name__ == "__main__":
    print()
    if in_venv():
        inside()
    else:
        outside()
