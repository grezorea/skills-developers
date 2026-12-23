---
name: data-team-comparator
description: Data Team Comparator — compare two record sets and explain differences for a data team (dataset records: dataset, owner, freshness_hours, rows), tracking freshness, null_rate, schema_drift and watching stale pipeline / pii exposure. Use when a data team team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Data Team Comparator

A dataset is only as good as its last successful load: stale freshness, rising nulls and unannounced schema drift silently corrupt every downstream report. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of dataset records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   dataset, owner, freshness_hours, rows. Metrics read when present:
   freshness, null_rate, schema_drift.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   data team rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (data team)
- `freshness_band`: hours since last load beyond breach means consumers read stale data.
- `freshness_consistency`: freshness metric must agree with freshness_hours.
- `null_rate_band`: null rate above breach means a source field stopped arriving.
- `schema_drift_band`: drifted columns beyond breach break downstream contracts.
- `rows_sanity`: zero or negative row count on a named dataset is a failed load.
- `pii_classification`: pii_class must be none/internal/confidential/restricted; restricted needs masking recorded.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `dataset` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
