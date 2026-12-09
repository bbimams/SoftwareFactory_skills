---
name: compound-eval
description: >-
  Turns recurring agent mistakes, session friction, and PR review feedback into
  permanent deterministic guardrails (types, lint rules, eval tests, or repo
  rules) so slop does not repeat. Use after fixing a recurring bug or closing a
  noisy session. Don't use for single-diff PR review (use anti-slop-review).
---

# Compound Eval (`/compound-eval`)

When a mistake shows up twice, patch the **system**, not just today's output (Rule 9 & Anti-Slop Manifesto).

## Steps

1. **Gather failure evidence**:
   - Review recent PR comments, test failures, or session friction (optionally inspect `transcript.jsonl` or `git log -n 10`).
   - State the concrete failure pattern in one sentence (what the agent did wrong + why existing checks missed it).
2. **Choose the highest-leverage guardrail** (always prefer deterministic enforcement over prose rules; see [Eval Extraction Guide](./references/eval-extraction.md)):
   1. **Type / Schema Constraint** (strongest: makes invalid state unrepresentable).
   2. **Linter / Static Rule** (Oxlint, ESLint, Ruff, or custom check in `slop_metrics.py`).
   3. **Regression / Eval Test** (unit or fixture test capturing the exact failure case).
   4. **Repo `AGENTS.md` or Skill Rule** (last resort—only for judgment calls that cannot be checked mechanically).
3. **Implement and verify the guardrail**:
   - Add the rule/test/update.
   - Verify it **fails** on the bad pattern (negative fixture) and **passes** on the fixed pattern (positive fixture).
4. **Keep context budgets lean**:
   - Never dump session transcripts or long anecdotes into `AGENTS.md`—keep added rules to 1–2 crisp imperative lines.
