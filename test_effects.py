"""Static checks of §9 effects in the C++ geometry submitted for rendering."""

import re
import unittest
from pathlib import Path


def effects():
    return Path("src/land.hpp").read_text(encoding="utf8").split("spray(s);")[1]


# The separate rendered-frame tests in test_film.py cover visibility and exposure.
class Effects(unittest.TestCase):
    def test_trace_layers_are_finer_than_half_the_previous_width(self):
        """§9. The warm line, hot core and veil must all be thin."""
        widths = re.findall(r"streak\([^;]+?,s\.trace,s\.eye,([.\d]+),", effects())
        self.assertTrue(len(widths) == 3 and all(
            0 < float(value) <= limit for value, limit in zip(widths, (.017, .007, .0465))
        ), widths)

    def test_no_solid_object_crosses_the_lens(self):
        """§9. Only streaks remain in the pulse geometry."""
        self.assertIsNone(re.search(r"\b(cyl|orb|plate)\(", effects()))

    def test_pulse_uses_offset_lobes_instead_of_radial_spokes(self):
        """§9. A lifted, off-centre cluster forms the compact burst."""
        source = effects()
        self.assertTrue("lobe" in source and "lean" in source and "streak(s.muzzle," not in source)

    def test_sparks_use_a_stable_seed_through_each_pulse(self):
        """§9. Isolate sparks from the changing pulse geometry and subframe rounding."""
        self.assertRegex(effects(), r"engine\.seed\([^;]*round\(s\.frame-s\.age\)")

    def test_spark_streaks_follow_curved_paths_and_fade_individually(self):
        """§9. Sample two distinct ages of each arc, with time-varying length and gain."""
        source = effects()
        self.assertTrue(source.count("arc(") >= 2 and "life" in source and "fade" in source)
