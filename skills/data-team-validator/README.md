# Data Team Validator

Validate records and list every defect for a data team, from exported dataset
records. A dataset is only as good as its last successful load: stale freshness, rising nulls and unannounced schema drift silently corrupt every downstream report. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw dataset export into a decision-ready validate without
inventing data: completeness, data team domain rules and risk phrases
(stale pipeline; pii exposure) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `dataset`, `owner`, `freshness_hours`, `rows`.
Metrics read when present: `freshness`, `null_rate`, `schema_drift`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `dataset` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `freshness_band` — hours since last load beyond breach means consumers read stale data
- `freshness_consistency` — freshness metric must agree with freshness_hours
- `null_rate_band` — null rate above breach means a source field stopped arriving
- `schema_drift_band` — drifted columns beyond breach break downstream contracts
- `rows_sanity` — zero or negative row count on a named dataset is a failed load
- `pii_classification` — pii_class must be none/internal/confidential/restricted; restricted needs masking recorded

## Example
`examples/input.json` holds three realistic dataset records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common data team practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (data team rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
