# Security Controls

Implemented or scaffolded controls:

- Read-only SQL client rejects non-SELECT SQL.
- Tool execution uses an allowlist.
- Request size limit is enforced before runtime execution.
- Rate limiting middleware is scaffolded.
- Configuration is typed and centralized.
- Secrets are not hardcoded.
- Scope policy gate exists before planning/tool execution.
- Safe error messages avoid leaking implementation details.

Recommended next steps:

- Replace in-memory rate limiter with Redis.
- Add JWT/OIDC identity adapter.
- Add structured log redaction at every ingress/egress boundary.
- Add SQL query-builder tests for every supported filter.
