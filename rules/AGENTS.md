# Anti-Slop Software Factory Rules

These workspace invariants apply across every task. They keep AI-assisted codebases maintainable across months of iterative checkpoints rather than degrading into slop.

## 1. Own the Codebase
- Treat this repository as yours to build on for months: when modifying an area, merge duplicate helpers and fix nearby structural rot instead of layering another special case on top.
- Prefer **subtracting** dead code, redundant wrappers, and workarounds over adding compatibility shims.

## 2. Reuse Before Creating
- Before writing a new utility, parser, client, or abstraction, search the repository and inspect declared dependencies (`package.json`, `pyproject.toml`, etc.) to reuse what already exists.
- Never rewrite standard library or installed library functionality inline.

## 3. Calibrate Planning to Expected Pain
- Estimate `Expected Pain = P(needs to change later) x Cost(to reverse later)`.
- For high-pain decisions (database schemas, persisted state formats, public API contracts, auth/security boundaries, cross-module architecture), explore prior art and align on a plan before editing code. Use `/factory-plan` and `/show-me`.
- For low-pain, isolated prototypes behind a branch or feature flag, keep iteration light—but keep experimental code isolated from core modules.

## 4. Backpressure Before Human Attention
- Never ask a human to review code, plans, or docs you have not verified yourself.
- Run deterministic checks (linters, typecheckers, tests, `/anti-slop-lint`, `/factory-verify`) after your final edit. State only observed command outputs and file paths.
- Anything a linter, typechecker, or test can catch must be fixed before handoff.
