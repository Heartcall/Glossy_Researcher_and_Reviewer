import inspect
import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from cycle_graph import (  # noqa: E402
    Cycle,
    CandidateRefreshSchedule,
    build_cycle_graph,
    evaluate_cycles,
    precision_recall_curve,
)


class FrozenObservationCycleTests(unittest.TestCase):
    def test_mutual_top1_builds_only_the_three_literal_identity_cycles(self):
        descriptors = {
            "v0": np.eye(3),
            "v1": np.eye(3),
            "v2": np.eye(3),
        }

        cycles = build_cycle_graph(
            descriptors, top_k=1, min_similarity=0.5, min_margin=0.1
        )

        self.assertEqual({cycle.nodes for cycle in cycles}, {(0, 0, 0), (1, 1, 1), (2, 2, 2)})
        np.testing.assert_allclose([cycle.score for cycle in cycles], np.ones(3), atol=1e-12)

    def test_constant_or_repeated_descriptors_are_rejected_by_margin(self):
        descriptors = {
            "v0": np.ones((3, 2)),
            "v1": np.ones((3, 2)),
            "v2": np.ones((3, 2)),
        }
        self.assertEqual(build_cycle_graph(descriptors, min_margin=0.05), [])

    def test_metrics_include_precision_recall_coverage_curve_and_calibration(self):
        cycles = [
            Cycle((0, 0, 0), 0.95),
            Cycle((1, 1, 1), 0.85),
            Cycle((2, 2, 3), 0.75),
            Cycle((3, 3, 3), 0.40),
        ]
        truth = {
            "v0": ["A", "B", "C", "D"],
            "v1": ["A", "B", "C", "D"],
            "v2": ["A", "B", "X", "D"],
        }

        metrics = evaluate_cycles(
            cycles, truth, accept_threshold=0.70, total_true_cycles=3, calibration_bins=2
        )
        curve = precision_recall_curve(cycles, truth, total_true_cycles=3)

        self.assertAlmostEqual(metrics["precision"], 2.0 / 3.0)
        self.assertAlmostEqual(metrics["recall"], 2.0 / 3.0)
        self.assertAlmostEqual(metrics["accepted_coverage"], 3.0 / 4.0)
        self.assertAlmostEqual(metrics["ece"], 0.2875)
        self.assertEqual(len(curve), 4)
        self.assertEqual(curve[0]["threshold"], 0.95)

    def test_public_builder_has_no_geometry_renderer_or_residual_input(self):
        names = set(inspect.signature(build_cycle_graph).parameters)
        self.assertEqual(
            names,
            {"descriptors_by_view", "top_k", "min_similarity", "min_margin"},
        )

    def test_candidate_refresh_is_periodic_and_frozen_between_updates(self):
        schedule = CandidateRefreshSchedule(period=5)
        self.assertEqual(
            [schedule.should_refresh(i) for i in range(8)],
            [True, False, False, False, False, True, False, False],
        )


if __name__ == "__main__":
    unittest.main()
