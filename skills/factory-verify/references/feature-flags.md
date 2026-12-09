# Feature Flags & Safe Rollout Checklist

Rules 7 & 8 (*Slop is a tool when isolated* + *Give models feature flags & experimentation*):

1. **Isolate unproven ideas**: Put speculative features, UX experiments, or agent-built prototypes behind a feature flag (PostHog, Statsig, LaunchDarkly, or config toggle) or separate branch before touching core flows.
2. **Verify both states**: Test the application with the flag **OFF** (zero regression to existing behavior) and **ON** (experiment behaves cleanly and fails safely).
3. **Measure outcomes, not output**: Define the product or performance signal that decides whether the experiment graduates or gets deleted.
4. **Schedule flag subtraction**: Every temporary flag needs an owner and a removal trigger so dead flags do not compound into permanent conditional slop.
