"""Screen checks for the advertising cut, March15 §§10, 12."""
import unittest

import numpy as np


def card(frame, tone):
    from signature import sign
    data = sign(bytes([tone]) * (960 * 540 * 3), 960, 540, frame)
    return np.frombuffer(data, np.uint8).reshape(540, 960, 3)[::-1]


# The signature occupies the bottom of the picture after the encoder flips it.
class Signature(unittest.TestCase):
    def test_small_preview_has_a_legible_signature(self):
        # 12. Text below the white brand line needs enough height on a phone.
        y, x = np.where(card(359, 0)[466:492, :, 0] > 170)
        self.assertTrue(np.ptp(y) >= 17 and np.ptp(x) > 300)

    def test_title_uses_the_supplied_spelling(self):
        from signature import COPY
        self.assertEqual(COPY, ("OpenAI", "Astra 6.3", "ASTRA...ASTARTES"))

    def test_earlier_pictures_are_returned_unchanged(self):
        from signature import sign
        data = bytes([149, 53, 87]) * (304 * 171)
        self.assertIs(sign(data, 304, 171, 299), data)

    def test_the_action_area_is_untouched(self):
        self.assertTrue(np.all(card(315, 173)[:351] == 173))

    def test_bright_type_stays_in_the_lower_centre(self):
        y, x = np.where(card(322, 0)[:, :, 0] > 170)
        self.assertTrue(399 <= y.min() < 415 < 475 < y.max() <= 491
                        and 384 < np.ptp(x) < 461 and abs(x.max() + x.min() - 960) < 8)

    def test_the_two_levels_are_separately_readable(self):
        red = card(359, 0)[:, :, 0]
        self.assertTrue(np.count_nonzero(red[400:461] > 180) > 3700
                        and np.count_nonzero(red[466:492] > 180) > 650
                        and not np.any(red[461:466] > 100))

    def test_the_entrance_builds_in_stages(self):
        energy = [card(f, 0).sum() for f in (300, 306, 311, 322)]
        self.assertTrue(0 < energy[0] < energy[1] < energy[2] < energy[3])

    def test_light_crosses_the_centre_on_the_flash(self):
        peaks = [card(f, 0)[400:455, 460:500, 0].mean() for f in (312, 315, 318)]
        self.assertGreater(peaks[1], max(peaks[0], peaks[2]))

    def test_bright_footage_is_shaded_locally(self):
        red = card(332, 255)[428, :, 0]
        self.assertTrue(red[0] == 255 and red[290:670].min() < 105 < red[290:670].max())

    def test_the_backlight_rolls_off_without_a_visible_edge(self):
        red = card(333, 255)[351:394, 480, 0]
        self.assertLess(np.abs(np.diff(red.astype(float))).max(), 7)

    def test_the_final_frame_holds_the_complete_title(self):
        self.assertTrue(np.array_equal(card(322, 31), card(359, 31)))
