"""29: Motherfucker, you ALIVE? (T0 53.67). Hero's face huge, both eyes wide, feathers fly"""
from kit_r5 import *
T0 = 53.67
def draw(t):
    m = talk(T0 + t)['open']; a = ease((t - .74) / .12); j = a * math.exp(-4 * max(0, t - .8)); box()
    wg = -52 + 98 * a + (6 + 26 * j) * wave(t, 6 if t > .74 else 2.2)
    put('hero', lambda F: hero(F, .56, puff=1 + .16 * a, pitch=-6 - 8 * a, head=(7 * snap(t, .05) - 14 * snap(t, .42) + 7 * snap(t, .72), 2 - 8 * m, 10 * snap(t, .42) - 10 * snap(t, .72) + 2 * wave(t, 9) * j), hx=(2 + 3 * a, 2 * m + 2 * a), wings=(wg, wg + 5), lid=.10 - .10 * a + .9 * blink(t, .36), gaze=(0, .1), tail=20 * a, st=.045, open=m), *bp(-30, -8, 101), -62)
    if t > .79: put('fe', lambda F: burst(F, (-30, -8, 134), t - .78, 24, 3, 240, 150, 7), *BOX)
def cam(t): aim((.12, .92 + .05 * t, 1.60), (-.222, 2.1, 1.485), 112 + 8 * ease((t - .6) / .3), 1.13, 4)
if __name__ == '__main__': import world as W; W.run(29, draw, cam)
