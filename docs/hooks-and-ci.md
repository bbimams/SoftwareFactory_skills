# Lifecycle Hooks & CI Integration

## Antigravity CLI Lifecycle Hooks (`hooks.json`)

[`hooks.json`](../hooks.json) sits directly at the plugin root (required for native Antigravity plugins) and ships with `"enabled": false` by default so experimental prototyping (Rule 7) stays friction-free.

### What Each Hook Does

1. **`anti-slop-post-edit` (`PostToolUse` on `write_file|edit_file`)**
   - Runs `scripts/hook_gate.py` against the edited file.
   - Writes findings to `<artifactDirectoryPath>/scratch/.slop_hook_last.json` and emits `{}` on stdout so it never overwrites the tool result.
2. **`anti-slop-stop-gate` (`Stop`)**
   - Guards against infinite loops by checking `continuationActive` and `terminationReason == "NO_TOOL_CALL"`.
   - Scans git-dirty files in `cwd` using `scripts/slop_metrics.py`.
   - If high-severity `"error"` violations exist (e.g., `as any`, `@ts-ignore`, bare `except:`, swallowed exceptions), emits `{"decision": "continue", "reason": "..."}` so the agent fixes them before returning to the user.

### Enabling Hooks

Edit `hooks.json` and change `"enabled": false` to `"enabled": true` on either or both hooks.

---

## GitHub Actions CI Integration

Pair agent-side backpressure with deterministic CI checks so slop cannot merge even if skipped locally:

```yaml
name: Anti-Slop Check
on: [pull_request]

jobs:
  anti-slop:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Run deterministic slop & complexity gate
        run: |
          bash scripts/check_slop.sh --mode quick .
```

To fail CI on warnings too, add `--strict`.
