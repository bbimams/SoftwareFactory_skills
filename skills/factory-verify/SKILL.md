---
name: factory-verify
description: >-
  Closes the agent verification loop with real runtime checks (unit/integration
  tests, curl/API probes, CLI smoke runs, browser screenshots) and feature-flag
  safety checks. Use after static linting passes to prove behavior works. Don't
  use for planning (use factory-plan) or static code-style linting (use anti-slop-lint).
---

# Factory Verify (`/factory-verify`)

Agents hill-climb reliably only when given real runtime feedback against an outcome. Never declare a task complete based on reading code alone.

## Steps

1. **Run the repository test suite**:
   - Execute unit and integration tests for the modified scope (plus full suite if fast).
   - Never relax, skip, or mock out failing assertions to force a pass.
2. **Exercise the live artifact directly** (pick matching runtime probe):
   - **CLI / Script**: run `--help` plus concrete positive and negative/error inputs; inspect exit codes and stdout/stderr.
   - **HTTP / API Service**: start locally and probe endpoints with `curl -i` on valid, invalid, and boundary payloads.
   - **Web / UI**: launch local dev server and inspect rendered states, console errors, and screenshots (`browser-skill` if available).
   - **Mobile / Native**: run target build + test harness command in the local environment.
3. **Check stakes & feature-flag isolation** (Rule 7 & Rule 8):
   - If shipping an experimental feature or `prototype` spike into a production codebase, verify it sits behind a feature flag/toggle with a safe fallback and cleanup plan. See [Feature Flags & Safe Rollouts](./references/feature-flags.md).
4. **Record exact evidence**:
   - Capture the exact commands executed and observed pass/fail counts after the **final** edit.
