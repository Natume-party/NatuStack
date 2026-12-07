"""A small model-independent client for the one permitted read-only capability."""
import argparse
import http.client
import json
import os


def request(port, method="GET", path="/v1/health", token=None):
    headers = {"Authorization": "Bearer " + token} if token is not None else {}
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        connection.request(method, path, headers=headers)
        response = connection.getresponse()
        return response.status, json.loads(response.read(4096))
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description="Read synthetic service health")
    parser.add_argument("--port", required=True, type=int)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("invalid loopback port")
    try:
        status, payload = request(args.port, token=os.environ.get("NATUSTACK_DEMO_TOKEN"))
    except (OSError, http.client.HTTPException, ValueError):
        print(json.dumps({"error": "adapter_unreachable_or_invalid_response"}))
        return 2
    if status == 200 and payload != {"device_id": "demo-node", "capability": "service.health.read", "status": "healthy"}:
        print(json.dumps({"error": "unexpected_health_response"}))
        return 2
    if status != 200 and not isinstance(payload, dict):
        print(json.dumps({"error": "invalid_response"}))
        return 2
    print(json.dumps({"http_status": status, **payload}, sort_keys=True))
    return 0 if status == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
