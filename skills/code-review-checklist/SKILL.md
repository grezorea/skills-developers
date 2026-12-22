---
name: code-review-checklist
description: Review a local code change (unified diff file or a folder of source files) for common risks — hard-coded secrets (values always redacted), debug prints, TODO/FIXME left behind, bare except, eval/exec, very long lines — and produce an explainable Markdown + JSON checklist. Use when the user asks to review a diff/PR locally, sanity-check code before committing, or scan a folder before sharing it. Offline, read-only; it never edits code, never prints secret values, and is a checklist aid, not a substitute for human review or a security audit.
license: Non-commercial use and distribution with attribution to Grezorea; selling is not permitted. See LICENSE.md.
---

# Code Review Checklist

A fast, honest first pass over a change so the human reviewer can spend
attention on logic and design instead of hunting for leftovers.

## When to use

- Before committing or opening a PR: scan the diff.
- Before sharing a folder/zip: scan for accidentally included secrets.
- As a teaching checklist for a junior developer's change.

## Workflow

1. **Confirm scope.** Which diff or folder, and is it the user's own code
   or code they are allowed to review? Read-only either way.
2. **Run the scan** (Python 3, standard library only, offline):
   ```bash
   python3 scripts/review.py --diff change.patch --out-md review.md --out-json review.json
   python3 scripts/review.py ./src --out-md review.md
   python3 scripts/review.py ./src --fail-on critical   # exit 1 if a secret-like line is found
   ```
   Diff mode only inspects added lines, so old TODOs are not blamed on
   this change. Folder mode skips `.git`, `__pycache__` and binary files.
3. **Walk the checklist with the author**, severity first: critical
   (secret-like assignment — rotate it if it was ever real, do not just
   delete the line), then warnings (debug prints, bare `except:`,
   `eval`/`exec`), then info (TODO/FIXME, long lines).
4. **Then do the human part the tool cannot:** does the change do what the
   ticket asked, are edge cases and error paths handled, are tests added
   for the new behaviour, is naming clear, is anything over-engineered?
5. **Record the outcome** — what was fixed, what was consciously accepted
   and why. Never paste a found secret into a ticket or chat; refer to
   file and line only.

## Human touch

- Review the code, not the person. Phrase findings as questions where
  intent is unclear ("was this print left for debugging?").
- A clean scan is not "approved". Say what you actually checked.
- If a secret was committed, treat it as compromised: rotate first,
  clean history second, blame never.

## Guardrails

- **Secret values are never printed** — findings show file, line and rule
  with the value redacted. Keep it that way in every report you forward.
- Read-only and offline: no edits, no uploads, no network calls.
- Pattern matching has false positives (test fixtures, placeholders like
  `api_key = "your-key-here"` are ignored) and false negatives. It does
  not replace a real secret scanner or security review for high-risk code.
