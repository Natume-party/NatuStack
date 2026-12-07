# v0.2 modular framework — developer quick start / 模块开发指南

**Local reference implementation (v0.2).** Use Linux and Python 3.11+ from the repository root. No dependency install, hardware purchase, external AI, account or cloud is required.

```sh
python3 -m examples.run_framework
python3 -m unittest discover -s tests -v
python3 demo/run_demo.py
```

The composition starts one isolated loopback synthetic service in a temporary directory, explicitly registers a health module, a synthetic system-status module, and an independent developer example. It shows scoped successes, denial, invalid input, failure/recovery, disable/enable and revocation. The default output is synthetic, with bounded results and core-generated receipt IDs. `FRAMEWORK PASS` means the expected outcomes were observed; the legacy demo remains separate.

The local status module defaults to fixture mode and does not inspect the host. On Linux the owner can opt in:

```sh
python3 -m examples.run_framework --local-system
```

This reads only a coarse band of the logical CPU count via Python (`1-4`, `5-16`, `17-plus`) and marks the source as local. This is not CPU utilization, hardware inventory, device identity, remote health monitoring or physical core count. It does not read hostnames, addresses, serials, file paths, credentials or process inventories. Do not publish local output unless you choose to disclose it. The fixture path works without inspecting host resources.

## Author an independent module

A minimal module is ordinary **trusted** local Python using the public contract/SDK. Save a new Python file in the trusted application; choose unique IDs, define the bounded shape, and explicitly register the returned module. For an example that accepts bounded input, see [external_module.py](../examples/external_module.py).

```python
from natustack.contracts import CONTRACT_VERSION, Capability, Field, Manifest
from natustack.sdk import Module
from natustack.core import Core, OwnerPolicy

CAP = "example.sample.read"

def read(_params, context):
    context.remaining()
    return {"status": "ok"}

capability = Capability(CAP, outputs=(Field("status", "enum", ("ok",)),))
manifest = Manifest("example.sample", "0.1.0", CONTRACT_VERSION, (capability,))
module = Module(manifest, {CAP: read})

policy = OwnerPolicy()
core = Core(policy)
core.register(module)   # explicit owner choice; no core source edits
token = policy.grant((CAP,))   # owner-controlled in-process administration
result = core.invoke(token, CAP, {})
print(result.receipt.outcome, result.data)
policy.revoke(token)
```

Expected: `success {'status': 'ok'}`. Do not publish grant tokens. Administration APIs must not be exposed to an untrusted caller. All modules run in the same trusted Python process; a malicious module is not constrained by Python validation. No automatic installation, remote discovery or arbitrary executable loading is provided. See the [contract](../contracts/README.md).

## Reference modules / 参考模块

| Module | Capability | Notes |
| --- | --- | --- |
| `modules.service_health` | `service.health.read` | Actual synthetic loopback marker service, owner-bound port, no caller-supplied URL |
| `modules.system_status` | `system.status.read` | Synthetic by default, opt-in coarse local Linux CPU count band |
| `examples.external_module` | `example.temperature.convert` | External-style deterministic sample, bounded integer input; output is fifths of Fahrenheit degrees so no floating-point ambiguity |

Adding a module requires only its own implementation plus explicit registration in owner-controlled composition. The core imports none of these modules. Check duplicate IDs, version mismatch, authorization, invalid inputs, output allowlist, failure/timeout, disabled/removal and recovery before making a compatibility claim.

## 中文快速开始

在仓库根目录执行上面的三条命令。前两条验证 v0.2 参考框架和模块契约，第三条复测已发布 v0.1 的原演示。默认只用合成数据；真正的 Linux 本地状态必须显式加 `--local-system`，也只返回逻辑 CPU 数量区间，不是完整设备清单。输出包含模块/能力、结果状态和最小回执，授权票据不打印。

第三方开发者按上面的 SDK 模板声明模块及能力、写处理函数，并经所有者显式注册即可；不修改 Core。未知/禁用模块、版本冲突、越权、非法输入及不合规输出会被拒绝。请注意接口只是可信进程内参考实现，不是隔离沙箱、硬超时取消或生产级控制面。可选的[本地 MCP stdio 接入](mcp-stdio.md)共享相同的 Core 与 SDK，不提供远程访问。原有网络及真实服务无需改动。
