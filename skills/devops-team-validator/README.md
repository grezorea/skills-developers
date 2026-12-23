# Devops Team Validator

Validate records and list every defect for a DevOps team, from exported service
records. Delivery health is error rate, recovery time and change failure together: fast deploys with no rollback plan turn one bad release into an outage. Output: type, format, vocabulary and cross-field defects, no fixes invented, with reasons a human can audit.

## Purpose
Turn a raw service export into a decision-ready validate without
inventing data: completeness, DevOps team domain rules and risk phrases
(alert fatigue; rollback missing) are checked explicitly, and anything missing is
reported as missing.

## Inputs
JSON file: a list of records, or `{"records": [...],
"compare_records": [...]}` (compare set used by the comparator).
Required per record: `service`, `environment`, `deploys_week`, `error_rate`.
Metrics read when present: `mttr`, `change_failure_rate`, `uptime`.
Optional: `notes` (free text), `owner`. See `references/field-guide.md`.

## Run
```bash
python3 scripts/tool.py examples/input.json
python3 scripts/tool.py examples/edge.json --out result.json
python3 -m unittest discover -s tests -v
```

## Output
Structured JSON: skill/domain/entity, records_in, the validate result with
per-record reasons, duplicate `service` keys where relevant, and the
guardrails. Exit code 2 with a clear error on invalid JSON/shape.

## Domain checks
- `environment_vocabulary` — environment must be production/staging/development/test
- `error_rate_band` — error rate above breach in production is user-facing failure
- `mttr_band` — mean time to restore beyond breach means incidents outlast the on-call rota
- `change_failure_band` — change failure rate above breach means deploys cause the incidents
- `uptime_band` — uptime below breach floor breaks the service-level objective
- `rollback_plan` — production service without a recorded rollback plan is blocked for release
- `deploys_sanity` — negative deploys_week is an export defect, never a real count

## Example
`examples/input.json` holds three realistic service records (clean,
watch and blocked) plus a compare set; `examples/edge.json` holds missing
fields, wrong types, an unknown vocabulary value, a non-object row and a
duplicate key. Run both before trusting the skill on real data.

## Limitations
- Rules encode common DevOps team practice, not your firm's policy:
  tune `config.json` thresholds and re-run tests before production use.
- Risk-phrase detection is literal text matching, not judgement.
- It never sends, publishes, charges or messages; approval stays human.

## Layout
`SKILL.md` (agent instructions), `scripts/tool.py` (CLI),
`scripts/domain.py` (DevOps team rule pack), `scripts/engine.py`
(validate logic), `references/` (method + field guide), `examples/`
(normal + edge), `tests/` (normal/edge/invalid), `config.json` (thresholds).

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
