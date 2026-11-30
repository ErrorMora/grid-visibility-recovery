---
name: visibility-grid
description: Design, implement, or debug visibility rules and cached views for synthetic grid data. Use when adding coverage states, an inspection mode, or a reversible view toggle.
---

# Visibility Grid

Model coverage as input data and render it through an explicit policy. An inspection view can reveal synthetic records while preserving the underlying coverage state.

## Workflow

1. Define the observable result for each coverage state and view mode. Start with one fixture whose expected cell values are small enough to derive by hand.
2. Use the same derivation for a full render and an incremental refresh. When the policy changes without a cell update, invalidate the affected results or rebuild the view from current inputs.
3. Keep the renderer downstream of the policy. When output is wrong, compare the input cell, derived state, cached value, and rendered result in order.
4. On disable, render the baseline policy using the latest grid. Changes that arrived during inspection should still be visible under baseline rules.

## Verification

- Assert the initial view, inspection view, and restored view against the same fixture.
- Toggle inspection without changing any cells to exercise policy-only refresh.
- Update an observed cell during inspection, then disable inspection and compare the result with a fresh baseline render.
- If there is an incremental path, compare it with the full derivation for the same event sequence.
