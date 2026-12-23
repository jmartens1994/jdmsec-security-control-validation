# JDM_SEC | Secure Service & Auditable Workflow — Technical Proof

**Original reference implementation | Synthetic data only | Python 3.10+ | No dependencies**

A runnable security engineering proof that models authorization, a constrained remediation workflow, evidence requirements, independent verification, and tamper-evident audit events. Inspired by general engineering experience with Python services and operational security; **not extracted from, connected to, or representative of any employer's production source code or environment.**

## What it demonstrates

- **Default-deny authorization:** explicit role/permission mapping; unknown roles denied.
- **State-machine enforcement:** `open → investigating → mitigated → verified` only.
- **Separation of duties:** an analyst can investigate/mitigate; a reviewer must verify.
- **Evidence gates:** transitions require a meaningful evidence note.
- **Audit integrity:** events are HMAC-linked, and edits to existing events are detectable while the key and trusted chain remain intact.
- **Executable verification:** eight standard-library unit tests.

## Architecture

![Architecture diagram](docs/architecture.png)

See [architecture.md](docs/architecture.md) for the trust boundaries, design decisions and deployment mapping.

## Quick start

```bash
python demo.py
python -m unittest discover -s tests -v
```

No installation, account, internet access, database or external service is required. Works on Windows, Linux and macOS with Python 3.10+.

## Expected demo output

```text
analyst  -> investigating | Reproduced synthetic version mismatch
analyst  -> mitigated     | Applied synthetic package update in test environment
reviewer -> verified      | Verified synthetic version and negative retest
Audit integrity: PASS (3 events)
Invalid transition rejected: InvalidTransition
```

## Repository map

- `src/security_core.py` — original role checks, state machine and HMAC audit chain
- `tests/test_security_core.py` — automated security behavior tests
- `demo.py` — repeatable walkthrough
- `docs/architecture.md` — component boundaries, controls and tradeoffs
- `docs/threat-model.md` — threats, mitigations and residual risks
- `docs/test-evidence.md` — test commands and results
- `docs/screenshots/` — real demonstration output screenshot
- `portfolio/case-study.html` — standalone static project page for JDM_SEC

## Security limitations

**This is an educational security core, not a production service.** There is no HTTP API, authentication provider, persistent database, secure secret store, TLS termination, CSRF protection, rate limiting, or durable append-only storage. The demonstration uses a hard-coded key solely for reproducibility; never use that pattern in production. An attacker who controls both the audit records and the signing key could rewrite the chain. See the [threat model](docs/threat-model.md).

## Portfolio publication and confidentiality

All asset names, accounts, evidence and findings are synthetic. No employer names, code, hostnames, IP addresses, screenshots, customer information, credentials, or internal network diagrams are included. The architecture is a generalized reference design, not an assertion that a specific production deployment has all these controls.

## License

MIT — see `LICENSE`.

## Security Engineering Validation Lab (automated report)

Run from the project root:

```powershell
python validate.py
```

This executes the eight actual `unittest` methods, prints the JDM_SEC validation summary,
and writes `reports/security-control-validation.html`. Open that HTML file in a browser.
The report reflects test outcomes; it does not simply print eight hard-coded PASS results.
If a test fails, the runner prints failure details, marks the control FAIL, and exits with
code 1. The report is a local synthetic application-control assessment, **not** a scan
of the host machine or network.

The `portfolio/case-study.html` file is a static explanation of the project. It does not
execute Python. To make a public interactive lab, a separate browser-side JavaScript
simulation or backend would be required.
