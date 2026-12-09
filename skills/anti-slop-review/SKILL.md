---
name: anti-slop-review
description: >-
  Audits diffs before human handoff to eliminate additive bloat, verify reuse and
  subtraction, enforce No-AI-Slop Manifesto standards, and generate a compact
  Attention-Optimized Review Brief. Use before opening a PR or handing work to a
  teammate. Don't use for editing features directly (use factory-plan) or running
  tests (use factory-verify).
---

# Anti-Slop Review (`/anti-slop-review`)

Slop is asymmetric: generating 1,000 lines costs almost nothing, while human review attention remains constant. Never pass AI output to a human without taking responsibility for its quality and readability.

## Steps

1. **Classify the stakes**:
   - **Prototype / Spike**: Verify isolation (branch or feature flag) and confirm it answers the product question without polluting core modules.
   - **Core / Long-Lived Codebase**: Enforce full anti-slop review below.
2. **Run quantitative diff & slop audit**:
   ```bash
   python3 ../../scripts/slop_metrics.py --diff --json
   ```
   Check net lines added vs deleted, complexity warnings, duplication, and new dependencies.
3. **Perform the Subtraction & Judgment Audit** (see [Manifesto Checklist](./references/manifesto-checklist.md)):
   - Did the change **subtract** dead code/workarounds, or only append another layer?
   - Did it reuse existing repo helpers and libraries (`LibraryDesignBench` check)?
   - Are there any unverified claims, placeholder `TODO`s, or speculative defensive code?
   - If you spot remediable slop, fix it before presenting to the human.
4. **Emit an Attention-Optimized Review Brief** (keep under ~25 lines):
   - **Intent & Outcome**: 1–2 sentences on *why* and *what outcome* this achieves.
   - **Net Diff Shape**: files touched, `+added / -deleted`, new deps (if any).
   - **Where Human Judgment Matters**: highlight the 1–3 irreversible or high-alpha spots (schema, API shape, UX edge case) for human focus.
   - **Verification & AI Disclosure**: exact checks run after final edit + clear note on AI-assisted parts reviewed.
   - **Decisions Saved Nearby**: link to any ADR/doc updated alongside the code (Rule 10).
