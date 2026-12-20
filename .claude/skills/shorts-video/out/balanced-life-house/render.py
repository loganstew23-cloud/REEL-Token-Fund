"""Runner for 'Balanced Life vs One Track: THE HOUSE'. Silent. Commands: see ../../stick2d/motiv_run.py
  python3 render.py | beat N | png N t.. | sheet"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sets as Z
S, M = Z.S, Z.M
import motiv_run

MESSAGE = 'Same 24 hours. Different priorities.'
D = Z.DUR
#            (global time of the change, (health, family, friends, work)); each change ramps over the 0.8 s before it
LEFT = [(0, (.55, .55, .55, .55)), (0 * D + 2.2, (.64, .58, .55, .56)), (1 * D + 2.2, (.74, .6, .57, .6)), (2 * D + 2.2, (.75, .76, .58, .62)),
        (3 * D + 2.2, (.76, .77, .76, .64)), (4 * D + 2.2, (.77, .78, .77, .76)), (5 * D + 2.2, (.84, .79, .78, .77)),
        (6 * D + 2.2, (.9, .9, .88, .84))]
RIGHT = [(0, (.55, .55, .55, .55)), (0 * D + 2.2, (.5, .53, .55, .64)), (1 * D + 2.2, (.38, .52, .54, .72)), (2 * D + 2.2, (.36, .3, .52, .8)),
         (3 * D + 2.2, (.33, .28, .24, .88)), (4 * D + 2.2, (.3, .26, .22, .98)), (5 * D + 2.2, (.16, .2, .2, .98)),
         (6 * D + 1.9, (.06, .08, .05, .4)), (7 * D + 2.8, (.22, .42, .22, .42))]   # beat 8: he opens the door, family + health start to come back
FLASH = {0: (0, 3), 1: (0, 0), 2: (1, 1), 3: (2, 2), 4: (3, 3), 5: (0, 1)}

def _track(keys, ramp=0.8):
    tr = S.Track(); prev = None
    for t, v in keys:
        if prev is not None: tr.set(t - ramp, list(prev), 'linear')
        tr.set(t, list(v), 'inout'); prev = v
    return tr
TL, TR = _track(LEFT), _track(RIGHT)

def hud(c, gt):
    b = int(gt // D); lt = gt - b * D
    fl = FLASH.get(b) if 1.6 < lt < 3.0 else None
    M.meters(c, 0, 430, TL.at(gt), 1.0, 540, fl[0] if fl else None)
    M.meters(c, 540, 430, TR.at(gt), 1.0, 540, fl[1] if fl else None)
    a = S.ease(min(1.0, gt / 0.5), 'out')                                    # side labels (user 2026-12-16), whole video
    motiv_run.side_tag(c, 270, 340, 'BALANCED LIFE', M.WARM, a)
    motiv_run.side_tag(c, 810, 340, 'UNBALANCED LIFE', M.COLD, a)

if __name__ == '__main__':
    motiv_run.main(HERE, Z, MESSAGE, hud, msg_y=196)
