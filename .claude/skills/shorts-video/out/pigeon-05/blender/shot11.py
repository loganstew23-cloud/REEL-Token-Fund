"""11: This other lady got a whole bird on her hat. (T0 21.83). Mother dabs her eyes under the hat, push up to the stiff pink bird, hero slides in to look"""
from kit_r2 import *
T0 = 21.8333; MX, MY = 0, 2.5
def cam(t): z = ease((t - 1.12) / .55); k = t / 2.5; aim((-.16 + .10 * k, .55, 1.30 + .22 * z), (MX + .01 + .04 * z + .05 * ease((t - 1.8) / .3), 2.35, 1.13 + .27 * z), 70 + 5 * k + 34 * z, 1.62, 3.2)
def draw(t):
    row(MY); d = 5 * abs(wave(t, 1.2)) * (1 - snap(t, 1.2)); nod = 5 * abs(wave(t, 1.6)); hk = snap(t, 1.0, .25)
    hd, ln = (9 * wave(t, .3, .1), 3 + nod * .5, 3 * wave(t, .8)), 6 + .6 * nod; HM = headM((0, 0, 47), ln, 0, hd); hp = lambda y: tuple(ap(HM, (10.6 + .6 * hk, y, -8.2 - 1.6 * hk)))
    def f(F, o): _M = F.M; F.M = _M @ Tr(*ap(HM, (12.3, -.6, -7.2 - 2.2 * hk))); hanky(F, (0, 0, 0), t * .5, .9); F.M = _M; tears(F, o['head'], t, 1.1, 3)
    sitter(t, 'mother', MX, MY, -90, .2, .2, f=f, head=hd, lid=.40 + .25 * abs(wave(t, .8)) - .3 * snap(t, 1.0), brow=.9 - .5 * snap(t, 1.0), lean=ln, twist=0, hands=(hp(4.2), hp(-4.2)), palm=((-1, -.35, 0), (-1, .35, 0)))
    if t > 1.8:                                                            # hero slides in beside the hat and inspects the other bird
        e = snap(t, 1.88, .16); m = talk(T0 + t)['open']; put('hero', lambda F: hero(F, .56, head=(8 * snap(t, 2.2), 3 - 4 * m, -10 * snap(t, 2.2)), hx=(2.5 * snap(t, 2.2), 0), lid=.24, st=.045, legs=False, open=m), .62 - .185 * e, 2.36, 1.135, 180)
    for i, (w, c) in enumerate((('deacon', 1), ('niece', .7))): s = (-1, 1)[i]; sitter(t, w, MX + s * .64, MY + .05, -90 - 6 * s, .36, .4 + .5 * i, cry=c)
    mourners(t + .6, MY + 1.05, seed=2, who=('cousin', 'sister', 'preacher', 'cousin'), x0=-.98, dx=.66); mourners(t + 1.4, MY + 2.1, seed=1, who=('niece', 'deacon', 'sister'), x0=-.8, dx=.8)
if __name__ == '__main__': import world as W; W.run(11, draw, cam)
