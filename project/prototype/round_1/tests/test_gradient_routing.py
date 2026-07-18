import pathlib
import sys
import unittest

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from gradient_routing import (  # noqa: E402
    corrected_full_photo_geometry_gradient,
    discrete_operation_modes,
    finite_difference_block_gradients,
    old_full_photo_geometry_gradient,
    route_table,
)


class GradientRoutingRegressionTests(unittest.TestCase):
    def test_full_renderer_geometry_input_is_stopped_not_only_residual_geometry(self):
        self.assertEqual(
            corrected_full_photo_geometry_gradient(
                geometry=0.5, material=2.0, residual_weight=3.0
            ),
            0.0,
        )

    def test_old_round0_formula_would_leak_geometry_gradient(self):
        self.assertEqual(
            old_full_photo_geometry_gradient(
                geometry=0.5, material=2.0, residual_weight=3.0
            ),
            5.0,
        )

    def test_geometry_route_excludes_full_photo_and_asset_bake(self):
        self.assertEqual(
            route_table()["geometry"],
            ("photo_low", "surface", "rtc_gated"),
        )

    def test_discrete_operations_are_detached_or_post_hoc(self):
        self.assertEqual(
            discrete_operation_modes(),
            {
                "candidate_refresh": "detached",
                "visibility": "detached",
                "bvh_first_hit": "out_of_scope_far_field_only",
                "mesh_extraction": "post_hoc",
                "uv_parameterization": "post_hoc",
                "knn_bake": "post_hoc",
            },
        )

    def test_one_iteration_finite_difference_has_zero_for_forbidden_block(self):
        gradients = finite_difference_block_gradients(
            geometry=0.5, material=2.0, target=0.0, step=1e-6
        )
        self.assertAlmostEqual(gradients["photo_full_to_geometry"], 0.0, places=12)
        self.assertAlmostEqual(gradients["photo_low_to_geometry"], 0.5, places=8)
        self.assertAlmostEqual(gradients["photo_full_to_material"], 0.5, places=8)


if __name__ == "__main__":
    unittest.main()
