"""Code Nexus ex1: a data stream."""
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


class DataStream:
    """Routes each element to the first processor that accepts it."""

    def __init__(self) -> None:
        self.processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self.processors.append(proc)

    def process_stream(self, stream: list[Any]) -> None:
        for element in stream:
            for proc in self.processors:
                if proc.validate(element):
                    proc.ingest(element)
                    break
            else:
                print("DataStream error - Can't process element in stream:"
                      f" {element}")

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")
        if not self.processors:
            print("No processor found, no data")
        for proc in self.processors:
            name = type(proc).__name__.replace("Processor", " Processor")
            print(f"{name}: total {proc.total} items processed, "
                  f"remaining {proc.remaining()} on processor")


def main() -> None:
    print("=== Code Nexus - Data Stream ===")
    stream = DataStream()
    stream.print_processors_stats()
    stream.register_processor(NumericProcessor())
    stream.process_stream(["Hello world", [3.14, -1, 2.71], 42])
    stream.print_processors_stats()


if __name__ == "__main__":
    main()
