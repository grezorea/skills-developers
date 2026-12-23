# Field guide — Devops Team Comparator

Entity: service (DevOps team). Key field: `service`
(duplicates are surfaced). Grouping field: `environment`.

## Required fields
- `service` (required): service field; blank counts as missing.
- `environment` (required): service field; blank counts as missing.
- `deploys_week` (required): service field; blank counts as missing.
- `error_rate` (required): service field; blank counts as missing.

## Metrics
- `mttr` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `change_failure_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `uptime` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases alert fatigue; rollback missing.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
