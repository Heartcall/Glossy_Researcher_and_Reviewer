"""Small faithful surface-Gaussian forward seam; not an official CUDA renderer."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np


@dataclass(frozen=True)
class SurfaceGaussianState:
    positions: np.ndarray
    log_scales: np.ndarray
    rotations: np.ndarray
    opacity_logits: np.ndarray
    surface_slopes: np.ndarray
    material: np.ndarray

    def __post_init__(self):
        positions = np.asarray(self.positions, dtype=float)
        number = positions.shape[0] if positions.ndim == 2 else -1
        expected = {
            "positions": (number, 3),
            "log_scales": (number, 2),
            "rotations": (number,),
            "opacity_logits": (number,),
            "surface_slopes": (number, 2),
            "material": (number,),
        }
        for name, shape in expected.items():
            value = np.asarray(getattr(self, name), dtype=float)
            if value.shape != shape or not np.all(np.isfinite(value)):
                raise ValueError(f"invalid surface-Gaussian block: {name}")
        if number <= 0 or np.any(positions[:, 2] <= 0.0):
            raise ValueError("at least one positive-depth surface Gaussian is required")


@dataclass(frozen=True)
class DensificationSnapshot:
    refresh_iteration: int
    sort_order: tuple[int, ...]
    projected_radii: tuple[float, ...]
    opacity_values: tuple[float, ...]
    split_candidates: tuple[int, ...]
    mode: str = "detached_refresh_snapshot"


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


def _dual_exp(value: _Dual) -> _Dual:
    exponential = math.exp(value.value)
    return _Dual(exponential, exponential * value.derivative)


def _dual_sin(value: _Dual) -> _Dual:
    return _Dual(math.sin(value.value), math.cos(value.value) * value.derivative)


def _dual_cos(value: _Dual) -> _Dual:
    return _Dual(math.cos(value.value), -math.sin(value.value) * value.derivative)


def _dual_sqrt(value: _Dual) -> _Dual:
    root = math.sqrt(value.value)
    return _Dual(root, value.derivative / (2.0 * root))


def _dual_sigmoid(value: _Dual) -> _Dual:
    if value.value >= 0.0:
        probability = 1.0 / (1.0 + math.exp(-value.value))
    else:
        exponential = math.exp(value.value)
        probability = exponential / (1.0 + exponential)
    return _Dual(probability, probability * (1.0 - probability) * value.derivative)


def _flatten_state(state: SurfaceGaussianState) -> tuple[np.ndarray, dict[str, slice]]:
    arrays = {
        "position": np.asarray(state.positions, dtype=float).reshape(-1),
        "log_scale": np.asarray(state.log_scales, dtype=float).reshape(-1),
        "rotation": np.asarray(state.rotations, dtype=float).reshape(-1),
        "opacity": np.asarray(state.opacity_logits, dtype=float).reshape(-1),
        "surface": np.asarray(state.surface_slopes, dtype=float).reshape(-1),
        "material": np.asarray(state.material, dtype=float).reshape(-1),
    }
    pieces = []
    slices = {}
    start = 0
    for name, array in arrays.items():
        stop = start + array.size
        slices[name] = slice(start, stop)
        pieces.append(array)
        start = stop
    return np.concatenate(pieces), slices


def _state_from_flat(
    values: np.ndarray, template: SurfaceGaussianState, slices: dict[str, slice]
) -> SurfaceGaussianState:
    number = template.positions.shape[0]
    return SurfaceGaussianState(
        positions=values[slices["position"]].reshape(number, 3),
        log_scales=values[slices["log_scale"]].reshape(number, 2),
        rotations=values[slices["rotation"]].reshape(number),
        opacity_logits=values[slices["opacity"]].reshape(number),
        surface_slopes=values[slices["surface"]].reshape(number, 2),
        material=values[slices["material"]].reshape(number),
    )


def _dual_blocks(
    state: SurfaceGaussianState, branch: str
) -> tuple[dict[str, np.ndarray], dict[str, slice]]:
    values, slices = _flatten_state(state)
    identity = np.eye(values.size)
    geometry_names = {"position", "log_scale", "rotation", "opacity", "surface"}
    dual_values = []
    for index, value in enumerate(values):
        block_name = next(name for name, block_slice in slices.items() if index in range(block_slice.start, block_slice.stop))
        derivative = (
            np.zeros(values.size)
            if branch == "full_photo" and block_name in geometry_names
            else identity[index]
        )
        dual_values.append(_Dual(float(value), derivative))
    number = state.positions.shape[0]
    blocks = {
        "position": np.asarray(dual_values[slices["position"]], dtype=object).reshape(number, 3),
        "log_scale": np.asarray(dual_values[slices["log_scale"]], dtype=object).reshape(number, 2),
        "rotation": np.asarray(dual_values[slices["rotation"]], dtype=object).reshape(number),
        "opacity": np.asarray(dual_values[slices["opacity"]], dtype=object).reshape(number),
        "surface": np.asarray(dual_values[slices["surface"]], dtype=object).reshape(number, 2),
        "material": np.asarray(dual_values[slices["material"]], dtype=object).reshape(number),
    }
    return blocks, slices


def _render_dual(
    blocks: dict[str, np.ndarray],
    target_pixel: tuple[float, float],
    focal_length: float,
) -> tuple[_Dual, dict[str, object]]:
    number = blocks["position"].shape[0]
    alphas = []
    colors = []
    projected = []
    rotated_offsets = []
    for index in range(number):
        x, y, z = blocks["position"][index]
        u = focal_length * x / z
        v = focal_length * y / z
        dx = target_pixel[0] - u
        dy = target_pixel[1] - v
        cosine = _dual_cos(blocks["rotation"][index])
        sine = _dual_sin(blocks["rotation"][index])
        rotated_x = cosine * dx + sine * dy
        rotated_y = -sine * dx + cosine * dy
        scale_x = _dual_exp(blocks["log_scale"][index, 0])
        scale_y = _dual_exp(blocks["log_scale"][index, 1])
        exponent = -0.5 * (
            (rotated_x / scale_x) * (rotated_x / scale_x)
            + (rotated_y / scale_y) * (rotated_y / scale_y)
        )
        footprint = _dual_exp(exponent)
        alpha = _dual_sigmoid(blocks["opacity"][index]) * footprint
        slope_u, slope_v = blocks["surface"][index]
        normal_z = 1.0 / _dual_sqrt(1.0 + slope_u * slope_u + slope_v * slope_v)
        color = blocks["material"][index] * (0.5 + 0.5 * normal_z)
        alphas.append(alpha)
        colors.append(color)
        projected.append((u, v))
        rotated_offsets.append((rotated_x, rotated_y))

    order = tuple(
        sorted(
            range(number),
            key=lambda index: (blocks["position"][index, 2].value, index),
        )
    )
    dimension = alphas[0].derivative.size
    transmittance = _Dual(1.0, np.zeros(dimension))
    composite = _Dual(0.0, np.zeros(dimension))
    transmittances = []
    for index in order:
        transmittances.append(transmittance)
        composite = composite + transmittance * alphas[index] * colors[index]
        transmittance = transmittance * (1.0 - alphas[index])
    trace = {
        "projected_centers": tuple(
            (pair[0].value, pair[1].value) for pair in projected
        ),
        "rotated_offsets": tuple(
            (pair[0].value, pair[1].value) for pair in rotated_offsets
        ),
        "alphas": tuple(value.value for value in alphas),
        "colors": tuple(value.value for value in colors),
        "transmittances": tuple(value.value for value in transmittances),
        "sort_order": order,
        "sort_mode": "detached_stable_depth",
        "composited_value": composite.value,
    }
    return composite, trace


def _rtc_loss_dual(blocks: dict[str, np.ndarray], target: float) -> _Dual:
    dimension = blocks["position"][0, 0].derivative.size
    loss = _Dual(0.0, np.zeros(dimension))
    for index in range(blocks["position"].shape[0]):
        residual = (
            blocks["position"][index, 2]
            + 0.3 * blocks["surface"][index, 0]
            - 0.2 * blocks["surface"][index, 1]
            - target
        )
        loss = loss + 0.5 * residual * residual
    return loss


def _loss_dual(
    state: SurfaceGaussianState,
    branch: str,
    target: float,
    target_pixel: tuple[float, float],
    focal_length: float,
) -> tuple[_Dual, dict[str, object] | None, dict[str, slice]]:
    blocks, slices = _dual_blocks(state, branch)
    if branch == "rtc":
        return _rtc_loss_dual(blocks, target), None, slices
    prediction, trace = _render_dual(blocks, target_pixel, focal_length)
    residual = prediction - target
    return 0.5 * residual * residual, trace, slices


def _gradient_blocks(
    derivative: np.ndarray, state: SurfaceGaussianState, slices: dict[str, slice]
) -> dict[str, np.ndarray]:
    number = state.positions.shape[0]
    return {
        "position": derivative[slices["position"]].reshape(number, 3),
        "log_scale": derivative[slices["log_scale"]].reshape(number, 2),
        "rotation": derivative[slices["rotation"]].reshape(number),
        "opacity": derivative[slices["opacity"]].reshape(number),
        "surface": derivative[slices["surface"]].reshape(number, 2),
        "material": derivative[slices["material"]].reshape(number),
    }


def render_trace(
    state: SurfaceGaussianState,
    target_pixel: tuple[float, float] = (0.0, 0.0),
    focal_length: float = 1.0,
) -> dict[str, object]:
    if focal_length <= 0.0:
        raise ValueError("focal length must be positive")
    blocks, _ = _dual_blocks(state, "full_photo")
    _, trace = _render_dual(blocks, target_pixel, focal_length)
    return trace


def render_value(
    state: SurfaceGaussianState,
    target_pixel: tuple[float, float] = (0.0, 0.0),
    focal_length: float = 1.0,
) -> float:
    return float(render_trace(state, target_pixel, focal_length)["composited_value"])


def _numeric_loss(
    values: np.ndarray,
    template: SurfaceGaussianState,
    slices: dict[str, slice],
    branch: str,
    target: float,
    target_pixel: tuple[float, float],
    focal_length: float,
    frozen_geometry_values: np.ndarray | None,
) -> float:
    effective = np.array(values, copy=True)
    if branch == "full_photo" and frozen_geometry_values is not None:
        for name in ("position", "log_scale", "rotation", "opacity", "surface"):
            effective[slices[name]] = frozen_geometry_values[slices[name]]
    state = _state_from_flat(effective, template, slices)
    loss, _, _ = _loss_dual(state, branch, target, target_pixel, focal_length)
    return float(loss.value)


def render_loss_and_gradients(
    state: SurfaceGaussianState,
    branch: str,
    target: float,
    target_pixel: tuple[float, float] = (0.0, 0.0),
    focal_length: float = 1.0,
    finite_difference_step: float = 1e-6,
) -> dict[str, object]:
    if branch not in {"full_photo", "low_photo", "rtc"}:
        raise ValueError("branch must be full_photo, low_photo or rtc")
    if finite_difference_step <= 0.0:
        raise ValueError("finite-difference step must be positive")
    loss, trace, slices = _loss_dual(
        state, branch, target, target_pixel, focal_length
    )
    values, _ = _flatten_state(state)
    finite = np.zeros_like(values)
    frozen_geometry = np.array(values, copy=True) if branch == "full_photo" else None
    for index in range(values.size):
        positive = np.array(values, copy=True)
        negative = np.array(values, copy=True)
        positive[index] += finite_difference_step
        negative[index] -= finite_difference_step
        finite[index] = (
            _numeric_loss(
                positive,
                state,
                slices,
                branch,
                target,
                target_pixel,
                focal_length,
                frozen_geometry,
            )
            - _numeric_loss(
                negative,
                state,
                slices,
                branch,
                target,
                target_pixel,
                focal_length,
                frozen_geometry,
            )
        ) / (2.0 * finite_difference_step)
    return {
        "branch": branch,
        "loss": loss.value,
        "trace": trace,
        "autodiff_gradients": _gradient_blocks(loss.derivative, state, slices),
        "finite_difference_gradients": _gradient_blocks(finite, state, slices),
        "renderer_scope": "numpy_dual_surface_gaussian_smoke_not_official_2dgs_cuda",
    }


def densification_snapshot(
    state: SurfaceGaussianState, refresh_iteration: int
) -> DensificationSnapshot:
    if refresh_iteration < 0:
        raise ValueError("refresh iteration must be non-negative")
    positions = np.array(state.positions, copy=True)
    scales = np.exp(np.array(state.log_scales, copy=True))
    opacities = 1.0 / (1.0 + np.exp(-np.array(state.opacity_logits, copy=True)))
    radii = np.max(scales, axis=1) / positions[:, 2]
    order = tuple(sorted(range(len(positions)), key=lambda index: (positions[index, 2], index)))
    split = tuple(
        int(index)
        for index in range(len(positions))
        if radii[index] > 0.25 and opacities[index] > 0.30
    )
    return DensificationSnapshot(
        refresh_iteration=refresh_iteration,
        sort_order=order,
        projected_radii=tuple(float(value) for value in radii),
        opacity_values=tuple(float(value) for value in opacities),
        split_candidates=split,
    )
