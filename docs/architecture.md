# Reference architecture

Status: v0.1 minimal reference, with later architectural layers proposed. Interfaces are not stable.

## Layers and responsibilities

| Layer | Responsibility | Examples of optional building blocks |
| --- | --- | --- |
| Owner and human interface | Approve scope, choose AI, review outcomes | UI, CLI, voice terminal |
| AI collaboration | Interpret intent, propose a plan, request scoped actions | Local or hosted models, MCP clients |
| Authority and control | Authenticate, authorize, register capabilities, record task outcomes | Policy engine, registry, adapters |
| Services and data | Personal development, storage, automation, knowledge and apps | Containers, dev environments, databases, backups |
| Device and network | Execute allowed operations and provide resources | Router, Linux/Windows nodes, NAS, optional VPS, embedded nodes |

Device roles are logical capabilities, not fixed machines; one device may implement several roles. Separate trust and failure domains even when resources share hardware.

## Trust boundaries

1. AI can propose actions; deterministic local policy and the owner authorize them.
2. Each node has an identity and declared capabilities. Default deny. Read-only inspection is separate from mutation.
3. A public-facing adapter must never expose arbitrary shell access or credentials by default. Use narrowly scoped operations, validated inputs and bounded execution.
4. Cross-node access is separately authorized. Disable unauthorized access to professional or third-party environments.
5. Keep secrets outside versioned manifests. Minimize exported status data and logs.
6. Cloud/model outage must not disable essential local networking, storage or manual administration.
7. Observe desired versus actual state; do not represent a dispatched task as success until its receipt is verified.

## Proposed capability contract

A future manifest will identify a device and its role, supported operations, required authorization, inputs, intended outputs, and health/verification method. Treat all identifiers and endpoints as deployment-specific, not embedded public defaults.

The first adapter should offer only a minimal read-only synthetic service health operation. A later bounded mutation requires explicit review, independent verification and rollback. MCP is a candidate interface, not the authority layer or a required transport.

## Deployment and recovery

A recipe should record prerequisites, supported versions, configuration variables, steps, expected results, validation, rollback and known failures. Use placeholder data and an isolated environment for public examples. Pin versions when an executable recipe is published.

Do not replace working infrastructure simply to fit this architecture. Reuse established tools and evaluate interoperability and licensing before adoption.

## Non-goals

No custom OS, mandatory Kubernetes cluster, compulsory cloud account, unrestricted agent shell, universal hardware compatibility or production availability promise at this stage.
