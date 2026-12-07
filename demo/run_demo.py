"""One-command synthetic acceptance demo; no access to real machine health or data."""
import json
import os
from pathlib import Path
import queue
import secrets
import subprocess
import sys
import tempfile
import threading

from health_adapter import CAPABILITY, MARKER, PATH, load_manifest
from client import request

HERE = Path(__file__).resolve().parent


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
    if process.stdout:
        process.stdout.close()


def start(script, *args, env=None):
    process = subprocess.Popen(
        [sys.executable, "-u", str(HERE / script), *map(str, args)],
        stdout=subprocess.PIPE, text=True, env=env,
    )
    messages = queue.Queue()
    reader = threading.Thread(target=lambda: messages.put(process.stdout.readline()), daemon=True)
    reader.start()
    try:
        readiness = messages.get(timeout=5).strip().split()
        check(len(readiness) == 2 and readiness[0] == "READY", "child failed to start")
        port = int(readiness[1])
        check(1 <= port <= 65535, "invalid child port")
        return process, port
    except BaseException:
        stop(process)
        raise


def expect(port, label, status, payload, **kwargs):
    result = request(port, **kwargs)
    check(result == (status, payload), f"{label}: expected {status}/{payload}, got {result}")
    print(f"PASS {label}: HTTP {status} {json.dumps(payload, sort_keys=True)}")


def health(status):
    return {"device_id": "demo-node", "capability": CAPABILITY, "status": status}


def main():
    load_manifest(HERE / "manifest.json")
    print("NatuStack pre-v0.1 | synthetic local reference")
    print("PASS manifest: only declared read-only capability")
    token = secrets.token_urlsafe(32)
    # Do not inherit unrelated secrets into the synthetic child environment.
    child_env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "LANG", "LC_ALL") if key in os.environ}
    adapter_env = dict(child_env, NATUSTACK_DEMO_TOKEN=token)
    processes = []
    with tempfile.TemporaryDirectory(prefix="natustack-demo-") as directory:
        invalid_manifest = Path(directory) / "invalid-manifest.json"
        invalid = load_manifest(HERE / "manifest.json")
        invalid["capabilities"][0]["access"] = "write"
        invalid_manifest.write_text(json.dumps(invalid), encoding="utf-8")
        try:
            load_manifest(invalid_manifest)
        except ValueError:
            print("PASS invalid manifest: unsupported write capability rejected")
        else:
            raise RuntimeError("invalid manifest accepted")
        invalid_manifest.unlink()
        marker = Path(directory) / "health.txt"
        marker.write_bytes(MARKER)
        try:
            service, service_port = start("service.py", "--directory", directory, env=child_env)
            processes.append(service)
            adapter, adapter_port = start("health_adapter.py", "--service-port", service_port, env=adapter_env)
            processes.append(adapter)
            expect(adapter_port, "authorized query", 200, health("healthy"), token=token)
            expect(adapter_port, "missing authorization", 401, {"error": "unauthorized"})
            expect(adapter_port, "wrong authorization", 401, {"error": "unauthorized"}, token="wrong")
            expect(adapter_port, "unknown capability", 404, {"error": "unknown_capability"}, path="/v1/other", token=token)
            expect(adapter_port, "unrequested input rejected", 404, {"error": "unknown_capability"}, path=PATH + "?target=other", token=token)
            expect(adapter_port, "mutation denied", 405, {"error": "method_not_allowed"}, method="POST", token=token)
            marker.write_bytes(b"UNEXPECTED\n")
            expect(adapter_port, "unexpected service response", 503, health("unavailable"), token=token)
            marker.write_bytes(MARKER)
            stop(service)
            expect(adapter_port, "service stopped", 503, health("unavailable"), token=token)
            expect(adapter_port, "unauthorized while service stopped", 401, {"error": "unauthorized"})
            restarted, restarted_port = start("service.py", "--directory", directory, "--port", service_port, env=child_env)
            processes.append(restarted)
            check(restarted_port == service_port, "unexpected recovery port")
            expect(adapter_port, "service recovered", 200, health("healthy"), token=token)
        finally:
            for process in reversed(processes):
                stop(process)
    print("PASS cleanup: child processes stopped; temporary service files removed")
    print("DEMO PASS (synthetic local scope; no production or MCP compatibility claim)")


if __name__ == "__main__":
    main()
