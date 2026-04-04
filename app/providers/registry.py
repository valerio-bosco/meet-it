from __future__ import annotations

import importlib
from typing import TypeVar, Type

T = TypeVar("T")


class ProviderRegistry:
    """Lazy-loading provider registry.

    Providers register as (module_path, class_name) pairs and are imported
    only when resolved — so unused providers' dependencies are never loaded.
    Each provider class must implement a ``from_settings()`` classmethod that
    returns a fully configured instance.
    """

    def __init__(self):
        self._entries: dict[type, dict[str, tuple[str, str]]] = {}

    def register(
        self, base_class: type, name: str, module: str, class_name: str
    ) -> None:
        self._entries.setdefault(base_class, {})[name] = (module, class_name)

    def resolve(self, base_class: Type[T], name: str) -> T:
        implementations = self._entries.get(base_class, {})
        entry = implementations.get(name)
        if entry is None:
            available = list(implementations.keys())
            raise ValueError(
                f"Unknown provider '{name}' for {base_class.__name__}. "
                f"Available: {available}"
            )
        module_path, cls_name = entry
        module = importlib.import_module(module_path)
        cls = getattr(module, cls_name)
        return cls.from_settings()

    def available(self, base_class: type) -> list[str]:
        return list(self._entries.get(base_class, {}).keys())


registry = ProviderRegistry()
