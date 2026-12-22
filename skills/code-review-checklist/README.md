# code-review-checklist

Scan a unified diff or a source folder for secret-like assignments
(values redacted), debug prints, TODO/FIXME, bare `except:`, `eval`/`exec`
and very long lines. Markdown + JSON checklist out. Python 3 standard
library only, offline, read-only.

```bash
python3 scripts/review.py --diff change.patch --out-md review.md --out-json review.json
python3 scripts/review.py ./src --fail-on critical
python3 -m unittest discover -s tests -v
```

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public code-review / PR-review skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
