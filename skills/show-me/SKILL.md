---
name: show-me
description: >-
  Turns plans, architecture options, diffs, and UI proposals into visual HTML
  mockups, comparison tables, or Mermaid diagrams so humans align fast without
  reading walls of text. Use when reviewing UI layouts, multi-option trade-offs,
  or system flows. Don't use for running tests (use factory-verify) or static
  linting (use anti-slop-lint).
---

# Show Me (`/show-me`)

Humans evolved to process visual structure instantaneously, not 10-page prose specs. Use this skill to align with human judgment *before* spending tokens building the wrong thing.

## Decision Tree: Pick the Right Visual Format

- **Comparing 2+ options, schemas, or migration paths** -> Compact Markdown comparison table (max 5 columns, clear recommendation row).
- **Explaining control flow, state transitions, or service boundaries** -> Mermaid diagram (`flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`).
- **Proposing a UI, dashboard, workflow, or multi-state screen** -> Self-contained single-file HTML mockup built from [mockup-template.html](./resources/mockup-template.html).

## Steps for HTML Mockups

1. Read [mockup-template.html](./resources/mockup-template.html) for the clean dark/light responsive shell.
2. Write the self-contained mockup to the artifact directory (or `docs/mockups/<name>.html` if repo-tracked) with:
   - Interactive state toggles (e.g., *Empty*, *Loading*, *Populated*, *Error*) so edge cases are visible before implementation.
   - Real domain copy and realistic data lengths—no `Lorem ipsum`.
   - Zero external CDN dependencies so it renders offline in any browser.
3. Present the exact clickable `file://` path (and offer `open <path>` on macOS if helpful) plus 3 concise decision questions for the human reviewer.

## Anti-Slop Rules for Visuals

- Never generate a prose wall alongside a visual—let the diagram/table/mockup carry the detail.
- Highlight the **1–3 irreversible or high-pain decisions** on screen so human attention goes straight to what matters.
