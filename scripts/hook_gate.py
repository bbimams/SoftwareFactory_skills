#!/usr/bin/env python3
"""Antigravity CLI hooks.json adapter for PostToolUse and Stop anti-slop gates.

Follows Antigravity's strict camelCase protojson contract:
- Reads JSON payload from stdin (`hookEventName`, `cwd`, `toolCall`,
  `continuationActive`, `terminationReason`, `artifactDirectoryPath`).
- Emits valid camelCase JSON to stdout (`{}` to pass, or `{"decision": "continue", "reason": "..."}`
  on Stop when high-severity anti-slop errors exist in modified files).
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from slop_metrics import Thresholds, _git_changed_files, _iter_source_files, analyze_files


def _handle_post_tool_use(payload: dict, cwd: Path) -> dict:
    """Record quick anti-slop diagnostics for an edited file without altering tool output."""
    tool_args = (payload.get("toolCall") or {}).get("args") or {}
    target_path = tool_args.get("Path") or tool_args.get("path")
    scratch = payload.get("artifactDirectoryPath")
    if not target_path or not scratch:
        return {}

    files = _iter_source_files([Path(target_path)], cwd)
    if not files:
        return {}

    report = analyze_files(files, cwd, Thresholds(), check_diff_bloat=False)
    if not report["findings"]:
        return {}

    try:
        scratch_dir = Path(scratch) / "scratch"
        scratch_dir.mkdir(parents=True, exist_ok=True)
        (scratch_dir / ".slop_hook_last.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    except OSError as exc:
        print(f"hook_gate: failed writing status: {exc}", file=sys.stderr)
    return {}


def _handle_stop(payload: dict, cwd: Path) -> dict:
    """Gate Stop turns when high-severity slop errors remain in modified files."""
    if payload.get("continuationActive"):
        return {}
    if payload.get("terminationReason") not in ("NO_TOOL_CALL", ""):
        return {}

    changed = _iter_source_files(_git_changed_files(cwd), cwd)
    if not changed:
        return {}

    report = analyze_files(changed, cwd, Thresholds(), check_diff_bloat=True)
    errors = [f for f in report["findings"] if f["severity"] == "error"]
    if not errors:
        return {}

    preview = "; ".join(f"{e['file']}:{e['line']} [{e['rule']}]" for e in errors[:5])
    return {
        "decision": "continue",
        "reason": (
            f"Anti-slop Stop gate found {len(errors)} error(s) in modified files ({preview}). "
            "Fix these deterministic issues or run `/anti-slop-lint` before completing."
        ),
    }


def handle_payload(payload: dict) -> dict:
    """Process one Antigravity hook stdin payload and return strict protojson output."""
    event = payload.get("hookEventName", "")
    cwd = Path(payload.get("cwd") or ".").resolve()

    if event == "PostToolUse":
        return _handle_post_tool_use(payload, cwd)
    if event == "Stop":
        return _handle_stop(payload, cwd)
    return {}


def main() -> int:
    try:
        raw = sys.stdin.read().strip()
        payload = json.loads(raw) if raw else {}
    except (OSError, json.JSONDecodeError) as exc:
        print(f"hook_gate: invalid stdin payload: {exc}", file=sys.stderr)
        print("{}")
        return 0

    print(json.dumps(handle_payload(payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
