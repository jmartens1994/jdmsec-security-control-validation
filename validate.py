"""Run the eight application-control tests and create a self-contained HTML report."""
import argparse
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import sys
import unittest

TESTS = [
    ('test_read_permission', 'Role-Based Access Control'),
    ('test_denied_unauthorized_investigation', 'Unauthorized Action Prevention'),
    ('test_separation_of_duties', 'Separation of Duties'),
    ('test_evidence_required', 'Evidence-Based Remediation'),
    ('test_no_skipped_states', 'Workflow State Enforcement'),
    ('test_duplicate_finding_rejected', 'Duplicate Finding Prevention'),
    ('test_audit_tamper_detected', 'Audit Integrity Verification'),
    ('test_unknown_role_denied', 'Unknown Role Rejection'),
]


def run_validation():
    from tests.test_security_core import SecurityTests
    suite = unittest.TestSuite(SecurityTests(name) for name, _ in TESTS)
    result = unittest.TestResult()
    suite.run(result)
    failed = {test._testMethodName for test, _ in result.failures + result.errors}
    skipped = {test._testMethodName for test, _ in result.skipped}
    entries = [(label, 'SKIP' if name in skipped else 'FAIL' if name in failed else 'PASS') for name, label in TESTS]
    return result, entries


def terminal_report(result, entries):
    passes = sum(status == 'PASS' for _, status in entries)
    lines = [
        '=' * 56,
        ' JDM_SEC | SECURITY ENGINEERING VALIDATION LAB',
        '=' * 56, '',
        'ASSESSMENT TYPE:', 'Application Security Control Validation', '',
        'TARGET:', 'Synthetic Vulnerability Management Workflow', '',
        'SECURITY CONTROLS EVALUATED:',
    ]
    lines.extend(f'[{status}] {label}' for label, status in entries)
    lines += ['', '-' * 56, f'RESULT: {passes} OF {len(entries)} SECURITY TESTS PASSED', '-' * 56, '', 'CONCLUSION:']
    if result.wasSuccessful() and passes == len(entries):
        lines.append('All eight automated security-control tests passed.')
    else:
        lines.append('One or more security-control tests did not pass. Review the failures.')
    lines += ['', 'The demonstration validates selected application security',
              'behaviors using fictional findings and synthetic events.', '',
              'No host vulnerability scanning or network assessment',
              'was performed.', '',
              'JDM_SEC | Security Engineering Technical Proof', '=' * 56]
    return '\n'.join(lines)


def html_report(entries, generated):
    passes = sum(status == 'PASS' for _, status in entries)
    rows = '\n'.join(f'<tr><td>{escape(label)}</td><td class="{status.lower()}">{status}</td></tr>' for label, status in entries)
    overall = 'PASS' if passes == len(entries) else 'INCOMPLETE / FAIL'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Security Control Validation | JDM_SEC</title>
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}body{{margin:0;background:#08131a;color:#e7f5f2;font:16px/1.6 system-ui,Segoe UI,sans-serif}}main{{max-width:900px;margin:0 auto;padding:48px 24px}}h1{{font-size:clamp(1.8rem,4vw,3rem);line-height:1.15}}.eyebrow{{color:#72e6cd;letter-spacing:.15em;font-size:.75rem;font-weight:700}}.card{{background:#10232c;border:1px solid #2b4d53;border-radius:14px;padding:22px;margin:22px 0}}.muted{{color:#b3c6c9}}.metric{{font-size:2.4rem;font-weight:800;color:#77ead0}}table{{border-collapse:collapse;width:100%}}th,td{{padding:12px;text-align:left;border-bottom:1px solid #2b4d53}}th{{color:#b3c6c9}}.pass{{color:#77ead0;font-weight:700}}.fail{{color:#ff8d8d;font-weight:700}}.skip{{color:#f8d48d;font-weight:700}}footer{{color:#a5bbc0;margin-top:36px}}@media print{{:root{{color-scheme:light}}body{{background:white;color:#111}}.card{{background:white;border-color:#bbb}}.muted,footer,th{{color:#444}}.metric,.pass{{color:#126e56}}}}
</style></head><body><main>
<div class="eyebrow">JDM_SEC / ENGINEERING PROOF / SYNTHETIC TESTS</div>
<h1>Security Engineering Validation Lab</h1>
<p class="muted">Application Security Control Validation · Synthetic Vulnerability Management Workflow</p>
<div class="card"><div class="eyebrow">VALIDATION RESULT · {escape(overall)}</div><div class="metric">{passes} / {len(entries)}</div><p>Automated security-control tests passed</p><p class="muted">Generated: {escape(generated)}</p></div>
<div class="card"><h2>Security controls evaluated</h2><table><thead><tr><th scope="col">Control</th><th scope="col">Result</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="card"><h2>Conclusion &amp; scope</h2><p>{'All eight automated security-control tests passed.' if passes == len(entries) else 'One or more tests did not pass; investigate before claiming validation success.'}</p><p>The demonstration validates selected application security behaviors using fictional findings and synthetic events. It does not establish production readiness.</p><p><strong>No host vulnerability scanning or network assessment was performed.</strong></p></div>
<footer>JDM_SEC | Security Engineering Technical Proof · Generated locally by validate.py</footer></main></body></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='reports/security-control-validation.html', help='HTML output path')
    args = parser.parse_args()
    result, entries = run_validation()
    print(terminal_report(result, entries))
    if result.failures or result.errors:
        print('\nTEST FAILURE DETAILS:', file=sys.stderr)
        for test, trace in result.failures + result.errors:
            print(f'{test}:\n{trace}', file=sys.stderr)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html_report(entries, datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')), encoding='utf-8')
    print(f'\nHTML report saved: {output.resolve()}')
    return 0 if result.wasSuccessful() and all(s == 'PASS' for _, s in entries) else 1


if __name__ == '__main__':
    sys.exit(main())
