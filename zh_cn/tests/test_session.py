import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from fog_of_war_removal import Cell, Grid, Session, ViewMode


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.grid = Grid(((Cell(7, True), Cell(9, False)),))
        self.session = Session(self.grid)

    def test_return_to_baseline_uses_latest_grid(self):
        baseline = self.session.snapshot()
        self.assertEqual(baseline.view, ((7, None),))
        active = self.session.set_mode(ViewMode.INSPECTION)
        self.assertEqual(active.view, ((7, 9),))
        updated = active.grid.with_cell(0, 0, Cell(42, True))
        self.assertTrue(self.session.commit_grid(updated, expected_revision=active.revision))
        self.assertEqual(self.session.snapshot().view, ((42, 9),))

        restored = self.session.set_mode(ViewMode.BASELINE)
        self.assertEqual(restored.view, ((42, None),))
        self.assertIs(restored.grid, updated)
        self.assertIs(self.session.set_mode(ViewMode.BASELINE), restored)
        self.assertEqual(baseline.view, ((7, None),))

    def test_projection_failure_leaves_the_previous_snapshot_available(self):
        baseline = self.session.snapshot()
        with patch(
            "fog_of_war_removal.grid.project_grid",
            side_effect=RuntimeError("projection unavailable"),
        ):
            with self.assertRaisesRegex(RuntimeError, "projection unavailable"):
                self.session.set_mode(ViewMode.INSPECTION)

        self.assertIs(self.session.snapshot(), baseline)
        recovered = self.session.set_mode(ViewMode.INSPECTION)
        self.assertEqual(recovered.revision, baseline.revision + 1)
        self.assertEqual(recovered.view, ((7, 9),))

    def test_reset_publishes_baseline_and_rejects_late_results(self):
        prior = self.session.set_mode(ViewMode.INSPECTION)
        late_result = prior.grid.with_cell(0, 0, Cell(99, True))
        replacement = Grid(((Cell(15, False),),))
        reset = self.session.reset(replacement)

        self.assertIs(reset.mode, ViewMode.BASELINE)
        self.assertEqual(reset.view, ((None,),))
        self.assertFalse(self.session.commit_grid(late_result, expected_revision=prior.revision))
        self.assertIs(self.session.snapshot(), reset)

    def test_reset_with_identical_grid_still_invalidates_pending_work(self):
        prior = self.session.snapshot()
        reset = self.session.reset(prior.grid)

        self.assertGreater(reset.revision, prior.revision)
        self.assertFalse(self.session.commit_grid(prior.grid, expected_revision=prior.revision))

    def test_two_commits_based_on_one_revision_have_one_winner(self):
        prior = self.session.snapshot()
        barrier = Barrier(2)

        def commit(value):
            updated = prior.grid.with_cell(0, 0, Cell(value, True))
            barrier.wait(timeout=5)
            return self.session.commit_grid(updated, expected_revision=prior.revision)

        with ThreadPoolExecutor(max_workers=2) as workers:
            results = list(workers.map(commit, (21, 22)))

        self.assertEqual(results.count(True), 1)
        self.assertEqual(self.session.snapshot().revision, prior.revision + 1)
        self.assertIn(self.session.snapshot().view[0][0], (21, 22))
