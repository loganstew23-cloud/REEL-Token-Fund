"""16: "Best listener I ever had." (T0 22.67) On a roof ridge under the moon he leans on her shoulder, one wing round her, talks and talks with the other, sighs on 'listener' (.35); on 'had' (1.03) she slowly tips over, his head drops after her"""
from kit_r2 import *
T0 = 22.67; Z = 2.4; HAD = 1.03; HX, PX, PY = -.125, .143, 1.808
def draw(t):
    m = talk(T0 + t)['open']; sg_ = ease((t - .34) / .16) * (1 - ease((t - .74) / .16)); tip = 15 * ease((t - HAD) / .17) + 3.0 * lag(t, HAD + .17, 3, 6); slip = snap(t, HAD + .09, .10); up = snap(t, 1.36, .10)
    moon(-.55, 30, Z + 8.0, 1.9); stars_(t, 60, 60, 24, (24, 60))
    put('ridge', ridge, 0, 1.85, Z, -90)
    P_ = Tr(0, 13, 0) @ Rx(-tip) @ Tr(0, -13, 0); put('miss', lambda F: miss_plank(F, P_ @ Ry(-4), .85), PX, PY, Z - .004, -90)
    def f(F):
        i0 = len(F.P); w1, w2 = wave(t, 2.6), wave(t, 1.7, .2)
        o = hero(F, .5, open=m, z=-13 + 1.2 * sg_, puff=1.02 + .08 * sg_ + .01 * wave(t, .9), roll=-15 - 5 * slip + 4 * up, pitch=-2, feet=((7, 6, 0), (8, -8, 0)), head=(12 - 5 * wave(t, .9) - 16 * up, 2 - 6 * sg_ + 5 * slip - 3 * m, -17 - 14 * slip + 16 * up - 3 * sg_), hx=(0, 1 - 5 * slip), lid=.36 + .42 * sg_ - .30 * slip * (1 - .3 * up), st=.045, gaze=(.0 + .6 * slip * (1 - up), 0), tuft=.8 * slip); unwing(F, i0, 0); unwing(F, i0, 1); bowtie(F, o)
        t_ = 1 - .75 * sg_; w = A3((14 + 3 * w2 * t_, -14.5 - 2.0 * w1 * t_ , 21 + 5.0 * w1 * t_ - 9 * sg_)); a = 26 * w1 * t_ - 25 * sg_; tips = [w + 11.5 * A3((.35, -math.cos(math.radians(a + b)), math.sin(math.radians(a + b)))) for b in (62, 36, 10, -16)]
        arm(F, o, -1, w, tips, pole=(-.2, 1, -.8), l=(26, 24), nrm=(.95, -.3, .1), w=3.6)
        c, s_ = math.cos(math.radians(tip)), math.sin(math.radians(tip)); q = lambda y, z, x=-3.4: A3((x + 4.2, (PX - HX) * 100 + 13 + (y - 13) * c + z * s_, z * c - (y - 13) * s_)); w2_ = q(3, 26, -5.0)      # the other wing lies round her
        arm(F, o, 1, w2_, None, pole=(-1, .3, .3), l=(27, 27), sleeve=0); [F.tube([q(9, 25 - 2.6 * j, -4.2), q(14.6, 24.5 - 2.8 * j, -3.0), q(15.9, 24 - 3.0 * j, 1.0), q(12.0 - .8 * (j % 2), 23.4 - 3.3 * j, 3.4)], (1.7, 1.9, 1.7, .7), (D9, mix(D9, '#ffffff', .15), D29)[j % 3], 8, .35, seed=j, lump=.04, side=(.6, .6, .1)) for j in range(4)]
    put('hero', f, HX, 1.85, Z - .004, -90)
def cam(t): k = ease(t / 1.58); aim((-.08 + .06 * k, .28 - .02 * k, Z + .27), (-.02, 1.85, Z + .215 + .006 * k), 72 + 3 * k, 1.58, 6)
def light(): lamp('moonl', (-1.3, .7, Z + 1.7), 26, (.62, .76, 1), .5, at=(0, 1.85, Z + .2)); lamp('warm', (1.2, 1.0, Z - .1), 9, (1, .55, .25), .4, at=(0, 1.85, Z + .2))
if __name__ == '__main__': import world as W; W.run(16, draw, cam, place='night', yaw=200, props=light)
