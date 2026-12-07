"""Loopback-only, read-only reference adapter. Not a production security boundary."""
import argparse
import hmac
import http.client
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

CAPABILITY = "service.health.read"
PATH = "/v1/health"
MARKER = b"NATUSTACK_DEMO_OK\n"
MANIFEST = {
    "schema_version": "1.0",
    "device_id": "demo-node",
    "role": "synthetic-local-service",
    "capabilities": [{
        "id": CAPABILITY, "access": "read-only",
        "authorization": "owner-granted-bearer",
        "method": "GET", "path": PATH, "inputs": [],
        "outputs": ["device_id", "capability", "status"],
    }],
}


def load_manifest(path):
    with open(path, encoding="utf-8") as source:
        manifest = json.load(source)
    if manifest != MANIFEST:
        raise ValueError("unsupported manifest; only the synthetic read-only capability is allowed")
    return manifest


def service_ready(port):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
    try:
        connection.request("GET", "/health.txt")
        response = connection.getresponse()
        return response.status == 200 and response.read(len(MARKER) + 1) == MARKER
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


class LocalServer(HTTPServer):
    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(2)
        return connection, address


def handler(manifest, token, service_port):
    class HealthHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            # Avoid recording request paths, authorization values or private data.
            pass

        def reply(self, code, payload, *, head=False):
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not head:
                self.wfile.write(body)

        def do_GET(self):
            supplied = self.headers.get_all("Authorization") or []
            expected = ("Bearer " + token).encode("ascii")
            if len(supplied) != 1 or not hmac.compare_digest(supplied[0].encode("latin-1"), expected):
                return self.reply(401, {"error": "unauthorized"})
            if self.path != PATH:
                return self.reply(404, {"error": "unknown_capability"})
            lengths = self.headers.get_all("Content-Length") or []
            if self.headers.get_all("Transfer-Encoding") or (lengths and lengths != ["0"]):
                return self.reply(400, {"error": "unexpected_input"})
            healthy = service_ready(service_port)
            return self.reply(200 if healthy else 503, {
                "device_id": manifest["device_id"],
                "capability": CAPABILITY,
                "status": "healthy" if healthy else "unavailable",
            })

        def deny_method(self):
            self.reply(405, {"error": "method_not_allowed"}, head=self.command == "HEAD")

        do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = do_CONNECT = do_TRACE = deny_method

    return HealthHandler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("manifest.json"))
    parser.add_argument("--service-port", type=int, required=True)
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    token = os.environ.get("NATUSTACK_DEMO_TOKEN", "")
    if not token.isascii() or len(token) < 32 or not all(c.isalnum() or c in "-_" for c in token):
        parser.error("set a randomly generated NATUSTACK_DEMO_TOKEN (at least 32 URL-safe ASCII characters)")
    if not 1 <= args.service_port <= 65535 or not 0 <= args.port <= 65535:
        parser.error("invalid port")
    manifest = load_manifest(args.manifest)
    with LocalServer(("127.0.0.1", args.port), handler(manifest, token, args.service_port)) as server:
        print(f"READY {server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
