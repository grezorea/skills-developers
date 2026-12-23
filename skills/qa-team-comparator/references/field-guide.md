# Field guide — Qa Team Comparator

Entity: test suite (QA team). Key field: `suite`
(duplicates are surfaced). Grouping field: `area`.

## Required fields
- `suite` (required): test suite field; blank counts as missing.
- `cases` (required): test suite field; blank counts as missing.
- `pass_rate` (required): test suite field; blank counts as missing.
- `flaky_rate` (required): test suite field; blank counts as missing.

## Metrics
- `coverage` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `flaky_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `escape_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases flaky tests; untested release.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
