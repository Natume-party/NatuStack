"""Reference module for the v0.1 loopback synthetic marker service."""
from http.client import HTTPConnection, HTTPException
from natustack.contracts import CONTRACT_VERSION, Capability, Field, Manifest
from natustack.sdk import Module, ModuleUnavailable

CAPABILITY = "service.health.read"
MARKER = b"NATUSTACK_DEMO_OK\n"


def build(port):
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("owner must bind a valid local service port")

    def probe(_params, context):
        conn = HTTPConnection("127.0.0.1", port, timeout=min(1, context.remaining()))
        try:
            conn.request("GET", "/health.txt")
            response = conn.getresponse()
            if response.status != 200 or response.read(len(MARKER) + 1) != MARKER:
                raise ModuleUnavailable()
        except TimeoutError:
            raise
        except (OSError, HTTPException):
            raise ModuleUnavailable() from None
        finally:
            conn.close()
        return {"status": "healthy"}

    cap = Capability(CAPABILITY, outputs=(Field("status", "enum", ("healthy",)),))
    return Module(Manifest("reference.service_health", "0.1.0", CONTRACT_VERSION, (cap,)),
                  {CAPABILITY: probe})
