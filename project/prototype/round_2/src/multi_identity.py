"""Join detector cycles as independent nuisances on one six-parameter surface block."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from frozen_detector import CalibratedCycle, ObservationNode
from noise_aware_gate import GateCalibration, evaluate_gate
from stable_rtc import centered_rtc_objective, sphere_log_coordinates


@dataclass(frozen=True)
class IdentityObservation:
    node: ObservationNode
    uv: tuple[float, float]
    camera: tuple[float, float, float]


@dataclass(frozen=True)
class IdentityGroup:
    group_id: str
    observations: tuple[IdentityObservation, ...]
    anchor: tuple[float, float, float]
    confidence: float
    local_owner: str
    projector: tuple[tuple[float, ...], ...]
    assignment_mode: str = "detached_precomputed_patch_id"


@dataclass(frozen=True)
class GroupingResult:
    groups_by_owner: dict[str, tuple[IdentityGroup, ...]]
    repeat_cycle_count: int
    repeated_node_count: int
    conflicting_owner_count: int
    missing_assignment_count: int
    ownership_mode: str


def cycle_signature(cycle: CalibratedCycle) -> tuple[tuple[str, int], ...]:
    return tuple((node.view, node.point_index) for node in cycle.nodes)


def _projector(number_of_observations: int) -> np.ndarray:
    centering = np.eye(number_of_observations) - np.ones(
        (number_of_observations, number_of_observations)
    ) / number_of_observations
    return np.kron(centering, np.eye(2))


def groups_from_cycles(
    cycles: tuple[CalibratedCycle, ...] | list[CalibratedCycle],
    ownership_by_node: dict[tuple[str, int], str],
    observation_geometry_by_node: dict[
        tuple[str, int], tuple[tuple[float, float], tuple[float, float, float]]
    ],
    anchor_by_signature: dict[tuple[tuple[str, int], ...], tuple[float, float, float]],
) -> GroupingResult:
    """Freeze cycle confidence and detached patch ownership before optimization."""

    seen = set()
    groups: dict[str, list[IdentityGroup]] = {}
    repeat_cycles = 0
    repeated_nodes = 0
    conflicts = 0
    missing = 0
    for cycle in cycles:
        signature = cycle_signature(cycle)
        if signature in seen:
            repeat_cycles += 1
            continue
        seen.add(signature)
        if len(set(signature)) != len(signature):
            repeated_nodes += 1
            continue
        if any(key not in ownership_by_node for key in signature):
            missing += 1
            continue
        owners = {ownership_by_node[key] for key in signature}
        if len(owners) != 1:
            conflicts += 1
            continue
        if any(key not in observation_geometry_by_node for key in signature):
            missing += 1
            continue
        if signature not in anchor_by_signature:
            missing += 1
            continue
        owner = next(iter(owners))
        anchor_array = np.asarray(anchor_by_signature[signature], dtype=float)
        if anchor_array.shape != (3,) or np.linalg.norm(anchor_array) == 0.0:
            missing += 1
            continue
        anchor_array /= np.linalg.norm(anchor_array)
        observations = []
        for node, key in zip(cycle.nodes, signature):
            uv, camera = observation_geometry_by_node[key]
            observations.append(
                IdentityObservation(
                    node=node,
                    uv=tuple(float(value) for value in uv),
                    camera=tuple(float(value) for value in camera),
                )
            )
        projector = _projector(len(observations))
        group = IdentityGroup(
            group_id="|".join(f"{view}:{index}" for view, index in signature),
            observations=tuple(observations),
            anchor=tuple(float(value) for value in anchor_array),
            confidence=float(cycle.probability),
            local_owner=owner,
            projector=tuple(tuple(float(value) for value in row) for row in projector),
        )
        groups.setdefault(owner, []).append(group)
    return GroupingResult(
        groups_by_owner={owner: tuple(values) for owner, values in groups.items()},
        repeat_cycle_count=repeat_cycles,
        repeated_node_count=repeated_nodes,
        conflicting_owner_count=conflicts,
        missing_assignment_count=missing,
        ownership_mode="detached_precomputed_patch_id",
    )


def monge_position_normal(
    theta: np.ndarray, u: float, v: float
) -> tuple[np.ndarray, np.ndarray]:
    z0, slope_u, slope_v, curvature_uu, curvature_uv, curvature_vv = np.asarray(
        theta, dtype=float
    )
    z = (
        z0
        + slope_u * u
        + slope_v * v
        + 0.5 * curvature_uu * u * u
        + curvature_uv * u * v
        + 0.5 * curvature_vv * v * v
    )
    derivative_u = slope_u + curvature_uu * u + curvature_uv * v
    derivative_v = slope_v + curvature_uv * u + curvature_vv * v
    normal = np.array([-derivative_u, -derivative_v, 1.0])
    normal /= np.linalg.norm(normal)
    return np.array([u, v, z]), normal


def _reflect(direction: np.ndarray, normal: np.ndarray) -> np.ndarray:
    reflected = 2.0 * float(normal @ direction) * normal - direction
    return reflected / np.linalg.norm(reflected)


def oracle_cameras_for_identity(
    theta: np.ndarray,
    uv: np.ndarray,
    anchor: np.ndarray,
    distance: float,
) -> np.ndarray:
    if distance <= 0.0:
        raise ValueError("camera distance must be positive")
    q = np.asarray(anchor, dtype=float)
    q /= np.linalg.norm(q)
    cameras = []
    for u, v in np.asarray(uv, dtype=float):
        position, normal = monge_position_normal(theta, float(u), float(v))
        view = _reflect(q, normal)
        if float(normal @ view) <= 0.0:
            raise ValueError("identity anchor lies behind the local surface")
        cameras.append(position + distance * view)
    return np.asarray(cameras)


def _raw_group_blocks(theta: np.ndarray, group: IdentityGroup) -> np.ndarray:
    q = np.asarray(group.anchor, dtype=float)
    blocks = []
    for observation in group.observations:
        u, v = observation.uv
        position, normal = monge_position_normal(theta, u, v)
        view = np.asarray(observation.camera, dtype=float) - position
        view /= np.linalg.norm(view)
        blocks.append(sphere_log_coordinates(q, _reflect(view, normal)))
    return np.asarray(blocks)


def _group_system(
    group: IdentityGroup, theta: np.ndarray, cauchy_scale: float, step: float
) -> tuple[np.ndarray, np.ndarray, dict[str, object]]:
    objective = centered_rtc_objective(
        _raw_group_blocks(theta, group), cauchy_scale, group.confidence
    )
    residual = np.asarray(objective["centered_blocks"]).reshape(-1)
    jacobian = np.zeros((residual.size, theta.size))
    for column in range(theta.size):
        delta = np.zeros_like(theta)
        delta[column] = step
        positive = centered_rtc_objective(
            _raw_group_blocks(theta + delta, group), cauchy_scale, group.confidence
        )["centered_blocks"]
        negative = centered_rtc_objective(
            _raw_group_blocks(theta - delta, group), cauchy_scale, group.confidence
        )["centered_blocks"]
        jacobian[:, column] = (
            np.asarray(positive).reshape(-1) - np.asarray(negative).reshape(-1)
        ) / (2.0 * step)
    return residual, jacobian, objective


def assemble_local_system(
    groups: tuple[IdentityGroup, ...] | list[IdentityGroup],
    theta: np.ndarray,
    calibration: GateCalibration,
    cauchy_scale: float,
    finite_difference_step: float = 1e-6,
) -> dict[str, object]:
    """Stack independent identities while sharing exactly one local surface block."""

    groups = tuple(groups)
    theta = np.asarray(theta, dtype=float)
    if theta.shape != (6,):
        raise ValueError("the local Monge surface block has six parameters")
    if cauchy_scale <= 0.0 or finite_difference_step <= 0.0:
        raise ValueError("scales and finite-difference step must be positive")
    if not groups:
        return {
            "number_of_identities": 0,
            "gate_pass": False,
            "reason": "no_identity_groups",
            "fallback": "skip_rtc_keep_surface_terms",
            "theoretical_rank_cap": 0,
            "numerical_rank": 0,
            "jacobian": np.zeros((0, 6)),
            "residual": np.zeros(0),
            "per_identity": [],
        }
    owners = {group.local_owner for group in groups}
    if len(owners) != 1:
        raise ValueError("joint gate requires one detached local surface owner")

    residuals = []
    jacobians = []
    weights = []
    records = []
    total_loss = 0.0
    rank_cap_sum = 0
    for group in groups:
        if len(group.observations) < 2:
            raise ValueError("each identity needs at least two observations")
        residual, jacobian, objective = _group_system(
            group, theta, cauchy_scale, finite_difference_step
        )
        projector = np.asarray(group.projector, dtype=float)
        expected_shape = (2 * len(group.observations),) * 2
        if projector.shape != expected_shape:
            raise ValueError("identity projector dimension mismatch")
        projector_rank = int(np.linalg.matrix_rank(projector, tol=1e-10))
        theoretical_identity_cap = 2 * (len(group.observations) - 1)
        if projector_rank != theoretical_identity_cap:
            raise ValueError("identity projector violates its residual-rank bound")
        residuals.append(residual)
        jacobians.append(jacobian)
        weights.extend(np.asarray(objective["block_weights"]).tolist())
        total_loss += float(objective["loss"])
        rank_cap_sum += min(theta.size, theoretical_identity_cap)
        records.append(
            {
                "group_id": group.group_id,
                "anchor": group.anchor,
                "projector": projector,
                "projector_rank": projector_rank,
                "theoretical_rank_cap": theoretical_identity_cap,
                "confidence": group.confidence,
                "block_weights": np.asarray(objective["block_weights"]),
                "local_owner": group.local_owner,
                "assignment_mode": group.assignment_mode,
            }
        )
    joint_residual = np.concatenate(residuals)
    joint_jacobian = np.vstack(jacobians)
    theoretical_rank_cap = min(theta.size, rank_cap_sum)
    gate = evaluate_gate(
        joint_jacobian,
        theoretical_rank_cap=theoretical_rank_cap,
        calibration=calibration,
        block_weights=np.asarray(weights),
    )
    return {
        **gate,
        "number_of_identities": len(groups),
        "local_owner": next(iter(owners)),
        "residual": joint_residual,
        "jacobian": joint_jacobian,
        "block_weights": np.asarray(weights),
        "joint_W_diagonal": np.repeat(np.asarray(weights), 2),
        "loss": total_loss,
        "theoretical_rank_cap": theoretical_rank_cap,
        "per_identity": records,
        "residual_definition": "per_identity_centered_sphere_log_blocks",
    }
