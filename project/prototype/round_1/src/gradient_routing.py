"""Scalar regression seam for the round-0 renderer stop-gradient bug."""

from __future__ import annotations


def old_full_photo_geometry_gradient(
    geometry: float, material: float, residual_weight: float
) -> float:
    """Derivative of old R(g,m,epsilon(sg(g))) = m*g + w*g^2."""

    return material + 2.0 * residual_weight * geometry


def corrected_full_photo_geometry_gradient(
    geometry: float, material: float, residual_weight: float
) -> float:
    """Full-photo renderer and residual both consume a detached geometry snapshot."""

    del geometry, material, residual_weight
    return 0.0


def route_table() -> dict[str, tuple[str, ...]]:
    return {
        "geometry": ("photo_low", "surface", "rtc_gated"),
        "material": ("photo_full", "pbr_regulariser"),
        "lighting": ("photo_full", "light_regulariser"),
        "appearance_residual": ("photo_full",),
    }


def discrete_operation_modes() -> dict[str, str]:
    return {
        "candidate_refresh": "detached",
        "visibility": "detached",
        "bvh_first_hit": "out_of_scope_far_field_only",
        "mesh_extraction": "post_hoc",
        "uv_parameterization": "post_hoc",
        "knn_bake": "post_hoc",
    }


def _central_difference(function, value: float, step: float) -> float:
    return (function(value + step) - function(value - step)) / (2.0 * step)


def finite_difference_block_gradients(
    geometry: float, material: float, target: float, step: float
) -> dict[str, float]:
    """One scalar iteration with the stopped geometry snapshot held fixed."""

    frozen_geometry = float(geometry)

    def full_with_geometry(_geometry_parameter: float) -> float:
        prediction = material * frozen_geometry
        return 0.5 * (prediction - target) ** 2

    def low_with_geometry(geometry_parameter: float) -> float:
        return 0.5 * (geometry_parameter - target) ** 2

    def full_with_material(material_parameter: float) -> float:
        prediction = material_parameter * frozen_geometry
        return 0.5 * (prediction - target) ** 2

    return {
        "photo_full_to_geometry": _central_difference(full_with_geometry, geometry, step),
        "photo_low_to_geometry": _central_difference(low_with_geometry, geometry, step),
        "photo_full_to_material": _central_difference(full_with_material, material, step),
    }
