"""Far-field RTC residual on S^2 with three independent Jacobian routes."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np


ANTIPODE_EPS = 1e-8


def _normalise(vector: np.ndarray) -> tuple[np.ndarray, float]:
    vector = np.asarray(vector, dtype=float)
    norm = float(np.linalg.norm(vector))
    if vector.shape != (3,) or norm <= 1e-15:
        raise ValueError("expected a non-zero three-vector")
    return vector / norm, norm


def frozen_tangent_basis(anchor: np.ndarray) -> np.ndarray:
    """Return a deterministic 3x2 orthonormal basis frozen for one edge update.

    The coordinate axis least aligned with the anchor is selected.  The argmin
    tie break is deterministic.  The basis is not differentiated and must be
    refreshed only when the candidate graph is refreshed.
    """

    q, _ = _normalise(anchor)
    axis = np.zeros(3)
    axis[int(np.argmin(np.abs(q)))] = 1.0
    first = axis - float(axis @ q) * q
    first /= np.linalg.norm(first)
    second = np.cross(q, first)
    return np.column_stack((first, second))


def _log_map_components(q: np.ndarray, r: np.ndarray) -> tuple[np.ndarray, float, float, np.ndarray]:
    c = float(np.clip(q @ r, -1.0, 1.0))
    if c <= -1.0 + ANTIPODE_EPS:
        raise ValueError("antipodal sphere log-map is undefined; reject this edge")
    alpha = math.acos(c)
    tangent = r - c * q
    if alpha < 1e-8:
        factor = 1.0 + alpha * alpha / 6.0
    else:
        factor = alpha / math.sin(alpha)
    return factor * tangent, c, alpha, tangent


def sphere_log_residual(anchor: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """Return B(anchor)^T log_anchor(direction), a genuine two-vector."""

    q, _ = _normalise(anchor)
    r, _ = _normalise(direction)
    log_vector, _, _, _ = _log_map_components(q, r)
    return frozen_tangent_basis(q).T @ log_vector


def analytic_log_residual_jacobian(anchor: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """Analytic derivative of the 2D residual with respect to raw direction."""

    q, _ = _normalise(anchor)
    r, raw_norm = _normalise(direction)
    _, c, alpha, tangent = _log_map_components(q, r)
    basis = frozen_tangent_basis(q)
    projector_q = np.eye(3) - np.outer(q, q)
    if alpha < 1e-5:
        factor = 1.0 + alpha * alpha / 6.0
        factor_prime = -1.0 / 3.0
    else:
        sine = math.sin(alpha)
        factor = alpha / sine
        factor_prime = -1.0 / (sine * sine) + alpha * c / (sine**3)
    dlog_dunit = factor * projector_q + np.outer(tangent, factor_prime * q)
    dunit_draw = (np.eye(3) - np.outer(r, r)) / raw_norm
    return basis.T @ dlog_dunit @ dunit_draw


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
            (self.derivative * other.value - other.derivative * self.value) / (other.value**2),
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


def _dual_acos(value: _Dual) -> _Dual:
    return _Dual(math.acos(value.value), -value.derivative / math.sqrt(1.0 - value.value**2))


def forward_mode_log_residual_jacobian(anchor: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """Minimal forward-mode autodiff implementation, independent of the analytic J."""

    q, _ = _normalise(anchor)
    raw = np.asarray(direction, dtype=float)
    if raw.shape != (3,):
        raise ValueError("expected a three-vector")
    variables = [_Dual(float(raw[i]), np.eye(3)[i]) for i in range(3)]
    norm = _dual_sqrt(sum(component * component for component in variables))
    r = [component / norm for component in variables]
    c = sum(q[i] * r[i] for i in range(3))
    if c.value <= -1.0 + ANTIPODE_EPS:
        raise ValueError("antipodal sphere log-map is undefined; reject this edge")
    alpha = _dual_acos(c)
    sine = _dual_sqrt(1.0 - c * c)
    factor = alpha / sine
    log_vector = [factor * (r[i] - c * q[i]) for i in range(3)]
    basis = frozen_tangent_basis(q)
    outputs = [sum(basis[i, j] * log_vector[i] for i in range(3)) for j in range(2)]
    return np.vstack([output.derivative for output in outputs])


def finite_difference_jacobian(
    anchor: np.ndarray, direction: np.ndarray, step: float = 1e-6
) -> np.ndarray:
    direction = np.asarray(direction, dtype=float)
    jacobian = np.zeros((2, 3))
    for column in range(3):
        delta = np.zeros(3)
        delta[column] = step
        jacobian[:, column] = (
            sphere_log_residual(anchor, direction + delta)
            - sphere_log_residual(anchor, direction - delta)
        ) / (2.0 * step)
    return jacobian


def cauchy_irls_weights(residual_blocks: np.ndarray, scale: float) -> np.ndarray:
    """IRLS weights for rho(s)=c^2 log(1+s/c^2), s=||e_i||_2^2."""

    blocks = np.asarray(residual_blocks, dtype=float)
    if blocks.ndim != 2 or blocks.shape[1] != 2 or scale <= 0.0:
        raise ValueError("expected E x 2 residual blocks and a positive scale")
    squared_norm = np.sum(blocks * blocks, axis=1)
    return 1.0 / (1.0 + squared_norm / (scale * scale))
