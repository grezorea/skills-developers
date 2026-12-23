# Field guide — Data Team Calculator

Entity: dataset (data team). Key field: `dataset`
(duplicates are surfaced). Grouping field: `owner`.

## Required fields
- `dataset` (required): dataset field; blank counts as missing.
- `owner` (required): dataset field; blank counts as missing.
- `freshness_hours` (required): dataset field; blank counts as missing.
- `rows` (required): dataset field; blank counts as missing.

## Metrics
- `freshness` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `null_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `schema_drift` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases stale pipeline; pii exposure.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
