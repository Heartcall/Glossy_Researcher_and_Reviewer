import dataclasses
import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from frozen_detector import FrozenDetectorSpec, build_cycles  # noqa: E402
from multi_identity import (  # noqa: E402
    assemble_local_system,
    cycle_signature,
    groups_from_cycles,
    oracle_cameras_for_identity,
)
from noise_aware_gate import GateCalibration  # noqa: E402


def spec():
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


def detector_output():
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
    return build_cycles(images, masks, spec())


def gate_calibration():
    return GateCalibration(
        parameter_std=(0.10, 0.20, 0.20, 1.0, 1.0, 1.0),
        parameter_units=("m", "1", "1", "m^-1", "m^-1", "m^-1"),
        angular_noise_covariance=((1e-4, 0.0), (0.0, 1e-4)),
        rank_relative_tolerance=1e-9,
        max_condition=1e10,
        min_absolute_information=1e-8,
        threshold_source="G0b_preregistered_mechanism_v1",
    )


def grouped_detector_output():
    result = detector_output()
    theta = np.array([0.10, 0.05, -0.04, 0.30, 0.06, -0.20])
    uv_sets = (
        np.array([[-0.45, -0.30], [-0.10, 0.35], [0.30, -0.08]]),
        np.array([[-0.36, 0.18], [0.12, 0.42], [0.42, -0.24]]),
        np.array([[-0.28, -0.40], [0.08, 0.12], [0.36, 0.34]]),
    )
    anchors = (
        np.array([0.20, -0.10, 0.9746794344808963]),
        np.array([-0.18, 0.16, 0.9707728879609278]),
        np.array([0.08, 0.24, 0.9674709297958259]),
    )
    ownership = {}
    geometry = {}
    anchor_by_signature = {}
    for cycle, uv, anchor in zip(result.cycles, uv_sets, anchors):
        anchor = anchor / np.linalg.norm(anchor)
        cameras = oracle_cameras_for_identity(theta, uv, anchor, distance=3.0)
        signature = cycle_signature(cycle)
        anchor_by_signature[signature] = tuple(anchor)
        for node, point_uv, camera in zip(cycle.nodes, uv, cameras):
            key = (node.view, node.point_index)
            ownership[key] = "patch_A"
            geometry[key] = (tuple(point_uv), tuple(camera))
    grouping = groups_from_cycles(
        result.cycles, ownership, geometry, anchor_by_signature
    )
    return theta, result, grouping


class MultiIdentityLocalSystemTests(unittest.TestCase):
    def test_single_triplet_rank_cap_four_cannot_pass_six_parameter_gate(self):
        theta, _, grouping = grouped_detector_output()

        single = assemble_local_system(
            grouping.groups_by_owner["patch_A"][:1],
            theta,
            gate_calibration(),
            cauchy_scale=0.25,
        )

        self.assertEqual(single["theoretical_rank_cap"], 4)
        self.assertLessEqual(single["numerical_rank"], 4)
        self.assertFalse(single["gate_pass"])
        self.assertEqual(single["reason"], "insufficient_residual_subspace")

    def test_actual_cycle_builder_output_feeds_complementary_joint_gate(self):
        theta, detector, grouping = grouped_detector_output()

        joint = assemble_local_system(
            grouping.groups_by_owner["patch_A"],
            theta,
            gate_calibration(),
            cauchy_scale=0.25,
        )

        self.assertEqual(len(detector.cycles), 3)
        self.assertEqual(joint["number_of_identities"], 3)
        self.assertEqual(joint["local_owner"], "patch_A")
        self.assertEqual(joint["jacobian"].shape, (18, 6))
        self.assertEqual(joint["theoretical_rank_cap"], 6)
        self.assertEqual(joint["numerical_rank"], 6)
        self.assertTrue(joint["gate_pass"])
        self.assertEqual(
            [record["projector_rank"] for record in joint["per_identity"]],
            [4, 4, 4],
        )
        self.assertEqual(
            len({tuple(record["anchor"]) for record in joint["per_identity"]}), 3
        )

    def test_detached_ownership_deduplicates_repeats_and_rejects_conflicts(self):
        theta, detector, grouping = grouped_detector_output()
        first, second = detector.cycles[:2]
        base_group = grouping.groups_by_owner["patch_A"][0]
        ownership = {}
        geometry = {}
        anchors = {}
        for cycle in (first, second):
            signature = cycle_signature(cycle)
            anchors[signature] = tuple(
                grouping.groups_by_owner["patch_A"][cycle.nodes[0].point_index].anchor
            )
            for index, node in enumerate(cycle.nodes):
                observation = grouping.groups_by_owner["patch_A"][
                    cycle.nodes[0].point_index
                ].observations[index]
                key = (node.view, node.point_index)
                ownership[key] = "patch_A"
                geometry[key] = (observation.uv, observation.camera)
        ownership[(second.nodes[2].view, second.nodes[2].point_index)] = "patch_B"

        audited = groups_from_cycles((first, first, second), ownership, geometry, anchors)

        self.assertEqual(audited.repeat_cycle_count, 1)
        self.assertEqual(audited.conflicting_owner_count, 1)
        self.assertEqual(len(audited.groups_by_owner["patch_A"]), 1)
        self.assertEqual(audited.ownership_mode, "detached_precomputed_patch_id")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            base_group.confidence = 0.0

        empty = assemble_local_system((), theta, gate_calibration(), cauchy_scale=0.25)
        self.assertEqual(empty["fallback"], "skip_rtc_keep_surface_terms")
        self.assertEqual(empty["reason"], "no_identity_groups")


if __name__ == "__main__":
    unittest.main()
