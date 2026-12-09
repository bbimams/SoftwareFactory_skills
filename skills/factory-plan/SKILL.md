---
name: factory-plan
description: >-
  Calibrates planning depth using Expected Pain (likelihood of future change
  times cost to reverse), enforces codebase reuse discovery, and keeps
  decisions near code. Use before implementing non-trivial features or schema
  changes. Don't use for visual HTML mockups (use show-me) or reviewing diffs
  (use anti-slop-review).
---

# Factory Plan (`/factory-plan`)

Unattended models optimize for passing today's tests while leaving tomorrow's feature harder to build. Plan proportionally to **Expected Pain** before writing code.

## Steps

1. **Score Expected Pain**:
   `Expected Pain = P(needs to change later) × Cost(to reverse later)`
   - Consult [Expected Pain Matrix](./references/expected-pain-matrix.md) to pick the right tier:
     - **Low pain** (button color, isolated copy, throwaway prototype behind a flag): skip heavy specs; implement and verify quickly.
     - **Medium pain** (new endpoint, UI flow, non-breaking module): write a 5–10 bullet alignment note covering files, interfaces, and test plan.
     - **High pain** (DB schema, persisted file/API format, auth, shared core abstraction): produce a full plan, check alternatives, and get human approval before editing.
2. **Explore Prior Art & Prevent Reinvention (`LibraryDesignBench` defense)**:
   - Search the repo for existing helpers, domain types, and patterns covering this problem.
   - Check project dependencies (`package.json`, `pyproject.toml`, etc.) so you **reuse** installed libraries instead of writing custom clones.
3. **Design for Evolution & Subtraction**:
   - Identify any existing abstraction that will break under this change; plan to consolidate or delete old paths rather than stacking a workaround.
   - Explicitly list **what will be deleted or simplified**.
4. **Align Visually if UI or Architecture Is Ambiguous**:
   - For layout, state machines, or multi-option trade-offs, invoke `/show-me` before coding.
5. **Leverage Antigravity CLI Session Controls**:
   - Use `/plan` (or `agy --mode plan`) for high-pain work.
   - After exploration finishes, recommend `/compact` before execution to keep the build context clean.
   - For uncertain architecture choices, recommend `/fork` to test one spike without polluting the main session.
6. **Keep Decisions Near the Code**:
   - Record non-obvious trade-offs in a concise ADR/doc or PR description inside the repo rather than leaving rationale trapped in chat history.
