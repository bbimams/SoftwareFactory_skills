---
name: factory-bootstrap
description: >-
  Bootstraps repository-specific verification harnesses, domain invariants, and
  forward/backpressure workflows for an Antigravity CLI software factory. Use
  when setting up a repo for reliable agentic coding or defining what "correct"
  means in a codebase. Don't use for planning a single feature (use factory-plan)
  or reviewing a diff (use anti-slop-review).
---

# Factory Bootstrap (`/factory-bootstrap`)

You cannot buy verification of your codebase from a vendor: only the repository's engineers know what invariants, tests, and runtime checks define correctness. Use this skill to codify repo-specific backpressure and forward-pressure intake.

## Steps

1. **Inspect the repository toolchain**:
   - Check root manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`, `.github/workflows/`).
   - Identify existing test, lint, typecheck, and build commands.
2. **Identify missing domain invariants** (ask the user 2–4 concise questions if unclear):
   - Critical state/schema invariants (auth, tenancy, billing, data migrations).
   - How a running build is verified locally (`curl` healthcheck, CLI smoke test, browser URL).
   - Which directories are `core` (strict anti-slop) vs `prototype` (feature-flagged / experimental).
3. **Write or update `.agents/AGENTS.md` in the target repo**:
   - Keep it under 4 KB: exact test/lint/build commands, forbidden patterns, reuse locations (where shared utilities live), and stakes boundaries.
4. **Wire deterministic backpressure**:
   - Add or verify a single fast verification entrypoint (e.g., `make verify` or `npm run verify`) running typecheck + lint + unit tests + `../../scripts/check_slop.sh --diff`.
   - Document when to enable `hooks.json` for automated `PostToolUse` / `Stop` enforcement.
5. **Configure forward pressure (optional)**:
   - See [Forward & Backpressure Patterns](./references/forward-back-pressure.md) for `agy -p` headless intake recipes (issue/incident -> proposed PR).
6. **Verify**:
   - Run the generated verification command once to confirm it executes cleanly and passes or surfaces real gaps.
