---
name: state-recovery
description: Design and validate recoverable view controls for a synthetic application. Use for enable and disable transitions, failed updates, reset behavior, or deterministic regression checks.
---

# State Recovery

Track view mode separately from application readiness when the interface supports restarting a scenario. Define what the operator sees on success, failure, and reset.

## Workflow

1. Record the expected state and visible output before each transition. A useful fixture sequence is baseline, inspection, input update, reset, and return to baseline.
2. If an update has multiple steps, publish success after the derived view is ready. On failure, retain or reconstruct the last consistent view and surface the failure.
3. Bind pending work to its scenario revision when updates run asynchronously. A reset invalidates pending work for the previous scenario.
4. Report the last completed transition and the observed output. Record which transitions the test executed so separate runs are easy to distinguish from a continuous sequence.

## Verification

- Trigger a failure during an update and assert both the view and the status indicator.
- Repeat enable and disable and check that the application returns to the same baseline for the same inputs.
- Reset while inspection is active and verify that the application stays ready with baseline output.
- Complete an old deferred update after reset and verify that the current view remains intact.
