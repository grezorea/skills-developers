# Field guide — Saas Product Classifier

Entity: customer account (SaaS product). Key field: `account`
(duplicates are surfaced). Grouping field: `plan`.

## Required fields
- `account` (required): customer account field; blank counts as missing.
- `plan` (required): customer account field; blank counts as missing.
- `seats` (required): customer account field; blank counts as missing.
- `renewal_at` (required): customer account field; blank counts as missing.

## Metrics
- `nrr` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `activation_rate` (metric): numeric; text/blank reads as unknown, never zero-filled.
- `support_tickets` (metric): numeric; text/blank reads as unknown, never zero-filled.

## Optional fields
- `notes`: free text scanned for amounts, dates, counts, percents and the
  risk phrases churn signal; seat waste.
- `owner`: used by planner/sequencer output; absent reads as unassigned.

## Conventions
- Dates as `YYYY-MM-DD`; periods as `YYYY-MM` where the pack requires it.
- Rates may be fractions (0.05) or percents (5) where documented; the pack
  normalises values above 1 for rate metrics and shows its working.
- Counts may be numbers or lists (a list counts its items) where documented.
- Unknown extra fields are preserved in record echoes and ignored by rules.
- Personal data: export only what the task needs; outputs stay local.
