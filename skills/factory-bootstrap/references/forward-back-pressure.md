# Forward Pressure & Backpressure Recipes (`agy` CLI)

Based on Rules 1 and 11 from *"12 Rules for a Software Factory That Doesn't Ship Slop"*:

## Forward Pressure (Automated Work Intake)

Use non-interactive `agy -p` with structured output to turn tracked issues or production incidents into reviewed PR drafts rather than raw stack traces:

```bash
# Triage an incident or issue into a bounded fix proposal (run in sandbox)
agy -p --sandbox --mode auto --output-format json \
  "Investigate incident #1234 from ./logs/error.json. Follow /factory-plan, apply minimal fix, run /anti-slop-lint and /factory-verify, and summarize with /anti-slop-review."
```

For CI pipelines or issue bots that require machine-parseable verdicts:

```bash
agy -p --output-format stream-json --json-schema ./verify-schema.json \
  "Run /anti-slop-review on HEAD~1..HEAD and report pass/fail with findings."
```

## Backpressure Stack (Agent Hill-Climbing Before Human Review)

Layer checks from fastest/cheapest to slowest/deepest:

1. **Compiler / Typechecker**: `tsc --noEmit`, `pyright`, `mypy`, `cargo check`
2. **Anti-Slop Linters**: `oxlint`, `eslint` (`anti-slop`), `ruff`, `../../scripts/slop_metrics.py --diff`
3. **Unit & Integration Tests**: `pytest`, `vitest`, `go test ./...`
4. **Runtime Smoke Probes**: local server + `curl`, CLI golden runs, or browser screenshot checks
5. **Agentic Pre-Review**: `/anti-slop-review` diff audit before requesting human attention
