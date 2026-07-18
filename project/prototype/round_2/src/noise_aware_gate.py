"""Split structural and absolute-information gates with frozen physical scales."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class GateCalibration:
    parameter_std: tuple[float, ...]
    parameter_units: tuple[str, ...]
    angular_noise_covariance: tuple[tuple[float, float], tuple[float, float]]
    rank_relative_tolerance: float
    max_condition: float
    min_absolute_information: float
    threshold_source: str

    def __post_init__(self):
        if not self.parameter_std or any(value <= 0.0 for value in self.parameter_std):
            raise ValueError("parameter standard deviations must be positive")
        if len(self.parameter_units) != len(self.parameter_std):
            raise ValueError("each parameter scale needs a physical unit")
        covariance = np.asarray(self.angular_noise_covariance, dtype=float)
        if covariance.shape != (2, 2) or not np.allclose(covariance, covariance.T):
            raise ValueError("angular noise covariance must be symmetric 2x2")
        if np.any(np.linalg.eigvalsh(covariance) <= 0.0):
            raise ValueError("angular noise covariance must be positive definite")
        if not 0.0 < self.rank_relative_tolerance < 1.0:
            raise ValueError("rank tolerance must lie in (0, 1)")
        if self.max_condition < 1.0 or self.min_absolute_information <= 0.0:
            raise ValueError("gate thresholds must be positive")
        if not self.threshold_source:
            raise ValueError("threshold source must be recorded")


def _row_weights(number_of_rows: int, block_weights: np.ndarray | None) -> np.ndarray:
    if block_weights is None:
        return np.ones(number_of_rows)
    weights = np.asarray(block_weights, dtype=float)
    if weights.shape == (number_of_rows // 2,) and number_of_rows % 2 == 0:
        weights = np.repeat(weights, 2)
    elif weights.shape != (number_of_rows,):
        raise ValueError("weights must be per two-coordinate block or per residual row")
    if np.any(weights < 0.0):
        raise ValueError("weights must be non-negative")
    return weights


def _whiten_two_coordinate_blocks(
    jacobian: np.ndarray, covariance: np.ndarray
) -> np.ndarray:
    if jacobian.shape[0] % 2 != 0:
        raise ValueError("sphere residual Jacobian must have 2N rows")
    factor = np.linalg.cholesky(covariance)
    blocks = jacobian.reshape(-1, 2, jacobian.shape[1])
    return np.asarray([np.linalg.solve(factor, block) for block in blocks]).reshape(
        jacobian.shape
    )


def evaluate_gate(
    jacobian: np.ndarray,
    theoretical_rank_cap: int,
    calibration: GateCalibration,
    block_weights: np.ndarray | None = None,
) -> dict[str, object]:
    """Evaluate rank/conditioning separately from absolute noise-aware information."""

    jacobian = np.asarray(jacobian, dtype=float)
    if jacobian.ndim != 2 or jacobian.shape[1] == 0:
        raise ValueError("jacobian must be a non-empty matrix")
    parameter_std = np.asarray(calibration.parameter_std, dtype=float)
    if parameter_std.shape != (jacobian.shape[1],):
        raise ValueError("fixed parameter scale must match the Jacobian columns")
    if not 0 <= theoretical_rank_cap <= min(jacobian.shape):
        raise ValueError("invalid theoretical residual-rank cap")

    covariance = np.asarray(calibration.angular_noise_covariance, dtype=float)
    whitened = _whiten_two_coordinate_blocks(jacobian, covariance)
    weights = _row_weights(jacobian.shape[0], block_weights)
    physical = np.sqrt(weights)[:, None] * whitened * parameter_std[None, :]

    singular_values = np.linalg.svd(physical, compute_uv=False)
    maximum = float(singular_values[0]) if singular_values.size else 0.0
    if maximum == 0.0:
        rank = 0
        condition = float("inf")
        rank_threshold = 0.0
    else:
        rank_threshold = calibration.rank_relative_tolerance * maximum
        retained = singular_values[singular_values > rank_threshold]
        rank = int(retained.size)
        condition = float(retained[0] / retained[-1]) if retained.size else float("inf")

    required_rank = jacobian.shape[1]
    if theoretical_rank_cap < required_rank:
        structural_pass = False
        structural_reason = "insufficient_residual_subspace"
    elif rank < required_rank:
        structural_pass = False
        structural_reason = "rank_deficient"
    elif condition > calibration.max_condition:
        structural_pass = False
        structural_reason = "ill_conditioned"
    else:
        structural_pass = True
        structural_reason = "pass"

    information = physical.T @ physical
    eigenvalues = np.linalg.eigvalsh(information)
    minimum_information = max(float(eigenvalues[0]), 0.0)
    absolute_pass = minimum_information >= calibration.min_absolute_information
    gate_pass = structural_pass and absolute_pass
    reason = structural_reason if not structural_pass else (
        "pass" if absolute_pass else "below_absolute_information"
    )

    return {
        "structural_pass": structural_pass,
        "absolute_pass": absolute_pass,
        "gate_pass": gate_pass,
        "reason": reason,
        "fallback": "use_rtc" if gate_pass else "skip_rtc_keep_surface_terms",
        "required_rank": required_rank,
        "theoretical_rank_cap": theoretical_rank_cap,
        "numerical_rank": rank,
        "rank_threshold": rank_threshold,
        "structural_condition": condition,
        "information_eigenvalues": eigenvalues,
        "minimum_absolute_information": minimum_information,
        "minimum_absolute_information_threshold": calibration.min_absolute_information,
        "parameter_scale_source": "fixed_prior_standard_deviation",
        "noise_scale_source": "fixed_angular_covariance",
        "parameter_std": calibration.parameter_std,
        "parameter_units": calibration.parameter_units,
        "angular_noise_covariance": calibration.angular_noise_covariance,
        "threshold_source": calibration.threshold_source,
    }
