"""r4's own helpers (shots 26-33)."""
from world import *
import clay
from clay import _HC, MATS
def eye_m(HM, s, gaze=(0, 0), cross=0, up=0):
    """matrix on the front of the hawk's eye s (+1 / -1): x = out of the eye, z = up, 1 unit = eye radius"""
    k = unit(A3((.92, s * (.27 - .24 * cross) + .42 * gaze[0], .02 + .40 * gaze[1]))); y = unit(np.cross((0, 0, 1.0), k)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = k * .37, y * .37, np.cross(k, y) * .37; m[:3, 3] = A3((.58, s * .56, .14)) + k * .37 * 1.035; return HM @ m
def drumstick(F, M, k=1.0, t=0):
    """golden roast leg, flat enough to sit in a pupil; middle at 0, faces +x"""
    m = M @ Sc(k) @ Rx(38); F.blob((0, 0, .26), (.10, .36, .40), '#d9791c', 3, .02, m, mat='horn'); F.tube([(0, 0, 0), (0, 0, -.34)], (.22, .10), '#d9791c', 10, .4, m, side=(1, 0, 0), lump=0, mat='horn'); F.tube([(0, 0, -.32), (0, 0, -.62)], .075, '#fff6e2', 8, .6, m, side=(1, 0, 0), lump=0, mat='horn'); [F.blob((0, .085 * s, -.68), (.06, .10, .10), '#fff6e2', 2, 0, m, mat='horn') for s in (1, -1)]; F.blob((.09, .13, .40), (.03, .07, .13), '#ffd58a', 2, 0, m, mat='horn')
def glaze(F, i0=0, i1=None, tint=(1.12, 1.02, .66), k=.7):
    """BUTTERED: everything drawn since F.P index i0 gets shiny and a little yellow (feathers stick together)"""
    for j in range(i0, len(F.P) if i1 is None else i1):
        v, tt, col, m, r = F.P[j]
        if MATS[m] in ('clay', 'skin', 'hair'): F.P[j] = (v, tt, np.clip(np.asarray(col) * (1 - k + k * np.array(tint)), 0, 1), MATS.index('wet'), r)
