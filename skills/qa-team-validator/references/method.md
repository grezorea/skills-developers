# Method — Qa Team Validator

## What this skill does
It validate records and list every defect for a QA team. A suite people ignore protects nothing: flaky rate destroys trust in red builds, and escaped defects measure what the suite actually missed. The output is type, format, vocabulary and cross-field defects, no fixes invented.
Everything runs offline on the export you supply; no network, no sending,
no spending, and no value is ever invented to fill a gap.

## Inputs and provenance
Records come from your own system export (JSON). Required fields are
suite, cases, pass_rate, flaky_rate; metrics coverage, flaky_rate, escape_rate are read
when present and reported as unknown when absent. Keep the export's source
and date with the output so a reviewer can reproduce the run exactly.

## Severity model
Every test suite record is assessed 0-3 by the domain pack:
0 clean (complete, no rule triggered), 1 watch (slow/minor signal),
2 at risk (missing required data or a risk phrase: flaky tests; untested release),
3 blocked (a hard QA team rule breached). Severity is the maximum of
all findings, and each finding carries a plain-language reason.

## Domain checks, in order
1. `suite_type_vocabulary` — suite_type must be unit/integration/e2e/contract/performance/security.
2. `pass_rate_band` — pass rate below breach means the build signal is red by default.
3. `flaky_band` — flaky rate above breach means failures get re-run instead of fixed.
4. `coverage_band` — coverage below breach floor leaves whole paths untested.
5. `escape_band` — escape rate above breach means defects reach users despite the suite.
6. `cases_sanity` — a suite with zero cases tests nothing and must not gate a release.
7. `pass_flaky_consistency` — pass_rate plus flaky_rate above 100% is an export inconsistency.

## Thresholds (config.json, mirrored in scripts/domain.py)
- `pass_rate_watch` = 0.95
- `pass_rate_breach` = 0.85
- `flaky_watch` = 0.02
- `flaky_breach` = 0.05
- `coverage_watch` = 0.7
- `coverage_breach` = 0.5
- `escape_watch` = 0.02
- `escape_breach` = 0.05
These are starting points from common QA team practice, not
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
- Duplicate `suite` keys: surfaced, since they double-count totals.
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
