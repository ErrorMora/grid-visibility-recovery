---
name: entity-lifecycle
description: Model and test display behavior across entity creation, updates, removal, and identifier reuse in a synthetic simulation.
---

# Entity Lifecycle

Treat a displayed entity as a lifetime. If fixture IDs can be reused, pair the ID with a generation or use an ID that is unique per creation.

## Workflow

1. Define creation, update, removal, and scenario reset events. Define which events end a lifetime and which only change its display state.
2. Derive display records from the currently live entities. Match delayed updates to the lifetime that issued them when the event source permits out-of-order delivery.
3. Apply the active view policy to each new entity. Use the same path for objects present at startup and objects created later.
4. Clear derived display records when a lifetime ends. A recreated entity must start from its current inputs even when it carries the same fixture ID.

## Verification

- Create, hide, reveal, and remove an entity in a deterministic run.
- Add two entities consecutively and verify that display rules apply to each.
- Reuse an ID after removal, then replay a late update from the previous generation and verify that the new entity retains its state.
- Reset the scenario with live entities and verify the resulting display contains only the new scenario.
