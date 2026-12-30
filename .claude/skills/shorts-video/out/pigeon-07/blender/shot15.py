"""15: Line went down, and a grown-ass man cried (T0 27.83, 2.83 s). The red line drops off the board and down the wall (.37 to .8), all heads follow. The big bearded man holds it in ... and sobs into the hero's wing (2.12)"""
from kit_r3 import *
T0 = 27.83; WALL = 3.0; BX, BZ, BW = -.27, 152, 112; CR = 2.08; HP = (-.30, 1.92, 1.04)
def cam(t):
    d = t / 2.83; k = ease((t - .95) / .7); aim((.06 - .06 * d, -.35, 1.42 - .02 * k), (-.02 + .08 * k, 2.2, 1.40 - .09 * k), 56 + 2 * d + 19 * k, 2.4 - .1 * k, 7)
def fall(t): u = clamp((t - .30) / .46); return u ** 1.7
def draw(t):
    floor(); back('wall', WALL, band='#ffc52e'); side(1, 2.4); side(-1, 2.4); m = talk(T0 + t)['open']
    P = [(4, y * BW, z + BZ - 125) for y, z in DNL] + [(5, .345 * BW, 101 + BZ - 160), (1.8, .36 * BW, 70), (1.8, .35 * BW, 8)]; P[-3] = (4, .335 * BW, BZ - 56)
    G = [(3.4, y * BW, z + BZ - 125) for y, z in UPL]; red = along(P, .05 + .95 * fall(t))
    put('bd', lambda F: (cboard(F, BW, 106, legs=0, z=BZ), fat(F, red, '#e0201c', 3.6)), BX, WALL - .04, 0, -90)
    put('cab', cabinet, HP[0], HP[1] + .02, 0, -90)
    # the man: watches it fall, lip shakes, swells up, dives into the wing
    lk = snap(t, .42, .3); tr = ease((t - 1.0) / .25); inh = ease((t - 1.45) / .5) * (1 - ease((t - CR) / .1)); c = ease((t - CR) / .17); sob = c * abs(wave(t - CR, 2.4)); q = tr * (1 - c) * wave(t, 9)
    hip = (-3 * c + 1.2 * inh, 0, 62.4 + 1.2 * inh - 1.5 * sob); ya = -150
    hd = (-62 * (1 - tr) + 30 * tr + 4 * c, -8 * (1 - lk) + 14 * lk * (1 - tr) - 9 * inh + 16 * c + 5 * sob, -10 * (1 - c) * tr + 1.0 * q - 16 * c)
    def g(F, o):
        if t > 1.30: drops(F, o['head'], t, 11 if c > .5 else 4, 1.25 if c > .5 else 1.0, fly=c > .5)
    j = ease((t - .95) / .3); ha = (A3((10, 33, 62)) * (1 - j) + A3((37, 9, 101)) * j) * (1 - c) + A3((31, 20, 104 - 2 * sob)) * c; hb = (A3((10, -33, 62)) * (1 - j) + A3((37, -9, 101)) * j) * (1 - c) + A3((36, -16, 100 - 2 * sob)) * c
    stander(t, 'bigman', .44 - .13 * c, 2.02, ya, st=.24, f=g, hip=hip, lean=2 - 4 * inh + 24 * c + 3 * sob, twist=0, hands=(tuple(ha), tuple(hb)) if inh + c > .02 or tr > 0 else (None, None), grip=(.7, .7), head=hd, smile=.7 * (1 - lk) - .9 * tr, brow=.3 * lk + .7 * tr, lid=.05 + .22 * tr + .35 * c + .3 * sob, gaze=(0, 0))
    # hero: follows the line, looks at the man, looks at us while he is being cried on
    a = snap(t, .10); b = snap(t, .46); e = snap(t, .98); f_ = snap(t, 1.52); g_ = snap(t, 2.42); hy = 126 * a * (1 - e) + 72 * e * (1 - f_) + 52 * snap(t, 2.12) * (1 - g_)
    w = ease((t - 1.95) / .14); wi = -62 * (1 - w) + 30 * w - 5 * sob
    put('hero', lambda F: hero7(F, .56, st=.045, open=m, head=(hy, -6 * a * (1 - b) + 12 * b * (1 - e) - 12 * e * (1 - f_) + 5 * f_, 8 * g_), wings=(wi, -66) if w > .02 else None, roll=-5 * c - 2 * sob, lid=.36 - .16 * e * (1 - f_) + .16 * g_ + .9 * blink(t, .95, 1.55, 2.45), sw=6 * wave(t, 1.2) * c), *HP, -92)
    aghast(t, 'gran', -1.0, 2.55, -50, .55, .3, look=(35, -4)); aghast(t, 'hr', .98, 2.6, -120, .62, .8, look=(-25, 0))
if __name__ == '__main__': import world as W; W.run(15, draw, cam)
