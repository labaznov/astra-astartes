"""V4 §20. Inspect the same tessellated surfaces the renderer receives."""
import ctypes
import unittest

import numpy as np

from film import data, dll, pose


def casting(code):
    pose(108, True)
    ptr = ctypes.cast(dll.vertices(), ctypes.POINTER(ctypes.c_float))
    vertices = np.ctypeslib.as_array(ptr, shape=(int(data[34]) * 13,)).reshape(-1, 13)
    return vertices[np.isclose(vertices[:, 12], code)]


class Armour(unittest.TestCase):
    """Relief and proportions in the object's own chart before animation."""

    def test_eyes_leave_space_for_an_armoured_bridge(self):
        # §20. Bright and dim lens glass must both clear the centre line.
        lens = casting(1.)
        x = lens[(lens[:, 6] > .45) & (lens[:, 9] ** 2 < .04), 9]
        self.assertTrue(abs(x).min() > .024 and x.min() < -.14 and x.max() > .14)

    def test_the_brow_has_a_deep_overhanging_return(self):
        # §20. Two shadowed edges roll away above the eye sockets.
        brow = casting(.213)
        self.assertTrue(len(brow) > 400 and np.ptp(brow[:, 9]) > .31
                        and np.ptp(brow[:, 10]) > .067)

    def test_a_blue_keystone_tapers_between_the_inner_lens_corners(self):
        # §20. Keep a dark V between the luminous edges, even at frame 133.
        wedge = casting(.217)
        blue = wedge[wedge[:, 8] > 3 * wedge[:, 6]]
        self.assertTrue(len(blue) > 80 and max(blue[:, 11]) > .23
                        and np.ptp(blue[blue[:, 10] > -.02, 9]) > .054
                        and np.ptp(blue[blue[:, 10] < -.046, 9]) < .033)

    def test_the_centre_of_the_mask_projects_past_the_vents(self):
        # §20. The faceted centre has a dark underside.
        jaw = casting(.244)
        self.assertTrue(len(jaw) > 100 and max(jaw[:, 11]) > .273
                        and min(jaw[:, 6]) < .01)

    def test_bronze_eye_sockets_have_a_raised_wall_and_recessed_floor(self):
        # §20. Confirm distinct dark and polished relief on the skull.
        skull = casting(.313)
        self.assertTrue(len(skull) > 3200 and min(skull[:, 6]) < .01
                        and max(skull[:, 6]) > .35 and np.ptp(skull[:, 11]) > .01)

    def test_cast_feathers_form_two_broad_banks_of_ridged_metal(self):
        # §20. Measure the span in breastplate space.
        wings = casting(.314)
        self.assertTrue(len(wings) > 3000 and np.ptp(wings[:, 9]) > .65
                        and np.ptp(wings[:, 10]) > .18)

    def test_lower_feathers_end_broadly_under_the_skull(self):
        # §20. The approved compact fan ends near the jaw, above the abdomen.
        wings = casting(.314)
        tips = wings[wings[:, 10] < .134]
        self.assertTrue(len(tips) and min(tips[:, 10]) > .09
                        and np.ptp(abs(tips[:, 9])) > .028)

    def test_wing_roots_reach_under_the_skull(self):
        # §20. Avoid the dark slit separating the two castings at frame 133.
        wings = casting(.314)
        self.assertLess(min(abs(wings[:, 9])), .069)

    def test_three_lapped_stomach_plates_follow_the_ribcage(self):
        # §20. Broad, curved lamination with distinct upper and lower edges.
        ribs = casting(.315)
        self.assertTrue(len(ribs) > 1200 and np.ptp(ribs[:, 10]) > .25
                        and np.ptp(ribs[:, 9]) > .44 and np.ptp(ribs[:, 11]) > .06)

    def test_the_lower_shoulder_trim_has_a_swept_return(self):
        # §20. Rolled edging on both outer ends of both shells.
        trim = casting(.343)
        self.assertTrue(len(trim) > 800 and np.ptp(trim[:, 9]) > .49
                        and np.ptp(trim[:, 11]) > .63)
