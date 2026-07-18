import math
import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from stable_rtc import (  # noqa: E402
    analytic_log_jacobian,
    center_jacobian,
    centered_rtc_objective,
    finite_difference_log_jacobian,
    forward_log_jacobian,
    sphere_log_coordinates,
)


class StableGaugeFreeRTCTests(unittest.TestCase):
    def test_exact_solution_has_consistent_analytic_forward_and_fd_jacobians(self):
        q = np.array([0.0, 0.0, 1.0])

        analytic = analytic_log_jacobian(q, q)
        forward = forward_log_jacobian(q, q)
        finite = finite_difference_log_jacobian(q, q, step=1e-6)

        expected = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
        np.testing.assert_allclose(analytic, expected, atol=1e-12)
        np.testing.assert_allclose(forward, expected, atol=1e-12)
        np.testing.assert_allclose(finite, expected, atol=5e-12)

    def test_small_angle_chart_is_finite_and_first_order_without_epsilon_mask(self):
        alpha = 1e-12
        q = np.array([0.0, 0.0, 1.0])
        r = np.array([math.sin(alpha), 0.0, math.cos(alpha)])

        residual = sphere_log_coordinates(q, r)
        forward = forward_log_jacobian(q, r)

        np.testing.assert_allclose(residual, np.array([alpha, 0.0]), atol=1e-20)
        self.assertTrue(np.all(np.isfinite(forward)))

    def test_centered_loss_weights_and_jacobian_ignore_common_two_coordinate_shift(self):
        blocks = np.array([[0.20, -0.10], [-0.05, 0.25], [0.10, 0.05]])
        common = np.array([3.0, -2.0])
        confidence = 0.8
        raw_jacobian = np.arange(36.0).reshape(6, 6) / 20.0
        common_jacobian = np.tile(np.arange(12.0).reshape(2, 6) / 11.0, (3, 1))

        baseline = centered_rtc_objective(blocks, scale=0.4, confidence=confidence)
        shifted = centered_rtc_objective(
            blocks + common[None, :], scale=0.4, confidence=confidence
        )
        baseline_j = center_jacobian(raw_jacobian)
        shifted_j = center_jacobian(raw_jacobian + common_jacobian)

        np.testing.assert_allclose(baseline["centered_blocks"], shifted["centered_blocks"], atol=1e-14)
        np.testing.assert_allclose(baseline["block_weights"], shifted["block_weights"], atol=1e-14)
        self.assertAlmostEqual(baseline["loss"], shifted["loss"], places=14)
        np.testing.assert_allclose(baseline_j, shifted_j, atol=1e-14)

    def test_unique_loss_and_irls_weights_are_both_computed_from_centered_blocks(self):
        blocks = np.array([[1.0, 0.0], [3.0, 0.0]])
        audit = centered_rtc_objective(blocks, scale=2.0, confidence=0.5)
        expected_centered = np.array([[-1.0, 0.0], [1.0, 0.0]])
        expected_weight = 0.5 / 1.25
        expected_loss = 0.5 * 0.5 * 4.0 * (2.0 * math.log(1.25))

        np.testing.assert_allclose(audit["centered_blocks"], expected_centered, atol=1e-12)
        np.testing.assert_allclose(audit["block_weights"], [expected_weight, expected_weight])
        self.assertAlmostEqual(audit["loss"], expected_loss)
        self.assertEqual(audit["residual_definition"], "centered_sphere_log_blocks")

    def test_antipode_is_rejected_deterministically(self):
        with self.assertRaisesRegex(ValueError, "antipodal"):
            sphere_log_coordinates(
                np.array([0.0, 0.0, 1.0]), np.array([0.0, 0.0, -1.0])
            )


if __name__ == "__main__":
    unittest.main()
