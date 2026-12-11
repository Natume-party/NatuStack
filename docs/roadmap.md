# Roadmap

Milestones are gated by working evidence rather than dates. Not all proposed features will become code.

## Foundation — completed

- Establish the public project identity, license and scope.
- Publish architectural principles, contribution/security guidance, and references.
- Keep private deployments, credentials, customer data and real network details outside the public repository.

## v0.1 — minimal reproducible reference

- [x] Define a small versioned device/capability manifest contract.
- [x] Provide one isolated, synthetic, Linux-compatible reference deployment recipe using an existing service/container.
- [x] Provide one read-only health adapter with a documented authorization contract and interchangeable client interface.
- [x] Demonstrate authorized health query and an unauthorized request being rejected; external AI is optional.
- [x] Document redeployment/rollback and verify recovery after intentionally stopping the synthetic service.
- [x] Reproduce from a fresh environment following only published steps, record exact version/commit and results.
- [x] Review public artifacts for sensitive data and third-party license obligations as the v0.1 release gate.

v0.1 reference: [demo/README.md](../demo/README.md). All seven engineering acceptance items are satisfied within the synthetic reference scope, including a clean externally hosted automated run and the bounded license/privacy review. See [test evidence](../demo/TEST-RESULTS.md) and [release review](../demo/RELEASE-REVIEW.md). Independent community human reproduction remains welcome.

Acceptance: another person can reproduce the demo without access to the original private lab; tests and known limits are documented. The demo does not imply production security or arbitrary node-management capabilities.

## v0.2 — modular framework (published)

- [x] Versioned module/capability contract, lightweight local core and SDK.
- [x] Two reference modules and an independent developer example using the same public API.
- [x] Scoped grant lifecycle, deterministic validation, discovery, bounded results and minimal receipts.
- [x] Clean-runner evidence, legacy v0.1 regression and bounded [release review](v0.2-release-review.md).
- [x] Optional [local MCP stdio bridge](mcp-stdio.md) using the official SDK with separate acceptance and one-command client demo.

Published as [v0.2.0](https://github.com/Natume-party/NatuStack/releases/tag/v0.2.0) on reviewed commit `0a87b9b` (closing [development task #4](https://github.com/Natume-party/NatuStack/issues/4)); the historical [v0.1.0](https://github.com/Natume-party/NatuStack/releases/tag/v0.1.0) tag remains unchanged. See [design RFC](v0.2-modular-framework.md), [developer guide](module-authoring.md) and [acceptance scope](v0.2-acceptance.md). Broader device roles, remote MCP transport and production controls remain outside v0.2.

## v0.3 — Homelab read-only reference modules (candidate scope)

Goal: extend the v0.2 contract with practical, read-only Homelab inspection modules while preserving synthetic defaults, explicit opt-in local checks, zero third-party core dependencies, and strict data-minimization boundaries.

- [ ] Add a `storage.health.read` reference module (fixture default; optional coarse local mount/capacity band and backup-freshness check without exposing raw host paths or file listings).
- [ ] Add a `container.health.read` reference module (fixture default; optional coarse container runtime health summary via explicit read-only probe, with no container mutation or arbitrary command execution).
- [ ] Evaluate cross-platform execution for the dependency-free core and conformance tests (Linux, macOS and Windows) while keeping the optional MCP dependency lock explicit by platform.
- [ ] Publish at least one synthetic, reproducible recipe promoting an item from [practice notes](practice-notes.md) from *Guidance* to *Reference-tested*.
- [ ] Complete clean-runner CI acceptance, legacy v0.1/v0.2 regression and bounded privacy/license review before tagging any v0.3 release.

Non-goals for v0.3: no remote MCP listener, no automated mutation of production routers/firewalls/storage, no untrusted third-party plugin sandbox, and no mandatory cloud or hardware dependency.

See [v0.3 planning task #9](https://github.com/Natume-party/NatuStack/issues/9) for discussion and acceptance tracking.

## Later — exploration

Optional voice/embedded device interfaces, broader hardware roles, portable knowledge/configuration, integration kits and support. Only advance after v0.1 is independently usable.

## Working rules

- Record success and failure with sources, conditions, and test evidence.
- Do not make production network changes while building examples.
- Avoid new paid services or hardware purchases until an identified capability gap justifies them.
- Preserve owner control and avoid provider lock-in.
