# Data Team Comparator

Compare two record sets and explain differences for a data team (dataset records: dataset, owner, freshness_hours, rows), tracking freshness, null_rate, schema_drift and watching stale pipeline / pii exposure. Use when a data team team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
