"""Synchronous local reference dispatcher. Not a remote identity provider."""
from dataclasses import dataclass
import math
import secrets
import time
from .contracts import CONTRACT_VERSION, Capability, matches, valid_id
from .sdk import CallContext, Module, ModuleUnavailable


class OwnerPolicy:
    """Owner-only administration. Short-lived in-memory grants; no persistence."""

    def __init__(self):
        self._grants = {}

    def grant(self, scopes, *, ttl_seconds=60):
        if type(scopes) not in (set, frozenset, tuple, list) or not 1 <= len(scopes) <= 32:
            raise ValueError("explicit bounded scope list required")
        if any(not valid_id(s) for s in scopes):
            raise ValueError("invalid scope")
        if type(ttl_seconds) not in (int, float) or not 0 < ttl_seconds <= 600:
            raise ValueError("grant TTL must be in (0, 600]")
        self._purge_expired()
        if len(self._grants) >= 128:
            raise ValueError("too many active grants")
        token = secrets.token_urlsafe(32)
        self._grants[token] = (frozenset(scopes), time.monotonic() + ttl_seconds)
        return token

    def _purge_expired(self):
        now = time.monotonic()
        for key, (_, expiry) in tuple(self._grants.items()):
            if now >= expiry:
                self._grants.pop(key)

    def scopes(self, token):
        self._purge_expired()
        if type(token) is not str or len(token) > 128:
            return frozenset()
        grant = self._grants.get(token)
        return grant[0] if grant is not None else frozenset()

    def revoke_scopes(self, scopes):
        """Revoke grants touching a removed capability, including replacement risk."""
        for token, (granted, _) in tuple(self._grants.items()):
            if granted.intersection(scopes):
                self._grants.pop(token)

    def revoke(self, token):
        if type(token) is str and len(token) <= 128:
            self._grants.pop(token, None)


@dataclass(frozen=True, slots=True)
class CapabilityInfo:
    module_id: str
    module_version: str
    contract_version: str
    capability: Capability


@dataclass(frozen=True, slots=True)
class Receipt:
    request_id: str
    module_id: str | None
    capability_id: str | None
    contract_version: str
    outcome: str
    elapsed_ms: int


@dataclass(frozen=True, slots=True)
class Result:
    receipt: Receipt
    data: dict | None = None


class Core:
    """Explicit owner registration, scoped discovery and sequential dispatch.

    A deadline is cooperative for trusted in-process handlers: the core detects
    overruns on return; it cannot interrupt a hung Python handler.
    """

    def __init__(self, policy, *, timeout_seconds=2):
        if type(policy) is not OwnerPolicy:
            raise ValueError("owner policy required")
        if (type(timeout_seconds) not in (int, float) or not 0 < timeout_seconds <= 5
                or not math.isfinite(timeout_seconds)):
            raise ValueError("timeout must be in (0, 5]")
        self._policy = policy
        self._timeout = timeout_seconds
        self._modules = {}
        self._capabilities = {}
        self._disabled = set()

    def register(self, module):
        if type(module) is not Module:
            raise ValueError("SDK Module required")
        m = module.manifest
        if m.contract_version != CONTRACT_VERSION:
            raise ValueError("incompatible contract version")
        if m.module_id in self._modules:
            raise ValueError("duplicate module ID")
        if any(c.id in self._capabilities for c in m.capabilities):
            raise ValueError("duplicate capability ID")
        # Only mutate the registry after all checks pass.
        self._modules[m.module_id] = module
        for cap in m.capabilities:
            self._capabilities[cap.id] = (module, cap)

    def disable(self, module_id):
        if module_id not in self._modules:
            raise ValueError("unknown module")
        self._disabled.add(module_id)

    def enable(self, module_id):
        if module_id not in self._modules:
            raise ValueError("unknown module")
        self._disabled.discard(module_id)

    def unregister(self, module_id):
        if module_id not in self._modules:
            raise ValueError("unknown module")
        module = self._modules.pop(module_id)
        self._disabled.discard(module_id)
        for cap in module.manifest.capabilities:
            del self._capabilities[cap.id]
        self._policy.revoke_scopes({cap.id for cap in module.manifest.capabilities})

    def discover(self, token):
        scopes = self._policy.scopes(token)
        return tuple(
            CapabilityInfo(module.manifest.module_id, module.manifest.module_version,
                           CONTRACT_VERSION, cap)
            for _, (module, cap) in sorted(self._capabilities.items())
            if cap.required_scope in scopes and module.manifest.module_id not in self._disabled
        )

    def invoke(self, token, capability_id, params):
        start = time.monotonic()
        request_id = secrets.token_hex(16)
        module_id = None
        receipt_cap = None

        def finish(outcome, data=None):
            return Result(Receipt(request_id, module_id, receipt_cap, CONTRACT_VERSION,
                                  outcome, max(0, int((time.monotonic() - start) * 1000))), data)

        # Check the granted scope before lookup to avoid leaking ungranted names.
        if not valid_id(capability_id) or capability_id not in self._policy.scopes(token):
            return finish("denied")
        selected = self._capabilities.get(capability_id)
        if selected is None:
            return finish("unknown_capability")
        module, cap = selected
        module_id, receipt_cap = module.manifest.module_id, cap.id
        if module_id in self._disabled:
            return finish("disabled")
        if not matches(cap.inputs, params):
            return finish("invalid_input")
        ctx = CallContext(start + self._timeout)
        try:
            ctx.remaining()
            value = module.handlers[cap.id](dict(params), ctx)
            ctx.remaining()
        except TimeoutError:
            return finish("timeout")
        except ModuleUnavailable:
            return finish("unavailable")
        except Exception:
            return finish("failed")
        if not matches(cap.outputs, value):
            return finish("invalid_output")
        # Check again before publishing a validated copy of the bounded response.
        if time.monotonic() >= ctx.deadline:
            return finish("timeout")
        return finish("success", dict(value))
