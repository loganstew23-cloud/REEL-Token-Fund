"""35: And up in the window, Kevin just showed up (T0 67.17): close on the feathered judge at work, the picture opens up and Kevin + wife land huge on the sill in front of us"""
from kit_r6 import *
T0 = 67.17; TD, WD = 1.56, 1.88                                              # touch-down of Kevin / his wife
def lander(t, td, at, frm, d=.74):
    """(x, y, z), flap 0..1, squash cm: flies in from frm, lands at td"""
    k = clamp((t - td + d) / d); e = 1 - (1 - k) ** 2; h = max(0, t - td); p = A3(frm) * (1 - e) + A3(at) * e; p[2] = frm[2] + (at[2] - frm[2]) * k ** 1.6; return p, 1 - ease((t - td - .02) / .12), 4.5 * math.exp(-9 * h) * math.cos(22 * h) * (h > 0)
def draw(t):
    u = t - 4.334; m = talk(T0 + t)['open']; sill_(); court(y=S.JY); S.people(u); jblock(); loaves((.66, S.JY + .12, 1.58))
    hit = lambda a: ease((t - a + .09) / .09) * (1 - ease((t - a - .06) / .16)); q = max(hit(.16), hit(.50)) if t < .75 else .92 * ease((t - .80) / .3); s1 = snap(t, .62)
    judgebird(t, S.JY + .14, s=.62, q=q, head=(-24 + 24 * snap(t, .34) + 6 * s1, 12 - 14 * s1 - 5 * m, 12 * snap(t, 1.68)), hx=(0, 4 * snap(t, 1.66)), pitch=4 * q, lid=.36 - .3 * snap(t, 1.64) + .9 * blink(t, .36, .64, 1.7), open=m, st=.045)
    if t > TD - .76:
        p, f, z = lander(t, TD, KX, (-.50, .66, 2.06)); w = kwings(t, 8) if f > .05 else None
        kevin(t, p, -80 - 20 * f, wings=w, z=-z, pitch=-3 - 22 * f, head=(-4 + 30 * snap(t, 1.80), 3 + 8 * f, 0), hx=(0, 2 * f), lid=.36 - .2 * f + .9 * blink(t, 1.82), feet=((-2 + 7 * f, 7, -5 * f), (6 + 5 * f, -7, -7 * f)))
    if t > WD - .62:
        p, f, z = lander(t, WD, WX, (.66, .70, 2.00), .60); w = kwings(t + .04, 9) if f > .05 else None
        wife(t, p, -118 + 25 * f, wings=w, z=-z, pitch=-3 - 22 * f, head=(20 - 20 * f, 2 + 8 * f, 0), lid=.24 - .15 * f, feet=((-2 + 7 * f, 7, -5 * f), (6 + 5 * f, -7, -7 * f)))
def cam(t):
    c = ease((t - .62) / .62); A, B_ = A3((-.02, 4.4, 1.86)), A3((.015, 1.2, 1.60)); f = lambda a, b: a + (b - a) * c
    aim((.30 - .02 * t, -.28, 1.80), tuple(A + (B_ - A) * c), f(150, 53) + 2 * t, f(4.7, 1.45), f(5, 9))
if __name__ == '__main__': import world as W; W.run(35, draw, cam)
