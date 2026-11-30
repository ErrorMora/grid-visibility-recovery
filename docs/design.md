# Design and Regression Cases

The source consumes synthetic readings and coverage flags. Each cell has an integer value and a flag indicating whether a survey covered it. Inspection changes which values appear in the projection. The input grid has the same contents in both modes.

## Project the latest input

A grid owns immutable rows of cells. The view is a tuple of rows containing integers and `None`, where `None` denotes a cell the baseline policy masks. A session holds a cache keyed by grid snapshot identity and view mode. Changing either input produces a new projection. The one-entry cache keeps lookup and invalidation constant-size. Projection traverses the grid once.

A minimal failure case is a fixed grid with one uncovered cell. A cache keyed only by the grid would return a masked value after entering inspection. The regression test switches modes on the same grid and checks the full output in each mode. A second test commits a reading during inspection and checks that the latest value remains present after returning to baseline.

## Track entity lifetimes

The registry assigns a fresh generation on every successful creation. Updates and removals must match both the entity ID and its active generation. IDs and generations are scoped to the registry instance. Returned entity states are immutable snapshots.

The regression case creates an entity, removes it, and creates another entity with the same ID. A delayed update and a delayed removal from the first lifetime both return `False`. The test checks the second entity's identity and its visibility.

## Publish completed transitions

The session derives a proposed view before replacing the current snapshot. A projection error leaves the previous grid, mode, view, and revision intact. A caller doing deferred work captures the current revision and passes it back through `commit_grid`. A committed transition invalidates pending results from earlier revisions. Reset always advances the revision, including when it reuses the grid, and selects the baseline policy.

A lock protects the revision check and publication as one operation. This gives two writers using the same revision one possible successful commit. Projection runs under the same lock, which keeps the implementation simple for small grids and blocks concurrent readers during the projection. Revisions are scoped to the session instance.

The regression tests force a projection error, attempt to commit stale results after reset, and submit concurrent updates based on the same revision. The entity registry and grid session expose separate APIs, so callers can choose how to coordinate them.

## Scenario interruption and recovery

A reported integration case involves a view that stops updating after an abrupt position change or a change in movement state. This report is a lead for future reproduction. The current regression suite verifies scenario reset and stale-update rejection with synthetic data.

To rebuild the view after an interruption, pass the current grid to `session.reset(grid)`. The reset returns the view to baseline mode and rejects pending updates from earlier revisions. Inspection mode can be selected again once the new baseline is available.

## Verification

All 12 regression tests passed on Windows with Python 3.13.9 using the source-tree command in the README. The suite covers policy-only cache invalidation, updates during inspection, reused entity IDs, failed transitions, scenario reset, and competing commits.
