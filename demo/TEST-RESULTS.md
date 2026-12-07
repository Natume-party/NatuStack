# Runnable preview — test evidence

- Date: 2026-12-07
- Tested source: [d0d4d053](https://github.com/Natume-party/NatuStack/commit/d0d4d0539f35a3c1ec3b672aaceae1842cbc6598)
- Environment: isolated Linux execution environment, Python 3.12.16, standard library only.
- Command: `python3 demo/run_demo.py`
- Method: executed the initial files, then retrieved all eight changed files at the exact source commit from GitHub, verified their contents, and ran the documented command in a new temporary directory. Exit code 0; all listed checks passed.
- Result: **local synthetic PASS; fresh-directory self-reproduction PASS; external independent reproduction pending.**

```text
NatuStack pre-v0.1 | synthetic local reference
PASS manifest: only declared read-only capability
PASS invalid manifest: unsupported write capability rejected
PASS authorized query: HTTP 200 {"capability": "service.health.read", "device_id": "demo-node", "status": "healthy"}
PASS missing authorization: HTTP 401 {"error": "unauthorized"}
PASS wrong authorization: HTTP 401 {"error": "unauthorized"}
PASS unknown capability: HTTP 404 {"error": "unknown_capability"}
PASS unrequested input rejected: HTTP 404 {"error": "unknown_capability"}
PASS mutation denied: HTTP 405 {"error": "method_not_allowed"}
PASS unexpected service response: HTTP 503 {"capability": "service.health.read", "device_id": "demo-node", "status": "unavailable"}
PASS service stopped: HTTP 503 {"capability": "service.health.read", "device_id": "demo-node", "status": "unavailable"}
PASS unauthorized while service stopped: HTTP 401 {"error": "unauthorized"}
PASS service recovered: HTTP 200 {"capability": "service.health.read", "device_id": "demo-node", "status": "healthy"}
PASS cleanup: child processes stopped; temporary service files removed
DEMO PASS (synthetic local scope; no production or MCP compatibility claim)
```

Scope: this is a read-only, loopback-only synthetic reference. No real device health, production configuration, remote encryption, real AI/MCP client, cross-machine identity, or security audit was tested. The service uses Python's existing standard-library HTTP server; no third-party package is bundled. Final independent reproduction and license/privacy review are required before tagging v0.1.
