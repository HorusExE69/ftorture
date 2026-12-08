import os

from dotenv import load_dotenv


def main() -> None:
    print()
    print("ORACLE STATUS: Consulting the configuration...")
    print()
    if not load_dotenv():
        print("[WARNING] No .env file found, using default values")
    mode = os.getenv("MATRIX_MODE", "development")
    level = os.getenv("LOG_LEVEL", "DEBUG")
    missing = [name for name in ("DATABASE_URL", "API_KEY", "ZION_ENDPOINT")
               if not os.getenv(name)]
    print("Configuration loaded:")
    print(f"Mode: {mode}")
    if os.getenv("DATABASE_URL"):
        where = "production cluster" if mode == "production" else "local"
        print(f"Database: Connected to {where} instance")
    print("API Access: " + ("Authenticated" if os.getenv("API_KEY")
                            else "[MISSING] API_KEY not set"))
    print(f"Log Level: {level}")
    print("Remote Network: " + ("Online" if os.getenv("ZION_ENDPOINT")
                                else "[MISSING] ZION_ENDPOINT not set"))
    print()
    if missing:
        print(f"[WARNING] missing: {', '.join(missing)}")
    else:
        print("The Oracle sees all configurations.")


if __name__ == "__main__":
    main()
