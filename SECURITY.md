# Security

NatuStack is in the design/foundation stage and does not currently maintain a production-ready release.

## Reporting

Do not create a public issue containing credentials, sensitive deployment details or a working exploit against a private system. Use GitHub's private vulnerability reporting if enabled. If it is unavailable, open an issue requesting a private reporting channel without including sensitive details.

Include affected commit/version, sanitized reproduction, impact, and suggested mitigation when a confidential channel has been established.

## Public artifact hygiene

- Examples use synthetic identities, placeholder endpoints and fake data.
- Never embed tokens, passwords, keys, account details or real device/network inventories.
- Public samples should be tested in an isolated environment.
- Separate authorization for read-only and write operations; explicitly deny out-of-scope operations.
- Do not expose arbitrary remote command execution as a default device capability.
- Validate recovery, permission isolation and the actual outcome of operations before claiming support.
