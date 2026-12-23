# Grezorea Skills — Developers

Advanced AI agent skills by **Grezorea** — not text-only prompts. Every
skill ships with working code (Python, standard library first), references,
examples and tests, so an AI agent can actually do the work, not just talk
about it. Built with a human touch: clear workflows, honest guardrails, and
output a person can review and trust.

## What this category is for

Skills for software work: coding, code review, testing, debugging, APIs, DevOps, security checks, documentation and release workflows. Grezorea-authored developer skills plus curated imports that pass the same gate, each labelled by provenance.

**Who it is for:** Developers and engineering teams running AI coding agents who want repeatable, test-backed workflows instead of one-off prompts.

Developer skills must be safe to run in a real repo: no destructive commands without an explicit confirmation step, no secret handling in plain text, and dry-run or read-only modes where the skill touches production systems.

## Skills index

| Skill | What it is for | Code | Provenance | Licence |
|---|---|---|---|---|
| [code-review-checklist](skills/code-review-checklist/) | Review a diff/folder for secrets (redacted), debug prints, TODOs, risky patterns; explainable checklist | `scripts/review.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |
| [api-contract-checker](skills/api-contract-checker/) | Validate payloads against schema and diff API specs for breaking changes, offline | `scripts/contract.py` | Grezorea (clean-room redesign) | Grezorea non-commercial |

More skills are added continuously, quality gate first
(see [CONTRIBUTING.md](CONTRIBUTING.md)).

## How to use in an AI agent

1. Copy a skill folder into your agent's skills directory (Claude Skills
   compatible layout: `SKILL.md` + `scripts/` + `references/`). The same
   layout works with other agents that read a `SKILL.md` instruction file.
2. The agent reads the `SKILL.md` frontmatter to decide when the skill
   applies, then follows the workflow and runs the bundled scripts.
3. Or run any script directly:
   `python3 skills/<name>/scripts/<tool>.py --help`
4. Before first use, read the skill's guardrails and licence/provenance
   line. Skills that touch other people stop for your approval first —
   that pause is part of the skill, not a bug.

## Licence

Grezorea-authored skills: **non-commercial use and distribution only** —
use them in AI agents and distribute them free with attribution to
Grezorea; do **not sell** them in any form. Imported/community skills keep
their **original licence and attribution**, which always govern that skill.
See [LICENSE.md](LICENSE.md) — read it before redistributing anything.

## The Grezorea skills family

| Repository | Category |
|---|---|
| [grezorea/skills](https://github.com/grezorea/skills) | Official — Grezorea-authored business-role skills |
| [grezorea/skills-community](https://github.com/grezorea/skills-community) | Community — contributed/curated, original licence + attribution kept |
| [grezorea/skills-developers](https://github.com/grezorea/skills-developers) | Developers — coding, testing, DevOps, API workflows |
| [grezorea/skills-apps](https://github.com/grezorea/skills-apps) | Apps — platform-use skills, one app + one job |
| [grezorea/skills-interactions](https://github.com/grezorea/skills-interactions) | Interactions — browser/screen, handoff, approval, multi-agent |

## About Grezorea

Grezorea implements AI across an organisation's systems and workflows so
work moves at the speed of thought — efficiently and at low cost.
https://grezorea.com · hello@grezorea.com

Skill by Grezorea — https://grezorea.com


## Bulk wave 1 — deepened to depth gate 2026-12-23 (50 skills)

These 50 skills (5 domains x 10 task algorithms) were first published shallow on 2026-12-22 and deepened on 2026-12-23 to the Grezorea depth gate: 11 files each, 674-720 total lines, core logic 256-285 lines across domain/engine/CLI modules with real per-domain rules (dataset freshness/nulls/schema drift, service error budgets and rollback, test-suite flakiness and escapes, SaaS seat/activation/renewal pressure, security finding ageing), method reference 40+ lines, normal + edge examples, and normal/edge/invalid tests. Shallow counts are never reported as verified. Full list: `data-team-audit`, `data-team-calculator`, `data-team-classifier`, `data-team-comparator`, `data-team-extractor`, `data-team-planner`, `data-team-scorer`, `data-team-sequencer`, `data-team-summariser`, `data-team-validator`, `devops-team-audit`, `devops-team-calculator`, `devops-team-classifier`, `devops-team-comparator`, `devops-team-extractor`, `devops-team-planner`, `devops-team-scorer`, `devops-team-sequencer`, `devops-team-summariser`, `devops-team-validator`, `qa-team-audit`, `qa-team-calculator`, `qa-team-classifier`, `qa-team-comparator`, `qa-team-extractor`, `qa-team-planner`, `qa-team-scorer`, `qa-team-sequencer`, `qa-team-summariser`, `qa-team-validator`, `saas-product-audit`, `saas-product-calculator`, `saas-product-classifier`, `saas-product-comparator`, `saas-product-extractor`, `saas-product-planner`, `saas-product-scorer`, `saas-product-sequencer`, `saas-product-summariser`, `saas-product-validator`, `security-team-audit`, `security-team-calculator`, `security-team-classifier`, `security-team-comparator`, `security-team-extractor`, `security-team-planner`, `security-team-scorer`, `security-team-sequencer`, `security-team-summariser`, `security-team-validator`
