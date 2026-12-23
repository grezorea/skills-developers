# Security Team Validator

Validate records and list every defect for a security team, from exported security finding
records. Findings age into incidents: an overdue critical on a named asset is an open door, and repeat findings mean the root cause was never fixed. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw security finding export into a decision-ready validate without
inventing data: completeness, security team domain rules and risk phrases
(unpatched critical; access overreach) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `finding`, `severity`, `asset`, `due`.
Metrics read when present: `open_critical`, `mean_time_fix`, `repeat_findings`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `finding` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `severity_vocabulary` — severity must be critical/high/medium/low/info
- `status_vocabulary` — status must be open/in-progress/resolved/accepted-risk
- `due_format` — due must be YYYY-MM-DD so the remediation queue sorts
- `overdue_critical` — critical finding past due and still open is blocked until patched or formally accepted
- `open_critical_band` — open critical count beyond breach means exposure is accumulating
- `mean_time_fix_band` — mean time to fix beyond breach means remediation capacity is the bottleneck
- `repeat_findings_band` — repeat findings beyond breach mean fixes are not sticking
- `accepted_risk_approver` — accepted-risk status without a named approver is not an acceptance

## Example
`examples/input.json` holds three realistic security finding records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common security team practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (security team rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
