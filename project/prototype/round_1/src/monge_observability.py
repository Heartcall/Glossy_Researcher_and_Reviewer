"""Minimal three-dimensional Monge-patch observability audit for far-field RTC."""

from __future__ import annotations

import numpy as np

from manifold_rtc import sphere_log_residual


PARAMETER_NAMES = (
    "z0",
    "slope_u",
    "slope_v",
    "curvature_uu",
    "curvature_uv",
    "curvature_vv",
)


def monge_position_normal(theta: np.ndarray, u: float, v: float) -> tuple[np.ndarray, np.ndarray]:
    """Evaluate X(u,v)=[u,v,z] and its surface-derived unit normal."""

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


def _reflect(view_direction: np.ndarray, normal: np.ndarray) -> np.ndarray:
    reflected = 2.0 * float(normal @ view_direction) * normal - view_direction
    return reflected / np.linalg.norm(reflected)


def oracle_cameras_for_common_reflection(
    theta: np.ndarray,
    uv: np.ndarray,
    common_reflection: np.ndarray,
    distance: float,
) -> np.ndarray:
    """Choose fixed cameras whose true patch reflections all equal q."""

    q = np.asarray(common_reflection, dtype=float)
    q /= np.linalg.norm(q)
    cameras = []
    for u, v in np.asarray(uv, dtype=float):
        position, normal = monge_position_normal(theta, float(u), float(v))
        view = _reflect(q, normal)  # reflection is an involution
        if float(normal @ view) <= 0.0:
            raise ValueError("common reflection is behind the Monge patch")
        cameras.append(position + distance * view)
    return np.asarray(cameras)


def _raw_residuals(
    theta: np.ndarray,
    uv: np.ndarray,
    cameras: np.ndarray,
    common_reflection: np.ndarray,
) -> np.ndarray:
    q = np.asarray(common_reflection, dtype=float)
    q /= np.linalg.norm(q)
    blocks = []
    for (u, v), camera in zip(np.asarray(uv, dtype=float), np.asarray(cameras, dtype=float)):
        position, normal = monge_position_normal(theta, float(u), float(v))
        view = camera - position
        view /= np.linalg.norm(view)
        blocks.append(sphere_log_residual(q, _reflect(view, normal)))
    return np.asarray(blocks).reshape(-1)


def gauge_projector(number_of_observations: int) -> np.ndarray:
    """Remove the two-coordinate common environment-direction nuisance."""

    if number_of_observations < 2:
        raise ValueError("at least two observations are required")
    centering = np.eye(number_of_observations) - np.ones(
        (number_of_observations, number_of_observations)
    ) / number_of_observations
    return np.kron(centering, np.eye(2))


def projected_rtc_system(
    theta: np.ndarray,
    uv: np.ndarray,
    cameras: np.ndarray,
    common_reflection: np.ndarray,
    step: float = 1e-6,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return projected residual, central-difference J and observation projector."""

    theta = np.asarray(theta, dtype=float)
    if theta.shape != (6,):
        raise ValueError("the local Monge block has six parameters")
    projector = gauge_projector(len(uv))

    def residual_at(value: np.ndarray) -> np.ndarray:
        return projector @ _raw_residuals(value, uv, cameras, common_reflection)

    residual = residual_at(theta)
    jacobian = np.zeros((residual.size, theta.size))
    for column in range(theta.size):
        delta = np.zeros_like(theta)
        delta[column] = step
        jacobian[:, column] = (residual_at(theta + delta) - residual_at(theta - delta)) / (
            2.0 * step
        )
    return residual, jacobian, projector


def information_spectrum(
    jacobian: np.ndarray,
    block_weights: np.ndarray | None = None,
    parameter_scale: np.ndarray | None = None,
    relative_tolerance: float = 1e-10,
) -> dict[str, object]:
    """Spectrum of the un-damped H=J^T W J in normalized parameters."""

    jacobian = np.asarray(jacobian, dtype=float)
    if jacobian.ndim != 2:
        raise ValueError("jacobian must be a matrix")
    scaled = jacobian.copy()
    if parameter_scale is not None:
        scale = np.asarray(parameter_scale, dtype=float)
        if scale.shape != (jacobian.shape[1],) or np.any(scale <= 0.0):
            raise ValueError("parameter_scale must be a positive vector with one entry per column")
        scaled = scaled * scale[None, :]
    if block_weights is None:
        row_weights = np.ones(jacobian.shape[0])
    else:
        weights = np.asarray(block_weights, dtype=float)
        if weights.shape == (jacobian.shape[0] // 2,) and jacobian.shape[0] % 2 == 0:
            row_weights = np.repeat(weights, 2)
        elif weights.shape == (jacobian.shape[0],):
            row_weights = weights
        else:
            raise ValueError("weights must be per residual row or per 2D residual block")
        if np.any(row_weights < 0.0):
            raise ValueError("weights must be non-negative")
    information = scaled.T @ (row_weights[:, None] * scaled)
    eigenvalues = np.linalg.eigvalsh(information)
    maximum = max(float(np.max(eigenvalues)), 0.0) if eigenvalues.size else 0.0
    tolerance = max(relative_tolerance * maximum, 1e-14)
    positive = eigenvalues[eigenvalues > tolerance]
    condition = float(positive[-1] / positive[0]) if positive.size else float("inf")
    return {
        "information": information,
        "eigenvalues": eigenvalues,
        "positive_eigenvalues": positive,
        "rank": int(positive.size),
        "nullity": int(jacobian.shape[1] - positive.size),
        "min_positive_eigenvalue": float(positive[0]) if positive.size else 0.0,
        "condition": condition,
        "tolerance": tolerance,
    }


def deterministic_gate(
    jacobian: np.ndarray,
    required_rank: int,
    min_positive_eigenvalue: float,
    max_condition: float,
    block_weights: np.ndarray | None = None,
    parameter_scale: np.ndarray | None = None,
) -> dict[str, object]:
    spectrum = information_spectrum(jacobian, block_weights, parameter_scale)
    if spectrum["rank"] < required_rank:
        reason = "rank_deficient"
    elif spectrum["min_positive_eigenvalue"] < min_positive_eigenvalue:
        reason = "below_minimum_information"
    elif spectrum["condition"] > max_condition:
        reason = "ill_conditioned"
    else:
        reason = "pass"
    return {
        **spectrum,
        "rtc_weight": 1.0 if reason == "pass" else 0.0,
        "reason": reason,
        "fallback": "use_rtc" if reason == "pass" else "skip_rtc_keep_surface_terms",
    }


def normal_only_absorption(
    true_theta: np.ndarray,
    wrong_theta: np.ndarray,
    uv: np.ndarray,
    cameras: np.ndarray,
    common_reflection: np.ndarray,
) -> dict[str, float]:
    """Fit an independent normal per sample while holding the wrong surface fixed."""

    q = np.asarray(common_reflection, dtype=float)
    q /= np.linalg.norm(q)
    residual_blocks = []
    squared_position_errors = []
    for (u, v), camera in zip(np.asarray(uv, dtype=float), np.asarray(cameras, dtype=float)):
        true_position, _ = monge_position_normal(true_theta, float(u), float(v))
        wrong_position, _ = monge_position_normal(wrong_theta, float(u), float(v))
        view = camera - wrong_position
        view /= np.linalg.norm(view)
        fitted_normal = view + q
        fitted_normal /= np.linalg.norm(fitted_normal)
        residual_blocks.append(sphere_log_residual(q, _reflect(view, fitted_normal)))
        squared_position_errors.append(float(np.sum((wrong_position - true_position) ** 2)))
    return {
        "rtc_residual_norm": float(np.linalg.norm(np.asarray(residual_blocks))),
        "position_rmse": float(np.sqrt(np.mean(squared_position_errors))),
    }
