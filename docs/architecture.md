# Architecture & design decisions

## Demonstrated implementation

```mermaid
flowchart LR
    A[Demo caller] --> B[Role permission check]
    B --> C[Finding state machine]
    C --> D[Evidence gate]
    D --> E[HMAC linked audit events]
    T[Unit tests] --> B
    T --> C
    T --> E
```

The repository executes **in one Python process**. It does not implement a web server, persistent database, or external authentication.

## Generalized production deployment pattern (NOT implemented here)

```mermaid
flowchart LR
    U[Authenticated client] --> P[TLS reverse proxy]
    P --> W[Python application service]
    W --> I[Identity and permission checks]
    I --> D[(Transactional datastore)]
    W --> L[Centralized audit collection]
```

The generalized pattern reflects common Flask/Linux/Nginx service engineering concepts, not a diagram of an employer environment.

## Decisions and tradeoffs

| Decision | Rationale | Limitation |
|---|---|---|
| Explicit permissions | Easy to review and default deny | Static role definitions; no identity lifecycle |
| Finite-state transitions | Prevent premature closure | No rollback or reopen workflow |
| Separate reviewer role | Reduces self-approval risk | Does not prove organizational independence |
| Evidence on each transition | Encourages traceable decisions | Evidence is untrusted free text |
| HMAC-linked audit events | Detects post-hoc edits with trusted key | In-memory, not immutable; key compromise defeats guarantee |
| Standard-library-only | Reproducible without network dependencies | No web framework or deployment controls |

## Production hardening checklist (future work)

1. Authenticate users with a trusted identity provider; validate sessions and CSRF tokens.
2. Enforce authorization server-side on every API and object; prevent cross-tenant access.
3. Store state and audit events transactionally; enforce concurrency/version checks.
4. Send audit events to an independently controlled, access-restricted log sink.
5. Store signing keys in managed secrets; rotate and monitor them.
6. Terminate TLS with a secure reverse proxy; apply headers and request limits.
7. Add structured logging, monitoring, backups, restore tests and security updates.
8. Add integration, concurrency, negative API and accessibility tests.
