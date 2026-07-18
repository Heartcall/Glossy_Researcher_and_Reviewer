import dataclasses
import inspect
import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from frozen_detector import (  # noqa: E402
    CalibratedCycle,
    FrozenDetectorSpec,
    GraphBuildResult,
    ObservationNode,
    build_cycles,
    evaluate_detector,
)


def detector_spec() -> FrozenDetectorSpec:
    return FrozenDetectorSpec(
        patch_size=5,
        color_space="linear_rgb",
        mask_source="frozen_observation_mask_v1",
        sampling_stride=1,
        block_size=2,
        top_k=1,
        min_similarity=0.8,
        min_margin=0.1,
        calibrator_family="logistic_2_parameter",
        calibrator_slope=8.0,
        calibrator_intercept=-6.0,
        calibrator_training_split="synthetic_train_v1",
        calibrator_freeze_id="before_g0b",
        accept_threshold=0.8,
    )


def three_identity_images():
    images = {}
    masks = {}
    centers = [(3, 3), (3, 8), (3, 13)]
    colors = np.eye(3)
    for view in ("v0", "v1", "v2"):
        image = np.zeros((7, 17, 3), dtype=float)
        mask = np.zeros((7, 17), dtype=bool)
        for (y, x), color in zip(centers, colors):
            image[y - 2 : y + 3, x - 2 : x + 3] = color
            mask[y, x] = True
        images[view] = image
        masks[view] = mask
    return images, masks


class FrozenObservationDetectorTests(unittest.TestCase):
    def test_public_builder_is_observation_only_and_spec_is_immutable(self):
        spec = detector_spec()
        self.assertEqual(
            set(inspect.signature(build_cycles).parameters),
            {"images_by_view", "reflection_masks_by_view", "spec"},
        )
        with self.assertRaises(dataclasses.FrozenInstanceError):
            spec.calibrator_slope = 0.0
        self.assertEqual(spec.patch_size, 5)
        self.assertEqual(spec.color_space, "linear_rgb")
        self.assertEqual(spec.mask_source, "frozen_observation_mask_v1")
        self.assertEqual(spec.calibrator_training_split, "synthetic_train_v1")

    def test_bounded_mutual_candidates_and_adjacency_join_are_deterministic(self):
        images, masks = three_identity_images()
        result = build_cycles(images, masks, detector_spec())

        self.assertEqual(result.point_counts, {"v0": 3, "v1": 3, "v2": 3})
        self.assertEqual(result.edge_counts, {"v0->v1": 3, "v1->v2": 3, "v2->v0": 3})
        self.assertEqual(len(result.cycles), 3)
        self.assertEqual(
            {tuple(node.point_index for node in cycle.nodes) for cycle in result.cycles},
            {(0, 0, 0), (1, 1, 1), (2, 2, 2)},
        )
        expected_probability = 1.0 / (1.0 + np.exp(-2.0))
        np.testing.assert_allclose(
            [cycle.probability for cycle in result.cycles], expected_probability
        )
        self.assertLessEqual(result.maximum_similarity_block_elements, 2 * 3)
        self.assertEqual(result.join_strategy, "adjacency_cycle_join")

    def test_proposal_acceptance_and_gt_coverage_use_different_denominators(self):
        nodes = tuple(ObservationNode(f"v{i}", 0, 3, 3) for i in range(3))
        result = GraphBuildResult(
            points_by_view={},
            cycles=(
                CalibratedCycle(nodes, 0.95, 0.95),
                CalibratedCycle(nodes, 0.90, 0.90),
                CalibratedCycle(nodes, 0.20, 0.20),
            ),
            edge_counts={},
            maximum_similarity_block_elements=0,
            join_strategy="adjacency_cycle_join",
            detector_signature="frozen_test",
        )
        truth = {
            "v0": {0: "A"},
            "v1": {0: "A"},
            "v2": {0: "A"},
        }

        metrics = evaluate_detector(
            result, truth, gt_eligible_opportunities=5, accept_threshold=0.8
        )

        self.assertAlmostEqual(metrics["proposal_acceptance_rate"], 2.0 / 3.0)
        self.assertAlmostEqual(metrics["accepted_correct_gt_coverage"], 2.0 / 5.0)
        self.assertAlmostEqual(metrics["precision"], 1.0)

    def test_reject_all_cannot_game_gt_coverage_or_precision_denominator(self):
        images, masks = three_identity_images()
        result = build_cycles(images, masks, detector_spec())
        truth = {
            view: {0: "A", 1: "B", 2: "C"} for view in ("v0", "v1", "v2")
        }

        metrics = evaluate_detector(
            result, truth, gt_eligible_opportunities=3, accept_threshold=1.1
        )

        self.assertEqual(metrics["accepted_count"], 0)
        self.assertEqual(metrics["proposal_acceptance_rate"], 0.0)
        self.assertEqual(metrics["accepted_correct_gt_coverage"], 0.0)
        self.assertEqual(metrics["precision"], 0.0)


if __name__ == "__main__":
    unittest.main()
