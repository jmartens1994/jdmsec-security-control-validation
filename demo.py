"""Run: python demo.py (Python 3.10+; no dependencies)."""
from src.security_core import Actor, AuditLog, Finding, Workflow, AccessDenied

def main():
    audit = AuditLog(b"DEMO-ONLY-NOT-A-REAL-SECRET")
    workflow = Workflow(audit)
    workflow.add_synthetic(Finding("LAB-1001", "sample-app-01", "high"))
    analyst = Actor("sample-analyst", "analyst")
    reviewer = Actor("sample-reviewer", "reviewer")
    for status, actor, evidence in [
        ("investigating", analyst, "Reproduced synthetic version mismatch"),
        ("mitigated", analyst, "Applied synthetic package update in test environment"),
        ("verified", reviewer, "Verified synthetic version and negative retest")]:
        finding = workflow.transition(actor, "LAB-1001", status, evidence)
        print(f"{actor.role:8} -> {finding.status:13} | {evidence}")
    print(f"Audit integrity: {'PASS' if audit.verify() else 'FAIL'} ({len(audit.events)} events)")
    try:
        workflow.transition(analyst, "LAB-1001", "open", "Attempt unauthorized rollback")
    except Exception as exc:
        print(f"Invalid transition rejected: {type(exc).__name__}")

if __name__ == "__main__": main()
