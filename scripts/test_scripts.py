#!/usr/bin/env python3
"""Unit tests for slop_metrics.py and hook_gate.py."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import hook_gate
import slop_metrics


class SlopMetricsTests(unittest.TestCase):
    def test_python_antipatterns_detected(self) -> None:
        bad_py = '''
def complex_fn(a, b, c, d, e):
    if a:
        for i in range(10):
            if b:
                if c:
                    if d:
                        if e:
                            return "%s" % i
    try:
        return 1
    except Exception:
        pass
'''
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "bad.py"
            target.write_text(bad_py, encoding="utf-8")
            report = slop_metrics.analyze_files([target], root, slop_metrics.Thresholds(max_cc=5, max_nesting=4), False)
            rules = {f["rule"] for f in report["findings"]}
            self.assertIn("py-high-complexity", rules)
            self.assertIn("py-deep-nesting", rules)
            self.assertIn("py-percent-format", rules)
            self.assertIn("py-swallowed-except", rules)
            self.assertGreater(report["errors"], 0)

    def test_python_duplicate_functions_detected(self) -> None:
        dup_py = '''
def alpha(x):
    y = x + 1
    z = y * 2
    return z

def beta(x):
    y = x + 1
    z = y * 2
    return z
'''
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "dup.py"
            target.write_text(dup_py, encoding="utf-8")
            report = slop_metrics.analyze_files([target], root, slop_metrics.Thresholds(), False)
            rules = {f["rule"] for f in report["findings"]}
            self.assertIn("py-duplicate-function", rules)

    def test_ts_antipatterns_detected_and_clean_passes(self) -> None:
        bad_ts = '''
// @ts-ignore
const x = value as any;
try { risky(); } catch (e) {}
'''
        clean_ts = '''
export function add(a: number, b: number): number {
  return a + b;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad = root / "bad.ts"
            good = root / "good.ts"
            bad.write_text(bad_ts, encoding="utf-8")
            good.write_text(clean_ts, encoding="utf-8")

            bad_rep = slop_metrics.analyze_files([bad], root, slop_metrics.Thresholds(), False)
            bad_rules = {f["rule"] for f in bad_rep["findings"]}
            self.assertIn("ts-as-any", bad_rules)
            self.assertIn("js-empty-catch", bad_rules)

            good_rep = slop_metrics.analyze_files([good], root, slop_metrics.Thresholds(), False)
            self.assertEqual(good_rep["errors"], 0)
            self.assertEqual(good_rep["warnings"], 0)


class HookGateTests(unittest.TestCase):
    def test_stop_guard_respects_continuation_active(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = hook_gate.handle_payload(
                {
                    "hookEventName": "Stop",
                    "cwd": tmp,
                    "continuationActive": True,
                    "terminationReason": "NO_TOOL_CALL",
                }
            )
            self.assertEqual(res, {})

    def test_stop_gate_flags_dirty_git_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
            (root / "bad.ts").write_text("const v = x as any;\n", encoding="utf-8")
            res = hook_gate.handle_payload(
                {
                    "hookEventName": "Stop",
                    "cwd": str(root),
                    "continuationActive": False,
                    "terminationReason": "NO_TOOL_CALL",
                }
            )
            self.assertEqual(res.get("decision"), "continue")
            self.assertIn("ts-as-any", res.get("reason", ""))

    def test_post_tool_use_never_clobbers_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            f = root / "bad.ts"
            f.write_text("const v = x as any;\n", encoding="utf-8")
            scratch_parent = root / "artifacts"
            res = hook_gate.handle_payload(
                {
                    "hookEventName": "PostToolUse",
                    "cwd": str(root),
                    "artifactDirectoryPath": str(scratch_parent),
                    "toolCall": {"name": "write_file", "args": {"Path": str(f)}},
                }
            )
            self.assertEqual(res, {})
            status_file = scratch_parent / "scratch" / ".slop_hook_last.json"
            self.assertTrue(status_file.is_file())
            data = json.loads(status_file.read_text(encoding="utf-8"))
            self.assertEqual(data["errors"], 1)


if __name__ == "__main__":
    unittest.main()
