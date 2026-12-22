---
name: devops-team-comparator
description: Compare two record sets and explain differences for a DevOps team (service records: service, environment, deploys_week, error_rate), tracking mttr, change_failure_rate, uptime and watching alert fatigue / rollback missing. Use when a DevOps team team needs this comparator done from exported records. Offline, approval-gated, never invents missing data.
---

# Devops Team Comparator

## Workflow
1. Confirm the export source and lawful basis; required fields: service, environment, deploys_week, error_rate.
2. Run `python3 scripts/tool.py examples/input.json` on the real export (same JSON shape).
3. Review output with a human: every finding/score/plan step is explained; missing stays blank.
4. Approve next actions explicitly — this skill never sends, publishes or spends by itself.
5. Feed outcomes back (replies, corrections, opt-outs) before the next run.

## Domain rules
- Entity: service. Metrics: mttr, change_failure_rate, uptime.
- Risks watched: alert fatigue; rollback missing.
- Detail: [references/method.md](references/method.md).

## Guardrails
- No invented facts, prices, clients or metrics. No secrets/payment data.
- Personal data stays local; external actions need human approval.

## License
Non-commercial use and distribution only — do not sell this skill or work derived from it. Attribution required: **Grezorea** (https://grezorea.com). Original Grezorea implementation, clean-room; no third-party code copied.
