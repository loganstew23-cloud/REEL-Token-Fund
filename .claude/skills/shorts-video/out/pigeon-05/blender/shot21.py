"""21: I said, "Where?" The ghost spins on the coffin and looks for the ghost (WHERE .53)"""
from kit_r4 import *
from kit_r3 import spook
T0 = 41.67; HERO = (-22, -12, 101)
def turnto(t): return -18 + 78 * snap(t, .04) - 120 * snap(t, .27) + 60 * snap(t, .47)
def draw(t):
    row(4.6, 420); box(); unc(t, st=.3); s = ease((t - .53) / .40); land = snap(t, .93, .1); air = math.sin(math.pi * clamp((t - .53) / .40)); m = talk(T0 + t)['open']
    for i, (w, x, y, v) in enumerate((('sister', -.95, 3.5, 1.15), ('cousin', -1.9, 3.9, 1.6), ('niece', .25, 3.7, -1.1), ('deacon', 1.0, 4.1, -1.3))): runner(t, w, x, y, 0 if v > 0 else 180, abs(v), p=.3 * i, open=.75 + .2 * wave(t, 4, .3 * i), head=((-55 if v > 0 else 55) + 10 * wave(t, 1.3, i), -4, 0), st=.45)
    yaw = -80 + 360 * s; hd = turnto(t) * (1 - snap(t, .5, .1)) + 14 * wave(t, 1.6) * land
    def g(F):
        spook(F, open=m, t=t * 3, turn=hd, lean=3 * land, hem=7 * air, flare=1 + 1.0 * air, tall=1.0 + .10 * air - .07 * land * math.exp(-9 * max(0, t - .93))); ghost_feet(F, (4, 5, 5 * air), (6, -6, 9 * air))
    put('ghost', g, *bp(*HERO), yaw)
def cam(t): k = ease(t / 1.17); aim((-.05 + .06 * k, .66 + .10 * k, 1.42), (-.17, 2.2, 1.25), 66, 1.5, 4)
if __name__ == '__main__': import world as W; W.run(21, draw, cam, place='church', fill=(1.3, -32, 26))
