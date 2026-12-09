# Converting Session Failures into Compounding Guardrails

Rule 9 (*Compound over time: eval everything, learn from past sessions*):

## Escalation Ladder (Most Durable -> Least Durable)

1. **Compile-Time / Schema Enforcement**: Branded types, strict tsconfig flags, Pydantic/Zod validation. Zero token cost per turn; impossible for an agent to ignore.
2. **Deterministic Linter / AST Check**: Add a rule to `.oxlintrc.json`, `eslint.config.*`, `pyproject.toml` (`[tool.ruff.lint]`), or `scripts/slop_metrics.py`. Runs automatically in `check_slop.sh` and `hooks.json`.
3. **Golden Eval / Regression Test**: Add a failing test fixture reproducing the exact agent mistake (e.g., checkpoint evolution test where Feature B broke Feature A's abstraction).
4. **Concise Rule / Skill Update** (or `/learn` in `agy`): Use only when no mechanical check is feasible. Write negative triggers or 1-line invariants; avoid bloated prose.

## Anti-Pattern: Prompt Bloat

Do **not** append every bug post-mortem to `AGENTS.md`. Antigravity enforces a `24 KB` per-file rule cap and a `20,000`-token aggregate rules budget. Rules pushed over budget are demoted to pointers. Encode mechanical fixes in code/tests/linters instead.
