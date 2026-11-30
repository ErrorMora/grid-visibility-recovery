# Fog of War Removal

[简体中文](README_CN.md)

A Python library for inspecting synthetic grid data. It derives two views from the same data, tracks entity lifetimes, and keeps a consistent view when an update fails or a scenario resets.

## How the model works

| Module | Responsibility |
| --- | --- |
| `grid` | Store immutable rows of cells. The baseline view shows cells with coverage. The inspection view shows every value. A one-entry cache uses both the grid snapshot and the view mode. |
| `entities` | Create and remove named entities. A generation number distinguishes successive entities that reuse the same ID. |
| `session` | Publish an immutable snapshot with its grid, view, mode, and revision. Reject a pending grid update if its revision is stale. |

## State recovery example

Imagine a map with a visible marker at point A. Inspection reveals the masked area, and the marker moves to point B while inspection is active. Returning to the baseline view masks the same area again. The marker stays at B.

The grid below represents the marker's new position by changing the upper-left value from `12` to `42`. A dash marks a masked cell.

```mermaid
flowchart LR
  baseline["Baseline view<br/>12 · — · 31<br/>— · 16 · —"]
  inspection["Inspection mode<br/>12 · 28 · 31<br/>7 · 16 · 40"]
  updated["Update one cell<br/>42 · 28 · 31<br/>7 · 16 · 40"]
  restored["Return to baseline<br/>42 · — · 31<br/>— · 16 · —"]
  baseline --> inspection --> updated --> restored
```

## Use the API

```python
from fog_of_war_removal import Cell, Grid, Session, ViewMode

session = Session(Grid(((Cell(7, True), Cell(9, False)),)))
assert session.snapshot().view == ((7, None),)
assert session.set_mode(ViewMode.INSPECTION).view == ((7, 9),)
```

## Run the tests

Python 3.10 or newer is required. The tests use `unittest` and can run directly from the source tree.

Run these commands from the project root in Windows PowerShell.

```powershell
$env:PYTHONPATH = (Resolve-Path src).Path
python -B -m unittest discover -s tests -v
```

For a POSIX shell, use the equivalent command below.

```sh
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

To install the library as a Python package, run `python -m pip install .` from the root directory. The library has no runtime dependencies. Building the package uses setuptools.

[Design and regression cases](docs/design.md) explains the state model and how to reproduce its failure cases. [Maintenance skills](skills/) contains the workflows for changing the visibility policy, entity handling, and recovery behavior.

## Install the maintenance skills

Use the [English skills](skills/) at the repository root by default. The [Chinese translations](zh_cn/skills/) share the same skill names. Choose one language for each installation.

When giving an AI assistant this repository link, you can use this prompt:

> Install the three English skills from this repository's root `skills/` directory. Use the current contents of `skills/visibility-grid/`, `skills/entity-lifecycle/`, and `skills/state-recovery/`. Install one copy of each skill.
