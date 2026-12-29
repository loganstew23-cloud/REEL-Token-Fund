"""13: Then the preacher asked for a moment of silence. (T0 27.08). He lifts one hand, all go still, he bows his head; hero looks about, the only one who does not get it"""
from kit_r2 import *
T0 = 27.0833
def cam(t): k = t / 2.17; aim((-.95 + .08 * k, .05, 1.46), (-.205 - .01 * k, 3.0, 1.40), 71 + 8 * k, 2.95, 3.4)
def draw(t):
    m = talk(T0 + t)['open']; h = ease((t - .12) / .3); b = ease((t - 1.5) / .3); q = ease((t - .5) / .5)
    box()
    stander(t, 'preacher', -.36, 3.05, -98, .22, z=.26, twist=0, head=(12 * snap(t, .75, .3) - 24 * snap(t, 1.1, .3) + 12 * b, 1 + 21 * b, 0), lean=3 + 5 * b, hands=((23, 18, 70 + 2 * b), mix_((22, -24, 72), (24, -27 + 3 * b, 146 - 9 * b), h)), palm=((-.5, -.6, -.3), mix_((0, .3, -1), (1, .1, .15), h)), grip=(.4, .5 - .45 * h), elbow=(None, (-.2, -1, -.5)), lid=.08 + .9 * blink(t, .9) + .9 * b * (t > 1.4), brow=.3 + .3 * b)
    for i, (w, x, y) in enumerate((('deacon', -.88, 4.0), ('niece', .02, 3.9), ('cousin', .42, 4.1))): bb = ease((t - 1.55 - .1 * i) / .3); stander(t + i, w, x, y, -90 + (8, -8, 0)[i], .42, .3 * i, z=.2, head=(14 * (1 - i) * (1 - bb), 3 + 20 * bb, 0), lid=.1 + .85 * bb, brow=.6)
    tn = -20 + 46 * snap(t, .22) - 70 * snap(t, .85) + 44 * snap(t, 1.35) + 20 * snap(t, 1.8)
    put('hero', lambda F: hero(F, .56, head=(tn, 1 - 4 * m, 10 * snap(t, 1.8)), lid=.36 - .2 * snap(t, .22) + .2 * snap(t, 1.35) + .9 * blink(t, .5, 1.62), st=.045, open=m), *bp(-17, -8, 101), -80)
if __name__ == '__main__': import world as W; W.run(13, draw, cam, place='altar', yaw=122)
