# Method — Devops Team Validator

## What this skill does
It validate records and list every defect for a DevOps team. Delivery health is error rate, recovery time and change failure together: fast deploys with no rollback plan turn one bad release into an outage. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
service, environment, deploys_week, error_rate; metrics mttr, change_failure_rate, uptime are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every service record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: alert fatigue; rollback missing),
3 blocked (a hard DevOps team rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `environment_vocabulary` — environment must be production/staging/development/test.
2. `error_rate_band` — error rate above breach in production is user-facing failure.
3. `mttr_band` — mean time to restore beyond breach means incidents outlast the on-call rota.
4. `change_failure_band` — change failure rate above breach means deploys cause the incidents.
5. `uptime_band` — uptime below breach floor breaks the service-level objective.
6. `rollback_plan` — production service without a recorded rollback plan is blocked for release.
7. `deploys_sanity` — negative deploys_week is an export defect, never a real count.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `error_rate_watch` = 0.01
- `error_rate_breach` = 0.05
- `mttr_watch_minutes` = 60
- `mttr_breach_minutes` = 240
- `change_failure_watch` = 0.15
- `change_failure_breach` = 0.3
- `uptime_watch` = 0.995
- `uptime_breach` = 0.99
These are starting points from common DevOps team practice, not
universal truth. A high-volume business and a boutique firm should tune
them differently; change the config, re-run the tests, and note the change
with the output so results stay comparable over time.

## How the validate uses severity
The engine (`scripts/engine.py`) is specific to the validate task: it consumes
severity, reasons, missing fields and metric verdicts from the domain pack
and shapes them into type, format, vocabulary and cross-field defects, no fixes invented. Weights in the domain pack differ per task,
so a sibling skill's output is not interchangeable with this one.

## Edge cases handled
- Blank/absent required fields: reported, severity raised, never filled.
- Wrong types (text where a number belongs): metric verdict `unknown`,
  defect listed by the validator, no crash anywhere.
- Non-object rows: severity blocked with an explicit reason.
- Duplicate `service` keys: surfaced, since they double-count totals.
- Rates as percents vs fractions: normalised only where the pack documents.
- Empty input: a valid empty result, not an error.
- Invalid JSON / wrong shape: exit code 2, error on stderr, no partial output.

## Verification
`tests/test_tool.py` covers the normal example, the edge example, empty
input, domain-rule firing (clean and blocked samples), and invalid-input
exit codes. Run `python3 -m unittest discover -s tests -v` after any
threshold or rule change; a red suite means do not trust the output.

## Human approval points
Review reasons before acting; approve any external message, charge or
publish separately and explicitly. Record outcomes (corrections, replies,
opt-outs) and feed them back before the next run.

## Limitations
Literal risk-phrase matching, threshold-based judgement, and export quality
bound the result. This skill explains its reasoning so a human can overrule
it — that overrule, recorded, is part of the method.
