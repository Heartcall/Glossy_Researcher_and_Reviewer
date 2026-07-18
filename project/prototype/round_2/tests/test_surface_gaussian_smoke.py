import dataclasses
import pathlib
import sys
import unittest

import numpy as np

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from surface_gaussian_smoke import (  # noqa: E402
    SurfaceGaussianState,
    densification_snapshot,
    render_loss_and_gradients,
    render_trace,
    render_value,
)


def state():
    return SurfaceGaussianState(
        positions=np.array([[0.20, -0.15, 1.20], [-0.25, 0.10, 1.80]]),
        log_scales=np.array([[-1.0, -0.5], [-0.7, -1.2]]),
        rotations=np.array([0.40, -0.30]),
        opacity_logits=np.array([0.20, -0.40]),
        surface_slopes=np.array([[0.20, -0.10], [-0.15, 0.25]]),
        material=np.array([0.80, 0.30]),
    )


class SurfaceGaussianRendererSeamTests(unittest.TestCase):
    def test_forward_trace_contains_projection_footprint_opacity_sort_and_compositing(self):
        base = state()
        trace = render_trace(base, target_pixel=(0.05, -0.02), focal_length=1.0)

        np.testing.assert_allclose(
            trace["projected_centers"][0],
            base.positions[0, :2] / base.positions[0, 2],
        )
        self.assertEqual(trace["sort_order"], (0, 1))
        self.assertEqual(trace["sort_mode"], "detached_stable_depth")
        a0, a1 = trace["alphas"]
        c0, c1 = trace["colors"]
        self.assertAlmostEqual(trace["composited_value"], a0 * c0 + (1.0 - a0) * a1 * c1)

        for field, index, delta in (
            ("positions", (0, 0), 0.05),
            ("log_scales", (0, 0), 0.10),
            ("rotations", (0,), 0.10),
            ("opacity_logits", (0,), 0.10),
        ):
            changed = np.array(getattr(base, field), copy=True)
            changed[index] += delta
            modified = dataclasses.replace(base, **{field: changed})
            self.assertNotAlmostEqual(
                render_value(modified, target_pixel=(0.05, -0.02)),
                trace["composited_value"],
                places=10,
            )

    def test_full_photo_stops_every_geometry_block_but_keeps_material_gradient(self):
        audit = render_loss_and_gradients(
            state(), branch="full_photo", target=0.10, target_pixel=(0.05, -0.02)
        )

        for route in ("autodiff_gradients", "finite_difference_gradients"):
            gradients = audit[route]
            for block in ("position", "log_scale", "rotation", "opacity", "surface"):
                np.testing.assert_allclose(gradients[block], 0.0, atol=1e-12)
            self.assertGreater(np.linalg.norm(gradients["material"]), 1e-8)

    def test_low_photo_and_rtc_keep_allowed_geometry_paths_nonzero(self):
        low = render_loss_and_gradients(
            state(), branch="low_photo", target=0.10, target_pixel=(0.05, -0.02)
        )
        rtc = render_loss_and_gradients(state(), branch="rtc", target=0.0)

        for block in ("position", "log_scale", "rotation", "opacity", "surface"):
            self.assertGreater(np.linalg.norm(low["autodiff_gradients"][block]), 1e-10)
        self.assertGreater(np.linalg.norm(rtc["autodiff_gradients"]["position"]), 1e-10)
        self.assertGreater(np.linalg.norm(rtc["autodiff_gradients"]["surface"]), 1e-10)
        for block in low["autodiff_gradients"]:
            np.testing.assert_allclose(
                low["autodiff_gradients"][block],
                low["finite_difference_gradients"][block],
                rtol=2e-5,
                atol=2e-7,
            )

    def test_depth_order_and_densification_state_are_detached_snapshots(self):
        base = state()
        snapshot = densification_snapshot(base, refresh_iteration=100)
        copied_order = snapshot.sort_order
        copied_radii = snapshot.projected_radii
        base.positions[:, 2] = base.positions[::-1, 2]
        base.log_scales[:] = 10.0

        self.assertEqual(snapshot.sort_order, copied_order)
        self.assertEqual(snapshot.projected_radii, copied_radii)
        self.assertEqual(snapshot.mode, "detached_refresh_snapshot")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            snapshot.refresh_iteration = 101


if __name__ == "__main__":
    unittest.main()
