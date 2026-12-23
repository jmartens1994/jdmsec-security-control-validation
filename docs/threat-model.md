# Focused threat model

**Assets:** integrity of finding status, authorization decisions, evidence history, and audit chain.

**Trust boundary:** all calls into `Workflow` are untrusted until permission and transition checks succeed. The example does not authenticate the caller; an actual web app must derive actor identity from a trusted authenticated session rather than user-supplied fields.

| Threat | Demonstrated defense | Remaining risk |
|---|---|---|
| Unauthorized status change | Permission checks | Caller identity is not authenticated in this demo |
| Skipping remediation steps | State-machine transitions | No transactional persistence or concurrency control |
| Unsupported closure | Reviewer-only verify + evidence requirement | Evidence content is not independently validated |
| Altered audit event | HMAC chain verification | Signing key and in-memory store are not isolated |
| Audit event deletion | Chain can detect some deletion patterns if trusted head is retained | Entire tail truncation is not detectable without an external trusted checkpoint |
| Sensitive evidence disclosure | Synthetic-only data | No production encryption, retention or access controls |

**Explicit non-claims:** No live scanning, no real CVEs, no HIPAA compliance certification, no production-grade tamper-proof logs, no deployment to an employer environment.
