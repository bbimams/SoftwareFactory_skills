# Expected Pain Calibration Matrix

Rule 3 (*Plan around the cost of changing your mind*):

`Expected Pain = P(change later) × Cost(to reverse later)`

| Change Type | Reversal Cost | Required Planning Depth | Human Alignment Needed |
|---|---|---|---|
| UI styling, copy, isolated component tweak | Low (minutes) | 1–2 sentence intent check | Inspect visual result after build |
| Throwaway prototype / experiment behind feature flag | Low (delete flag/branch) | Scope boundary + kill criteria | Confirm experiment hypothesis |
| New service module, endpoint, CLI subcommand | Medium (hours) | Short file/interface/test plan | Quick plan sign-off |
| Shared core abstraction / library interface | High (days, ripple edits) | Prior-art scan + interface contract + subtraction plan | Explicit plan approval |
| Database schema, migration, wire/file format, auth | Very High (data backfill / downtime) | Full spec + migration/rollback plan + invariant tests | Mandatory human review before implementation |
