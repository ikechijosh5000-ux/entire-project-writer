"""
Base registry implementation.

All registries inherit from this class.

The registry layer centralizes knowledge about supported technologies,
templates, validators, prompts, repair strategies, and plugins.
"""

from __future__ import annotations

from typing import Dict, Generic, Iterable, TypeVar

T = TypeVar("T")


class BaseRegistry(Generic[T]):
    def __init__(self) -> None:

        self._items: Dict[str, T] = {}

    # --------------------------------------------------

    def register(
        self,
        key: str,
        value: T,
    ) -> None:

        normalized = key.lower()

        if normalized in self._items:
            raise ValueError(f"{key} already registered.")

        self._items[normalized] = value

    # --------------------------------------------------

    def get(
        self,
        key: str,
    ) -> T:

        normalized = key.lower()

        if normalized not in self._items:
            raise KeyError(key)

        return self._items[normalized]

    # --------------------------------------------------

    def contains(
        self,
        key: str,
    ) -> bool:

        return key.lower() in self._items

    # --------------------------------------------------

    def all(self) -> Iterable[T]:

        return self._items.values()

    # --------------------------------------------------

    def keys(self) -> list[str]:

        return sorted(self._items.keys())

    # --------------------------------------------------

    def count(self) -> int:

        return len(self._items)
