# Method — Security Team Validator

## What this skill does
It validate records and list every defect for a security team. Findings age into incidents: an overdue critical on a named asset is an open door, and repeat findings mean the root cause was never fixed. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
finding, severity, asset, due; metrics open_critical, mean_time_fix, repeat_findings are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every security finding record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: unpatched critical; access overreach),
3 blocked (a hard security team rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `severity_vocabulary` — severity must be critical/high/medium/low/info.
2. `status_vocabulary` — status must be open/in-progress/resolved/accepted-risk.
3. `due_format` — due must be YYYY-MM-DD so the remediation queue sorts.
4. `overdue_critical` — critical finding past due and still open is blocked until patched or formally accepted.
5. `open_critical_band` — open critical count beyond breach means exposure is accumulating.
6. `mean_time_fix_band` — mean time to fix beyond breach means remediation capacity is the bottleneck.
7. `repeat_findings_band` — repeat findings beyond breach mean fixes are not sticking.
8. `accepted_risk_approver` — accepted-risk status without a named approver is not an acceptance.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `open_critical_watch` = 1
- `open_critical_breach` = 5
- `mean_time_fix_watch_days` = 30
- `mean_time_fix_breach_days` = 90
- `repeat_watch` = 2
- `repeat_breach` = 5
These are starting points from common security team practice, not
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
- Duplicate `finding` keys: surfaced, since they double-count totals.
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
