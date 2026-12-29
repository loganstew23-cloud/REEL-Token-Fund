"""22: Shit, now I'm running. Everybody runs out (the camera stands in the door), the ghost overtakes them all (1.05)"""
from kit_r4 import *
from kit_r3 import spook
T0 = 42.83
def far(at=(0, 5.6, 0, 0)):
    """the empty altar end with the box, unc under the open lid"""
    box(at=at); unc(0, at=at, st=.45)
def gy(t): return 3.15 - 1.0 * t - 1.25 * ease((t - .30) / .75)                # ghost: distance to the door
def draw(t):
    far(); m = talk(T0 + t)['open']
    for i, (w, x, y, v, a, yw) in enumerate((('sister', .37, 2.75, .95, 'up', -89), ('deacon', -.42, 2.45, .85, 'run', -92), ('mother', -.12, 3.45, 1.0, 'up', -90), ('cousin', .72, 3.7, 1.25, 'run', -94), ('niece', .20, 4.4, 1.3, 'up', -88), ('preacher', -.70, 4.1, 1.35, 'up', -87))):
        runner(t, w, x, y, yw, v, p=.37 * i, arms=a, st=.36, wob=3, round=.35, smile=-.6, open=.75 + .2 * wave(t, 3.3, .3 * i), **(dict(hat=hat_on(w, 3 + 2.5 * wave(t, 2.6, i * .3), 0, 6 * wave(t, 2.6))) if w in HATS else {}))
    ph = 7.5 * t; hop = abs(math.sin(math.pi * ph)); look = 42 * snap(t, .16) - 42 * snap(t, .42) - 46 * snap(t, .62) + 46 * snap(t, .84)
    def g(F):
        spook(F, open=m, t=t * 4, turn=look, lean=7, hem=6 + 5 * hop, run=.62, flare=1.25, tall=1.02 + .05 * hop)
        ghost_feet(F, *[(4 + 13 * math.cos(math.pi * ph + k), s * 6, max(0, 11 * math.sin(math.pi * ph + k)) + 1) for s, k in ((1, 0), (-1, math.pi))])
    put('ghost', g, -.02 - .10 * math.sin(2.6 * t + .4), gy(t), 0, -90 + 6 * wave(t, 1.9), roll=5 * wave(t, 3.75))
def cam(t): k = t / 1.58; e = ease((t - .35) / .9); aim((.03, -.55 - .15 * k, .74 - .14 * e), (0, 2.4, .98 - .30 * e), 46, gy(t) + .55 + .5 * (1 - e), 7)
if __name__ == '__main__': import world as W; W.run(22, draw, cam, place='altar', fill=(1.6, -32, 26))
