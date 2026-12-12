"""March15 §§1,2,4,23. The score and picture share the same short edit."""
import json, pathlib, unittest

# Contract between the two independent renders.
class Clock(unittest.TestCase):
    def test_cut_has_exactly_the_new_cues(self):
        self.assertEqual(json.loads(pathlib.Path("cues.json").read_text()),{"fps":24,"frames":432,"steps":[6,24,43,61,79,98,115,133,152,170,187,205,224,242,259,277,296,314,331,349,367,385,403,421],"lightning":[19,23,148,151,275],"raise":[195,238],"incoming":[],"shots":[246,252,259,280,286,293,315,321,327,339,346],"pass":4})
