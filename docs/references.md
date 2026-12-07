# Ecosystem references

This is an initial research map, not a list of dependencies or a completed evaluation. Verify current versions, licenses, and compatibility before integrating or redistributing any component.

| Project | Idea worth evaluating |
| --- | --- |
| [Start9 / Start Technologies](https://github.com/Start9Labs/start-technologies) | Personal server, service packaging, network integration |
| [OpenClaw](https://github.com/openclaw/openclaw) | Gateway/agent and scoped device interaction |
| [Home Assistant](https://www.home-assistant.io/) and [ESPHome](https://esphome.io/) | Local interfaces, sensors, embedded devices and automation |
| [khuedoan/homelab](https://github.com/khuedoan/homelab) | Infrastructure as code and reproducible operations |
| [NixOS](https://nixos.org/) | Declarative configuration and environment reproducibility |
| [Coolify](https://coolify.io/) | Self-hosted application delivery |
| [DevPod](https://devpod.sh/) | Portable development environments |
| [CasaOS](https://github.com/IceWhaleTech/CasaOS) | Accessible personal service management |
| [OpenWrt](https://openwrt.org/) | Router/gateway roles, network segmentation and observable traffic policy |
| [WireGuard](https://www.wireguard.com/) | Lightweight encrypted tunnels and scoped remote access |
| [Tailscale](https://tailscale.com/) | Alternative mesh access; evaluate direct versus relay paths, control-plane dependency and licensing |
| [Immich](https://immich.app/) | Local photo management; distinguish original-file backup from full application restoration |
| [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) | Standardized AI tool/capability interfaces; authentication, authorization and execution evidence remain separate |

NatuStack should compose selected capabilities rather than fork or rebuild these ecosystems wholesale. The first demonstration should use the smallest suitable subset; no project on this list is required.

For each candidate, record license, purpose, alternatives, integration cost, compatibility, tested evidence, failure boundaries and a decision before adopting it. A public source repository alone is not a grant of commercial reuse rights.

## 中文说明：基础设施生态拼图

- **网络与接入**：OpenWrt（网关及策略）、WireGuard（加密隧道）、Tailscale（候选组网路线，须实测直连/中继、依赖及适用边界）。
- **数据与存储**：Immich（本地照片管理，需区分原件备份与应用完整恢复）。
- **AI 与设备协作**：MCP（能力接口协议，不代替身份、权限、执行验证及审计）。

这些均为生态参考及评估对象，不是 NatuStack 已集成、保证兼容或强制依赖的组件。具体版本、第三方许可证、成本与能力边界须在选型时审查。
