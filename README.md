# NatuStack

**Build your own infrastructure for the AI era.**

[简体中文](docs/README.zh-CN.md) · [Architecture](docs/architecture.md) · [Roadmap](docs/roadmap.md) · [References](docs/references.md) · [Practice notes](docs/practice-notes.md) · [Run the demo](demo/README.md)

NatuStack is an early-stage open reference architecture for personal digital infrastructure, designed to bring existing hardware, software, and AI agents together under the owner's control.

A personal computing environment should be more than one computer or an AI subscription. A router, a workstation, a small server, storage, optional cloud resources, and embedded devices can work together as one coherent environment. AI models and providers can change; the owner's infrastructure, data, and knowledge should remain portable.

## Try the first runnable demo

Run from the repository root on a Linux system with Python 3.11+:

```sh
python3 demo/run_demo.py
```

The demo launches an isolated synthetic local service and a narrow read-only health adapter, exercises actual authorized/denied HTTP requests, injects failures, restarts the service and cleans up. It needs no external AI provider, paid service, Docker or additional hardware. See [quick start and evidence boundaries](demo/README.md).

## v0.2 — modular reference

```sh
python3 -m examples.run_framework
python3 -m unittest discover -s tests -v
```

Representative output (truncated; per-run `request_id` values vary):

```json
{"data": {"status": "healthy"}, "receipt": {"capability_id": "service.health.read", "contract_version": "1", "elapsed_ms": 4, "module_id": "reference.service_health", "outcome": "success", "request_id": "<hex>"}}
{"data": {"cpu_band": "5-16", "source": "fixture"}, "receipt": {"capability_id": "system.status.read", "contract_version": "1", "elapsed_ms": 0, "module_id": "reference.system_status", "outcome": "success", "request_id": "<hex>"}}
{"data": null, "receipt": {"capability_id": null, "contract_version": "1", "elapsed_ms": 0, "module_id": null, "outcome": "denied", "request_id": "<hex>"}}
{"data": null, "receipt": {"capability_id": "service.health.read", "contract_version": "1", "elapsed_ms": 1, "module_id": "reference.service_health", "outcome": "unavailable", "request_id": "<hex>"}}
FRAMEWORK PASS
```

A local Python reference core, module contract and SDK with two reference modules and an independent developer example. Explicit registration, scoped grants/discovery, validation, receipts, disable/remove, and recovery are exercised. The [optional local MCP stdio bridge](docs/mcp-stdio.md) uses the official MCP Python SDK; the core remains dependency-free. No remote MCP transport, untrusted-code sandbox or production control plane. See the [developer guide](docs/module-authoring.md), [design RFC](docs/v0.2-modular-framework.md), [contract](contracts/README.md) and [acceptance scope](docs/v0.2-acceptance.md). Reproduce real local MCP discovery, authorized calls and denial with the [one-command MCP client demo](docs/mcp-stdio.md). Published as [v0.2.0](https://github.com/Natume-party/NatuStack/releases/tag/v0.2.0); the historical [v0.1.0 release](https://github.com/Natume-party/NatuStack/releases/tag/v0.1.0) stays unchanged.

## Design principles

- **Owner control:** the owner decides which resources and actions are authorized.
- **Local-first, cloud-optional:** keep sensitive data and essential operations local where practical; use cloud services intentionally.
- **Hardware + software:** integrate existing heterogeneous devices rather than require proprietary hardware or a custom OS.
- **AI-ready, model-agnostic:** expose explicitly scoped capabilities through pluggable interfaces; AI is not the authority.
- **Reproducibility:** version configuration, document prerequisites, verify outcomes and recovery.
- **Reuse before building:** leverage mature tools where their licenses and capabilities fit.
- **Accessible:** start with the hardware you have; scale only when evidence justifies it.

## Reference architecture

```mermaid
flowchart TD
    Owner[Owner] --> AI[Local or cloud AI / human tools]
    AI --> Policy[Identity and scoped authorization]
    Policy --> Capability[Device registry and capability adapters]
    Capability --> Services[Development, storage, automation, services]
    Services --> Nodes[Gateway, workstation, server, storage, optional cloud and IoT]
    Nodes --> Evidence[Health, receipts, backups and recovery]
    Evidence --> Owner
```

The diagram describes intended boundaries, not a deployed platform.

## Repository

| Path | Purpose |
| --- | --- |
| [docs/module-authoring.md](docs/module-authoring.md) | v0.2 module guide |
| [docs/mcp-stdio.md](docs/mcp-stdio.md) | Optional official SDK and executable local client demo |
| [docs/v0.2-release-review.md](docs/v0.2-release-review.md) | Bounded source, dependency and release review |
| [contracts/README.md](contracts/README.md) | Versioned local capability contract |
| [docs/architecture.md](docs/architecture.md) | Architecture and trust boundaries |
| [docs/roadmap.md](docs/roadmap.md) | Incremental delivery, acceptance criteria and non-goals |
| [docs/references.md](docs/references.md) | Existing projects and reusable ideas |
| [docs/practice-notes.md](docs/practice-notes.md) | Sanitized infrastructure lessons and evidence boundaries |
| [demo/README.md](demo/README.md) | Runnable read-only capability demo and acceptance procedure |
| [docs/README.zh-CN.md](docs/README.zh-CN.md) | Chinese introduction |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guidance |
| [SECURITY.md](SECURITY.md) | Security and disclosure boundaries |

## Status

**v0.2.0 — Published local modular reference and optional local MCP stdio bridge.** The [v0.2.0 release](https://github.com/Natume-party/NatuStack/releases/tag/v0.2.0) (tagged at reviewed commit `0a87b9b`) delivers the dependency-free Python core, versioned module contract, two reference modules, an independent developer example, and an optional hash-pinned official MCP SDK local stdio demo. Clean GitHub-hosted runners verified core (23 tests), optional MCP (7 tests), and legacy v0.1 regression checks; see [v0.2 acceptance scope](docs/v0.2-acceptance.md) and [v0.2 release review](docs/v0.2-release-review.md). The historical [v0.1.0 minimal reference](https://github.com/Natume-party/NatuStack/releases/tag/v0.1.0) ([test evidence](demo/TEST-RESULTS.md), [release review](demo/RELEASE-REVIEW.md)) remains preserved unchanged.

This is an early-stage local reference, not a production control plane, remote MCP server, or untrusted-code sandbox. Community reproduction and feedback on the [v0.3 roadmap](docs/roadmap.md) are welcome. No particular provider, OS or hardware is required by the architecture.

## Open ecosystem

NatuStack is committed to remaining fully open source: all project specifications, reference implementations, adapters, recipes and documentation will remain openly available. Private deployment data and credentials are not part of the project. Any separate commercial hardware, integration or support services must preserve this commitment. Third-party dependencies keep their own licenses. No hardware kit or commercial service is currently announced.

Contributions and practical, sanitized lab experiences are welcome.

## Community

We recognize and support the [LINUX DO](https://linux.do/) community and its values of sincerity, friendliness, collaboration and professionalism. We welcome open technical discussion and community feedback, and respect its community rules.

## License

Original repository materials are licensed under [Apache-2.0](LICENSE), unless otherwise specified. Third-party materials retain their respective licenses.
