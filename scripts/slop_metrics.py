#!/usr/bin/env python3
"""Static anti-slop and code-erosion analyzer inspired by SlopCodeBench and Anti-Slop.

Checks Python AST quality metrics (cyclomatic complexity, nesting depth, function size,
legacy `%` string formatting, swallowed exceptions, duplicated functions), TypeScript/JS
low-evidence patterns (`as any`, `@ts-ignore`, empty `catch`, `eslint-disable`), and
git-diff additive bloat.
"""

from __future__ import annotations

import argparse
import ast
from collections import defaultdict
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Iterable


DEFAULT_IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".next",
    ".turbo",
}

TS_JS_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs"}
PY_EXTS = {".py"}
MARKER_WORDS = tuple(
    "".join(parts) for parts in (("TO", "DO"), ("FIX", "ME"), ("XX", "X"), ("PLACE", "HOLDER"))
)
MARKER_RE = re.compile(r"\b(?:" + "|".join(MARKER_WORDS) + r")\b")
BRANCH_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.With,
    ast.AsyncWith,
    ast.IfExp,
    ast.Assert,
)
NESTING_NODES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try)


@dataclass
class Finding:
    file: str
    line: int
    rule: str
    severity: str  # "error" | "warn"
    message: str


@dataclass
class Thresholds:
    max_cc: int = 12
    max_nesting: int = 4
    max_func_lines: int = 60
    max_net_lines: int = 400


def _git_changed_files(cwd: Path) -> list[Path]:
    """Return existing modified/untracked files from git status relative to cwd."""
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return []
    if res.returncode != 0:
        return []

    paths: list[Path] = []
    for raw in res.stdout.splitlines():
        if len(raw) < 4 or "D" in raw[:2]:
            continue
        rel = raw[3:].split(" -> ")[-1].strip().strip('"')
        candidate = cwd / rel
        if candidate.is_file():
            paths.append(candidate)
    return paths


def _git_diff_stats(cwd: Path) -> tuple[int, int]:
    """Return (added_lines, deleted_lines) across staged and unstaged changes."""
    added = 0
    deleted = 0
    for args in (["git", "diff", "--numstat"], ["git", "diff", "--cached", "--numstat"]):
        try:
            res = subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=False)
        except OSError:
            continue
        if res.returncode != 0:
            continue
        for line in res.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
                added += int(parts[0])
                deleted += int(parts[1])
    return added, deleted


def _walk_supported_files(directory: Path) -> Iterable[Path]:
    """Yield supported source files under `directory`, skipping ignored folders."""
    for item in sorted(directory.rglob("*")):
        if item.is_file() and not any(part in DEFAULT_IGNORE_DIRS for part in item.parts):
            yield item


def _iter_source_files(targets: list[Path], cwd: Path) -> list[Path]:
    """Expand files and directories into deduplicated supported source files."""
    seen: set[Path] = set()
    files: list[Path] = []
    supported = PY_EXTS | TS_JS_EXTS

    def add_if_valid(p: Path) -> None:
        resolved = p.resolve()
        if resolved not in seen and p.suffix in supported:
            seen.add(resolved)
            files.append(p)

    for target in targets:
        p = target if target.is_absolute() else (cwd / target)
        if p.is_file():
            add_if_valid(p)
        elif p.is_dir():
            for item in _walk_supported_files(p):
                add_if_valid(item)
    return files


def _node_branch_weight(node: ast.AST) -> int:
    """Return the cyclomatic complexity increment contributed by one AST node."""
    if isinstance(node, BRANCH_NODES):
        return 1
    if isinstance(node, ast.BoolOp):
        return max(0, len(node.values) - 1)
    if isinstance(node, ast.comprehension):
        return 1 + len(node.ifs)
    if hasattr(ast, "Match") and isinstance(node, ast.Match):
        return max(0, len(node.cases) - 1)
    return 0


def _cyclomatic_complexity(node: ast.AST) -> int:
    """Compute McCabe-style cyclomatic complexity for a Python function AST."""
    return 1 + sum(_node_branch_weight(child) for child in ast.walk(node))


def _max_nesting(node: ast.AST, depth: int = 0) -> int:
    """Compute maximum control-flow nesting depth inside a Python function."""
    best = depth
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        next_depth = depth + 1 if isinstance(child, NESTING_NODES) else depth
        best = max(best, _max_nesting(child, next_depth))
    return best


def _normalized_body_hash(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Create a structural AST signature ignoring function name and docstrings."""
    body = list(fn.body)
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    if len(body) < 3:
        return ""
    return "|".join(ast.dump(stmt, annotate_fields=False) for stmt in body)


def _is_swallowed_handler(handler: ast.ExceptHandler) -> bool:
    """Return True if an except block silently swallows errors (`pass` / `...`)."""
    if len(handler.body) != 1:
        return False
    stmt = handler.body[0]
    if isinstance(stmt, ast.Pass):
        return True
    return isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and stmt.value.value is ...


def _check_python_function(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    display_path: str,
    thresholds: Thresholds,
    body_hashes: dict[str, list[tuple[str, int, str]]],
) -> list[Finding]:
    """Evaluate complexity, nesting, length, and duplication hash for one Python function."""
    findings: list[Finding] = []
    end_line = getattr(node, "end_lineno", node.lineno) or node.lineno
    fn_lines = end_line - node.lineno + 1
    cc = _cyclomatic_complexity(node)
    nesting = _max_nesting(node)

    if cc > thresholds.max_cc:
        findings.append(
            Finding(display_path, node.lineno, "py-high-complexity", "warn", f"Function `{node.name}` cyclomatic complexity is {cc} (limit {thresholds.max_cc}).")
        )
    if nesting > thresholds.max_nesting:
        findings.append(
            Finding(display_path, node.lineno, "py-deep-nesting", "warn", f"Function `{node.name}` nesting depth is {nesting} (limit {thresholds.max_nesting}).")
        )
    if fn_lines > thresholds.max_func_lines:
        findings.append(
            Finding(display_path, node.lineno, "py-long-function", "warn", f"Function `{node.name}` is {fn_lines} lines (limit {thresholds.max_func_lines}); split or simplify.")
        )

    sig = _normalized_body_hash(node)
    if sig:
        body_hashes[sig].append((display_path, node.lineno, node.name))
    return findings


def _check_python_statement(node: ast.AST, display_path: str) -> Finding | None:
    """Check non-function Python AST nodes for bare/swallowed exceptions and `%` formatting."""
    if isinstance(node, ast.ExceptHandler):
        if node.type is None:
            return Finding(display_path, node.lineno, "py-bare-except", "error", "Bare `except:` hides failures; catch specific exceptions.")
        if _is_swallowed_handler(node):
            return Finding(display_path, node.lineno, "py-swallowed-except", "error", "Swallowed exception (`pass`/`...`) hides bugs.")
    elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        if (
            isinstance(node.left, ast.Constant)
            and isinstance(node.left.value, str)
            and re.search(r"%[sdfrx]", node.left.value)
        ):
            return Finding(display_path, node.lineno, "py-percent-format", "warn", "Legacy `%` string formatting detected; use f-strings in Python 3.")
    return None


def analyze_python(path: Path, display_path: str, thresholds: Thresholds) -> tuple[list[Finding], dict[str, list[tuple[str, int, str]]]]:
    """Analyze a Python file for SlopCodeBench metrics and anti-patterns."""
    findings: list[Finding] = []
    body_hashes: dict[str, list[tuple[str, int, str]]] = defaultdict(list)

    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=display_path)
    except (OSError, UnicodeDecodeError, SyntaxError) as exc:
        findings.append(
            Finding(display_path, getattr(exc, "lineno", 1) or 1, "py-parse-error", "error", f"Parse error: {exc}")
        )
        return findings, body_hashes

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            findings.extend(_check_python_function(node, display_path, thresholds, body_hashes))
        else:
            finding = _check_python_statement(node, display_path)
            if finding is not None:
                findings.append(finding)

    return findings, body_hashes


TS_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    ("ts-as-any", "error", re.compile(r"\bas\s+any\b"), "Avoid `as any`; narrow or type the value properly."),
    ("ts-explicit-any", "warn", re.compile(r":\s*any\b"), "Avoid explicit `: any`; define a concrete type or `unknown`."),
    ("js-empty-catch", "error", re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}"), "Empty `catch` block swallows errors silently."),
]

TS_DIRECTIVE_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    ("ts-ignore", "error", re.compile(r"@ts-(?:ignore|nocheck)\b"), "Avoid `@ts-ignore` / `@ts-nocheck`; fix the underlying type error."),
    ("js-eslint-disable-all", "warn", re.compile(r"eslint-disable(?:-next-line)?\s*$"), "Blanket `eslint-disable` hides lint issues; fix the code or specify rule + reason."),
]

TS_STR_RE = re.compile(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`")
TS_COMMENT_RE = re.compile(r"//[^\n]*|/\*[\s\S]*?\*/")


def _blank_preserving_newlines(match: re.Match[str]) -> str:
    """Replace matched text with spaces while keeping line breaks intact."""
    return "".join("\n" if ch == "\n" else " " for ch in match.group(0))


def _scan_ts_rules(lines: list[str], rules: list[tuple[str, str, re.Pattern[str], str]], display_path: str) -> list[Finding]:
    """Run a list of regex rules against line-numbered TS/JS text."""
    findings: list[Finding] = []
    for idx, line in enumerate(lines, start=1):
        for rule_id, sev, pattern, msg in rules:
            if pattern.search(line):
                findings.append(Finding(display_path, idx, rule_id, sev, msg))
    return findings


def analyze_ts_js(path: Path, display_path: str, thresholds: Thresholds) -> list[Finding]:
    """Analyze TypeScript/JavaScript files for anti-slop patterns."""
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [Finding(display_path, 1, "ts-read-error", "error", f"Read error: {exc}")]

    no_strings = TS_STR_RE.sub(_blank_preserving_newlines, source)
    code_only = TS_COMMENT_RE.sub(_blank_preserving_newlines, no_strings)

    findings = _scan_ts_rules(no_strings.splitlines(), TS_DIRECTIVE_RULES, display_path)
    code_lines = code_only.splitlines()
    findings.extend(_scan_ts_rules(code_lines, TS_RULES, display_path))

    brace_depth = 0
    max_depth_seen = 0
    max_depth_line = 1
    for idx, line in enumerate(code_lines, start=1):
        brace_depth += line.count("{") - line.count("}")
        if brace_depth > max_depth_seen:
            max_depth_seen = brace_depth
            max_depth_line = idx

    if max_depth_seen > thresholds.max_nesting + 2:
        findings.append(
            Finding(display_path, max_depth_line, "ts-deep-nesting", "warn", f"Brace nesting reaches depth {max_depth_seen}; extract helper functions or use early returns.")
        )
    return findings


def analyze_generic_markers(path: Path, display_path: str) -> list[Finding]:
    """Flag placeholder stubs left behind by partial implementations."""
    findings: list[Finding] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return findings
    for idx, line in enumerate(lines, start=1):
        if MARKER_RE.search(line):
            findings.append(
                Finding(display_path, idx, "slop-placeholder", "warn", "Placeholder marker left in code.")
            )
    return findings


def _display_path(path: Path, cwd: Path) -> str:
    """Format `path` relative to `cwd` when possible."""
    try:
        return str(path.resolve().relative_to(cwd.resolve()))
    except ValueError:
        return str(path)


def _duplicate_findings(all_py_hashes: dict[str, list[tuple[str, int, str]]]) -> list[Finding]:
    """Convert duplicate Python function AST buckets into Finding entries."""
    findings: list[Finding] = []
    for locs in all_py_hashes.values():
        if len(locs) < 2:
            continue
        first_file, first_line, first_name = locs[0]
        for dup_file, dup_line, dup_name in locs[1:]:
            findings.append(
                Finding(
                    dup_file,
                    dup_line,
                    "py-duplicate-function",
                    "warn",
                    f"Function `{dup_name}` duplicates `{first_name}` ({first_file}:{first_line}); consolidate shared logic.",
                )
            )
    return findings


def _diff_bloat_findings(cwd: Path, thresholds: Thresholds) -> tuple[int, int, list[Finding]]:
    """Measure git diff net line growth and return any additive-bloat finding."""
    added, deleted = _git_diff_stats(cwd)
    net = added - deleted
    if net > thresholds.max_net_lines and deleted < max(10, added // 20):
        return added, deleted, [
            Finding(
                "<git-diff>",
                1,
                "diff-additive-bloat",
                "warn",
                f"Diff adds {added} lines and deletes only {deleted} (net +{net}). Check for duplication or unpruned dead code.",
            )
        ]
    return added, deleted, []


def analyze_files(files: Iterable[Path], cwd: Path, thresholds: Thresholds, check_diff_bloat: bool) -> dict[str, object]:
    """Run all checks on `files` and return a structured report dictionary."""
    findings: list[Finding] = []
    all_py_hashes: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    checked_count = 0

    for f in files:
        checked_count += 1
        display = _display_path(f, cwd)
        if f.suffix in PY_EXTS:
            py_findings, hashes = analyze_python(f, display, thresholds)
            findings.extend(py_findings)
            for sig, locs in hashes.items():
                all_py_hashes[sig].extend(locs)
        elif f.suffix in TS_JS_EXTS:
            findings.extend(analyze_ts_js(f, display, thresholds))
        findings.extend(analyze_generic_markers(f, display))

    findings.extend(_duplicate_findings(all_py_hashes))

    added, deleted = (0, 0)
    if check_diff_bloat:
        added, deleted, bloat_findings = _diff_bloat_findings(cwd, thresholds)
        findings.extend(bloat_findings)

    errors = sum(1 for item in findings if item.severity == "error")
    warnings = sum(1 for item in findings if item.severity == "warn")
    return {
        "files_checked": checked_count,
        "diff_added": added,
        "diff_deleted": deleted,
        "errors": errors,
        "warnings": warnings,
        "findings": [asdict(item) for item in findings],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze Python/TS/JS files for AI-slop and code-erosion metrics.")
    parser.add_argument("paths", nargs="*", help="Files or directories to check (defaults to `.` or git dirty files with --diff).")
    parser.add_argument("--cwd", default=".", help="Workspace root directory.")
    parser.add_argument("--diff", action="store_true", help="Check only git-modified/untracked files and diff bloat.")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors.")
    parser.add_argument("--max-cc", type=int, default=12, help="Max cyclomatic complexity per Python function (default: 12).")
    parser.add_argument("--max-nesting", type=int, default=4, help="Max nesting depth (default: 4).")
    parser.add_argument("--max-func-lines", type=int, default=60, help="Max lines per Python function (default: 60).")
    parser.add_argument("--max-net-lines", type=int, default=400, help="Net added lines threshold for bloat warning (default: 400).")
    args = parser.parse_args(argv)

    cwd = Path(args.cwd).resolve()
    thresholds = Thresholds(
        max_cc=args.max_cc,
        max_nesting=args.max_nesting,
        max_func_lines=args.max_func_lines,
        max_net_lines=args.max_net_lines,
    )

    if args.paths:
        files = _iter_source_files([Path(p) for p in args.paths], cwd)
    elif args.diff:
        files = _iter_source_files(_git_changed_files(cwd), cwd)
    else:
        files = _iter_source_files([cwd], cwd)

    report = analyze_files(files, cwd, thresholds, check_diff_bloat=args.diff)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"Checked {report['files_checked']} file(s): "
            f"{report['errors']} error(s), {report['warnings']} warning(s)"
        )
        for item in report["findings"]:
            print(f"[{item['severity'].upper()}] {item['file']}:{item['line']} ({item['rule']}) {item['message']}")

    if report["errors"] > 0 or (args.strict and report["warnings"] > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
