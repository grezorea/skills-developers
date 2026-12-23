---
name: qa-team-comparator
description: Qa Team Comparator — compare two record sets and explain differences for a QA team (test suite records: suite, cases, pass_rate, flaky_rate), tracking coverage, flaky_rate, escape_rate and watching flaky tests / untested release. Use when a QA team team needs this compare done from exported records with explained, approval-gated output. Offline, stdlib only, never invents missing data.
---

# Qa Team Comparator

A suite people ignore protects nothing: flaky rate destroys trust in red builds, and escaped defects measure what the suite actually missed. This skill compare two record sets and explain differences: key-based added/removed/changed with field-level diffs.

## When to use
- You have an export of test suite records (JSON list, or
  `{"records": [...], "compare_records": [...]}`) and need a compare a human
  can review line by line before acting.
- Do not use it to send, publish, charge or message anyone: output is a
  review artefact, and every external step needs explicit human approval.

## Workflow
1. Confirm the export source and lawful basis. Required fields:
   suite, cases, pass_rate, flaky_rate. Metrics read when present:
   coverage, flaky_rate, escape_rate.
2. Run `python3 scripts/tool.py examples/input.json` to see the shape, then
   run it on the real export (same JSON shape). Edge behaviour:
   `examples/edge.json`.
3. Review with a human: severities/scores/buckets are explained from the
   QA team rules in `scripts/domain.py`; missing stays blank.
4. Approve next actions explicitly. Feed outcomes (corrections, replies,
   opt-outs) back before the next run so thresholds stay honest.

## Domain rules (QA team)
- `suite_type_vocabulary`: suite_type must be unit/integration/e2e/contract/performance/security.
- `pass_rate_band`: pass rate below breach means the build signal is red by default.
- `flaky_band`: flaky rate above breach means failures get re-run instead of fixed.
- `coverage_band`: coverage below breach floor leaves whole paths untested.
- `escape_band`: escape rate above breach means defects reach users despite the suite.
- `cases_sanity`: a suite with zero cases tests nothing and must not gate a release.
- `pass_flaky_consistency`: pass_rate plus flaky_rate above 100% is an export inconsistency.
- Thresholds live in `config.json` / `scripts/domain.py` (`THRESHOLDS`);
  tune them per business, then re-run the tests.
- Method detail: [references/method.md](references/method.md);
  field definitions: [references/field-guide.md](references/field-guide.md).

## Failure modes
- Non-object rows, wrong types and blank fields are reported per record,
  never crashed on and never silently repaired.
- Invalid JSON or a wrong top-level shape exits with code 2 and an error.
- Duplicate `suite` values are surfaced, because they double-count.
- Rates given as percents (>1) are normalised where the domain pack says so;
  ambiguous values stay visible in the output for a human to judge.

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.
- Quality gate: 8+ files, 300+ lines, domain pack + engine modules,
  normal/edge examples, normal/edge/invalid tests — see README.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
