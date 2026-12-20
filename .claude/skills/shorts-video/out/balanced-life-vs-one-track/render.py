"""Runner for 'Balanced Life vs One Track'. Silent (no music, user 2026-12-15). See ../../stick2d/motiv_run.py for commands:
  python3 render.py | beat N | png N t.. | sheet
Life meters (health, family, friends, work) sit at the top of each panel and change in global time with the story."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sets as Z
S, M = Z.S, Z.M
import motiv_run

MESSAGE = 'Same 24 hours. Different priorities.'
D = Z.DUR
#            (global time, (health, family, friends, work))  values hold between keys, eased
LEFT = [(0, (.55, .55, .55, .55)), (0 * D + 2.2, (.64, .58, .55, .56)), (1 * D + 2.2, (.74, .6, .57, .6)), (2 * D + 2.2, (.75, .76, .58, .62)),
        (3 * D + 2.2, (.76, .77, .76, .64)), (4 * D + 2.2, (.77, .78, .77, .76)), (5 * D + 2.2, (.84, .79, .78, .77)),
        (6 * D + 2.2, (.9, .9, .88, .84))]
RIGHT = [(0, (.55, .55, .55, .55)), (0 * D + 2.2, (.5, .53, .55, .64)), (1 * D + 2.2, (.38, .52, .54, .72)), (2 * D + 2.2, (.36, .3, .52, .8)),
         (3 * D + 2.2, (.33, .28, .24, .88)), (4 * D + 2.2, (.3, .26, .22, .98)), (5 * D + 2.2, (.16, .24, .2, .98)),
         (6 * D + 1.9, (.06, .08, .05, .4))]
FLASH = {0: (0, 3), 1: (0, 0), 2: (1, 1), 3: (2, 2), 4: (3, 3), 5: (0, 0)}      # beat index -> meter to ring (L, R)

def _track(keys, ramp=0.8):
    """Meters hold, then change over `ramp` s ending at each key time (so a drop lands on the action, not across a whole beat)."""
    tr = S.Track(); prev = None
    for t, v in keys:
        if prev is not None: tr.set(t - ramp, list(prev), 'linear')
        tr.set(t, list(v), 'inout'); prev = v
    return tr
TL, TR = _track(LEFT), _track(RIGHT)

def hud(c, gt):
    b = int(gt // D); lt = gt - b * D
    a = 1.0 if b < 7 else 1.0 - S.ease(min(1, max(0, (lt - 0.2) / 0.7)))           # fades out as the split opens in beat 8
    fl = FLASH.get(b) if 1.6 < lt < 3.0 else None
    M.meters(c, 0, 430, TL.at(gt), a, 540, fl[0] if fl else None)
    M.meters(c, 540, 430, TR.at(gt), a, 540, fl[1] if fl else None)

if __name__ == '__main__':
    motiv_run.main(HERE, Z, MESSAGE, hud)
