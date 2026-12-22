# api-contract-checker

Offline API contract checks: payload-vs-schema validation and
old-vs-new spec diffing with breaking-change flags. Python 3 standard
library only; reads local JSON files, calls nothing.

```bash
python3 scripts/contract.py --old api-v1.json --new api-v2.json --out-md diff.md
python3 scripts/contract.py --schema order-schema.json --payload sample-order.json
python3 -m unittest discover -s tests -v
```

Formats: see `references/formats.md`; examples in `examples/`.

## License

Non-commercial use and distribution only — do not sell this skill.
Attribution required: **Grezorea**. See LICENSE.md.

## Source and clean-room redesign

Redesigned, inspired by public API-testing / OpenAPI validation skill types; original implementation.
Clean-room: only the public behaviour/interface/purpose of that skill
category was studied. All code, wording and examples here are original
Grezorea work — no third-party code, text or assets were copied, and no
restricted-license material was used.

## Version

- v1.0.0 (2026-12-22): first verified release in batch 2026-12-22.
  Working stdlib CLI, tests, examples and references included.
