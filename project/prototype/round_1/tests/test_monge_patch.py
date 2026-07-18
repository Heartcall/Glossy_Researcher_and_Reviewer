import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from monge_observability import (  # noqa: E402
    PARAMETER_NAMES,
    deterministic_gate,
    gauge_projector,
    information_spectrum,
    monge_position_normal,
    normal_only_absorption,
    oracle_cameras_for_common_reflection,
    projected_rtc_system,
)


class ThreeDimensionalMongePatchTests(unittest.TestCase):
    def setUp(self):
        self.theta = np.array([0.10, 0.05, -0.04, 0.30, 0.06, -0.20])
        self.uv = np.array(
            [
                [-0.45, -0.30],
                [-0.40, 0.25],
                [-0.15, 0.42],
                [0.05, -0.38],
                [0.18, 0.32],
                [0.38, -0.22],
                [0.42, 0.12],
                [0.25, 0.44],
            ]
        )
        self.q = np.array([0.20, -0.10, 0.9746794344808963])
        self.q /= np.linalg.norm(self.q)
        self.cameras = oracle_cameras_for_common_reflection(
            self.theta, self.uv, self.q, distance=3.0
        )

    def test_monge_parameters_jointly_determine_position_normal_and_curvature(self):
        theta = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
        position, normal = monge_position_normal(theta, u=1.0, v=2.0)
        np.testing.assert_allclose(position, np.array([1.0, 2.0, 33.0]), atol=1e-12)
        np.testing.assert_allclose(
            normal,
            np.array([-16.0, -20.0, 1.0]) / np.sqrt(657.0),
            atol=1e-12,
        )
        self.assertEqual(
            PARAMETER_NAMES,
            ("z0", "slope_u", "slope_v", "curvature_uu", "curvature_uv", "curvature_vv"),
        )

    def test_gauge_projector_removes_common_two_component_environment_shift(self):
        projector = gauge_projector(number_of_observations=8)
        common_shift = np.tile(np.array([1.25, -0.75]), 8)
        np.testing.assert_allclose(projector @ common_shift, np.zeros(16), atol=1e-12)
        self.assertEqual(np.linalg.matrix_rank(projector, tol=1e-10), 14)

    def test_projected_system_has_real_3d_multivariable_jacobian_and_nonzero_rank(self):
        residual, jacobian, projector = projected_rtc_system(
            self.theta, self.uv, self.cameras, self.q, step=1e-6
        )
        self.assertEqual(residual.shape, (16,))
        self.assertEqual(jacobian.shape, (16, 6))
        self.assertEqual(projector.shape, (16, 16))
        np.testing.assert_allclose(residual, np.zeros(16), atol=2e-12)
        self.assertGreaterEqual(np.linalg.matrix_rank(jacobian, tol=1e-7), 4)

    def test_independent_normals_absorb_rtc_while_wrong_surface_positions_remain(self):
        wrong_theta = self.theta + np.array([0.12, 0.08, -0.07, -0.18, 0.13, 0.22])
        audit = normal_only_absorption(
            true_theta=self.theta,
            wrong_theta=wrong_theta,
            uv=self.uv,
            cameras=self.cameras,
            common_reflection=self.q,
        )
        self.assertLess(audit["rtc_residual_norm"], 1e-10)
        self.assertGreater(audit["position_rmse"], 0.05)

    def test_parameter_normalisation_exposes_raw_unit_sensitivity(self):
        jacobian = np.diag([1.0, 100.0])
        raw = information_spectrum(jacobian)
        normalised = information_spectrum(jacobian, parameter_scale=np.array([1.0, 0.01]))
        self.assertAlmostEqual(raw["condition"], 10000.0)
        self.assertAlmostEqual(normalised["condition"], 1.0)
        np.testing.assert_allclose(normalised["positive_eigenvalues"], np.ones(2), atol=1e-12)

    def test_rank_failure_uses_deterministic_skip_rtc_fallback(self):
        decision = deterministic_gate(
            jacobian=np.ones((4, 3)),
            required_rank=3,
            min_positive_eigenvalue=1e-4,
            max_condition=1e4,
        )
        self.assertEqual(decision["rtc_weight"], 0.0)
        self.assertEqual(decision["fallback"], "skip_rtc_keep_surface_terms")
        self.assertEqual(decision["reason"], "rank_deficient")


if __name__ == "__main__":
    unittest.main()
