# No AI Slop Manifesto Pre-Handoff Checklist

Distilled from `https://slopmanifesto.com` (Rule 12):

## Core Values
- **Outcomes** over output (shipped user value > LOC or PR count)
- **Understanding** over speed (keep system mental model intact)
- **Own thinking** over model's first draft
- **Better work** over easier work
- **Improving the system** over patching the output

## Mandatory Pre-Send Checks
- [ ] **Effort balance**: Did I spend at least enough review effort so the recipient spends less effort reading than I spent verifying?
- [ ] **Subtraction check**: Can any new helper, wrapper, branch, or doc paragraph be deleted without losing clarity?
- [ ] **Prior-art & reuse**: No existing repository function or dependency was silently reimplemented.
- [ ] **Explicit AI disclosure**: When sharing generated PRs, plans, or messages, make AI assistance clear and confirm I checked every critical claim.
- [ ] **No unverified assertions**: Every test, command, file path, and metric reported was directly observed after the final edit.
