# NatuStack

[English](../README.md) · [架构](architecture.md) · [路线图](roadmap.md) · [生态参考](references.md) · [实践经验](practice-notes.md) · [运行 Demo](../demo/README.md)

**构建属于自己的 AI 时代基础设施。**

NatuStack 是面向个人开发者、小型实验室及技术爱好者的开放式参考架构。它尝试将已有硬件、软件、数据、自动化及 AI 协作能力整合为一套由个人自主掌控、能够持续演进的数字基础设施。

## 先跑一次 Demo

在仓库根目录，使用 Linux 和 Python 3.11+：

```sh
python3 demo/run_demo.py
```

一条命令启动合成服务与只读健康适配器，真实执行授权查询、拒绝越权、故障检测、服务重启及清理；无需购买硬件、云服务或 AI 订阅。详见[中英文 Demo 说明](../demo/README.md)。

## v0.2：模块化参考框架

```sh
python3 -m examples.run_framework
python3 -m unittest discover -s tests -v
```

典型运行输出节选（单次运行的 `request_id` 会动态变化）：

```json
{"data": {"status": "healthy"}, "receipt": {"capability_id": "service.health.read", "contract_version": "1", "elapsed_ms": 4, "module_id": "reference.service_health", "outcome": "success", "request_id": "<hex>"}}
{"data": {"cpu_band": "5-16", "source": "fixture"}, "receipt": {"capability_id": "system.status.read", "contract_version": "1", "elapsed_ms": 0, "module_id": "reference.system_status", "outcome": "success", "request_id": "<hex>"}}
{"data": null, "receipt": {"capability_id": null, "contract_version": "1", "elapsed_ms": 0, "module_id": null, "outcome": "denied", "request_id": "<hex>"}}
{"data": null, "receipt": {"capability_id": "service.health.read", "contract_version": "1", "elapsed_ms": 1, "module_id": "reference.service_health", "outcome": "unavailable", "request_id": "<hex>"}}
FRAMEWORK PASS
```

已正式发布 [v0.2.0](https://github.com/Natume-party/NatuStack/releases/tag/v0.2.0)（锚定审查提交 `0a87b9b`），包含本地最小 Core、模块契约及 SDK、两类参考模块与独立开发者示例；默认合成数据，真实 Linux 粗粒度状态需要显式启用。验证显式注册、授权、能力发现、输入输出校验、回执、禁用移除和恢复。另含[可选本地 MCP stdio 接入](mcp-stdio.md)，复用官方 SDK，不改变 Core 的无第三方依赖属性；不提供远程 MCP、第三方代码沙箱或生产平台。完成可选依赖安装后，可执行一条命令演示实际 MCP 工具发现、授权调用和越权拒绝，详见[本地 MCP 快速开始](mcp-stdio.md)。参阅[模块开发指南](module-authoring.md)、[设计草案](v0.2-modular-framework.md)、[能力契约](../contracts/README.md)、[验收边界](v0.2-acceptance.md)。历史 [v0.1.0](https://github.com/Natume-party/NatuStack/releases/tag/v0.1.0) 保持不变。

## 为什么需要它？

AI 产品和模型不断变化，个人的数据、知识、配置与工作环境不应随之反复重建。个人可以利用已有电脑、低功耗主机、路由器、存储及可选云资源逐步成长，不需要一开始购买整套昂贵设备。

## 基本原则

- Owner 拥有最终授权和决策权。
- 本地优先，云端能力按需接入，AI 与平台可替换。
- 软件和硬件共同设计，按能力而不是机器型号划分角色。
- 优先复用成熟开源项目，提供可移植的接口及实践模板。
- 以证据验证部署、权限、故障及恢复，而不是只记录成功结果。
- 保持公开资产和私有环境隔离；所有示例使用虚拟名称与数据。

## 参考架构

```mermaid
flowchart TD
    Owner["所有者（Owner）"] --> AI["本地或云端 AI / 人工工具"]
    AI --> Policy["身份与最小权限授权"]
    Policy --> Capability["设备登记与能力适配器"]
    Capability --> Services["开发、存储、自动化与服务"]
    Services --> Nodes["网关、工作站、服务器、存储、可选云资源与 IoT"]
    Nodes --> Evidence["健康状态、回执、备份与恢复"]
    Evidence --> Owner
```

本图与英文首页表达相同的目标边界，不代表已部署完成的平台。

## 计划交付

架构规范、设备能力描述、适配器、部署实践、故障案例和可验证的演示环境；按实际成果逐步加入，不提前承诺完整平台。

当前公开发布版本为 **[v0.2.0](https://github.com/Natume-party/NatuStack/releases/tag/v0.2.0)**（模块化参考框架与可选本地 MCP stdio 桥接），已通过全新 GitHub 托管运行器的核心（23 项）、MCP（7 项）及历史回归验收，详见[验收边界](v0.2-acceptance.md)、[本地 MCP 说明](mcp-stdio.md)与[发布审查](v0.2-release-review.md)。历史 **[v0.1.0](https://github.com/Natume-party/NatuStack/releases/tag/v0.1.0)** 最小可复现参考版本（[测试证据](../demo/TEST-RESULTS.md)、[发布审查](../demo/RELEASE-REVIEW.md)）保持原样归档。欢迎社区独立复现，并参与下一阶段 [v0.3 路线图](roadmap.md) 讨论。

详见[架构](architecture.md)、[路线图](roadmap.md)、[生态参考](references.md)、[九类脱敏实践经验与五个真实案例](practice-notes.md)、[贡献规范](../CONTRIBUTING.md)及[安全报告规范](../SECURITY.md)。

NatuStack 承诺保持完整开源：项目规范、参考实现、适配器、实践模板与文档均公开。私有部署数据及凭据不属于开源项目。独立的硬件、集成和支持服务不得破坏这一承诺。项目采用 [Apache-2.0](../LICENSE) 许可证，第三方组件仍遵循各自许可，当前不发布商业产品。

## 社区

认可并支持 [LINUX DO（L 站）](https://linux.do/) 社区，尊重真诚、友善、团结、专业的社区文化及社区规则，欢迎开放的技术交流与反馈。
