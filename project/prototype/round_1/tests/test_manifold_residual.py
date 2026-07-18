import math
import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from manifold_rtc import (  # noqa: E402
    analytic_log_residual_jacobian,
    cauchy_irls_weights,
    finite_difference_jacobian,
    forward_mode_log_residual_jacobian,
    sphere_log_residual,
)


class SphereLogResidualTests(unittest.TestCase):
    def test_known_rotation_has_two_component_first_order_residual(self):
        alpha = 0.2
        q = np.array([0.0, 0.0, 1.0])
        r = np.array([math.sin(alpha), 0.0, math.cos(alpha)])

        residual = sphere_log_residual(q, r)

        np.testing.assert_allclose(residual, np.array([alpha, 0.0]), atol=1e-12)
        self.assertEqual(residual.shape, (2,))

    def test_analytic_forward_mode_and_finite_difference_jacobians_agree(self):
        q = np.array([0.2, -0.3, 0.9327379053088815])
        q = q / np.linalg.norm(q)
        r = np.array([-0.1, 0.4, 0.9110433579144299])
        r = r / np.linalg.norm(r)

        analytic = analytic_log_residual_jacobian(q, r)
        forward = forward_mode_log_residual_jacobian(q, r)
        finite = finite_difference_jacobian(q, r, step=1e-6)

        np.testing.assert_allclose(analytic, forward, rtol=2e-10, atol=2e-10)
        np.testing.assert_allclose(analytic, finite, rtol=2e-5, atol=2e-6)

    def test_antipodal_boundary_is_rejected_deterministically(self):
        with self.assertRaisesRegex(ValueError, "antipodal"):
            sphere_log_residual(np.array([0.0, 0.0, 1.0]), np.array([0.0, 0.0, -1.0]))

    def test_cauchy_irls_weight_operates_on_vector_block_norm(self):
        blocks = np.array([[0.0, 0.0], [3.0, 4.0]])
        weights = cauchy_irls_weights(blocks, scale=5.0)
        np.testing.assert_allclose(weights, np.array([1.0, 0.5]), atol=1e-12)


if __name__ == "__main__":
    unittest.main()
