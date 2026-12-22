# Review checklist (the human part)

The script covers mechanical leftovers. A reviewer still checks:

1. **Intent** — does the change match the ticket/PR description? Anything
   unrelated bundled in?
2. **Correctness** — edge cases: empty input, nulls, large input,
   concurrency, time zones, money rounding.
3. **Errors** — failures are visible and recoverable, not swallowed.
4. **Tests** — new behaviour has a test that fails without the change.
5. **Security** — authz checked server-side, input validated, no secrets
   in code/logs, dependencies pinned and reputable.
6. **Readability** — names say what things are; comments explain why.
7. **Operations** — logging, migration/rollback, feature flag if risky.

Severity guide used by the script: `critical` = secret-like value,
`warning` = likely bug/noise (debug print, bare except, eval/exec),
`info` = tidy-up (TODO/FIXME, line over 120 chars).
