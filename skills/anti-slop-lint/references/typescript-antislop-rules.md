# TypeScript / JavaScript Anti-Slop Rules

Inspired by Dylan Mulroy's `anti-slop` (Oxlint/ESLint) and Factory's ESLint ruleset (Rule 6):

| Pattern | Why Models Emit It | Fix |
|---|---|---|
| `as any`, `@ts-ignore`, `@ts-nocheck` | Forces typecheck to pass without modeling actual shapes | Use `unknown` + type guards or fix generic constraints |
| Empty `catch (e) {}` | Swallows runtime errors to keep happy path running | Handle explicitly, log context, or rethrow typed error |
| Single-use trivial wrappers | Additive bias inflates call stacks across checkpoints | Inline or consolidate into existing module helper |
| Unnecessary barrel re-export bloat | Obscures dependency graph and causes circular imports | Import from concrete module boundaries |
| Blanket `eslint-disable` | Bypasses deterministic backpressure | Fix root cause; if truly exceptional, disable specific rule + comment why |
| Deeply nested `if/else` chains | Incremental feature patches appended onto existing functions | Invert conditions with early returns or lookup maps |

## Recommended Repo Tooling

If the repository uses JS/TS, check for and install fast deterministic linters:
- `oxlint` (supports custom JS/TS anti-slop rules at native speed)
- `eslint` with strict `@typescript-eslint/no-explicit-any`, `complexity`, and `max-depth`
- `tsc --noEmit` on every edit cycle
