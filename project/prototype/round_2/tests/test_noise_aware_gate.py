import dataclasses
import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from noise_aware_gate import GateCalibration, evaluate_gate  # noqa: E402


def calibration(noise_std: float) -> GateCalibration:
    return GateCalibration(
        parameter_std=(1.0, 1.0, 1.0, 1.0, 1.0, 1.0),
        parameter_units=("m", "1", "1", "m^-1", "m^-1", "m^-1"),
        angular_noise_covariance=(
            (noise_std * noise_std, 0.0),
            (0.0, noise_std * noise_std),
        ),
        rank_relative_tolerance=1e-10,
        max_condition=10.0,
        min_absolute_information=100.0,
        threshold_source="G0a_preregistered_design_v1",
    )


class FixedScaleNoiseAwareGateTests(unittest.TestCase):
    def test_uniformly_weak_jacobian_keeps_structure_but_closes_absolute_gate(self):
        jacobian = np.eye(6)
        strong = evaluate_gate(jacobian, theoretical_rank_cap=6, calibration=calibration(0.01))
        weak = evaluate_gate(
            1e-3 * jacobian,
            theoretical_rank_cap=6,
            calibration=calibration(0.01),
        )

        self.assertTrue(strong["structural_pass"])
        self.assertTrue(weak["structural_pass"])
        self.assertAlmostEqual(strong["structural_condition"], weak["structural_condition"])
        self.assertTrue(strong["absolute_pass"])
        self.assertFalse(weak["absolute_pass"])
        self.assertAlmostEqual(
            weak["minimum_absolute_information"]
            / strong["minimum_absolute_information"],
            1e-6,
        )
        self.assertEqual(weak["reason"], "below_absolute_information")

    def test_more_angular_noise_reduces_absolute_information_and_can_close_gate(self):
        jacobian = np.eye(6)
        low_noise = evaluate_gate(jacobian, 6, calibration(0.01))
        high_noise = evaluate_gate(jacobian, 6, calibration(0.20))

        self.assertTrue(low_noise["absolute_pass"])
        self.assertFalse(high_noise["absolute_pass"])
        self.assertAlmostEqual(
            high_noise["minimum_absolute_information"]
            / low_noise["minimum_absolute_information"],
            (0.01 / 0.20) ** 2,
        )

    def test_single_triplet_rank_cap_cannot_request_six_parameter_rank(self):
        decision = evaluate_gate(np.eye(6), theoretical_rank_cap=4, calibration=calibration(0.01))

        self.assertFalse(decision["structural_pass"])
        self.assertFalse(decision["gate_pass"])
        self.assertEqual(decision["reason"], "insufficient_residual_subspace")
        self.assertEqual(decision["fallback"], "skip_rtc_keep_surface_terms")

    def test_calibration_is_frozen_and_reports_units_without_self_column_scaling(self):
        fixed = calibration(0.01)
        before = fixed.parameter_std
        with self.assertRaises(dataclasses.FrozenInstanceError):
            fixed.min_absolute_information = 0.0

        decision = evaluate_gate(np.eye(6), theoretical_rank_cap=6, calibration=fixed)

        self.assertEqual(fixed.parameter_std, before)
        self.assertEqual(decision["parameter_scale_source"], "fixed_prior_standard_deviation")
        self.assertEqual(decision["noise_scale_source"], "fixed_angular_covariance")
        self.assertEqual(decision["threshold_source"], "G0a_preregistered_design_v1")
        self.assertEqual(decision["parameter_units"], fixed.parameter_units)
        self.assertNotIn("column_norm", " ".join(decision.keys()))
        self.assertNotIn("equilibr", " ".join(decision.keys()))


if __name__ == "__main__":
    unittest.main()
