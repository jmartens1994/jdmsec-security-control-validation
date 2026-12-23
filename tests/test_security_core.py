import unittest
from src.security_core import Actor, AuditLog, Finding, Workflow, AccessDenied, InvalidTransition

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.audit = AuditLog(b"test-secret")
        self.w = Workflow(self.audit)
        self.w.add_synthetic(Finding("LAB-1", "asset-1", "critical"))
        self.analyst = Actor("a1", "analyst")
        self.reviewer = Actor("r1", "reviewer")

    def test_read_permission(self):
        self.assertEqual(self.w.get(self.analyst, "LAB-1").asset, "asset-1")
        with self.assertRaises(AccessDenied): self.w.get(Actor("x", "guest"), "LAB-1")

    def test_denied_unauthorized_investigation(self):
        with self.assertRaises(AccessDenied):
            self.w.transition(self.reviewer, "LAB-1", "investigating", "Evidence for this synthetic test")
        self.assertEqual(self.w.findings["LAB-1"].status, "open")

    def test_evidence_required(self):
        with self.assertRaises(ValueError):
            self.w.transition(self.analyst, "LAB-1", "investigating", "short")
        self.assertEqual(len(self.audit.events), 0)

    def test_no_skipped_states(self):
        with self.assertRaises(InvalidTransition):
            self.w.transition(self.analyst, "LAB-1", "verified", "Synthetic verification evidence")

    def test_separation_of_duties(self):
        self.w.transition(self.analyst, "LAB-1", "investigating", "Synthetic investigation evidence")
        self.w.transition(self.analyst, "LAB-1", "mitigated", "Synthetic remediation evidence")
        with self.assertRaises(AccessDenied):
            self.w.transition(self.analyst, "LAB-1", "verified", "Synthetic verification evidence")
        self.w.transition(self.reviewer, "LAB-1", "verified", "Independent synthetic retest evidence")
        self.assertEqual(self.w.findings["LAB-1"].status, "verified")
        self.assertTrue(self.audit.verify())

    def test_audit_tamper_detected(self):
        self.w.transition(self.analyst, "LAB-1", "investigating", "Synthetic investigation evidence")
        self.assertTrue(self.audit.verify())
        self.audit.events[0]["detail"] = "tampered"
        self.assertFalse(self.audit.verify())

    def test_duplicate_finding_rejected(self):
        with self.assertRaises(ValueError): self.w.add_synthetic(Finding("LAB-1", "other", "low"))

    def test_unknown_role_denied(self):
        with self.assertRaises(AccessDenied): self.w.get(Actor("z", "unknown"), "LAB-1")

if __name__ == "__main__": unittest.main()
