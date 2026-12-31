"""10: "Very." (T0 13.92) Hero's face close, a whole red chili across his beak. Bites it on 'very' (.08), the ends drop, his eyes water, his face stays dead, then fire comes out of his beak"""
from kit_r2 import *
T0 = 13.92; X, Y, Z = 0, 1.62, .62
BITE = .13
def draw(t):
    appland(t, x=.26, y=3.3, yaw=-97, hole=(20, 270, 150), k=1.0, f=lambda F: [chili(F, Tr(-14, y, z) @ Rx(-62 + 6 * wave(t, .8, i * .3)), 2.5, seed=i) for i, (y, z) in enumerate(((-24, 82), (0, 88), (24, 80)))]); m = talk(T0 + t)['open']; b = snap(t, BITE, .06); fire = ease((t - .37) / .10) * (.88 + .12 * wave(t, 9)); shut = snap(t, .33, .04)
    o_ = (.34 if t < BITE else m * (1 - shut)) + .62 * snap(t, .37, .06)
    if t < BITE: o_ = .34 + .30 * snap(t, .05, .05) - .5 * snap(t, .10, .04)
    o_ = clamp(o_); rec = lag(t, .37, 5, 6)
    def f(F):
        o = hero(F, .5, open=o_, lid=.36 - .10 * snap(t, .30, .3) + .55 * blink(t, .27), head=(2 + 3 * snap(t, .2), 4 - 9 * lag(t, BITE, 5, 9) - 6 * snap(t, .36, .06) + 5 * rec, 5), hx=(0 - 2.4 * snap(t, .37, .06), 0), st=.04, tuft=.9 * snap(t, .36, .08), puff=1 + .05 * fire, gaze=(0, .1)); H = o['head']
        eyes(F, H, .40 - .14 * snap(t, .2, .08), (0, .1)); W_ = H @ Tr(1.62, 0, -.26) @ Rz(0) @ Sc(1 / 7.75)
        if b < .5: chili(F, W_ @ Tr(0, 1.0, .1) @ Rx(13), 1.0)
        else:                                                                # two ends fly down and turn, each its own way
            u = t - BITE - .02
            for s, c, vy, w in ((-1, (-99, -1.9), -34, 260), (1, (2.1, 99), 47, -390)): chili(F, W_ @ Tr(9 * u, vy * u, 34 * u - 330 * u * u) @ Rx(w * u) @ Rz(50 * u * s) @ Rx(13), 1.0, c)
        for s in (1, -1):                                                    # water stands in the eye, then runs, uneven
            g = ease((t - .16 - .03 * s) / .25); g > .02 and F.blob(ap(H, (.72, s * .78, -.13)), (.9 * g, 1.7 * g, .75 * g), '#7cc8ff', 3, .01, mat='wet')
            for i in range(4):
                q = rnd(40 + i + 9 * s); t1 = .24 + .13 * i + .06 * q.rand(); u = (t - t1) / .42
                if 0 < u < 1.1: r = q.uniform(.55, .95); F.tube([ap(H, (.74 + .05 * u, s * (.82 + .05 * i % 2), -.18 - 1.15 * u * u)), ap(H, (.76 + .05 * u, s * (.83 + .05 * i % 2), -.30 - 1.15 * u * u))], (r * .45, r), '#6cbcff', 14, lump=.0, mat='wet')
        if fire > .03: flame(F, H @ Tr(1.72, 0, -.30) @ Ry(10) @ Sc(1 / 7.75), t, .66 * fire, 3)
        if t > .40:
            for i in range(9): q = rnd(70 + i); u = (t - .40 - .03 * i) / .4; 0 < u < 1 and F.blob(ap(H, (2.4 + 3.4 * u * q.uniform(.6, 1.2), q.uniform(-1, 1) * 1.5 * u, -.3 + q.uniform(-.2, 1.6) * u)), (.36 * (1 - u) + .08,) * 3, FL[i % 2 + 1], 1, 0, mat='glow')
    put('hero', f, X, Y, .008, -70)
def cam(t): k = t / .75; aim((-.01 - .02 * k, .70 + .03 * k, .50), (.052, 1.55, .408 - .004 * k), 80, .76, 5)
if __name__ == '__main__': import world as W; W.run(10, draw, cam, place='cloud')
