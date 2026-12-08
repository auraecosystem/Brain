"""Thread-safe, process-local memory primitives."""

from threading import RLock
from typing import Any


class LocalMemory:
    """A small in-process key/value store with explicit mutation methods.

    Values are held by reference and are not persisted to disk. Callers should
    avoid storing credentials or other secrets in this object.
    """

    def __init__(self) -> None:
        self._values: dict[str, Any] = {}
        self._lock = RLock()

    @staticmethod
    def _validate_key(key: str) -> str:
        if not isinstance(key, str) or not key.strip():
            raise ValueError("memory key must be a non-empty string")
        return key

    def remember(self, key: str, value: Any) -> None:
        key = self._validate_key(key)
        with self._lock:
            self._values[key] = value

    def recall(self, key: str, default: Any = None) -> Any:
        key = self._validate_key(key)
        with self._lock:
            return self._values.get(key, default)

    def contains(self, key: str) -> bool:
        key = self._validate_key(key)
        with self._lock:
            return key in self._values

    def forget(self, key: str) -> bool:
        key = self._validate_key(key)
        with self._lock:
            return self._values.pop(key, _MISSING) is not _MISSING

    def snapshot(self) -> dict[str, Any]:
        """Return a shallow copy; nested values are not deep-copied."""
        with self._lock:
            return dict(self._values)


_MISSING = object()
