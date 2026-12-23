---
name: security-team-comparator
description: Security Team Comparator — compare two record sets and explain differences for a security team (security finding records: finding, severity, asset, due), tracking open_critical, mean_time_fix, repeat_findings and watching unpatched critical / access overreach. Use when a security team team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Security Team Comparator

Findings age into incidents: an overdue critical on a named asset is an open door, and repeat findings mean the root cause was never fixed. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of security finding records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   finding, severity, asset, due. Metrics read when present:
   open_critical, mean_time_fix, repeat_findings.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   security team rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (security team)
- `severity_vocabulary`: severity must be critical/high/medium/low/info.
- `status_vocabulary`: status must be open/in-progress/resolved/accepted-risk.
- `due_format`: due must be YYYY-MM-DD so the remediation queue sorts.
- `overdue_critical`: critical finding past due and still open is blocked until patched or formally accepted.
- `open_critical_band`: open critical count beyond breach means exposure is accumulating.
- `mean_time_fix_band`: mean time to fix beyond breach means remediation capacity is the bottleneck.
- `repeat_findings_band`: repeat findings beyond breach mean fixes are not sticking.
- `accepted_risk_approver`: accepted-risk status without a named approver is not an acceptance.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `finding` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
