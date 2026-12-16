# Prompts, Installation & Team Setup Guide

## 1. Installation Commands

### Install from GitHub

```bash
agy plugin install https://github.com/bbimams/SoftwareFactory_skills
```

### Install from a Local Clone

```bash
git clone https://github.com/bbimams/SoftwareFactory_skills.git
agy plugin install ./SoftwareFactory_skills
```

### Verify Plugin & Manage State

```bash
# Inspect loaded plugin and bundled skills
agy plugin list --json

# Temporarily disable or re-enable without uninstalling
agy plugin disable software-factory-anti-slop
agy plugin enable software-factory-anti-slop

# Uninstall
agy plugin uninstall software-factory-anti-slop
```

### Team-Wide Project Registration (`.agents/plugins.json`)

Commit `.agents/plugins.json` at the root of a project repository so every teammate's `agy` session loads the plugin automatically:

```json
{
  "entries": [
    {
      "path": "../SoftwareFactory_skills"
    }
  ]
}
```

Or copy specific skills into `<project>/.agents/skills/` if you only want standalone skills without plugin rules/hooks.

---

## 2. Copy-Paste Prompt Library

### A. New Repository Onboarding

```text
/factory-bootstrap Inspect this repository's build, lint, and test setup. Ask me 2-4 questions about domain invariants we must protect, then create our .agents/AGENTS.md and verification command.
```

### B. Feature Planning (Expected Pain + Reuse)

```text
/factory-plan We need to add rate limiting to the public API. Score Expected Pain, search existing dependencies and helpers so we don't reinvent anything, and align on the schema/interface before editing.
```

### C. Visual Alignment Before Coding

```text
/show-me Show me an interactive HTML mockup of the billing settings page (Default, Empty, Error states) and list the 3 key product/UX decisions I need to confirm.
```

### D. Deterministic Backpressure After Coding

```text
/anti-slop-lint Run full static anti-slop checks on our git diff. Fix any complexity, duplication, swallowed error, or `as any` findings cleanly without adding lint-disable comments.
```

```text
/factory-verify Run the unit tests and start the server locally to probe the new endpoints with curl. Report only directly observed outputs after your final edit.
```

### E. Pre-PR Human Handoff

```text
/anti-slop-review Audit our current branch against main. Check what code or helpers can be subtracted, verify all checks, and write a concise Attention-Optimized Review Brief.
```

### F. UI Copy & Surface Cleanup

```text
/unslop Clean up AI-generated UI copy, eyebrows, stateless badges, and chart clutter in src/pages/Billing.tsx. Use --plan to preview first or --surface to include visual polish.
```

### G. Turn Repeated Mistakes into Guardrails

```text
/compound-eval Review the last 5 commits and the mistakes we fixed during review. Turn the recurring pattern into a deterministic lint rule or regression test.
```

### H. Headless Forward-Pressure Automation (`agy -p`)

```bash
# Incident-to-PR draft (run in sandboxed auto mode with JSON output)
agy -p --sandbox --mode auto --output-format json \
  "Read ./incident.json. Use /factory-plan to diagnose root cause, implement the minimal fix, pass /anti-slop-lint and /factory-verify, and produce an /anti-slop-review brief."
```

```bash
# CI PR gate check
agy -p --output-format text \
  "Run /anti-slop-lint on the current git diff and exit with a clear summary of blocking errors vs warnings."
```
