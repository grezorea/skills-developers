---
name: devops-team-comparator
description: Devops Team Comparator — compare two record sets and explain differences for a DevOps team (service records: service, environment, deploys_week, error_rate), tracking mttr, change_failure_rate, uptime and watching alert fatigue / rollback missing. Use when a DevOps team team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Devops Team Comparator

Delivery health is error rate, recovery time and change failure together: fast deploys with no rollback plan turn one bad release into an outage. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of service records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   service, environment, deploys_week, error_rate. Metrics read when present:
   mttr, change_failure_rate, uptime.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   DevOps team rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (DevOps team)
- `environment_vocabulary`: environment must be production/staging/development/test.
- `error_rate_band`: error rate above breach in production is user-facing failure.
- `mttr_band`: mean time to restore beyond breach means incidents outlast the on-call rota.
- `change_failure_band`: change failure rate above breach means deploys cause the incidents.
- `uptime_band`: uptime below breach floor breaks the service-level objective.
- `rollback_plan`: production service without a recorded rollback plan is blocked for release.
- `deploys_sanity`: negative deploys_week is an export defect, never a real count.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `service` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
