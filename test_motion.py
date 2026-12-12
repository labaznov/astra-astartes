"""Physical checks on the actual articulated poses in revision 2."""
import ctypes as ct
import unittest

import numpy as np
from film import cues, data as state, dll, pose


def samples(begin, end):
    rows = []
    data = (ct.c_float * 45)()
    for frame in range(begin, end):
        _, clock = pose(frame, False)
        dll.articulation(clock, data)
        rows.append(data[:])
    return np.array(rows).reshape(-1, 15, 3)


# Test sustained motion in the actor's moving frame.
class Motion(unittest.TestCase):
    def test_articulation_matches_the_foot_plant(self):
        # 13.1 Check heel height on the actual foot from each side.
        a = samples(152, 178)
        self.assertTrue(abs(a[8, 0, 1] - .245) < .001 and abs(a[25, 6, 1] - .245) < .001)
    def test_shoulders_allow_a_reserve_of_bend_in_the_elbows(self):
        # 13.2 Overextension used to snap both elbows straight.
        a = samples(40, 246)
        self.assertLess(np.linalg.norm(a[:, [4, 10]] - a[:, [3, 9]], axis=2).max(), .541)

    def test_elbows_and_gloves_move_without_snapping(self):
        # 13.2 Second differences include the handoff into the raised position.
        a = samples(40, 246)
        offsets = a[:, [4, 5, 10, 11]] - a[:, 12:13]
        self.assertLess(np.linalg.norm(np.diff(offsets, n=2, axis=0), axis=2).max(), .019)

    def test_loaded_glove_is_heavy_and_free_arm_is_quiet(self):
        # 13, 19.1. While free, restrict total world travel, which includes rotation of the chest.
        a = samples(36, 100)
        heavy, free = np.ptp(a[:, [5, 11], 2] - a[:, 13:14, 2], axis=0)
        self.assertTrue(.09 < heavy < .25 and .29 < free < .49, (heavy, free))

    def test_opposite_glove_arrives_with_each_heel(self):
        # 13.2, 19.1. Before support, a loaded wrist may trail by a frame, but cannot lead its own leg.
        a = samples(0, 100)
        hands = a[:, [11, 5], 2] - a[:, 13:14, 2]
        offsets = [np.argmax(hands[k-5:k+6, i % 2]) - 5
                   for i, k in enumerate(cues["steps"]) if k < 96]
        self.assertLessEqual(max(abs(v) for v in offsets), 2, offsets)

    def test_head_floats_over_the_transferring_hips(self):
        # 13.2 Limit the left-right pendulum on both body masses.
        hips, head = np.ptp(samples(100, 195)[:, [12, 14], 0], axis=0)
        self.assertTrue(hips < .126 and head < .153, (hips, head))

    def test_trailing_boot_has_time_to_pass_the_support_leg(self):
        # 13.2 Check through the final title as well.
        a = samples(0, 432)
        self.assertLess(np.max(np.diff(a[:, [0, 6], 2], axis=0)), .157)

    def test_knees_do_not_pop_through_the_stride(self):
        # 13.2 Inspect both legs in the travelling reference frame.
        a = samples(0, 432)
        knees = a[:, [1, 7]] - a[:, 12:13]
        self.assertLess(np.linalg.norm(np.diff(knees, n=2, axis=0), axis=2).max(), .026)

    def test_boot_clears_the_road_without_lifting_like_a_parade(self):
        # 13.2 Require the heel to start through before the old delayed swing.
        a = samples(0, 432)
        self.assertLess(np.max(a[:, [0, 6], 1]), .389)

    def test_leading_toe_rolls_up_before_the_heel_meets_the_road(self):
        # 13.3 The sole is .245 below the ankle with a .382 forward tip.
        gaps = []
        for i, strike in enumerate(cues["steps"]):
            for f in (strike - 5, strike - 4):
                pose(f, False)
                pitch = state[36+i%2]
                floor = state[24+3*(i%2)] - .245*np.cos(pitch)
                gaps.append((floor-.382*np.sin(pitch), floor+.241*np.sin(pitch)))
        toe, heel = np.min(gaps, axis=0)
        self.assertTrue(toe > .085 and heel > .035, (toe, heel))
    def test_both_gloves_travel_with_the_silhouette_during_the_hero_view(self):
        # 19.1 Both hands now stay fixed to the heavy silhouette in the medium and the wide.
        a = samples(130,195)
        separation = np.linalg.norm(a[:,5]-a[:,11],axis=1)
        self.assertTrue(.68<separation.min() and separation.max()<.99 and np.ptp(separation)<.003, separation)
    def test_medium_shot_retains_the_helmet(self):
        # 19.2 Read the projected head anchor at every pose in the transition.
        def height(i, head):
            pose(i, False)
            point = head - state[8:11]
            return 360*(1-point.dot(state[14:17])/point.dot(state[17:20])/state[32])
        self.assertGreater(min(height(i,row[14]) for i,row in enumerate(samples(121,146),121)),88)
    def test_title_extends_the_camera_move_with_the_walking_actor(self):
        # 23.1. Compare camera coordinates relative to the advancing character.
        positions=np.loadtxt('build/path.txt')[359:]
        self.assertTrue(len(positions)==73 and positions[0,2]-positions[-1,2]>.4
                        and abs(positions[0,0]-positions[-1,0])>.35
                        and np.abs(np.diff(positions[:,2],n=2)).max()<.005,
                        (len(positions),positions[-1,:3]))
    def test_each_last_step_has_the_expected_support_interval(self):
        # 23. World-space contact brackets must lock both feet in every exposure.
        from film import contacts
        for f in range(359,432):
            a=contacts(f)
            self.assertTrue(len(a)==6 and a[0]<=f<a[2] and a[3]<=f<a[5]
                            and min(np.diff(a[:3]))==18 and min(np.diff(a[3:]))==18,(f,a))
