"""27: 'Psst, they GONE?' (T0 51.0). From above: unc's calm face, one eye opens and checks both sides, he whispers"""
from kit_r5 import *
T0 = 51.0
def draw(t):
    m = talk(T0 + t)['open']; pk = snap(t, .02, .1) * (1 - .9 * blink(t, .62)); g = track(t, (.12, 0.), (.2, -.9), (.36, -.9), (.46, .9), (.66, .9), (.74, 0.))
    box(); unc(t, hip=(0, 0, 63 + .5 * wave(t, .5)), head=(-26 + 7 * g + 2 * wave(t, .8), -5 * ease(t / .3) , 5 * ease((t - .7) / .15)), peek=pk, gaze=(g, .1), f=shave, open=.75 * m, round=.9 * (1 - ease((t - .5) / .15)) * min(1, 4 * m), brow=.6 * snap(t, .7), st=.2)
def cam(t): aim((.36 + .02 * t, 1.52, 2.0 - .04 * t), (.44, 2.13, .98), 82, 1.05, 4); roll_cam(-62)
if __name__ == '__main__': import world as W; W.run(27, draw, cam)
