import json
import unittest
from pathlib import Path
from unittest.mock import patch

from fog_of_war_removal import Cell, Grid, ViewMode, project_grid
from fog_of_war_removal.grid import GridViewCache


class GridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parent / "fixtures" / "small_scenario.json"
        with path.open(encoding="utf-8") as file:
            scenario = json.load(file)
        cls.grid = Grid(
            tuple(tuple(Cell(**cell) for cell in row) for row in scenario["cells"])
        )
        cls.expected = {
            mode: tuple(tuple(row) for row in rows)
            for mode, rows in scenario["expected"].items()
        }

    def test_projects_the_expected_values_for_each_mode(self):
        for mode in ViewMode:
            with self.subTest(mode=mode):
                self.assertEqual(
                    project_grid(self.grid, mode), self.expected[mode.value]
                )

    def test_cache_recomputes_for_policy_changes_without_cell_updates(self):
        cache = GridViewCache()
        with patch("fog_of_war_removal.grid.project_grid", wraps=project_grid) as render:
            baseline = cache.render(self.grid, ViewMode.BASELINE)
            self.assertIs(cache.render(self.grid, ViewMode.BASELINE), baseline)
            self.assertEqual(render.call_count, 1)

            inspection = cache.render(self.grid, ViewMode.INSPECTION)
            self.assertEqual(inspection, self.expected["inspection"])
            self.assertEqual(cache.render(self.grid, ViewMode.BASELINE), baseline)
            self.assertEqual(render.call_count, 3)

    def test_cache_recomputes_for_new_input_in_the_same_mode(self):
        cache = GridViewCache()
        baseline = cache.render(self.grid, ViewMode.BASELINE)
        updated = self.grid.with_cell(0, 1, Cell(55, covered=True))
        self.assertEqual(cache.render(updated, ViewMode.BASELINE)[0][1], 55)
        self.assertIsNone(baseline[0][1])
        self.assertEqual(self.grid.rows[0][1], Cell(28, covered=False))

    def test_rejects_empty_or_ragged_grids_and_out_of_range_positions(self):
        with self.assertRaises(ValueError):
            Grid(())
        with self.assertRaises(ValueError):
            Grid(((Cell(1, True),), ()))
        for position in [(-1, 0), (0, -1), (2, 0), (0, 3)]:
            with self.subTest(position=position):
                with self.assertRaises(IndexError):
                    self.grid.with_cell(*position, Cell(1, True))
