# Roadmap

Milestones are gated by working evidence rather than dates. Not all proposed features will become code.

## Foundation — current stage

- Establish the public project identity, license and scope.
- Publish architectural principles, contribution/security guidance, and references.
- Keep private deployments, credentials, customer data and real network details outside the public repository.

## v0.1 — minimal reproducible reference

- [ ] Define a small versioned device/capability manifest contract.
- [ ] Provide one isolated, synthetic, Linux-compatible reference deployment recipe using an existing service/container.
- [ ] Provide one read-only health adapter with a documented authorization contract and interchangeable client interface.
- [ ] Demonstrate authorized health query and an unauthorized request being rejected; external AI is optional.
- [ ] Document redeployment/rollback and verify recovery after intentionally stopping the synthetic service.
- [ ] Reproduce from a fresh environment following only published steps, record exact version/commit and results.
- [ ] Review public artifacts for sensitive data and third-party license obligations before tagging v0.1.

Acceptance: another person can reproduce the demo without access to the original private lab; tests and known limits are documented. The demo does not imply production security or arbitrary node-management capabilities.

## v0.2 — interoperability (proposed)

Evaluate a second device/OS adapter, scoped task receipts, and reusable development/service templates. Keep the core minimal; prefer existing software.

## Later — exploration

Optional voice/embedded device interfaces, broader hardware roles, portable knowledge/configuration, integration kits and support. Only advance after v0.1 is independently usable.

## Working rules

- Record success and failure with sources, conditions, and test evidence.
- Do not make production network changes while building examples.
- Avoid new paid services or hardware purchases until an identified capability gap justifies them.
- Preserve owner control and avoid provider lock-in.
