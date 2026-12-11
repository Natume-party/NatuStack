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

## Sanitized field cases

These cases summarize observations from separate, private lab experiments. They intentionally use no real endpoints, device names, rule values, credentials, logs, or private implementation links. They are historical field evidence, not a deployed NatuStack release or a public reproduction.

### Case 1 — Correct HTTP egress, unexpected WebRTC path

- **Symptom:** HTTP egress checks passed, yet an interactive browser exposed an unexpected public address in a server-reflexive ICE candidate. Controlled single-STUN and mixed-STUN tests showed different paths; HTTP alone had missed the problem.
- **Cause:** A broad UDP bypass rule was shared by browser traffic and necessary remote-management connectivity. Removing that rule globally would have risked breaking management; a destination-based exception is not proof of process isolation.
- **Bounded response and result:** The lab verified a browser-local restriction on non-proxied WebRTC UDP rather than removing the shared network exception. The tested Chrome sessions no longer reported the unexpected public ICE address, while ordinary HTTP paths were checked separately. No ICE candidate does **not** establish that UDP was forwarded through the intended egress. Other browsers, IPv6 and all media workloads were not accepted as passing; real-time calls may degrade.
- **Public reproduction target:** Use isolated test networks, synthetic endpoints and two controlled STUN paths. Record HTTP egress, ICE candidates, management connectivity and media functionality before/after the change. Verify failure and restoration separately; do not copy a private production exception.

### Case 2 — Healthy endpoint, expired enrollment grant, and independently checked receipts

- **Symptom:** In a real, time-bounded device experiment, one device completed enrollment, heartbeat, a restricted Echo operation and revocation; its old token was rejected afterwards. Two other ready devices reached a healthy TLS endpoint but their enrollment grants had expired before task pickup. They stopped before registration instead of reusing or bypassing credentials.
- **Lesson:** Endpoint health, local readiness, authorization, enrollment and successful task execution are different states. Issue a device-specific short-lived grant only when the recipient is ready, reject expired grants, and require a separate authorization for any retry.
- **Receipt boundary:** A separate synthetic cross-device challenge was read back independently: task identifier, request digest, output digest and expected challenge result matched. This verified the tested round trip, not arbitrary command execution or privileged device control.
- **Candidate hardening:** Local synthetic/runtime tests of an enrollment-management candidate exercised single-winner ticket consumption, monotonic revocation epochs, rejection of older tickets and atomic state/audit updates. This candidate was not deployed or independently accepted on all real devices.
- **Public reproduction target:** Use mock identities and a harmless Echo payload. Test fresh and expired grants, concurrent replay, revoked credentials, wrong scope, mismatched digests, and independent readback. Record which steps ran and which were stopped or remain untested.

### Case 3 — Gateway-hosted containers vs. transparent proxy policy routing

- **Symptom:** Installing a container runtime on a Linux gateway that also runs bridge-level transparent proxy rules broke LAN client policy routing, even though gateway-local checks still appeared healthy.
- **Cause:** The container runtime package pulled in `br_netfilter` sysctl defaults (`bridge-nf-call-iptables=1`) and default container firewall chain management, causing bridged LAN traffic to traverse unintended filter/NAT paths instead of the existing transparent-proxy routing table.
- **Lesson:** Treat a gateway hosting containers as a shared blast radius. Disable container firewall takeover when an explicit host firewall owns the policy, persist `bridge-nf-call-iptables=0` and `bridge-nf-call-ip6tables=0` across reboots, run gateway-side services bound strictly to internal or tunnel interfaces (zero WAN listen), and verify both policy routing and reboot survival as separate gates.
- **Public reproduction target:** In an isolated virtual router + LAN client testbed, baseline policy-routing and firewall counters before installing a container runtime, apply explicit isolation settings, reboot the guest router, and verify zero WAN port exposure plus unchanged client routing afterwards.

### Case 4 — Direct-play media sharing, mount-level write boundaries, and empty-directory watchers

- **Symptom:** Hosting a lightweight media server on a low-power gateway without hardware video-transcoding devices risks CPU saturation if clients trigger server-side transcoding. Separately, initializing a media library on an initially empty mount caused the service's file watcher to skip attaching `inotify`, leaving newly copied files invisible to clients until a manual rescan.
- **Lesson:** Match workload placement to hardware capability: disable server-side audio/video transcoding when client devices support direct hardware decoding, and enforce write boundaries at the mount layer (read-only mount for shared family archives, read-write only for a disposable media directory with admin-scoped cleanup) rather than relying solely on UI permissions. Never rely exclusively on container `inotify` over network file shares; pair realtime monitoring with a lightweight periodic incremental scan and test non-ASCII folder/file naming explicitly.
- **Public reproduction target:** Use a synthetic container with one read-write mount and one read-only mount containing sample non-ASCII media filenames. Verify zero transcode invocation, confirmed deletion failure on the read-only mount, and automatic discovery of files added after initial startup.

### Case 5 — Per-client tunnel MTU tuning, client kill-switch collisions, and direct-access transport checks

- **Symptom:** Three distinct remote-access failure modes surfaced across mixed client networks: (1) a single tunnel MTU caused silent large-packet drops on cellular paths while looking fine on small pings; (2) enabling a desktop VPN client's full-tunnel kill-switch while a local split-proxy or stale route remained active allowed overseas destinations through the tunnel while silently blocking domestic traffic; (3) reviewing an open-source remote-desktop tool's source code revealed its "direct IP" path disabled application-layer encryption even though relayed sessions were encrypted.
- **Lesson:** Tune tunnel MTU per link class (smaller MTU for cellular/mobile clients, standard tunnel MTU for broadband endpoints) and test with don't-fragment (`DF`) probes rather than small ICMP pings. When debugging asymmetric client failures, inspect gateway flow logs first to distinguish "dropped at gateway" from "never left the client." Finally, never assume a direct-connection mode inherits the encryption guarantees of a tool's relayed mode—read the source or wrap direct access inside an authenticated encrypted tunnel.
- **Public reproduction target:** Reproduce in a synthetic lab with configurable link MTU (`DF` probe comparison), a simulated client-side split-route conflict, and an explicit transport-encryption verification checklist before approving any remote-access tool.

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

### 五个脱敏真实案例

**案例一：HTTP 出口正常，不代表 WebRTC 路径正确。** 实际浏览器的单一及混合 STUN 测试发现不同 ICE 路径；一条宽泛 UDP 例外同时承载了必要远程管理和浏览器流量。全局删除会影响管理面，因此在限定浏览器范围内验证非代理 WebRTC UDP 限制，受测 Chrome 未再观察到异常公网 ICE 地址，并分别核对 HTTP 路径。其他浏览器、IPv6 与全部音视频业务未验收，无 ICE 候选也不能证明 UDP 已经转发至预期出口。公开复现将采用隔离网络与合成端点，分别测试 HTTP、ICE、管理连通、音视频及恢复。

**案例二：健康检查通过，不代表已获得设备操作授权。** 一台设备完成限时登记、心跳、受限 Echo 和撤销，旧 Token 随后被拒绝；另外两台虽然 TLS 和健康检查通过，却因任务领取时登记凭据过期而停止，未执行正式登记。另一次跨设备合成挑战经独立回读，任务标识、请求/结果摘要及预期结果一致，只证明该测试能力的往返闭环。一次性票据并发单赢家、撤销 epoch 递增、旧票据拒绝和状态/审计原子更新已有本地合成及运行时测试候选，**未部署、未完成全设备独立验收**。公开复现将覆盖过期、重放、撤销、越权、摘要不一致及回读。

**案例三：网关宿主机装容器，可能静默破坏原有透明代理策略路由。** 在承载局域网透明代理的 Linux 网关上安装容器运行时，可能自动启用 `br_netfilter`（`bridge-nf-call-iptables=1`）或注入默认容器防火墙链，导致网桥流量绕偏、终端策略路由失效，而网关本机自检却仍显示正常。经验：关闭容器防火墙接管、持久化关闭网桥 netfilter、容器服务仅绑定内网或隧道接口（公网零监听），并将重启后自愈与零回退作为独立验收门禁。

**案例四：无硬解网关的原画直出、挂载级防误删与空目录监听失效。** 低功耗网关若无硬件转码设备，应在服务端显式关闭音视频转码，由终端直接硬解原画；对家庭共享目录应在容器挂载层强制 `:ro` 只读，仅对可清理影音目录开放 `:rw`，避免仅靠应用层权限防误删。另外，媒体库首次扫描若遇到空目录，文件监听服务可能跳过挂载 `inotify`，导致后续经网络共享写入的文件不会自动出现；应配合轻量定时增量扫描，并对中文目录及非标准命名做显式验证。

**案例五：多端隧道按链路分治 MTU、客户端 kill-switch 冲突与直连加密核查。** 跨网远程接入中常见三类隐蔽坑：① 全端一刀切 MTU 在蜂窝链路下会出现“小包延迟极低、大包静默黑洞”，需按移动蜂窝与宽带链路分别设定 MTU 并用禁止分片（DF）探测验证；② 桌面端开启全隧道 kill-switch 时若本机残留分流代理或旧路由，会出现“海外通、本地直连全被拦”，先查网关流量日志即可一秒定界是否为客户端侧拦截；③ 评估开源远控工具时不能默认“直连 IP 模式与中继模式同等加密”，须核查源码或外层套用已鉴权加密隧道。

以上是历史实机经验及明确标注的候选测试，不是 NatuStack 当前版本的实机测试结果；公开可执行复现尚待交付。

所有后续公开实现均使用合成样例独立复现，并区分「通用经验」「参考环境验证」「独立复现」。真实节点标识、地址、账号、凭据、原始日志、内部拓扑与私有源码不进入公开项目。
