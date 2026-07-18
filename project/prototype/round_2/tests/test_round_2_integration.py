import pathlib
import sys
import unittest

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from run_round_2_audit import run_audit  # noqa: E402


class Round2G0bIntegrationTests(unittest.TestCase):
    def test_detector_to_joint_gate_to_renderer_seam(self):
        audit = run_audit(performance_repeats=2, training_step_repeats=2)

        self.assertLess(audit["stable_rtc"]["exact_max_three_route_error"], 5e-12)
        self.assertLess(audit["stable_rtc"]["common_shift_loss_difference"], 1e-14)
        self.assertTrue(audit["information_gate"]["strong"]["gate_pass"])
        self.assertFalse(audit["information_gate"]["weak_1e_minus_3"]["absolute_pass"])
        self.assertFalse(audit["information_gate"]["higher_noise"]["absolute_pass"])
        self.assertEqual(audit["g0b"]["single_triplet"]["theoretical_rank_cap"], 4)
        self.assertFalse(audit["g0b"]["single_triplet"]["gate_pass"])
        self.assertEqual(audit["g0b"]["joint_three_identity"]["numerical_rank"], 6)
        self.assertTrue(audit["g0b"]["joint_three_identity"]["gate_pass"])
        self.assertEqual(audit["g0b"]["cycle_count"], 3)
        self.assertEqual(audit["detector_metrics"]["reject_all_gt_coverage"], 0.0)
        self.assertLess(audit["renderer_seam"]["max_full_photo_geometry_gradient"], 1e-12)
        self.assertGreater(audit["renderer_seam"]["minimum_low_photo_geometry_block_norm"], 1e-10)
        self.assertGreater(audit["renderer_seam"]["rtc_position_gradient_norm"], 1e-10)
        self.assertGreater(audit["renderer_seam"]["rtc_surface_gradient_norm"], 1e-10)
        self.assertEqual(audit["graph_performance"]["join_strategy"], "adjacency_cycle_join")
        self.assertEqual(audit["graph_performance"]["overhead_kill_threshold"], 0.10)
        self.assertEqual(
            audit["graph_performance"]["overhead_pass"],
            audit["graph_performance"]["refresh_to_training_window_ratio"] <= 0.10,
        )

    def test_scientific_fields_are_deterministic_across_runs(self):
        first = run_audit(performance_repeats=1, training_step_repeats=1)
        second = run_audit(performance_repeats=1, training_step_repeats=1)
        self.assertEqual(first["scientific_fingerprint"], second["scientific_fingerprint"])


if __name__ == "__main__":
    unittest.main()
