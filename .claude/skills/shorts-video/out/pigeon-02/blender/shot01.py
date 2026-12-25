"""01 HOOK: Man (.1), this bitch (.9) cold (1.2) as fuck (1.84)"""
import world as W; from world import *; from kit_p1 import *
C, A, L = (-.20, -.36, 1.22), (.005, 2.6, 1.175), 94
FU = 1.80
def bird1(t, **k):
    """shared by 01 and 29: t = 0 here is the loop point"""
    extra = k.pop('extra', None); hp = k.pop('hp', 1.0)
    def ov(F, q):
        heap(F, hp, .5 * q)
        if extra: F.push = 5; extra(F); F.push = 0
    H = icebird(t, over=ov, **k); beakice(H, .62); return H
def cam1(t): aim((C[0] + .018 * t, C[1] + .035 * t, C[2]), A, L, 1.6, 16)
def nose(t, H, *at_):
    for n, a in enumerate(at_): breath(f'br{n}', t, *hpt(H, (24, -60), d=.05), a, 1, .032, .6)
def draw(t):
    away = snap(t, .55) - snap(t, FU, .1)
    H = bird1(t, us=1 - away, lid=.32 - .14 * away + .30 * snap(t, FU + .14, .16) + .6 * blink(t, 1.3), h=-12 * away + 5 * pop(t, FU, .08, .05, .2) + 3 * snap(t, FU, .1), k=1 + .5 * pop(t, 1.1, .1, .4, .2))
    g = 1.2 * (snap(t, .25, .1) - 2 * snap(t, .75, .1) + 2 * snap(t, 1.25, .1) - 2.0 * snap(t, 1.9, .1))
    frozen_man(t, (g, .3), .9 * blink(t, .5, 1.6)); nose(t, H, .12, 1.15)
    snowcap('cap', -.23, 1.24, .795, .44, .34, .045); flakes(t)
if __name__ == '__main__': W.run(1, draw, cam1, box=(-.23, 1.24), lamp=(1.84, 5.0))
