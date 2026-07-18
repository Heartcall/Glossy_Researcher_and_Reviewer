"""Stable far-field sphere-log RTC residual with one gauge-free robust objective."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np


ANTIPODE_COSINE = -1.0 + 1e-8
SMALL_SINE_SQUARED = 1e-8


def _normalise(vector: np.ndarray) -> tuple[np.ndarray, float]:
    vector = np.asarray(vector, dtype=float)
    if vector.shape != (3,):
        raise ValueError("expected a three-vector")
    norm = float(np.linalg.norm(vector))
    if norm <= 0.0:
        raise ValueError("expected a non-zero three-vector")
    return vector / norm, norm


def frozen_tangent_basis(anchor: np.ndarray) -> np.ndarray:
    q, _ = _normalise(anchor)
    axis = np.zeros(3)
    axis[int(np.argmin(np.abs(q)))] = 1.0
    first = axis - float(axis @ q) * q
    first /= np.linalg.norm(first)
    second = np.cross(q, first)
    return np.column_stack((first, second))


def _small_angle_factor(sine_squared: float) -> float:
    """asin(s)/s series in s^2 for the c>0 local chart."""

    return (
        1.0
        + sine_squared / 6.0
        + 3.0 * sine_squared * sine_squared / 40.0
        + 5.0 * sine_squared * sine_squared * sine_squared / 112.0
    )


def _log_map(q: np.ndarray, r: np.ndarray) -> tuple[np.ndarray, float, np.ndarray, float]:
    c = float(np.clip(q @ r, -1.0, 1.0))
    if c <= ANTIPODE_COSINE:
        raise ValueError("antipodal sphere log-map is undefined; reject this identity")
    tangent = r - c * q
    sine_squared = float(tangent @ tangent)
    if sine_squared <= SMALL_SINE_SQUARED and c > 0.0:
        factor = _small_angle_factor(sine_squared)
    else:
        sine = math.sqrt(sine_squared)
        factor = math.atan2(sine, c) / sine
    return factor * tangent, c, tangent, sine_squared


def sphere_log_coordinates(anchor: np.ndarray, direction: np.ndarray) -> np.ndarray:
    q, _ = _normalise(anchor)
    r, _ = _normalise(direction)
    log_vector, _, _, _ = _log_map(q, r)
    return frozen_tangent_basis(q).T @ log_vector


def analytic_log_jacobian(anchor: np.ndarray, direction: np.ndarray) -> np.ndarray:
    q, _ = _normalise(anchor)
    r, raw_norm = _normalise(direction)
    _, c, tangent, sine_squared = _log_map(q, r)
    projector = np.eye(3) - np.outer(q, q)
    if sine_squared <= SMALL_SINE_SQUARED and c > 0.0:
        factor = _small_angle_factor(sine_squared)
        factor_prime_s2 = (
            1.0 / 6.0
            + 3.0 * sine_squared / 20.0
            + 15.0 * sine_squared * sine_squared / 112.0
        )
        dlog_dunit = factor * projector + np.outer(
            tangent, 2.0 * factor_prime_s2 * tangent
        )
    else:
        sine = math.sqrt(sine_squared)
        alpha = math.atan2(sine, c)
        factor = alpha / sine
        factor_prime_c = -1.0 / sine_squared + alpha * c / (sine_squared * sine)
        dlog_dunit = factor * projector + np.outer(tangent, factor_prime_c * q)
    dunit_draw = (np.eye(3) - np.outer(r, r)) / raw_norm
    return frozen_tangent_basis(q).T @ dlog_dunit @ dunit_draw


@dataclass(frozen=True)
class _Dual:
    value: float
    derivative: np.ndarray

    def __add__(self, other):
        other = _as_dual(other, self.derivative.size)
        return _Dual(self.value + other.value, self.derivative + other.derivative)

    __radd__ = __add__

    def __neg__(self):
        return _Dual(-self.value, -self.derivative)

    def __sub__(self, other):
        return self + (-_as_dual(other, self.derivative.size))

    def __rsub__(self, other):
        return _as_dual(other, self.derivative.size) - self

    def __mul__(self, other):
        other = _as_dual(other, self.derivative.size)
        return _Dual(
            self.value * other.value,
            self.derivative * other.value + other.derivative * self.value,
        )

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = _as_dual(other, self.derivative.size)
        return _Dual(
            self.value / other.value,
            (self.derivative * other.value - other.derivative * self.value)
            / (other.value * other.value),
        )

    def __rtruediv__(self, other):
        return _as_dual(other, self.derivative.size) / self


def _as_dual(value, dimension: int) -> _Dual:
    if isinstance(value, _Dual):
        return value
    return _Dual(float(value), np.zeros(dimension))


def _dual_sqrt(value: _Dual) -> _Dual:
    root = math.sqrt(value.value)
    return _Dual(root, value.derivative / (2.0 * root))


def _dual_atan2(y: _Dual, x: _Dual) -> _Dual:
    denominator = x.value * x.value + y.value * y.value
    return _Dual(
        math.atan2(y.value, x.value),
        (x.value * y.derivative - y.value * x.derivative) / denominator,
    )


def _dual_small_angle_factor(sine_squared: _Dual) -> _Dual:
    return (
        1.0
        + sine_squared / 6.0
        + 3.0 * sine_squared * sine_squared / 40.0
        + 5.0 * sine_squared * sine_squared * sine_squared / 112.0
    )


def forward_log_jacobian(anchor: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """Independent hand-written forward mode using a stable local series."""

    q, _ = _normalise(anchor)
    raw = np.asarray(direction, dtype=float)
    if raw.shape != (3,):
        raise ValueError("expected a three-vector")
    variables = [_Dual(float(raw[i]), np.eye(3)[i]) for i in range(3)]
    norm = _dual_sqrt(sum(component * component for component in variables))
    r = [component / norm for component in variables]
    c = sum(q[i] * r[i] for i in range(3))
    if c.value <= ANTIPODE_COSINE:
        raise ValueError("antipodal sphere log-map is undefined; reject this identity")
    tangent = [r[i] - c * q[i] for i in range(3)]
    sine_squared = sum(component * component for component in tangent)
    if sine_squared.value <= SMALL_SINE_SQUARED and c.value > 0.0:
        factor = _dual_small_angle_factor(sine_squared)
    else:
        sine = _dual_sqrt(sine_squared)
        factor = _dual_atan2(sine, c) / sine
    log_vector = [factor * component for component in tangent]
    basis = frozen_tangent_basis(q)
    outputs = [
        sum(basis[i, column] * log_vector[i] for i in range(3))
        for column in range(2)
    ]
    return np.vstack([output.derivative for output in outputs])


def finite_difference_log_jacobian(
    anchor: np.ndarray, direction: np.ndarray, step: float = 1e-6
) -> np.ndarray:
    if step <= 0.0:
        raise ValueError("finite-difference step must be positive")
    direction = np.asarray(direction, dtype=float)
    jacobian = np.zeros((2, 3))
    for column in range(3):
        delta = np.zeros(3)
        delta[column] = step
        jacobian[:, column] = (
            sphere_log_coordinates(anchor, direction + delta)
            - sphere_log_coordinates(anchor, direction - delta)
        ) / (2.0 * step)
    return jacobian


def _center_blocks(blocks: np.ndarray) -> np.ndarray:
    blocks = np.asarray(blocks, dtype=float)
    if blocks.ndim != 2 or blocks.shape[1] != 2 or blocks.shape[0] < 2:
        raise ValueError("expected at least two two-coordinate residual blocks")
    return blocks - np.mean(blocks, axis=0, keepdims=True)


def center_jacobian(raw_jacobian: np.ndarray) -> np.ndarray:
    raw_jacobian = np.asarray(raw_jacobian, dtype=float)
    if raw_jacobian.ndim != 2 or raw_jacobian.shape[0] % 2 != 0:
        raise ValueError("expected a 2N by d raw Jacobian")
    number_of_blocks = raw_jacobian.shape[0] // 2
    if number_of_blocks < 2:
        raise ValueError("at least two residual blocks are required")
    shaped = raw_jacobian.reshape(number_of_blocks, 2, raw_jacobian.shape[1])
    return (shaped - np.mean(shaped, axis=0, keepdims=True)).reshape(
        raw_jacobian.shape
    )


def centered_rtc_objective(
    raw_blocks: np.ndarray, scale: float, confidence: float
) -> dict[str, object]:
    """One RTC definition: centered Cauchy blocks, their IRLS weights and loss."""

    if scale <= 0.0:
        raise ValueError("Cauchy scale must be positive")
    if not 0.0 <= confidence <= 1.0:
        raise ValueError("confidence must lie in [0, 1]")
    centered = _center_blocks(raw_blocks)
    squared_norm = np.sum(centered * centered, axis=1)
    ratio = squared_norm / (scale * scale)
    block_weights = confidence / (1.0 + ratio)
    loss = 0.5 * confidence * scale * scale * float(np.sum(np.log1p(ratio)))
    return {
        "centered_blocks": centered,
        "block_weights": block_weights,
        "row_weights": np.repeat(block_weights, 2),
        "loss": loss,
        "residual_definition": "centered_sphere_log_blocks",
    }
