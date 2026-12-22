# Devops Team Comparator

Compare two record sets and explain differences for a DevOps team (service records: service, environment, deploys_week, error_rate), tracking mttr, change_failure_rate, uptime and watching alert fatigue / rollback missing. Use when a DevOps team team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.

Run: `python3 scripts/tool.py examples/input.json` · Tests: `python3 -m unittest discover -s tests`

Provenance: original Grezorea, clean-room. Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
