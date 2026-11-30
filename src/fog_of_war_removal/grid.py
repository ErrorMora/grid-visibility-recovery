"""Project immutable grid data through a visibility policy."""

from dataclasses import dataclass
from enum import Enum


class ViewMode(Enum):
    BASELINE = "baseline"
    INSPECTION = "inspection"


GridView = tuple[tuple[int | None, ...], ...]


@dataclass(frozen=True, slots=True)
class Cell:
    value: int
    covered: bool


@dataclass(frozen=True, slots=True)
class Grid:
    rows: tuple[tuple[Cell, ...], ...]

    def __post_init__(self) -> None:
        rows = tuple(tuple(row) for row in self.rows)
        if not rows or not rows[0]:
            raise ValueError("grid must contain at least one cell")
        width = len(rows[0])
        if any(len(row) != width for row in rows):
            raise ValueError("grid rows must have the same width")
        if any(not isinstance(cell, Cell) for row in rows for cell in row):
            raise TypeError("grid entries must be Cell instances")
        object.__setattr__(self, "rows", rows)

    def with_cell(self, row: int, column: int, cell: Cell) -> "Grid":
        """Return a new snapshot with the cell at a zero-based position replaced."""
        if not 0 <= row < len(self.rows) or not 0 <= column < len(self.rows[0]):
            raise IndexError("cell position is outside the grid")
        current_row = self.rows[row]
        updated_row = current_row[:column] + (cell,) + current_row[column + 1 :]
        return Grid(self.rows[:row] + (updated_row,) + self.rows[row + 1 :])


def project_grid(grid: Grid, mode: ViewMode) -> GridView:
    """Return cell values, using None where the baseline policy masks a cell."""
    if not isinstance(mode, ViewMode):
        raise TypeError("mode must be a ViewMode")
    inspect = mode is ViewMode.INSPECTION
    return tuple(
        tuple(cell.value if inspect or cell.covered else None for cell in row)
        for row in grid.rows
    )


class GridViewCache:
    """Memoize one projection for the owning session."""

    def __init__(self) -> None:
        self._entry: tuple[Grid, ViewMode, GridView] | None = None

    def render(self, grid: Grid, mode: ViewMode) -> GridView:
        if self._entry is not None:
            cached_grid, cached_mode, cached_view = self._entry
            if cached_grid is grid and cached_mode is mode:
                return cached_view

        view = project_grid(grid, mode)
        self._entry = (grid, mode, view)
        return view
