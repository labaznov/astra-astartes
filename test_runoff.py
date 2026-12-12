"""March15 §22. Inspect camera and armour particles directly on the CPU."""
import ctypes
import unittest

import numpy as np

import film


def geometry(frame, material):
    count, _ = film.pose(frame, True)
    buffer = (ctypes.c_float * (count * 13)).from_address(film.dll.vertices())
    mesh = np.ctypeslib.as_array(buffer).reshape(count, 13)
    return mesh[np.abs(mesh[:, 12] - material) < .001]


def water(frame):
    # Six angular slices and three latitude bands per wet highlight.
    return geometry(frame, 1.87).reshape(-1, 108, 13)


# Use the actual buffer so a missing call in the scene graph is caught as well.
class Runoff(unittest.TestCase):
    def test_spray_survives_without_oversized_near_lens_streaks(self):
        """§22. Thin angular size through the near plane and enough depth layers."""
        rain = geometry(108, 5).reshape(-1, 6, 13)
        depth = film.data[10] - rain[:, 0, 2]
        width = np.linalg.norm(rain[:, 1, :3] - rain[:, 0, :3], axis=1)
        counts = np.histogram(depth, [0, 3, 10, 25])[0]
        self.assertTrue(counts.min() > 900 and (width / depth).max() < .00145, counts)

    def test_highlights_are_tiny_and_within_geometry_budget(self):
        """§22. Use silver water geometry rather than large glowing sprites."""
        drops = water(199)
        self.assertTrue(0 < drops.size // 13 < 36000 and np.abs(drops[:, :, 9:12]).max() < .016)

    def test_bead_positions_follow_both_pauldrons_and_cuffs(self):
        """§22. The first fixed beads on each articulated shell move as a rigid group."""
        start = water(109)[:, :, :3].mean(axis=1)
        end = water(291)[:, :, :3].mean(axis=1)
        for offset in (0, 88, 128, 216):
            with self.subTest(offset=offset):
                a = start[offset:offset+32]
                b = end[offset:offset+32]
                self.assertTrue(len(a) == len(b) == 32 and np.linalg.norm(a-b, axis=1).min() > 5
                                and np.allclose(np.linalg.norm(a-a[0], axis=1),
                                                np.linalg.norm(b-b[0], axis=1), atol=.00006))

    def test_released_water_falls_faster_than_the_moving_metal(self):
        """§22. At least one edge drop moves down relative to its lip during a shutter."""
        for frame in (111, 178, 232):
            first = water(frame)[256:, :, 1].mean(axis=1)
            second = water(frame + .25)[256:, :, 1].mean(axis=1)
            if len(first) == len(second) and np.any(first - second > .009):
                return
        self.fail("No timed drop leaves the moving rims")
