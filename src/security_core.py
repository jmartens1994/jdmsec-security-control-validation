"""Original, dependency-free security workflow demonstration. Synthetic records only."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import hmac
import json
import secrets
from typing import Optional

ROLES = {
    "analyst": frozenset({"findings:read", "findings:investigate"}),
    "reviewer": frozenset({"findings:read", "findings:verify"}),
    "admin": frozenset({"findings:read", "findings:investigate", "findings:verify", "audit:read"}),
}

class AccessDenied(Exception): pass
class InvalidTransition(Exception): pass

@dataclass(frozen=True)
class Actor:
    user_id: str
    role: str

@dataclass
class Finding:
    finding_id: str
    asset: str
    severity: str
    status: str = "open"
    evidence: list[str] = field(default_factory=list)

class AuditLog:
    """HMAC-linked event records to demonstrate tamper evidence, not immutable storage."""
    def __init__(self, key: bytes):
        if not key: raise ValueError("Audit key must not be empty")
        self._key = key
        self.events: list[dict] = []

    def append(self, actor: str, action: str, subject: str, detail: str) -> dict:
        previous = self.events[-1]["mac"] if self.events else "GENESIS"
        payload = {"time": datetime.now(timezone.utc).isoformat(), "actor": actor,
                   "action": action, "subject": subject, "detail": detail, "previous": previous}
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        event = {**payload, "mac": hmac.new(self._key, canonical, hashlib.sha256).hexdigest()}
        self.events.append(event)
        return event

    def verify(self) -> bool:
        previous = "GENESIS"
        for event in self.events:
            payload = {k: v for k, v in event.items() if k != "mac"}
            if payload.get("previous") != previous: return False
            canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
            expected = hmac.new(self._key, canonical, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, event.get("mac", "")): return False
            previous = event["mac"]
        return True

def authorize(actor: Actor, permission: str) -> None:
    if permission not in ROLES.get(actor.role, frozenset()):
        raise AccessDenied(f"Permission denied: {permission}")

class Workflow:
    def __init__(self, audit: AuditLog):
        self.audit = audit
        self.findings: dict[str, Finding] = {}

    def add_synthetic(self, finding: Finding):
        if finding.finding_id in self.findings: raise ValueError("Duplicate finding")
        self.findings[finding.finding_id] = finding

    def get(self, actor: Actor, finding_id: str) -> Finding:
        authorize(actor, "findings:read")
        return self.findings[finding_id]

    def transition(self, actor: Actor, finding_id: str, new_status: str, evidence: Optional[str] = None):
        finding = self.findings[finding_id]
        transitions = {"open": "investigating", "investigating": "mitigated", "mitigated": "verified"}
        if transitions.get(finding.status) != new_status:
            raise InvalidTransition(f"Invalid: {finding.status} -> {new_status}")
        permission = "findings:verify" if new_status == "verified" else "findings:investigate"
        authorize(actor, permission)
        if not evidence or len(evidence.strip()) < 12:
            raise ValueError("Evidence of at least 12 characters is required")
        old_status = finding.status
        finding.status = new_status
        finding.evidence.append(evidence.strip())
        self.audit.append(actor.user_id, "finding.transition", finding_id,
                          f"{old_status}->{new_status}; evidence={evidence.strip()}")
        return finding
