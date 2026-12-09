#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="quick"
TARGET="."
DIFF_FLAG=""
JSON_FLAG=""
STRICT_FLAG=""

usage() {
  cat <<'EOF'
Usage: check_slop.sh [options] [target_dir]

Unified deterministic backpressure runner combining slop_metrics.py with
available repository linters and typecheckers.

Options:
  --mode quick|full   quick runs slop_metrics only (default); full also runs repo linters/typecheckers
  --diff              Restrict slop_metrics to git-modified/untracked files and diff bloat
  --json              Pass --json to slop_metrics (quick mode)
  --strict            Fail on warnings as well as errors
  -h, --help          Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)
      MODE="${2:-}"
      shift 2
      ;;
    --diff)
      DIFF_FLAG="--diff"
      shift
      ;;
    --json)
      JSON_FLAG="--json"
      shift
      ;;
    --strict)
      STRICT_FLAG="--strict"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
    *)
      TARGET="$1"
      shift
      ;;
  esac
done

if [[ "$MODE" != "quick" && "$MODE" != "full" ]]; then
  echo "Invalid --mode '$MODE'. Expected 'quick' or 'full'." >&2
  exit 2
fi

TARGET_ABS="$(cd "$TARGET" && pwd)"
EXIT_CODE=0

if ! python3 "$SCRIPT_DIR/slop_metrics.py" --cwd "$TARGET_ABS" $DIFF_FLAG $JSON_FLAG $STRICT_FLAG; then
  EXIT_CODE=1
fi

if [[ "$MODE" == "full" ]]; then
  cd "$TARGET_ABS"
  if command -v ruff >/dev/null 2>&1 && compgen -G "*.py" >/dev/null 2>&1 || find . -maxdepth 3 -name "*.py" -not -path "*/.*" | grep -q .; then
    echo "--- Running ruff check ---"
    ruff check . || EXIT_CODE=1
  fi
  if [[ -f "tsconfig.json" ]] && command -v npx >/dev/null 2>&1; then
    if npx --no-install tsc --version >/dev/null 2>&1; then
      echo "--- Running tsc --noEmit ---"
      npx --no-install tsc --noEmit || EXIT_CODE=1
    fi
    if npx --no-install oxlint --version >/dev/null 2>&1; then
      echo "--- Running oxlint ---"
      npx --no-install oxlint . || EXIT_CODE=1
    elif npx --no-install eslint --version >/dev/null 2>&1; then
      echo "--- Running eslint ---"
      npx --no-install eslint . || EXIT_CODE=1
    fi
  fi
fi

exit "$EXIT_CODE"
