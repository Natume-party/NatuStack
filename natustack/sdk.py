"""Module authoring API. Registered handlers are trusted code, not sandboxed."""
from dataclasses import dataclass
from types import MappingProxyType
from typing import Callable, Mapping
import time
from .contracts import Manifest


class ModuleUnavailable(Exception):
    """Report a known unavailable resource; message is never exported."""


@dataclass(frozen=True, slots=True)
class CallContext:
    deadline: float

    def remaining(self) -> float:
        seconds = self.deadline - time.monotonic()
        if seconds <= 0:
            raise TimeoutError("deadline exceeded")
        return seconds


@dataclass(frozen=True, slots=True)
class Module:
    manifest: Manifest
    handlers: Mapping[str, Callable[[dict, CallContext], dict]]

    def __post_init__(self):
        if type(self.manifest) is not Manifest:
            raise ValueError("invalid manifest")
        handlers = dict(self.handlers)
        if set(handlers) != {c.id for c in self.manifest.capabilities}:
            raise ValueError("handlers must match declared capabilities exactly")
        if not all(callable(h) for h in handlers.values()):
            raise ValueError("non-callable handler")
        object.__setattr__(self, "handlers", MappingProxyType(handlers))
