"""March15 §21. Project the foundry mesh through the live camera."""
import ctypes as ct
import unittest

import numpy as np

import film


def skyline(material):
    count = film.dll.terrain()
    data = (ct.c_float * (count * 13)).from_address(film.dll.vertices())
    mesh = np.ctypeslib.as_array(data).reshape(count, 13)
    return mesh[mesh[:, 12] == material]


def project(points, frame):
    film.pose(frame, False)
    eye, right, up, look = np.array(film.data[8:20]).reshape(4, 3)
    offsets = points[:, :3] - eye
    depth = offsets @ look
    rays = offsets[depth > 0] / depth[depth > 0, None]
    return .5 + (rays @ np.stack([right, up]).T) * [.28125, -.5] / film.data[32]


# The skyline is static terrain. Screen coordinates use a top-left origin.
class Skyline(unittest.TestCase):
    def test_foundries_form_distinct_profiles_on_both_sides(self):
        x, y, z = skyline(3.26)[:, :3].T
        self.assertTrue(all(np.any((x * side > 7) & (y > 5)) for side in (-1, 1)))

    def test_new_mesh_respects_the_vertex_budget(self):
        count = len(skyline(3.26)) + len(skyline(4))
        self.assertTrue(0 < count < 125000)

    def test_furnace_windows_are_tiny_and_warm(self):
        lights = skyline(4)
        red, green, blue = lights[:, 6:9].T
        self.assertTrue(len(lights) > 60 and np.all((red > green) & (green > blue))
                        and np.ptp(lights[:, :3].reshape(-1, 6, 3), axis=1).max() < .18)

    def test_each_window_is_attached_to_a_facade(self):
        shell = skyline(3.26)
        lights = skyline(4)[:, :3].reshape(-1, 6, 3).mean(axis=1)
        self.assertTrue(len(lights) > 0 and all(
            np.any(np.linalg.norm(shell[:, :3] - p, axis=1) < .26) for p in lights))

    def test_the_opening_sky_stays_clear(self):
        shell = skyline(3.26)
        self.assertTrue(len(shell) and all(
            not np.any(np.all((uv >= 0) & (uv <= 1), axis=1))
            for uv in (project(shell, f) for f in (0, 24, 48))))

    def test_glow_flanks_the_march_and_late_shot(self):
        lights = skyline(4)
        for frame, side in ((176, 1), (279, -1), (359, 1), (359, -1)):
            with self.subTest(frame=frame, side=side):
                x, y = project(lights, frame).T
                offset = side * (x - .5)
                self.assertTrue(np.any((offset > .2) & (offset < .49)
                                       & (y > .12) & (y < .69)))

    def test_right_furnaces_reach_the_medium_portrait(self):
        x, y = project(skyline(4)[::6], 133).T
        self.assertGreaterEqual(np.count_nonzero((x > .8) & (x < .985)
                                                 & (y > .18) & (y < .62)), 4)

    def test_windows_have_a_range_of_apertures_and_close_groups(self):
        points = skyline(4)[:, :3].reshape(-1, 6, 3)
        sizes = np.linalg.norm(np.ptp(points, axis=1), axis=1)
        centres = points.mean(axis=1)
        pitch = np.linalg.norm(np.diff(centres, axis=0), axis=1)
        self.assertTrue(sizes.max() > sizes.min() * 1.8
                        and np.count_nonzero(pitch < .17) > 8)
