# Module contract v1 (v0.2 reference)

The executable implementation is [natustack/contracts.py](../natustack/contracts.py), [SDK](../natustack/sdk.py), [Core](../natustack/core.py). This contract is a local Python API, not a JSON Schema interpreter, an HTTP wire protocol, an MCP server or a stable production API. The design RFC's JSON is illustrative. Future changes require compatibility review; the reference does not promise long-term API stability.

## Module metadata

- `Manifest(module_id, module_version, contract_version, capabilities)`; lower-case dot-separated IDs with segments beginning with letters, at most 96 characters.
- Module implementation version is three decimal components; the contract version is independently checked against `"1"`.
- One to 32 distinct named read capabilities per module; module IDs and capability IDs must be globally unique in a registry.
- Each capability defines exact input/output field tuples, at most 16 fields each. Field names are lower-case letters/digits/underscore, start with a letter, at most 32 characters. All listed keys are required, all other keys rejected.
- Field types: fixed enum (1–16 distinct short lower-case ASCII labels), exact boolean, exact integer with inclusive bounds within ±1,000,000. Booleans are not accepted as integers. No arbitrary text, arrays, nested objects, unrestricted paths/URLs or shell commands.
- `Module(manifest, handlers)` contains exactly one callable per declared capability. The handler receives a copy of the input dict and a cooperative deadline context. It returns a dict matching the declared output shape. It may raise `ModuleUnavailable` or `TimeoutError`; unhandled ordinary exceptions are reported as failed without details.

## Owner administration and client path

Owner code explicitly constructs a `Core(OwnerPolicy())`, selects trusted module implementations and registers them; no automatic plugin scan, installation or import. The owner obtains a scoped, randomly generated in-memory grant (maximum 10 minutes, 32 scopes, 128 active grants) and supplies it to the local client. This grant mechanism is a reference only, not remote authentication. Each capability ID is its required scope. No wildcard scopes or caller-supplied privilege claims. A grant to an unregistered ID cannot dispatch anything.

`discover(token)` returns only enabled capabilities within granted scopes, including their public contract. `invoke(token, capability_id, params)` checks the scope before registry lookup, rejects disabled/unregistered/invalid inputs, dispatches the handler, validates and bounds the result, and returns a receipt with `data` only on success. Owner-only methods register, disable, enable and unregister. Disable blocks calls while disabled; enable can reuse unexpired grants. Unregister invalidates grants touching removed capabilities, including grants with additional scopes, so replacement requires re-granting. Revocation and expiry deny future calls. There is no concurrency or in-flight revocation guarantee.

## Outcomes and receipts

| Outcome | Meaning |
| --- | --- |
| success | The bounded result passed output validation before deadline. |
| denied | Missing/expired/revoked grant or scope not present; no handler call. |
| unknown_capability | Granted ID is not registered; no handler call. |
| disabled | Granted, registered module currently disabled. |
| invalid_input | Exact input constraints fail; no handler call. |
| unavailable | Handler reports the resource unavailable. |
| timeout | Cooperative timeout or a result returned after deadline; no result published. |
| failed | Ordinary handler exception, details not exported. |
| invalid_output | Handler output violates its declared shape; not exported. |

A receipt contains only core-generated request ID, known authorized module/capability ID (otherwise null), contract version, outcome and elapsed milliseconds; no grant token, exception text, raw request or raw result. The separate successful data object is bounded by the declared schema. This is an ephemeral in-process receipt, not durable, tamper-evident or signed audit storage. An owner may choose what to do with receipts; the core does not transmit or persist them.

A deadline is **cooperative**: the dispatcher detects overrun when a handler returns, not forcibly stops a blocked Python handler. Reference handlers bound ordinary I/O or check the deadline. It is not a hard cancellation or sandbox guarantee. Concurrent calls, remote identities/transports, multi-device enrollment, untrusted modules and writes stay outside this reference.

## Compatibility

Contract version mismatch, duplicate IDs and invalid module definitions fail before registration. The SDK currently accepts only manifest objects, not arbitrary JSON. Future wire formats, transport-specific credentials, process isolation, mutation and persistent audit storage require separate design, testing and versioning.
