"""Frozen observation-only reflection cycle detector with bounded candidates."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np


@dataclass(frozen=True)
class FrozenDetectorSpec:
    patch_size: int
    color_space: str
    mask_source: str
    sampling_stride: int
    block_size: int
    top_k: int
    min_similarity: float
    min_margin: float
    calibrator_family: str
    calibrator_slope: float
    calibrator_intercept: float
    calibrator_training_split: str
    calibrator_freeze_id: str
    accept_threshold: float

    def __post_init__(self):
        if self.patch_size != 5:
            raise ValueError("the primary detector freezes a 5x5 patch")
        if self.color_space != "linear_rgb":
            raise ValueError("the primary detector accepts linear RGB only")
        if self.mask_source != "frozen_observation_mask_v1":
            raise ValueError("CL1 mask must be the frozen observation mask")
        if self.sampling_stride <= 0 or self.block_size <= 0 or self.top_k <= 0:
            raise ValueError("sampling, block size and top-k must be positive")
        if not -1.0 <= self.min_similarity <= 1.0 or self.min_margin < 0.0:
            raise ValueError("invalid similarity or margin threshold")
        if self.calibrator_family != "logistic_2_parameter":
            raise ValueError("the frozen calibrator family is two-parameter logistic")
        if not self.calibrator_training_split or not self.calibrator_freeze_id:
            raise ValueError("calibrator training split and freeze id are required")
        if not 0.0 <= self.accept_threshold <= 1.0:
            raise ValueError("acceptance threshold must lie in [0, 1]")


@dataclass(frozen=True)
class ObservationNode:
    view: str
    point_index: int
    y: int
    x: int


@dataclass(frozen=True)
class CalibratedCycle:
    nodes: tuple[ObservationNode, ObservationNode, ObservationNode]
    raw_score: float
    probability: float


@dataclass(frozen=True)
class GraphBuildResult:
    points_by_view: dict[str, tuple[ObservationNode, ...]]
    cycles: tuple[CalibratedCycle, ...]
    edge_counts: dict[str, int]
    maximum_similarity_block_elements: int
    join_strategy: str
    detector_signature: str

    @property
    def point_counts(self) -> dict[str, int]:
        return {view: len(points) for view, points in self.points_by_view.items()}


def _extract_descriptors(
    view: str, image: np.ndarray, mask: np.ndarray, spec: FrozenDetectorSpec
) -> tuple[tuple[ObservationNode, ...], np.ndarray]:
    image = np.asarray(image, dtype=float)
    mask = np.asarray(mask, dtype=bool)
    if image.ndim != 3 or image.shape[2] != 3 or mask.shape != image.shape[:2]:
        raise ValueError("each view needs an HxWx3 linear-RGB image and matching mask")
    if not np.all(np.isfinite(image)) or np.any(image < 0.0):
        raise ValueError("linear-RGB observations must be finite and non-negative")
    radius = spec.patch_size // 2
    nodes = []
    descriptors = []
    for y in range(0, image.shape[0], spec.sampling_stride):
        for x in range(0, image.shape[1], spec.sampling_stride):
            if not mask[y, x]:
                continue
            if (
                y - radius < 0
                or y + radius >= image.shape[0]
                or x - radius < 0
                or x + radius >= image.shape[1]
            ):
                continue
            patch = image[
                y - radius : y + radius + 1,
                x - radius : x + radius + 1,
                :,
            ].reshape(-1)
            norm = float(np.linalg.norm(patch))
            if norm == 0.0:
                continue
            index = len(nodes)
            nodes.append(ObservationNode(view, index, y, x))
            descriptors.append(patch / norm)
    if not nodes:
        raise ValueError("frozen reflection mask produced no valid non-zero patches")
    return tuple(nodes), np.asarray(descriptors)


def _directed_topk(
    left: np.ndarray, right: np.ndarray, spec: FrozenDetectorSpec
) -> tuple[dict[tuple[int, int], float], np.ndarray, int]:
    if spec.top_k > right.shape[0]:
        raise ValueError("top-k exceeds the number of points in a target view")
    candidates: dict[tuple[int, int], float] = {}
    margins = np.empty(left.shape[0])
    maximum_block_elements = 0
    for start in range(0, left.shape[0], spec.block_size):
        stop = min(start + spec.block_size, left.shape[0])
        similarities = left[start:stop] @ right.T
        maximum_block_elements = max(maximum_block_elements, int(similarities.size))
        order = np.argsort(-similarities, axis=1, kind="stable")
        for local_row in range(stop - start):
            row = start + local_row
            if right.shape[0] == 1:
                margins[row] = float("inf")
            else:
                margins[row] = float(
                    similarities[local_row, order[local_row, 0]]
                    - similarities[local_row, order[local_row, 1]]
                )
            for column in order[local_row, : spec.top_k]:
                candidates[(row, int(column))] = float(similarities[local_row, column])
    return candidates, margins, maximum_block_elements


def _mutual_pairs(
    left: np.ndarray, right: np.ndarray, spec: FrozenDetectorSpec
) -> tuple[dict[tuple[int, int], float], int]:
    forward, left_margins, memory_forward = _directed_topk(left, right, spec)
    reverse, right_margins, memory_reverse = _directed_topk(right, left, spec)
    edges = {}
    for (left_index, right_index), score in sorted(forward.items()):
        if (right_index, left_index) not in reverse:
            continue
        if left_margins[left_index] < spec.min_margin:
            continue
        if right_margins[right_index] < spec.min_margin:
            continue
        if score >= spec.min_similarity:
            edges[(left_index, right_index)] = score
    return edges, max(memory_forward, memory_reverse)


def _calibrate(raw_score: float, spec: FrozenDetectorSpec) -> float:
    logit = spec.calibrator_slope * raw_score + spec.calibrator_intercept
    if logit >= 0.0:
        return 1.0 / (1.0 + math.exp(-logit))
    exponential = math.exp(logit)
    return exponential / (1.0 + exponential)


def build_cycles(
    images_by_view: dict[str, np.ndarray],
    reflection_masks_by_view: dict[str, np.ndarray],
    spec: FrozenDetectorSpec,
) -> GraphBuildResult:
    """Build cycles without geometry, renderer, residual, or geometry visibility."""

    if set(images_by_view) != set(reflection_masks_by_view) or len(images_by_view) != 3:
        raise ValueError("the frozen cycle detector requires the same three named views")
    views = sorted(images_by_view)
    points_by_view = {}
    descriptors = {}
    for view in views:
        points, array = _extract_descriptors(
            view, images_by_view[view], reflection_masks_by_view[view], spec
        )
        points_by_view[view] = points
        descriptors[view] = array
    if len({array.shape[1] for array in descriptors.values()}) != 1:
        raise ValueError("descriptor dimensions must match")

    edge_01, memory_01 = _mutual_pairs(descriptors[views[0]], descriptors[views[1]], spec)
    edge_12, memory_12 = _mutual_pairs(descriptors[views[1]], descriptors[views[2]], spec)
    edge_20, memory_20 = _mutual_pairs(descriptors[views[2]], descriptors[views[0]], spec)
    adjacency_12: dict[int, list[tuple[int, float]]] = {}
    for (node_1, node_2), score in edge_12.items():
        adjacency_12.setdefault(node_1, []).append((node_2, score))

    cycles = []
    for (node_0, node_1), score_01 in sorted(edge_01.items()):
        for node_2, score_12 in sorted(adjacency_12.get(node_1, [])):
            if (node_2, node_0) not in edge_20:
                continue
            score_20 = edge_20[(node_2, node_0)]
            raw_score = float(np.cbrt(score_01 * score_12 * score_20))
            cycles.append(
                CalibratedCycle(
                    (
                        points_by_view[views[0]][node_0],
                        points_by_view[views[1]][node_1],
                        points_by_view[views[2]][node_2],
                    ),
                    raw_score,
                    _calibrate(raw_score, spec),
                )
            )
    signature = (
        f"rgb5x5:{spec.mask_source}:stride={spec.sampling_stride}:"
        f"topk={spec.top_k}:sim={spec.min_similarity}:margin={spec.min_margin}:"
        f"logistic={spec.calibrator_slope},{spec.calibrator_intercept}:"
        f"split={spec.calibrator_training_split}:freeze={spec.calibrator_freeze_id}"
    )
    return GraphBuildResult(
        points_by_view=points_by_view,
        cycles=tuple(cycles),
        edge_counts={
            f"{views[0]}->{views[1]}": len(edge_01),
            f"{views[1]}->{views[2]}": len(edge_12),
            f"{views[2]}->{views[0]}": len(edge_20),
        },
        maximum_similarity_block_elements=max(memory_01, memory_12, memory_20),
        join_strategy="adjacency_cycle_join",
        detector_signature=signature,
    )


def _cycle_label(
    cycle: CalibratedCycle, truth_by_view: dict[str, dict[int, str | None]]
) -> float:
    identities = [
        truth_by_view[node.view].get(node.point_index) for node in cycle.nodes
    ]
    return float(identities[0] is not None and len(set(identities)) == 1)


def evaluate_detector(
    result: GraphBuildResult,
    truth_by_view: dict[str, dict[int, str | None]],
    gt_eligible_opportunities: int,
    accept_threshold: float,
) -> dict[str, float | int]:
    if gt_eligible_opportunities <= 0:
        raise ValueError("GT-eligible opportunity count must be positive")
    probabilities = np.asarray([cycle.probability for cycle in result.cycles], dtype=float)
    labels = np.asarray(
        [_cycle_label(cycle, truth_by_view) for cycle in result.cycles], dtype=float
    )
    accepted = probabilities >= accept_threshold
    proposed_count = len(result.cycles)
    accepted_count = int(np.sum(accepted))
    correct_accepted = int(np.sum(labels[accepted]))
    proposal_acceptance = accepted_count / proposed_count if proposed_count else 0.0
    gt_coverage = correct_accepted / gt_eligible_opportunities
    precision = correct_accepted / accepted_count if accepted_count else 0.0
    brier = float(np.mean((probabilities - labels) ** 2)) if proposed_count else 0.0
    ece = 0.0
    if proposed_count:
        boundaries = np.linspace(0.0, 1.0, 11)
        for index in range(10):
            selected = (probabilities >= boundaries[index]) & (
                probabilities <= boundaries[index + 1]
                if index == 9
                else probabilities < boundaries[index + 1]
            )
            if np.any(selected):
                ece += float(np.mean(selected)) * abs(
                    float(np.mean(probabilities[selected])) - float(np.mean(labels[selected]))
                )
    return {
        "proposed_count": proposed_count,
        "accepted_count": accepted_count,
        "correct_accepted_count": correct_accepted,
        "proposal_acceptance_rate": proposal_acceptance,
        "accepted_correct_gt_coverage": gt_coverage,
        "recall_over_gt_eligible": gt_coverage,
        "precision": precision,
        "ece": ece,
        "brier": brier,
    }
