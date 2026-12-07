# NatuStack v0.1: minimal runnable reference

[中文](#中文快速开始)

This is a **synthetic, loopback-only reference** for one read-only device capability. It is not a production control plane, a real machine health monitor, or an MCP server. It demonstrates the authority boundary before integrating an AI provider.

## Quick start

Requirements: Linux and Python 3.11+ (standard library only). Tested with Python 3.12.16 on Linux; other platforms/versions should be verified separately. No account, AI subscription, Docker, root access, cloud service or extra hardware is needed.

From the repository root:

```sh
python3 demo/run_demo.py
```

The runner creates an isolated temporary directory containing synthetic data, starts a standard-library HTTP service and a separate read-only adapter on dynamically allocated **127.0.0.1** ports, generates a one-run random authorization token, performs actual HTTP queries, injects failures, restarts the service and removes both processes and temporary files. It does not touch your existing network or services. Exit code 0 and the final line `DEMO PASS` indicate the assertions passed; any failure exits nonzero.

```mermaid
flowchart LR
    Owner["Owner grants one-run token"] --> Client["Python client / future AI adapter"]
    Client -->|"GET /v1/health"| Adapter["Default-deny capability adapter"]
    Manifest["Versioned synthetic manifest"] --> Adapter
    Adapter -->|"bounded local health probe"| Service["Separate HTTP service"]
    Service --> Adapter
    Adapter -->|"200 healthy / 503 unavailable"| Client
```

## Expected acceptance evidence

| Check | Expected |
| --- | --- |
| Only declared capability; a write manifest is rejected | PASS |
| Authorized health query | HTTP 200, healthy |
| Missing/wrong/duplicate authorization | HTTP 401 |
| Unexpected body or transfer encoding | HTTP 400 |
| Direct service directory query | HTTP 404 |
| Undeclared capability or extra request input | HTTP 404 |
| Mutation attempted with valid token | HTTP 405; no write capability |
| Incorrect upstream marker | HTTP 503, unavailable |
| Upstream intentionally stopped | HTTP 503, unavailable |
| Missing authorization while service stopped | HTTP 401 |
| Upstream restarted on the same loopback port | HTTP 200, healthy |
| Cleanup | No demo child processes or temporary data left |

A passing probe establishes only the expected synthetic marker, not device identity, real hardware health, arbitrary task execution or production security.

[Read the actual local test evidence](TEST-RESULTS.md).

## Interface and files

- [manifest.json](manifest.json): versioned synthetic device identity, role, one strictly declared capability.
- [service.py](service.py): wrapper around Python's existing static HTTP service; serves only the temporary synthetic marker path.
- [health_adapter.py](health_adapter.py): loopback-only adapter; accepts exactly `GET /v1/health` with a single owner-granted bearer token and no request body, does a bounded probe of the configured service, and returns minimal JSON. All other capabilities and mutation methods are denied.
- [client.py](client.py): model-independent reference client; `python3 demo/client.py --port PORT` reads the token from `NATUSTACK_DEMO_TOKEN` and queries a running adapter on loopback. The runner uses the same client function. No token is written to a repository or printed.
- [run_demo.py](run_demo.py): executable acceptance procedure including failure injection and recovery.

Example successful response (synthetic identifiers):

```json
{"device_id":"demo-node","capability":"service.health.read","status":"healthy"}
```

HTTP 503 returns the same schema with `status: unavailable`. Authorization failure returns a minimal error without probing the service. A service port is fixed at adapter startup, never chosen by a client. This local demo uses plain loopback HTTP; a bearer value is not a cross-machine authentication design. The service marker is not a proof of identity. Do not expose the adapter or static service to a LAN or the Internet. Remote enrollment, replay protection, multiple identities, TLS, real device metrics and MCP transport are separate future acceptance gates.

## Recovery / cleanup

The runner manages the child processes and temporary directory even when an assertion fails, with bounded terminate/kill fallback. It restarts only the synthetic service that it starts. Press Ctrl+C to interrupt and allow cleanup; a forced host/process kill cannot guarantee the cleanup handler runs. Do not reuse this script to stop real services. No deployment files or changes are installed outside the temporary directory; Python may create ignored bytecode caches.

## 中文快速开始

这是一份 **v0.1 可运行参考样机**，不是生产级设备管理平台。仅需 Linux 与 Python 3.11+，无需安装第三方包，不需要账号、API Key、付费服务或新增硬件。

在仓库根目录运行：

```sh
python3 demo/run_demo.py
```

脚本在本机临时环境启动两个独立进程：一个合成服务及一个仅开放只读健康能力的适配器。随机临时授权、能力清单、真实 HTTP 调用、缺失/错误授权拒绝、越权输入/写操作拒绝、异常结果、服务停止与恢复、清理均有断言。全部通过才输出 `DEMO PASS`。不会访问真实硬件状态、配置、网络策略或私有文件。

**当前不是 MCP 服务**：HTTP 客户端接口与授权边界已可运行，未来可将受限能力接入 MCP 或其他 AI 工具，但不得把模型调用当作授权。已在独立 GitHub 托管运行器按公开步骤复现成功；仍欢迎其他开发者自行复现并反馈。
