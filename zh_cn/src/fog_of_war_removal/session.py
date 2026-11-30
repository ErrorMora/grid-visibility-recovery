"""Publish complete grid views and reject work based on stale snapshots."""

from dataclasses import dataclass
from threading import Lock

from .grid import Grid, GridView, GridViewCache, ViewMode


@dataclass(frozen=True, slots=True)
class SessionSnapshot:
    revision: int
    grid: Grid
    mode: ViewMode
    view: GridView


class Session:
    """Manage one scenario and its current view mode."""

    def __init__(self, grid: Grid) -> None:
        self._cache = GridViewCache()
        self._lock = Lock()
        mode = ViewMode.BASELINE
        self._current = SessionSnapshot(0, grid, mode, self._cache.render(grid, mode))

    def snapshot(self) -> SessionSnapshot:
        with self._lock:
            return self._current

    def set_mode(self, mode: ViewMode) -> SessionSnapshot:
        with self._lock:
            if mode is self._current.mode:
                return self._current
            return self._publish(self._current.grid, mode)

    def commit_grid(self, grid: Grid, *, expected_revision: int) -> bool:
        """Publish work derived from the given revision if it is still current."""
        with self._lock:
            if expected_revision != self._current.revision:
                return False
            self._publish(grid, self._current.mode)
            return True

    def reset(self, grid: Grid) -> SessionSnapshot:
        """Start a baseline view and invalidate work from the previous revision."""
        with self._lock:
            return self._publish(grid, ViewMode.BASELINE)

    def _publish(self, grid: Grid, mode: ViewMode) -> SessionSnapshot:
        view = self._cache.render(grid, mode)
        snapshot = SessionSnapshot(self._current.revision + 1, grid, mode, view)
        self._current = snapshot
        return snapshot
