"""31: Got a mug and everything. (T0 58.83, 1.58 s). The mug comes up big into the picture (.43): a drawing of tired Kevin on it. On 'everything' (.79) the real one sips, two tired eyes over the rim look at us"""
from kit_r5 import *
T0 = 58.83; KY = 1.90; K = 1.02
def cam(t): z = ease((t - .74) / .30); k = t / 1.58; aim((-.24 + .12 * k, .62, 1.13 + .14 * z), (-.015 + .01 * z, KY - .12, 1.073 + .055 * z), 112 + 5 * k + 16 * z, 1.12, 14)
def draw(t):
    office(t, desk=(0, 2.2), chair=None, lamp=0, pencil=0); si = ease((t - .76) / .22); m = talk(T0 + t)['open'] * (1 - si); br = wave(t, .6); up = ease((t - .10) / .30); up2 = up + .06 * math.exp(-7 * max(0, t - .4)) * math.sin(20 * max(0, t - .4)); gulp = max(0, math.sin(2 * math.pi * 2.6 * (t - 1.0))) * (t > 1.0)
    def h(F):
        o = kev(F, .5, face=1, st=.045, open=max(m, .10 * si), puff=1.12 + .02 * br, pitch=1 - 2 * si, roll=1.5 * wave(t, .5), lid=.50 + .12 * si + .9 * blink(t, .60) - .10 * ease((t - 1.12) / .14), gaze=(0, .15), head=(-4 + 5 * snap(t, .20) + 1 * si, 6 - 5 * snap(t, .20) + 1 * si - 2 * gulp, 7 * snap(t, .20) - 7 * si), hx=(0, 1.2 * m + .6 * gulp))
        tl = 20 * si + 5 * gulp; bk = ap(o['head'], (1.80, 0, -.40)); R = Ry(-tl); sip = bk - ap(R, A3((-1.9, 0, 8.6)) * K); low = ap(o['body'], (47, -11, -46 + 47 * up2)); at = low * (1 - si) + sip * si
        kmug(F, o, None, 6 * (1 - si) - 7, tl, K, 4 * (1 - si) * wave(t, 1.4), at=at); w = ap(np.linalg.inv(o['body']), at + ap(R, A3((-1.5, -4.6, 4.2)) * K)); arm(F, o, -1, w, (w * .5 + [2, -24, -6]) if up > .3 else None, grip=.4, dirn=(.8, .30, .05), n=4)
    put('kevin', h, 0, KY, TOP, -90, cast=KEVIN)
if __name__ == '__main__': import world as W; W.run(31, draw, cam, fill=(1.9, -32, 22))
