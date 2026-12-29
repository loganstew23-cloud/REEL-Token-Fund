"""06: Now everybody dressed up, crying. (T0 9.83, 2.42 s)  Hero sits up in the box, looks at the sobbing pews, at us, at the pews; on 'crying' the tears shoot out like fountains"""
from kit_r1 import *
from shot04 import bed_unc
T0 = 9.83
def cam(t): k = ease(t / 2.42); aim((.36 - .03 * k, .98 + .10 * k, 1.74), (-.60 - .01 * k, 3.0, 1.12), 46 + 9 * k, 2.1, 7)
def draw(t):
    m = talk(T0 + t)['open']; box(dip=2); bed_unc(t + 9.83, st=.35); jet = ease((t - 1.62) / .12); T = t + 9.8
    row(3.62); row(4.75)
    def gush(p):                                                            # loose drops of different sizes, up and out over the hanky, so they do not read as a string of beads
        def f(F, o):
            if jet < .05: return
            for s in (1, -1):
                for i in range(6):
                    r = lambda j: (math.sin(12.9 * i + 78.2 * j + 5 * s + 31 * p) * 43758.5) % 1
                    u = (T * 1.7 + p + i / 6 + .10 * r(1)) % 1; w = 9 + 7 * r(2); h = 20 + 9 * r(3); z = (1.3 + 1.1 * r(4)) * jet * min(1, 8 * u, 5 * (1 - u))
                    F.blob(ap(o['head'], (9 + 5 * u, s * (4 + w * u), h * u - 34 * u * u)), (z, z, z * 1.35), '#9fdcff', 1, .02, mat='wet')
        return f
    for i, (w, x, c) in enumerate((('niece', -2.12, .8), ('sister', -1.58, 1), ('mother', -1.04, .9), ('cousin', -.50, 1))):
        a = clamp(c * (.75 + .25 * jet)); sitter(T, w, x, 3.62, -90 + (22, 14, 16, 8)[i], .28, .3 + .37 * i, cry=a, f=gush(i * .3))
    for i, (w, x, c) in enumerate((('deacon', -2.75, .9), ('cousin', -2.12, 0), ('preacher', -1.5, .7), ('niece', -.9, 1))): sitter(T + 1.1, w, x, 4.75, -80, .42, .2 + .43 * i, cry=c, name='b' + w)
    p = ease((t - .08) / .13); ov = 1 + .12 * math.sin(clamp((t - .2) / .3) * 9.4) * math.exp(-5 * max(0, t - .2)); us = snap(t, 1.02) * (1 - snap(t, 1.62)) + snap(t, 2.14)
    def f(F): lying(F, up=.92 * p * ov, turn=34 * p, open=m, st=.045, head=(p * (-50 + 16 * snap(t, .42) - 18 * snap(t, .72) + 122 * us), 4 - 5 * m, 0), hx=(0, 1.4 * m), lid=.36 - .06 * us + .9 * blink(t, .60, 1.42))
    put('hero', f, *BOX); cover(30, 8, t, cap=(200, 97))
if __name__ == '__main__': W.run(6, draw, cam)
