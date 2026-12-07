# Reusable practice notes

[中文摘要](#中文摘要)

Status: **experience-derived guidance, not NatuStack compatibility or release test results.** The practices below are generalized from infrastructure work. Examples and descriptions deliberately omit private deployments, original logs, device identities, addresses, account details, credentials, and configuration values. A published executable recipe must independently reproduce its claims in a synthetic environment.

## Practices and evidence boundaries

| Area | Reusable lesson | What to verify before claiming success |
| --- | --- | --- |
| Network migration and remote access | Prefer incremental migration with an independently usable fallback. Centralize policy where it fits the network; keep management and service access scoped separately. Compare candidate access paths rather than assuming a transport will work in every topology. | Test real client paths, reconnection after a network change, intended access and denied access; document known limitations and rollback. |
| Traffic and privacy diagnostics | Measure the actual client and traffic path before changing policy. Treat HTTP egress, DNS, IPv6 and browser/media connectivity as separate observations. A single IP check or a successful ping is insufficient. | Run independent tests for each relevant protocol; verify intended policy and necessary ordinary traffic. Record unavailable or untested protocols explicitly. |
| Latency and measurement reliability | A test harness can introduce delays or false timeouts; cached connections and network interface choices can change observed paths. Isolate measurements from unrelated blocking work before tuning production. | Reproduce the symptom under controlled conditions, verify timestamps and measurement overlap, compare with an independent probe, and report distributions rather than a single sample. |
| Local storage and photos | Separate primary data, application metadata and independent backups. A synchronized copy of original files is not necessarily a recoverable application. | Validate import quality, backup integrity, metadata coverage and an isolated restoration. Report partial coverage rather than treating a backup job's success as a restore test. |
| AI/device control | Keep model choice distinct from device authority. Separate read-only capability inspection from mutations; scope identity and authorization to each operation. A transport connection does not establish end-to-end task execution. | Test authorized and unauthorized requests, capability restrictions, actual service outcomes and behavior when a node or model is unavailable. |
| Device enrollment and credentials | Short-lived enrollment grants must be consumed in a usable window, not assumed usable because a node is healthy. Treat issue, enrollment, heartbeat and revocation as separate state transitions. Do not reuse expired grants or confuse a local readiness check with successful enrollment. | Exercise positive registration, expiry, replay/denial, heartbeat, and revocation in an isolated demo; record which stages were actually observed. |
| Cross-node task receipts | Distinguish dispatched, accepted, executed and verified. Bind a receipt to the request identifier and request/output digests, and verify an expected result independently rather than trusting a success message. | Perform an end-to-end synthetic challenge with exact request/result correlation, negative cases and an independent readback. Scope the result to that tested capability. |
| Change control and recovery | A successful command, a green unit test, or a reported rollback is not alone proof of a recovered system. Check actual state, fail safely and make permitted retries idempotent. | Inject controlled failures, verify both the failure indication and recovered state, record the tested version/environment, and never claim unobserved success. |
| Resource and dependency selection | Reuse existing hardware and mature, licensed components before purchasing or rebuilding. Define roles by capability and avoid coupling essential functionality to one AI subscription. | Compare alternatives against actual requirements, resource limits, total cost, license obligations and the ability to operate/recover without an optional provider. |

## Publication and evidence levels

- **Guidance** — a transferable design lesson or test method; not a claim of support.
- **Reference-tested** — a published synthetic recipe was executed at an exact version, with prerequisites, observations, failed cases and recovery recorded.
- **Independently reproduced** — another clean environment achieved the stated acceptance criteria following only public instructions.

These notes are guidance. They do not establish that NatuStack has implemented the listed capabilities. Promote a practice to a recipe only after a public, safe reproduction. Keep confirmed successes, reported results, untested assumptions and known failures separate.

## 中文摘要

本页是经过抽象整理的可复用实践经验，不是内部环境的原始施工记录，也不是 NatuStack 已通过的实机验收清单。

- **网络迁移与远程接入**：分阶段、可回退；以真实客户端路径、换网重连和权限隔离验证结果。
- **隐私与流量诊断**：先核实际流量，再改规则；HTTP 出口、DNS、IPv6 和浏览器连接分别验证。
- **性能测量**：先排除测量工具自身误差及既有会话影响，再修改生产参数。
- **本地存储与备份**：原件同步不等于完整应用可恢复，须检查元数据并做隔离恢复演练。
- **AI 与设备协作**：AI 不等于授权主体；读写分权，连通、执行、结果分别取证。
- **设备登记与凭据**：登记、心跳、过期、拒绝、撤销分别验收，不能把就绪状态等同于注册成功。
- **跨机任务回执**：任务标识、请求摘要、结果摘要及独立回读对应起来，明确已验证的能力边界。
- **变更与回退**：不能只看命令或测试成功；需要故障注入、幂等与真实状态恢复证据。
- **资源复用**：优先利用现有软硬件及适配工具，按真实需求与证据扩展。

所有后续公开实现均使用合成样例独立复现，并区分「通用经验」「参考环境验证」「独立复现」。真实节点标识、地址、账号、凭据、原始日志、内部拓扑与私有源码不进入公开项目。
