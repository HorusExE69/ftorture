"""Code Nexus ex0: data processors."""
from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    """Common interface: validate, ingest, output."""

    def __init__(self) -> None:
        self._items: list[tuple[int, str]] = []
        self._rank = 0
        self.total = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        """True if this processor can ingest data."""

    @abstractmethod
    def ingest(self, data: Any) -> None:
        """Store data, raise ValueError if it is invalid."""

    def _store(self, value: str) -> None:
        self._items.append((self._rank, value))
        self._rank += 1
        self.total += 1

    def remaining(self) -> int:
        return len(self._items)

    def output(self) -> tuple[int, str]:
        """The oldest item with its rank."""
        if not self._items:
            raise IndexError("no data left on this processor")
        return self._items.pop(0)


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(_number(item) for item in data)
        return _number(data)

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        for item in data if isinstance(data, list) else [data]:
            self._store(str(item))


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(item, str) for item in data)
        return isinstance(data, str)

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")
        for item in data if isinstance(data, list) else [data]:
            self._store(item)


def _log(value: Any) -> bool:
    return isinstance(value, dict) and all(
        isinstance(k, str) and isinstance(v, str) for k, v in value.items())


class LogProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(_log(item) for item in data)
        return _log(data)

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")
        for item in data if isinstance(data, list) else [data]:
            level = item.get("log_level", "")
            self._store(f"{level}: {item.get('log_message', '')}")


def main() -> None:
    print("=== Code Nexus - Data Processor ===")
    numeric = NumericProcessor()
    print(f"Trying to validate input '42': {numeric.validate(42)}")
    try:
        numeric.ingest("foo")
    except ValueError as error:
        print(f"Got exception: {error}")
    numeric.ingest([1, 2, 3, 4, 5])
    for _ in range(3):
        rank, value = numeric.output()
        print(f"Numeric value {rank}: {value}")


if __name__ == "__main__":
    main()
