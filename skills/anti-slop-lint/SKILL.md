---
name: anti-slop-lint
description: >-
  Runs deterministic anti-slop static checks, SlopCodeBench complexity/duplication
  metrics, and project linters/typecheckers to catch LLM code erosion before human
  review. Use after writing or editing code. Don't use for runtime integration or
  browser testing (use factory-verify) or session post-mortems (use compound-eval).
---

# Anti-Slop Lint (`/anti-slop-lint`)

Anything a linter, AST analyzer, or typechecker can catch must never consume human review attention. Run deterministic checks early and fix root causes rather than adding suppression comments.

## Steps

1. **Run the unified backpressure script** (pass `--help` first if flags are unfamiliar):
   ```bash
   bash ../../scripts/check_slop.sh --mode full --diff .
   ```
   For non-git folders or full-repo scans, omit `--diff`.
2. **Inspect flagged findings against language catalogs**:
   - **TypeScript / JavaScript**: [TypeScript Anti-Slop Rules](./references/typescript-antislop-rules.md) (inspired by Dylan Mulroy's `anti-slop` & Factory ESLint rules).
   - **Python**: [Python SlopCodeBench Rules](./references/python-slopcodebench-rules.md) (complexity, nesting, symbol size, duplication, `%` formatting, swallowed errors).
3. **Fix structurally—do not paper over**:
   - Never silence failures with `as any`, `@ts-ignore`, `# noqa`, or `eslint-disable` unless strictly justified and explained.
   - If `py-duplicate-function` or `diff-additive-bloat` triggers, **subtract**: extract one parameterized helper and delete duplicate paths.
   - If complexity or nesting exceeds limits, split small single-purpose helpers and use early returns.
4. **Re-run after final edit**:
   - Confirm `0` errors before moving to `/factory-verify` or `/anti-slop-review`.
