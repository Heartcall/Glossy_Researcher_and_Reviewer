"""Tri-view reflection-identity cycles from frozen observation descriptors only."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Cycle:
    nodes: tuple[int, int, int]
    score: float


@dataclass(frozen=True)
class CandidateRefreshSchedule:
    period: int

    def __post_init__(self):
        if self.period <= 0:
            raise ValueError("refresh period must be positive")

    def should_refresh(self, iteration: int) -> bool:
        if iteration < 0:
            raise ValueError("iteration must be non-negative")
        return iteration % self.period == 0


def _normalised_rows(descriptors: np.ndarray) -> np.ndarray:
    descriptors = np.asarray(descriptors, dtype=float)
    if descriptors.ndim != 2 or descriptors.shape[0] == 0:
        raise ValueError("each view needs a non-empty N x D descriptor array")
    norms = np.linalg.norm(descriptors, axis=1, keepdims=True)
    if np.any(norms <= 1e-15):
        raise ValueError("zero descriptor is not a valid observation anchor")
    return descriptors / norms


def _row_margins(similarities: np.ndarray) -> np.ndarray:
    ordered = np.sort(similarities, axis=1)[:, ::-1]
    if ordered.shape[1] == 1:
        return np.full(ordered.shape[0], np.inf)
    return ordered[:, 0] - ordered[:, 1]


def _mutual_pairs(
    left: np.ndarray,
    right: np.ndarray,
    top_k: int,
    min_similarity: float,
    min_margin: float,
) -> dict[tuple[int, int], float]:
    similarity = left @ right.T
    if top_k <= 0 or top_k > min(left.shape[0], right.shape[0]):
        raise ValueError("top_k must be positive and no larger than either view")
    left_order = np.argsort(-similarity, axis=1, kind="stable")[:, :top_k]
    right_order = np.argsort(-similarity.T, axis=1, kind="stable")[:, :top_k]
    left_margin = _row_margins(similarity)
    right_margin = _row_margins(similarity.T)
    edges: dict[tuple[int, int], float] = {}
    for left_index in range(left.shape[0]):
        if left_margin[left_index] < min_margin:
            continue
        for right_index in left_order[left_index]:
            right_index = int(right_index)
            if right_margin[right_index] < min_margin:
                continue
            if left_index not in right_order[right_index]:
                continue
            score = float(similarity[left_index, right_index])
            if score >= min_similarity:
                edges[(left_index, right_index)] = score
    return edges


def build_cycle_graph(
    descriptors_by_view: dict[str, np.ndarray],
    top_k: int = 1,
    min_similarity: float = 0.5,
    min_margin: float = 0.05,
) -> list[Cycle]:
    """Build algebraic v0->v1->v2->v0 cycles without geometry inputs."""

    if len(descriptors_by_view) != 3:
        raise ValueError("the minimal cycle detector requires exactly three views")
    views = sorted(descriptors_by_view)
    arrays = [_normalised_rows(descriptors_by_view[view]) for view in views]
    if len({array.shape[1] for array in arrays}) != 1:
        raise ValueError("descriptor dimensions must match")
    edge_01 = _mutual_pairs(arrays[0], arrays[1], top_k, min_similarity, min_margin)
    edge_12 = _mutual_pairs(arrays[1], arrays[2], top_k, min_similarity, min_margin)
    edge_20 = _mutual_pairs(arrays[2], arrays[0], top_k, min_similarity, min_margin)
    cycles: list[Cycle] = []
    for (node_0, node_1), score_01 in sorted(edge_01.items()):
        for (candidate_1, node_2), score_12 in sorted(edge_12.items()):
            if candidate_1 != node_1 or (node_2, node_0) not in edge_20:
                continue
            score_20 = edge_20[(node_2, node_0)]
            cycle_score = float((score_01 * score_12 * score_20) ** (1.0 / 3.0))
            cycles.append(Cycle((node_0, node_1, node_2), cycle_score))
    return cycles


def _truth_labels(cycles: list[Cycle], truth_by_view: dict[str, list[str]]) -> np.ndarray:
    views = sorted(truth_by_view)
    if len(views) != 3:
        raise ValueError("truth must contain exactly three views")
    labels = []
    for cycle in cycles:
        identities = [truth_by_view[views[k]][cycle.nodes[k]] for k in range(3)]
        labels.append(float(identities[0] is not None and len(set(identities)) == 1))
    return np.asarray(labels, dtype=float)


def evaluate_cycles(
    cycles: list[Cycle],
    truth_by_view: dict[str, list[str]],
    accept_threshold: float,
    total_true_cycles: int,
    calibration_bins: int = 10,
) -> dict[str, float]:
    labels = _truth_labels(cycles, truth_by_view)
    scores = np.asarray([cycle.score for cycle in cycles], dtype=float)
    accepted = scores >= accept_threshold
    true_accepted = float(np.sum(labels[accepted]))
    precision = true_accepted / max(int(np.sum(accepted)), 1)
    recall = true_accepted / max(total_true_cycles, 1)
    coverage = float(np.mean(accepted)) if len(cycles) else 0.0
    ece = 0.0
    if len(cycles):
        boundaries = np.linspace(0.0, 1.0, calibration_bins + 1)
        for index in range(calibration_bins):
            if index == calibration_bins - 1:
                selected = (scores >= boundaries[index]) & (scores <= boundaries[index + 1])
            else:
                selected = (scores >= boundaries[index]) & (scores < boundaries[index + 1])
            if np.any(selected):
                ece += float(np.mean(selected)) * abs(
                    float(np.mean(scores[selected])) - float(np.mean(labels[selected]))
                )
    brier = float(np.mean((scores - labels) ** 2)) if len(cycles) else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "accepted_coverage": coverage,
        "ece": ece,
        "brier": brier,
    }


def precision_recall_curve(
    cycles: list[Cycle], truth_by_view: dict[str, list[str]], total_true_cycles: int
) -> list[dict[str, float]]:
    labels = _truth_labels(cycles, truth_by_view)
    scores = np.asarray([cycle.score for cycle in cycles], dtype=float)
    curve = []
    for threshold in sorted(set(scores.tolist()), reverse=True):
        accepted = scores >= threshold
        true_accepted = float(np.sum(labels[accepted]))
        curve.append(
            {
                "threshold": float(threshold),
                "precision": true_accepted / max(int(np.sum(accepted)), 1),
                "recall": true_accepted / max(total_true_cycles, 1),
                "accepted_coverage": float(np.mean(accepted)),
            }
        )
    return curve
