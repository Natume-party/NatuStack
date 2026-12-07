"""Synthetic by default; owner opt-in exposes only a coarse Linux CPU-count band."""
import os
import sys
from natustack.contracts import CONTRACT_VERSION, Capability, Field, Manifest
from natustack.sdk import Module, ModuleUnavailable

CAPABILITY = "system.status.read"
BANDS = ("1-4", "5-16", "17-plus")


def build(*, local=False):
    if type(local) is not bool:
        raise ValueError("explicit boolean opt-in required")

    def status(_params, context):
        context.remaining()
        if not local:
            return {"source": "fixture", "cpu_band": "5-16"}
        if sys.platform != "linux":
            raise ModuleUnavailable()
        count = os.cpu_count()
        if type(count) is not int or count < 1:
            raise ModuleUnavailable()
        return {"source": "local", "cpu_band": "1-4" if count <= 4 else
                "5-16" if count <= 16 else "17-plus"}

    cap = Capability(CAPABILITY, outputs=(Field("source", "enum", ("fixture", "local")),
                                         Field("cpu_band", "enum", BANDS)))
    return Module(Manifest("reference.system_status", "0.1.0", CONTRACT_VERSION, (cap,)),
                  {CAPABILITY: status})
