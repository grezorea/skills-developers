# Method — Saas Product Validator

## What this skill does
It validate records and list every defect for a SaaS product. Renewal is decided months early: low activation, unused seats and rising tickets on an account approaching renewal is churn already in motion. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
account, plan, seats, renewal_at; metrics nrr, activation_rate, support_tickets are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every customer account record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: churn signal; seat waste),
3 blocked (a hard SaaS product rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `plan_vocabulary` — plan must be trial/starter/growth/enterprise.
2. `renewal_format` — renewal_at must be YYYY-MM-DD so renewals sort by urgency.
3. `seats_sanity` — seats must be a positive whole number on a named account.
4. `seat_utilisation` — active seats below half of purchased seats is paid-for waste at renewal.
5. `nrr_band` — net revenue retention below breach means the account is shrinking.
6. `activation_band` — activation below breach means users never reached first value.
7. `ticket_pressure` — support tickets beyond breach signal a struggling account.
8. `renewal_proximity` — renewal inside watch days with weak activation needs a save play.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `nrr_watch` = 1.0
- `nrr_breach` = 0.9
- `activation_watch` = 0.6
- `activation_breach` = 0.4
- `tickets_watch` = 5
- `tickets_breach` = 15
- `seat_utilisation_floor` = 0.5
- `renewal_watch_days` = 30
These are starting points from common SaaS product practice, not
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
- Duplicate `account` keys: surfaced, since they double-count totals.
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
