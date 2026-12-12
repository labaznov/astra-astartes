"""Read the fictional prop in the camera and local coordinate frames."""
import ctypes as ct
import unittest
import numpy as np
from film import pose, dll, data
from test_motion import samples


def relief():
    _, clock = pose(240, False)
    count = dll.relief(clock)
    array = ct.cast(dll.vertices(), ct.POINTER(ct.c_float))
    return np.ctypeslib.as_array(array, shape=(count * 13,)).reshape(count, 13).copy()


def view(frame):
    glove = samples(frame, frame+1)[0, 5]
    pose(frame, False)
    eye = np.array(data[8:11])
    axes = np.array(data[11:20]).reshape(3, 3)
    front = np.array(data[20:23])
    p = (np.array([glove, front]) - eye) @ axes.T
    return (p[:, :2]/p[:, 2:]/data[32]*360)


# The diagnostic stream uses exactly the same mesh and transforms as the movie.
class Relic(unittest.TestCase):
    def test_diagonal_carry_reads_against_the_body(self):
        # 16.1 An off-axis view must retain lateral extent in the picture.
        spans = np.array([view(n)[1]-view(n)[0] for n in [165, 176, 187, 199]])
        self.assertTrue(np.all(spans[:, 0]>116) and np.min(np.linalg.norm(spans,axis=1))>181, spans)

    def test_silhouette_reaches_past_the_glove(self):
        # 16. Front attachment and gesture share one origin.
        glove = samples(184,185)[0,5]
        pose(184, False)
        self.assertGreater(np.linalg.norm(np.array(data[20:23])-glove),1.)

    def test_cast_relief_has_an_extended_profile(self):
        # 18 Measure the finished art in its own chart.
        length = np.ptp(relief()[:, 9:12], axis=0)
        self.assertTrue(0.16<length[0]<.306 and length[1]>.61 and length[2]>1.39, length)

    def test_gold_and_charcoal_have_actual_geometry(self):
        # 18. Brass relief over dark metal, replacing the red disc.
        r,g,b = relief()[:,6:9].T
        self.assertTrue(np.sum((r>.26)&(g>.115)&(b<.125))>4000 and
                        np.sum((r<.08)&(b<.10))>10000 and np.sum((r>.12)&(r>4*g)&(r>5*b))==0)

    def test_light_origin_sits_at_the_front_face(self):
        # 16.1 Sample coordinates after the same model transformation as the actor.
        a = relief()
        pose(240,False)
        self.assertLess(np.linalg.norm(a[:, :3]-np.array(data[20:23]),axis=1).min(),.035)
    def test_no_glowing_target_on_the_compact_front(self):
        # 18. Inspect the tip of the sculpture where it dominates the end card.
        a = relief()
        nose = a[a[:,11]>a[:,11].max()-.065]
        self.assertTrue(len(nose)>110 and np.ptp(nose[:,9])<.161 and np.all(a[:,12]==np.float32(1.72)))
    def test_card_turn_exposes_the_side_after_the_last_pass(self):
        # 18. Visible turn to viewer left, clear of the face.
        self.assertTrue(view(359)[1,0]<-81 and np.linalg.norm(view(359)[1]-view(359)[0])>83,view(359))
    def test_prop_is_carried_across_the_chest_in_the_portrait(self):
        # 19.1 Both ends must fit in the frame and follow a shallow diagonal.
        x,y=view(133)
        self.assertTrue(-310<y[1]<-94 and (y-x)[0]>358 and -.45<(y-x)[1]/(y-x)[0]<-.08, (x,y))
