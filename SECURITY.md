# Security

NatuStack v0.1 is a synthetic loopback-only reference and does not maintain a production-ready control plane.

The unreleased v0.2 local framework candidate accepts only explicitly registered trusted in-process Python modules. Its scoped grants and validation are not a sandbox, hard cancellation, remote authentication or concurrency guarantee. The owner administration methods must not be exposed to untrusted callers. No automatic plugin downloading, arbitrary command execution or mutation is provided. The optional [MCP stdio adapter](docs/mcp-stdio.md) uses a separately hash-pinned official SDK and an explicitly owner-launched in-memory grant. It opens no remote MCP listener, is not a remote identity provider, and must not be shared with untrusted clients. The system-status fixture is synthetic unless the owner opts in to a coarse Linux CPU-count band; avoid publishing local output without consent.

## Reporting

Do not create a public issue containing credentials, sensitive deployment details or a working exploit against a private system. Use GitHub's private vulnerability reporting via this repository's Security tab (enabled). If it is unavailable, open an issue requesting a private reporting channel without including sensitive details.

Include affected commit/version, sanitized reproduction, impact, and suggested mitigation when a confidential channel has been established.

## Public artifact hygiene

- Examples use synthetic identities, placeholder endpoints and fake data.
- Never embed tokens, passwords, keys, account details or real device/network inventories.
- Public samples should be tested in an isolated environment.
- Separate authorization for read-only and write operations; explicitly deny out-of-scope operations.
- Do not expose arbitrary remote command execution as a default device capability.
- Validate recovery, permission isolation and the actual outcome of operations before claiming support.
