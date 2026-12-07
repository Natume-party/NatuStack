# Optional local MCP adapter / 可选本地 MCP 接入

The v0.2 reference uses the official [MCP Python SDK v2.3.0](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.3.0)
(MIT; installed separately) for protocol framing, initialization, tool discovery
and tool calls. NatuStack maps its existing capability contract to MCP tool
schemas, then sends every call through the same Core and OwnerPolicy. It does
not implement JSON-RPC itself or hand authority to the MCP client.

## Reproduce

From the repository root, on Linux x86_64 and CPython 3.12:

```sh
python3.12 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements-mcp-linux-py312.txt
.venv-mcp/bin/python -m pip check
.venv-mcp/bin/python -m examples.run_mcp_demo
.venv-mcp/bin/python -m unittest discover -s tests_mcp -v
.venv-mcp/bin/python -O -m unittest discover -s tests_mcp -v
```

The separate lock pins and hashes all 28 resolved wheels for this platform.
Other platforms need their own reviewed lock. The Core and regular tests still
require only the standard library. No dependency is vendored. See the upstream
[security advisories](https://github.com/modelcontextprotocol/python-sdk/security/advisories/);
pinning is not a full dependency security audit. Re-review the lock and rerun
acceptance whenever the upstream supported release or a dependency changes.

The MCP demo prints discovered tools, two synthetic successes, a denied scope, and an invalid-input receipt, followed by `MCP DEMO PASS`. No model or real system information is required. The official SDK test launches the server as a subprocess, negotiates MCP, lists
tools and invokes them without an AI subscription or remote service. Example
local MCP client configuration (replace both absolute paths; exact config key
may differ by client):

```json
{
  "mcpServers": {
    "natustack": {
      "command": "/absolute/path/NatuStack/.venv-mcp/bin/python",
      "args": [
        "-m", "natustack.transports.mcp_stdio",
        "--allow", "service.health.read",
        "--allow", "example.temperature.convert"
      ],
      "cwd": "/absolute/path/NatuStack"
    }
  }
}
```

If the client does not support cwd, launch from the project root using a
trusted wrapper. Only install into a trusted local client. Inspect the
configuration before granting access; do not share a client or its environment
with an untrusted user. The process starts a synthetic loopback service
on an ephemeral port; no MCP listener or remote transport is opened.

| Capability | Input | Result |
| --- | --- | --- |
| service.health.read | {} | Synthetic health marker |
| system.status.read | {} | Fixture CPU band; --local-system explicitly opts in to coarse Linux CPU count |
| example.temperature.convert | celsius: integer -40..100 | Fifths of degrees Fahrenheit (20 → 340) |

A launch must list at least one exact --allow scope. The grant lives only in
memory for 300 seconds by default (1–600 configurable); after expiry the list
is empty and direct calls are denied. Re-launch by the owner for a new grant.
Client inputs cannot grant, revoke, register or replace modules. List results
are not proof of authority: every call is checked, even with stale discovery.
Success and tool-level failure both return a structured Core envelope with a
minimal receipt; malformed protocol requests can fail at the SDK layer without
a Core receipt. The token is never exposed in tool results. Receipts are not
signed or persisted.

## Boundaries

Local stdio is a trusted subprocess boundary, not remote authentication or a
sandbox. Only trusted in-process Python modules are allowed; no auto-download,
shell, arbitrary path/URL, network discovery, host mutation or remote MCP
transport. Health accesses only the reference loopback marker. The Core
deadline remains cooperative, so it cannot terminate arbitrary hung code.
No claim of independent audit, broad MCP-client interoperability, production
deployment, remote access or signed receipts.

## 中文摘要

复用官方 MCP Python SDK，NatuStack 只实现一层契约映射。Core 仍是唯一权限
与参数校验入口。独立依赖锁包含精确版本与哈希，不影响无第三方依赖的核心。
运行上方 `examples.run_mcp_demo` 即可观察真实发现、授权、拒绝及回执。默认只读且合成数据，所有者启动时必须显式指定能力，票据短时有效、不会出现在
工具回复中。实际官方 SDK 客户端测试覆盖发现、调用、越权、非法输入、到期、
禁用及注销失效。当前只支持本地 stdio，非远程认证、代码沙箱或生产控制面。
