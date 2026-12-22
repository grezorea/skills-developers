---
name: api-contract-checker
description: Check API contracts offline — validate a sample JSON payload against a simple JSON schema (required fields, types, enums) and diff two API spec versions (OpenAPI-style paths or a simple endpoints/schemas format) to flag breaking changes such as removed endpoints, removed fields and type changes. Use when the user asks whether an API change is breaking, whether a payload matches the agreed contract, or to review a spec before release. Reads local files only; never calls the live API and never invents fields the spec does not declare.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# API Contract Checker

Catch the change that breaks a client *before* it ships, using only the
spec and sample payloads the user provides.

## When to use

- "Is this API change breaking?" — diff old spec vs new spec.
- "Does this payload match what we agreed?" — validate against a schema.
- Pre-release contract review with a partner/integration team.

## Workflow

1. **Get the real artefacts.** Old and new spec files (OpenAPI JSON with
   `paths`, or the simple format in `references/formats.md`), or a schema
   + a real (sanitised) sample payload. Remove real customer data and
   secrets from payloads before sharing them anywhere.
2. **Diff the specs:**
   ```bash
   python3 scripts/contract.py --old api-v1.json --new api-v2.json --out-md diff.md --out-json diff.json
   ```
   Breaking = removed endpoint, removed schema field, field type change,
   a field becoming required. Non-breaking = added endpoint/optional
   field, field becoming optional. Exit code 1 when breaking changes exist.
3. **Validate payloads:**
   ```bash
   python3 scripts/contract.py --schema order-schema.json --payload sample-order.json
   ```
   Reports each missing required field, type mismatch and enum violation
   with its JSON path (e.g. `$.items[0].qty`). Unknown extra fields are
   listed as warnings, not errors — many APIs allow them.
4. **Discuss like humans.** A breaking change is sometimes the right call;
   the question is versioning, deprecation notice and who is affected.
   Agree the migration path and timeline with consumers before release.
5. **Record the decision** next to the spec: what changed, who was told,
   and the date old behaviour stops working.

## Human touch

- Consumers are people with deadlines. Give notice proportional to the
  breakage, and a worked before/after example for every breaking change.
- Prefer additive changes; when removal is unavoidable, deprecate first.
- A payload that validates can still be semantically wrong (wrong
  currency, wrong timezone). Read one real example end to end.

## Guardrails

- Offline and read-only: never calls the live API, never sends payloads
  anywhere. Sanitise sample payloads (no real personal data or secrets).
- Only reports what the files declare. If the spec is incomplete, say so —
  do not invent endpoints, fields or types to fill gaps.
- This checks shape, not business rules, auth, or performance.
