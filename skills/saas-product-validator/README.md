# Saas Product Validator

Validate records and list every defect for a SaaS product, from exported customer account
records. Renewal is decided months early: low activation, unused seats and rising tickets on an account approaching renewal is churn already in motion. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw customer account export into a decision-ready validate without
inventing data: completeness, SaaS product domain rules and risk phrases
(churn signal; seat waste) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `account`, `plan`, `seats`, `renewal_at`.
Metrics read when present: `nrr`, `activation_rate`, `support_tickets`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `account` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `plan_vocabulary` — plan must be trial/starter/growth/enterprise
- `renewal_format` — renewal_at must be YYYY-MM-DD so renewals sort by urgency
- `seats_sanity` — seats must be a positive whole number on a named account
- `seat_utilisation` — active seats below half of purchased seats is paid-for waste at renewal
- `nrr_band` — net revenue retention below breach means the account is shrinking
- `activation_band` — activation below breach means users never reached first value
- `ticket_pressure` — support tickets beyond breach signal a struggling account
- `renewal_proximity` — renewal inside watch days with weak activation needs a save play

## Example
`examples/input.json` holds three realistic customer account records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common SaaS product practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (SaaS product rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
