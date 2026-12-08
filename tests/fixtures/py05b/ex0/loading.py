import importlib

REAGENTS: dict[str, str] = {
    "pandas": "Data manipulation ready",
    "numpy": "Numerical computation ready",
}


def check() -> list[str]:
    print("REAGENT STATUS: Loading reagents...")
    print()
    print("Checking dependencies:")
    missing: list[str] = []
    for name, role in REAGENTS.items():
        try:
            module = importlib.import_module(name)
        except ImportError:
            print(f"[MISSING] {name} - not installed")
            missing.append(name)
            continue
        print(f"[OK] {name} ({getattr(module, '__version__', '?')}) - {role}")
    return missing


def explain() -> None:
    print()
    print("pip vs Poetry:")
    print("  requirements.txt declares what to install; pip resolves it at "
          "install time.")
    print("  pyproject.toml declares the same constraints, and Poetry pins "
          "the resolved")
    print("  versions in poetry.lock so every install is identical.")


if __name__ == "__main__":
    print()
    missing = check()
    if missing:
        print()
        print("Install the missing reagents:")
        print("  pip install -r ex0/requirements.txt")
        print("  poetry install")
    explain()
    print()
    if missing:
        print("Some reagents are missing.")
    else:
        print("All reagents present and accounted for.")
