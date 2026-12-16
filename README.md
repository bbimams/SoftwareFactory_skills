# SoftwareFactory Skills — Anti-Slop Plugin for Antigravity CLI (`agy`)

![SoftwareFactory Skills Banner](assets/banner.png)

> Turn **"12 Rules for a Software Factory That Doesn't Ship Slop"** ([Dex Horthy, AI Engineer Code Summit 2026](https://www.youtube.com/watch?v=-NFMsM2y0Vk)) and the **[No AI Slop Manifesto](https://slopmanifesto.com)** into concrete **Antigravity CLI (`agy`) skills, behavioral rules, deterministic linters, and lifecycle hooks**.

---

## Why This Exists

Frontier coding agents can pass today's tests while quietly leaving tomorrow's feature harder to build. On **SlopCodeBench**, models average ~15–16% across multi-checkpoint codebase evolution as cyclomatic complexity, duplication, swallowed errors, and reinvented utilities (`LibraryDesignBench`) accumulate.

This repository packages all 12 rules into a native **Antigravity Plugin** (`software-factory-anti-slop`) so `agy` plans proportionally to change cost, aligns visually before building, runs deterministic backpressure before asking for human review, and compounds mistakes into permanent guardrails.

![Software Factory Loop](assets/factory-loop.png)

```mermaid
flowchart LR
    FP["Forward Pressure\n(Issues, Incidents, Specs)"] --> P["/factory-plan\n& /show-me"]
    P --> B["Build & Reuse\n(AGENTS.md invariants)"]
    B --> L["/anti-slop-lint\n(AST + Linters + Diff)"]
    L --> V["/factory-verify\n(Tests, curl, Browser)"]
    V -- "Fail -> Hill-climb" --> B
    V -- "Pass" --> R["/anti-slop-review\n(Attention Brief)"]
    R --> H["Human Judgment"]
    H -- "Mistake x2" --> C["/compound-eval\n(New Rule / Test)"]
    C --> L
```

---

## Quick Install (`agy` CLI)

### Option 1: Install from GitHub (Once Pushed)

```bash
agy plugin install https://github.com/bbimams/SoftwareFactory_skills
```

### Option 2: Install from Local Clone

```bash
git clone https://github.com/bbimams/SoftwareFactory_skills.git
agy plugin install ./SoftwareFactory_skills
```

### Option 3: Share with Your Team via Workspace Config (`.agents/plugins.json`)

Add to your project's `.agents/plugins.json`:

```json
{
  "entries": [
    {
      "path": "./path/to/SoftwareFactory_skills"
    }
  ]
}
```

### Verify Installation

```bash
agy plugin list --json
```

Inside an interactive `agy` session, run `/skills reload` (or start a new session) and type `/` to see all eight slash commands.

---

## Included Skills (Slash Commands)

| Slash Command | Video Rules Covered | What It Does |
|---|---|---|
| `/factory-bootstrap` | Rules 1, 11 | Audits a repo and codifies domain invariants, verification commands, and `agy -p` intake recipes. |
| `/factory-plan` | Rules 2, 3, 10 | Calibrates planning depth via `Expected Pain = P(change) × Cost(reverse)`, enforces library reuse, and keeps ADRs near code. |
| `/show-me` | Rule 4 | Generates self-contained HTML mockups, comparison tables, or Mermaid diagrams instead of walls of text. |
| `/anti-slop-lint` | Rules 2, 6 | Runs `check_slop.sh` + `slop_metrics.py` (Python AST complexity/duplication/format + TS `as any`/empty catch + diff bloat) + repo linters. |
| `/factory-verify` | Rules 1, 5, 8 | Executes real runtime checks (tests, `curl`, CLI probes, browser screenshots) and feature-flag safety checks. |
| `/anti-slop-review` | Rules 10, 12 | Runs pre-handoff subtraction audit, verifies AI disclosure, and writes a 1-screen Attention-Optimized Review Brief. |
| `/unslop` | Rules 4, 12 | Strips AI-generated UI copy, decorative chrome, chart clutter, and optional visual surface slop (`--surface`) from web screens. |
| `/compound-eval` | Rule 9 | Converts recurring session failures or review comments into types, lint rules, regression tests, or concise repo rules. |

Plus always-on lightweight invariants in [`rules/AGENTS.md`](rules/AGENTS.md) and opt-in lifecycle gates in [`hooks.json`](hooks.json).

---

## Ready-to-Use Prompts

### Interactive `agy` Session Workflow

```text
/factory-bootstrap Inspect this repository, ask me about any missing invariants, and set up our verification loop.
```

```text
/factory-plan Add webhook signature verification and persistence for billing events. Score expected pain first and show what existing libraries we should reuse.
```

```text
/show-me Render an interactive HTML mockup for the new API key rotation flow with Default, Empty, and Error states before writing production code.
```

```text
/anti-slop-lint Check all modified files for complexity, duplication, swallowed errors, or TS/Python slop and refactor any findings.
```

```text
/factory-verify Run the test suite, curl the local endpoints with valid and invalid payloads, and report observed outputs only.
```

```text
/anti-slop-review Audit my current git diff for additive bloat, check what can be subtracted, and produce an Attention-Optimized Review Brief.
```

```text
/unslop Clean up AI-generated copy, decorative chrome, and chart clutter in src/components/Dashboard.tsx. Pass --surface for spacing, weight, and alignment cleanup.
```

```text
/compound-eval The agent reinvented our retry helper twice this week. Encode a permanent lint/test guardrail so it cannot happen again.
```

### Headless Forward Pressure (`agy -p`)

```bash
agy -p --sandbox --mode auto --output-format json \
  "Triage issue #42. Use /factory-plan, implement the minimal fix, pass /anti-slop-lint and /factory-verify, and output /anti-slop-review."
```

See [Prompts, Install & Team Setup Guide](docs/prompts-and-install.md) for more recipes.

---

## Deterministic Analyzer & Hooks

Run the standalone analyzer in any repository:

```bash
python3 scripts/slop_metrics.py --diff .
bash scripts/check_slop.sh --mode full --diff .
```

`hooks.json` ships with `"enabled": false` so quick prototypes are never slowed down. To enable automatic `PostToolUse` and `Stop` backpressure gates, set `"enabled": true` in [`hooks.json`](hooks.json). See [Hooks & CI Integration](docs/hooks-and-ci.md).

---

## Documentation

- [12 Rules Deep-Dive Mapping](docs/12-rules-mapping.md)
- [Prompts, Install & Team Setup Guide](docs/prompts-and-install.md)
- [Hooks & CI Integration](docs/hooks-and-ci.md)
- [Contributing](CONTRIBUTING.md)

---

## Credits & References

- **Talk**: [12 Rules for a Software Factory That Doesn't Ship Slop](https://www.youtube.com/watch?v=-NFMsM2y0Vk) — Dex Horthy (Factory / HumanLayer), AI Engineer Code Summit 2026 ([Official Talk Page](https://ai.engineer/talks/-NFMsM2y0Vk-12-rules-software-factory-that-doesnt-ship))
- **Manifesto**: [No AI Slop: A Manifesto](https://slopmanifesto.com)
- **Benchmarks & Tooling Referenced**: [SlopCodeBench](https://scbench.ai), [LibraryDesignBench](https://ldbench.com), [`humanlayer/skills` (`show-me`)](https://github.com/humanlayer/skills), Dylan Mulroy's `anti-slop`
