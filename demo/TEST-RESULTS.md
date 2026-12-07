# v0.1 — test evidence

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

Scope: this is a read-only, loopback-only synthetic reference. No real device health, production configuration, remote encryption, real AI/MCP client, cross-machine identity, or security audit was tested. The service uses Python's existing standard-library HTTP server; no third-party package is bundled. This original preview result is preserved as a historical baseline. See the later clean-runner result below.

## Release hardening and clean externally hosted reproduction — 2026-12-07

- Tested exact commit: [fc6183d1](https://github.com/Natume-party/NatuStack/commit/fc6183d18402e25eb011fccb159dcf2fbed01c5e)
- [GitHub Actions run 47800381288](https://github.com/Natume-party/NatuStack/actions/runs/47800381288), job `demo`: **success**. Git fetch and exact checkout verification passed.
- Fresh standard hosted Ubuntu 24.04.5 LTS, Python 3.12.3. The workflow retrieved public source and ran `python3 demo/run_demo.py` and `python3 -O demo/run_demo.py` with no project secrets or additional packages.
- Both runs passed all 17 checks, including the additional duplicate authorization, request-body, transfer-encoding, service-path and explicit cleanup assertions.
- Bounded [privacy, authorization and license review](RELEASE-REVIEW.md) completed; no human third-party review or real device/MCP integration is claimed.

The final v0.1 tag must point to an exact commit with a successful execution of the same acceptance workflow. Hosted automation establishes reproducibility in a distinct environment; it does not establish independent human endorsement or production readiness.
