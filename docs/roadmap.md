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

## v0.2 — modular framework (development candidate)

- Versioned module/capability contract, lightweight local core and SDK.
- Two reference modules and an independent developer example using the same public API.
- Scoped grant lifecycle, deterministic validation, discovery, bounded results and minimal receipts.
- Clean-runner evidence and legacy v0.1 regression; exact-commit review before release.
- Optional [local MCP stdio bridge](mcp-stdio.md) using the official SDK has distinct acceptance; broader device roles and remote transport remain separate gates.

See [development task #4](https://github.com/Natume-party/NatuStack/issues/4), [design RFC](v0.2-modular-framework.md), [developer guide](module-authoring.md) and [acceptance scope](v0.2-acceptance.md). Do not claim a v0.2 release or production capabilities before the corresponding gates are met.

## Later — exploration

Optional voice/embedded device interfaces, broader hardware roles, portable knowledge/configuration, integration kits and support. Only advance after v0.1 is independently usable.

## Working rules

- Record success and failure with sources, conditions, and test evidence.
- Do not make production network changes while building examples.
- Avoid new paid services or hardware purchases until an identified capability gap justifies them.
- Preserve owner control and avoid provider lock-in.
