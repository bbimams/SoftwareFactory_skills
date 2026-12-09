# Contributing

Contributions that strengthen deterministic backpressure without bloating agent context are welcome.

## Guidelines

1. **Follow Antigravity Size Budgets**:
   - Keep each `SKILL.md` under 500 lines and under 24,000 bytes.
   - Keep YAML `description` fields concise (~1–3 sentences) and include explicit negative triggers (`Don't use for...`).
   - Offload detailed reference tables to `skills/<name>/references/` (one level deep).
   - Keep `rules/AGENTS.md` minimal; encode mechanical checks in `scripts/` rather than adding prose rules.
2. **Test Every Script Change**:
   ```bash
   python3 -m unittest scripts/test_scripts.py -v
   bash scripts/check_slop.sh --mode quick .
   ```
3. **Eat Your Own Dogfood**:
   Run `/anti-slop-lint` and `/anti-slop-review` on your own changes before opening a PR.
