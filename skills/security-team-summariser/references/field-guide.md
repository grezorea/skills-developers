# Field guide — Security Team Summariser

Entity: security finding (security team). Key field: `finding`
(duplicates are surfaced). Grouping field: `severity`.

## Required fields
- `finding` (required): security finding field; blank counts as missing.
- `severity` (required): security finding field; blank counts as missing.
- `asset` (required): security finding field; blank counts as missing.
- `due` (required): security finding field; blank counts as missing.

## Metrics
- `open_critical` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `mean_time_fix` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `repeat_findings` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases unpatched critical; access overreach.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
