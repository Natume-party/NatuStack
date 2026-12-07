"""Versioned v0.2 contract: a deliberately small, strict JSON subset."""
from dataclasses import dataclass
import re

CONTRACT_VERSION = "1"
_ID = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+")
_FIELD = re.compile(r"[a-z][a-z0-9_]{0,31}")
_VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
_ENUM = re.compile(r"[a-z0-9][a-z0-9_.-]{0,63}")


def valid_id(value):
    return type(value) is str and len(value) <= 96 and _ID.fullmatch(value) is not None


@dataclass(frozen=True, slots=True)
class Field:
    name: str
    kind: str
    choices: tuple[str, ...] = ()
    minimum: int = 0
    maximum: int = 0

    def __post_init__(self):
        if type(self.name) is not str or not _FIELD.fullmatch(self.name):
            raise ValueError("invalid field name")
        if type(self.choices) is not tuple or type(self.minimum) is not int or type(self.maximum) is not int:
            raise ValueError("invalid field constraints")
        if self.kind == "enum":
            if (not 1 <= len(self.choices) <= 16 or self.minimum != 0 or self.maximum != 0
                or any(type(v) is not str or not _ENUM.fullmatch(v) for v in self.choices)
                or len(set(self.choices)) != len(self.choices)):
                raise ValueError("invalid enum")
        elif self.kind == "integer":
            if self.choices or not -1_000_000 <= self.minimum <= self.maximum <= 1_000_000:
                raise ValueError("invalid integer bounds")
        elif self.kind == "boolean":
            if self.choices or self.minimum != 0 or self.maximum != 0:
                raise ValueError("invalid boolean constraints")
        else:
            raise ValueError("unsupported field kind")

    def accepts(self, value):
        if self.kind == "enum":
            return type(value) is str and value in self.choices
        if self.kind == "integer":
            return type(value) is int and self.minimum <= value <= self.maximum
        return type(value) is bool


def _validate_shape(fields):
    if type(fields) is not tuple or len(fields) > 16 or any(type(f) is not Field for f in fields):
        raise ValueError("shape must contain at most sixteen Field objects")
    if len({f.name for f in fields}) != len(fields):
        raise ValueError("duplicate field")


def matches(fields, value):
    """Exact keys, exact primitive types, fixed enum or bounded integer values."""
    return (type(value) is dict and len(value) == len(fields)
            and all(type(k) is str for k in value)
            and all(f.name in value and f.accepts(value[f.name]) for f in fields))


@dataclass(frozen=True, slots=True)
class Capability:
    id: str
    inputs: tuple[Field, ...] = ()
    outputs: tuple[Field, ...] = ()
    effect: str = "read"

    def __post_init__(self):
        if not valid_id(self.id) or self.effect != "read":
            raise ValueError("only named read capabilities are supported")
        _validate_shape(self.inputs)
        _validate_shape(self.outputs)

    @property
    def required_scope(self):
        # One capability = one scope in contract v1. Modules cannot grant scopes.
        return self.id


@dataclass(frozen=True, slots=True)
class Manifest:
    module_id: str
    module_version: str
    contract_version: str
    capabilities: tuple[Capability, ...]

    def __post_init__(self):
        if not valid_id(self.module_id):
            raise ValueError("invalid module ID")
        if (type(self.module_version) is not str or len(self.module_version) > 32
                or not _VERSION.fullmatch(self.module_version)):
            raise ValueError("invalid module version")
        if type(self.contract_version) is not str or not self.contract_version.isascii() or not self.contract_version.isdecimal() or len(self.contract_version) > 8:
            raise ValueError("invalid contract version")
        if (type(self.capabilities) is not tuple or not 1 <= len(self.capabilities) <= 32
                or any(type(c) is not Capability for c in self.capabilities)):
            raise ValueError("invalid capabilities")
        if len({c.id for c in self.capabilities}) != len(self.capabilities):
            raise ValueError("duplicate capability")
