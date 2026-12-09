# Python SlopCodeBench Quality Rules

Derived from **SlopCodeBench** (`scbench.ai`, Rule 2 & Rule 6) metrics for long-horizon codebase maintainability:

| Metric / Rule | Slop Failure Mode | Target Threshold |
|---|---|---|
| `cc_max` / `cc_normalized` | Monolithic functions absorbing every new checkpoint via `if/elif` chains | Cyclomatic complexity <= 12 per function |
| `max_nesting_depth` | Deeply nested loops/conditionals making control flow unreadable | Nesting depth <= 4 |
| `lines_per_symbol` | `main.py` / handler functions ballooning past maintainable size | <= 60 lines per function |
| `cloned_pct` | Copy-pasting helpers across modules instead of centralizing | 0 duplicated multi-statement function bodies |
| `py-bare-except` / `py-swallowed-except` | `except:` or `except Exception: pass` hiding failures | Catch specific exceptions; propagate or surface context |
| `py-percent-format` | LLM regression emitting Python-2 style `"%s" % x` | Use Python 3 f-strings (`f"{x}"`) |
| Library reinvention (`LibraryDesignBench`) | Rewriting CLI arg parsing, HTTP retries, schema checks inline | Use stdlib (`argparse`, `pathlib`, `dataclasses`) or repo deps |

## Recommended Repo Tooling

- `ruff check` with `C90` (McCabe complexity), `B` (bugbear), `UP` (pyupgrade / f-strings), `SIM` (simplify)
- `pyright` or `mypy --strict` for boundary types
