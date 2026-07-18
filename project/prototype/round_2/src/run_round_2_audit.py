"""Generate every Round-2 mechanism and integration number from executable code."""

from __future__ import annotations

import json
import platform
import time
import tracemalloc

import numpy as np

from frozen_detector import FrozenDetectorSpec, build_cycles, evaluate_detector
from multi_identity import (
    assemble_local_system,
    cycle_signature,
    groups_from_cycles,
    oracle_cameras_for_identity,
)
from noise_aware_gate import GateCalibration, evaluate_gate
from stable_rtc import (
    analytic_log_jacobian,
    center_jacobian,
    centered_rtc_objective,
    finite_difference_log_jacobian,
    forward_log_jacobian,
)
from surface_gaussian_smoke import SurfaceGaussianState, render_loss_and_gradients


def _detector_spec(block_size: int) -> FrozenDetectorSpec:
    return FrozenDetectorSpec(
        patch_size=5,
        color_space="linear_rgb",
        mask_source="frozen_observation_mask_v1",
        sampling_stride=1,
        block_size=block_size,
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


def _identity_images(number_of_identities: int) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    if not 1 <= number_of_identities <= 75:
        raise ValueError("the deterministic patch fixture supports 1..75 identities")
    width = 5 * number_of_identities + 4
    images = {}
    masks = {}
    for view in ("v0", "v1", "v2"):
        image = np.zeros((7, width, 3), dtype=float)
        mask = np.zeros((7, width), dtype=bool)
        for identity in range(number_of_identities):
            center_x = 2 + 5 * identity
            local_index = identity
            local_pixel, channel = divmod(local_index, 3)
            local_y, local_x = divmod(local_pixel, 5)
            image[1 + local_y, center_x - 2 + local_x, channel] = 1.0
            mask[3, center_x] = True
        images[view] = image
        masks[view] = mask
    return images, masks


def _joint_calibration() -> GateCalibration:
    return GateCalibration(
        parameter_std=(0.10, 0.20, 0.20, 1.0, 1.0, 1.0),
        parameter_units=("m", "1", "1", "m^-1", "m^-1", "m^-1"),
        angular_noise_covariance=((1e-4, 0.0), (0.0, 1e-4)),
        rank_relative_tolerance=1e-9,
        max_condition=1e10,
        min_absolute_information=1e-8,
        threshold_source="G0b_preregistered_mechanism_v1",
    )


def _small_g0b_fixture():
    images, masks = _identity_images(3)
    detector = build_cycles(images, masks, _detector_spec(block_size=2))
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
    for cycle, uv, anchor in zip(detector.cycles, uv_sets, anchors):
        anchor = anchor / np.linalg.norm(anchor)
        cameras = oracle_cameras_for_identity(theta, uv, anchor, distance=3.0)
        signature = cycle_signature(cycle)
        anchor_by_signature[signature] = tuple(float(value) for value in anchor)
        for node, point_uv, camera in zip(cycle.nodes, uv, cameras):
            key = (node.view, node.point_index)
            ownership[key] = "patch_A"
            geometry[key] = (
                tuple(float(value) for value in point_uv),
                tuple(float(value) for value in camera),
            )
    grouping = groups_from_cycles(
        detector.cycles, ownership, geometry, anchor_by_signature
    )
    groups = grouping.groups_by_owner["patch_A"]
    return theta, detector, grouping, groups


def _renderer_state() -> SurfaceGaussianState:
    return SurfaceGaussianState(
        positions=np.array([[0.20, -0.15, 1.20], [-0.25, 0.10, 1.80]]),
        log_scales=np.array([[-1.0, -0.5], [-0.7, -1.2]]),
        rotations=np.array([0.40, -0.30]),
        opacity_logits=np.array([0.20, -0.40]),
        surface_slopes=np.array([[0.20, -0.10], [-0.15, 0.25]]),
        material=np.array([0.80, 0.30]),
    )


def _gate_record(decision: dict[str, object]) -> dict[str, object]:
    return {
        "structural_pass": bool(decision["structural_pass"]),
        "absolute_pass": bool(decision["absolute_pass"]),
        "gate_pass": bool(decision["gate_pass"]),
        "reason": str(decision["reason"]),
        "theoretical_rank_cap": int(decision["theoretical_rank_cap"]),
        "numerical_rank": int(decision["numerical_rank"]),
        "structural_condition": float(decision["structural_condition"]),
        "minimum_absolute_information": float(decision["minimum_absolute_information"]),
        "threshold_source": str(decision["threshold_source"]),
        "parameter_scale_source": str(decision["parameter_scale_source"]),
        "noise_scale_source": str(decision["noise_scale_source"]),
    }


def _information_calibration(noise_std: float) -> GateCalibration:
    return GateCalibration(
        parameter_std=(0.01, 0.10, 0.10, 0.50, 0.50, 0.50),
        parameter_units=("m", "1", "1", "m^-1", "m^-1", "m^-1"),
        angular_noise_covariance=(
            (noise_std * noise_std, 0.0),
            (0.0, noise_std * noise_std),
        ),
        rank_relative_tolerance=1e-10,
        max_condition=100.0,
        min_absolute_information=0.10,
        threshold_source="G0a_preregistered_absolute_information_v1",
    )


def _performance_refresh():
    images, masks = _identity_images(32)
    detector = build_cycles(images, masks, _detector_spec(block_size=8))
    ownership = {}
    geometry = {}
    anchors = {}
    for identity, cycle in enumerate(detector.cycles):
        signature = cycle_signature(cycle)
        anchors[signature] = (0.0, 0.0, 1.0)
        owner = f"patch_{identity % 4}"
        for node_index, node in enumerate(cycle.nodes):
            key = (node.view, node.point_index)
            ownership[key] = owner
            geometry[key] = (
                (0.01 * identity, 0.02 * node_index),
                (0.1 * node_index, -0.05 * identity, 3.0),
            )
    grouping = groups_from_cycles(detector.cycles, ownership, geometry, anchors)
    return detector, grouping


def _graph_performance(performance_repeats: int, training_step_repeats: int) -> dict[str, object]:
    if performance_repeats <= 0 or training_step_repeats <= 0:
        raise ValueError("performance repeat counts must be positive")
    tracemalloc.start()
    detector, grouping = _performance_refresh()
    _, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    refresh_times = []
    for _ in range(performance_repeats):
        start = time.perf_counter()
        _performance_refresh()
        refresh_times.append(time.perf_counter() - start)

    state = _renderer_state()
    training_times = []
    for _ in range(training_step_repeats):
        start = time.perf_counter()
        render_loss_and_gradients(
            state, branch="low_photo", target=0.10, target_pixel=(0.05, -0.02)
        )
        training_times.append(time.perf_counter() - start)
    refresh_mean = float(np.mean(refresh_times))
    training_mean = float(np.mean(training_times))
    refresh_period = 100
    overhead_ratio = refresh_mean / (refresh_period * training_mean)
    group_sizes = sorted(
        len(groups) for groups in grouping.groups_by_owner.values()
    )
    return {
        "point_distribution": detector.point_counts,
        "edge_distribution": detector.edge_counts,
        "cycle_count": len(detector.cycles),
        "group_count": len(grouping.groups_by_owner),
        "group_size_distribution": group_sizes,
        "maximum_similarity_block_elements": detector.maximum_similarity_block_elements,
        "join_strategy": detector.join_strategy,
        "peak_memory_bytes": int(peak_memory),
        "refresh_wall_clock_mean_ms": 1000.0 * refresh_mean,
        "reference_training_step_mean_ms": 1000.0 * training_mean,
        "refresh_period_steps": refresh_period,
        "refresh_to_training_window_ratio": overhead_ratio,
        "overhead_kill_threshold": 0.10,
        "overhead_pass": overhead_ratio <= 0.10,
        "timing_scope": "bundled_numpy_cpu_smoke_not_gpu_training",
    }


def run_audit(
    performance_repeats: int = 10, training_step_repeats: int = 5
) -> dict[str, object]:
    q = np.array([0.0, 0.0, 1.0])
    analytic = analytic_log_jacobian(q, q)
    forward = forward_log_jacobian(q, q)
    finite = finite_difference_log_jacobian(q, q)
    exact_error = float(
        max(np.max(np.abs(analytic - forward)), np.max(np.abs(analytic - finite)))
    )
    blocks = np.array([[0.20, -0.10], [-0.05, 0.25], [0.10, 0.05]])
    baseline = centered_rtc_objective(blocks, 0.4, 0.8)
    shifted = centered_rtc_objective(blocks + np.array([3.0, -2.0]), 0.4, 0.8)
    raw_jacobian = np.arange(36.0).reshape(6, 6) / 20.0
    common_jacobian = np.tile(np.arange(12.0).reshape(2, 6) / 11.0, (3, 1))

    information_jacobian = np.vstack((np.eye(6), np.eye(6)))
    strong = evaluate_gate(
        information_jacobian, 6, _information_calibration(0.01)
    )
    weak = evaluate_gate(
        1e-3 * information_jacobian, 6, _information_calibration(0.01)
    )
    higher_noise = evaluate_gate(
        information_jacobian, 6, _information_calibration(0.10)
    )

    theta, detector, grouping, groups = _small_g0b_fixture()
    single = assemble_local_system(groups[:1], theta, _joint_calibration(), 0.25)
    joint = assemble_local_system(groups, theta, _joint_calibration(), 0.25)
    truth = {
        view: {0: "A", 1: "B", 2: "C"} for view in ("v0", "v1", "v2")
    }
    accepted_metrics = evaluate_detector(detector, truth, 3, 0.8)
    reject_all_metrics = evaluate_detector(detector, truth, 3, 1.1)

    state = _renderer_state()
    full = render_loss_and_gradients(
        state, branch="full_photo", target=0.10, target_pixel=(0.05, -0.02)
    )
    low = render_loss_and_gradients(
        state, branch="low_photo", target=0.10, target_pixel=(0.05, -0.02)
    )
    rtc = render_loss_and_gradients(state, branch="rtc", target=0.0)
    geometry_blocks = ("position", "log_scale", "rotation", "opacity", "surface")
    full_geometry_max = max(
        float(np.max(np.abs(full["autodiff_gradients"][name])))
        for name in geometry_blocks
    )
    low_norms = {
        name: float(np.linalg.norm(low["autodiff_gradients"][name]))
        for name in geometry_blocks
    }
    graph_performance = _graph_performance(
        performance_repeats, training_step_repeats
    )

    stable_record = {
        "exact_max_three_route_error": exact_error,
        "common_shift_loss_difference": abs(float(baseline["loss"] - shifted["loss"])),
        "common_shift_weight_max_difference": float(
            np.max(np.abs(baseline["block_weights"] - shifted["block_weights"]))
        ),
        "common_shift_jacobian_max_difference": float(
            np.max(
                np.abs(
                    center_jacobian(raw_jacobian)
                    - center_jacobian(raw_jacobian + common_jacobian)
                )
            )
        ),
        "residual_definition": "centered_sphere_log_blocks",
        "small_angle_implementation": "analytic_asin_s_over_s_series_without_epsilon_mask",
    }
    renderer_record = {
        "max_full_photo_geometry_gradient": full_geometry_max,
        "full_photo_material_gradient_norm": float(
            np.linalg.norm(full["autodiff_gradients"]["material"])
        ),
        "low_photo_geometry_block_norms": low_norms,
        "minimum_low_photo_geometry_block_norm": min(low_norms.values()),
        "rtc_position_gradient_norm": float(
            np.linalg.norm(rtc["autodiff_gradients"]["position"])
        ),
        "rtc_surface_gradient_norm": float(
            np.linalg.norm(rtc["autodiff_gradients"]["surface"])
        ),
        "sort_order": list(full["trace"]["sort_order"]),
        "renderer_scope": full["renderer_scope"],
    }
    g0b_record = {
        "cycle_count": len(detector.cycles),
        "group_count": sum(len(values) for values in grouping.groups_by_owner.values()),
        "ownership_mode": grouping.ownership_mode,
        "single_triplet": _gate_record(single),
        "joint_three_identity": _gate_record(joint),
        "joint_jacobian_shape": list(joint["jacobian"].shape),
        "per_identity_projector_ranks": [
            int(record["projector_rank"]) for record in joint["per_identity"]
        ],
    }
    detector_record = {
        "proposal_acceptance_rate": float(accepted_metrics["proposal_acceptance_rate"]),
        "accepted_correct_gt_coverage": float(
            accepted_metrics["accepted_correct_gt_coverage"]
        ),
        "precision": float(accepted_metrics["precision"]),
        "reject_all_gt_coverage": float(
            reject_all_metrics["accepted_correct_gt_coverage"]
        ),
        "calibrator_family": "logistic_2_parameter",
        "calibrator_training_split": "synthetic_train_v1",
        "calibrator_freeze_id": "before_g0b",
    }
    information_record = {
        "strong": _gate_record(strong),
        "weak_1e_minus_3": _gate_record(weak),
        "higher_noise": _gate_record(higher_noise),
        "fixed_parameter_std": list(_information_calibration(0.01).parameter_std),
        "parameter_units": list(_information_calibration(0.01).parameter_units),
        "absolute_information_threshold": 0.10,
    }
    scientific_fingerprint = {
        "exact_error": exact_error,
        "shift_loss_difference": stable_record["common_shift_loss_difference"],
        "information_decisions": [
            strong["gate_pass"],
            weak["gate_pass"],
            higher_noise["gate_pass"],
        ],
        "g0b_ranks": [single["numerical_rank"], joint["numerical_rank"]],
        "g0b_caps": [single["theoretical_rank_cap"], joint["theoretical_rank_cap"]],
        "detector_counts": [
            detector.point_counts,
            detector.edge_counts,
            len(detector.cycles),
        ],
        "renderer_full_geometry_max": full_geometry_max,
        "performance_distribution": {
            "points": graph_performance["point_distribution"],
            "edges": graph_performance["edge_distribution"],
            "cycles": graph_performance["cycle_count"],
            "groups": graph_performance["group_size_distribution"],
        },
    }
    return {
        "round": 2,
        "stable_rtc": stable_record,
        "information_gate": information_record,
        "detector_metrics": detector_record,
        "g0b": g0b_record,
        "renderer_seam": renderer_record,
        "graph_performance": graph_performance,
        "scientific_fingerprint": scientific_fingerprint,
        "runtime": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "platform": platform.platform(),
        },
        "evidence_boundary": {
            "established": "formula_unit_and_minimal_integration_sanity",
            "not_established": [
                "real_image_reflection_identity",
                "gaussian_object_reconstruction",
                "official_2dgs_or_pgsr_cuda_backward",
                "pbr_or_asset_quality",
                "gpu_scalability",
                "external_baseline_advantage",
            ],
            "status": "candidate_interface_only_not_ready",
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_audit(), ensure_ascii=False, indent=2, sort_keys=True))
