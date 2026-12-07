"""Local end-to-end reference composition; run as python3 -m examples.run_framework."""
from argparse import ArgumentParser
from contextlib import contextmanager
from dataclasses import asdict
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import json

from demo.service import QuietHandler
from examples import external_module
from modules import service_health, system_status
from natustack.core import Core, OwnerPolicy


@contextmanager
def synthetic_service():
    with TemporaryDirectory(prefix="natustack-ref-") as directory:
        marker = Path(directory, "health.txt")
        marker.write_bytes(service_health.MARKER)
        handler = partial(QuietHandler, directory=directory)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            worker = Thread(target=server.serve_forever, kwargs={"poll_interval": .05},
                            daemon=True)
            worker.start()
            try:
                yield server.server_port, marker
            finally:
                server.shutdown()
                worker.join(timeout=2)
                if worker.is_alive():
                    raise RuntimeError("synthetic service thread failed to stop")


def run(local=False):
    policy = OwnerPolicy()
    core = Core(policy)
    with synthetic_service() as (port, marker):
        core.register(service_health.build(port))
        core.register(system_status.build(local=local))
        # Independent example consumes the same SDK; the core imports no modules.
        core.register(external_module.build())
        caps = (service_health.CAPABILITY, system_status.CAPABILITY, external_module.CAPABILITY)
        token = policy.grant(caps)
        limited = policy.grant((service_health.CAPABILITY,))
        rows = []
        for cap, params in ((caps[0], {}), (caps[1], {}), (caps[2], {"celsius": 20})):
            result = core.invoke(token, cap, params)
            if result.receipt.outcome != "success":
                raise RuntimeError("reference invocation failed")
            rows.append(result)
        expected = [
            (core.invoke(limited, caps[1], {}), "denied"),
            (core.invoke(token, caps[2], {"celsius": True}), "invalid_input")
        ]
        marker.write_bytes(b"incorrect synthetic marker\n")
        expected.append((core.invoke(token, caps[0], {}), "unavailable"))
        marker.write_bytes(service_health.MARKER)
        expected.append((core.invoke(token, caps[0], {}), "success"))
        core.disable("example.converter")
        expected.append((core.invoke(token, caps[2], {"celsius": 20}), "disabled"))
        core.enable("example.converter")
        expected.append((core.invoke(token, caps[2], {"celsius": 20}), "success"))
        policy.revoke(limited)
        expected.append((core.invoke(limited, caps[0], {}), "denied"))
        for result, outcome in expected:
            if result.receipt.outcome != outcome:
                raise RuntimeError("unexpected boundary outcome")
            rows.append(result)
        for result in rows:
            print(json.dumps(asdict(result), sort_keys=True))
    print("FRAMEWORK PASS")


def main():
    parser = ArgumentParser(description="NatuStack local modular reference")
    parser.add_argument("--local-system", action="store_true",
                        help="opt in to a coarse Linux CPU-count band")
    args = parser.parse_args()
    run(local=args.local_system)


if __name__ == "__main__":
    main()
