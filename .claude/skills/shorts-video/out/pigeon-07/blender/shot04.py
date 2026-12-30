"""04: "Welcome to the team." (T0 6.25, 1.5 s). HR man's face huge, all teeth, HIS mouth speaks; he comes closer and closer, the hero at the side leans away from him"""
from kit_r1 import *
T0 = 6.25
def cam(t): k = t / 1.5; aim((.0, .16 + .03 * k, 1.35), (.02, 1.5, 1.33), 82 + 7 * k, 1.2, 6)
def draw(t):
    floor(); back('wall', 4.4, band='#ff7a5c'); m = talk(T0 + t)['open']; m *= .15 < t + .06 < 1.45
    stroll(t, 'teen', -1.2, 3.4, 0, v=.8, p=.1); worker(t, 'tourist', .85, 3.0, 60, p=.4); put('scr', lambda F: (desk(F, 120, 50, 74), screen(F, (0, 0, 74), '#18a08a', t)), 1.1, 3.5, 0, -120)
    k = ease(t / .9); nod = 4 * snap(t, .11, .14) - 5 * snap(t, .42, .14) + 5 * snap(t, .73, .14)
    def f(F):
        o = person(F, 'hr', hip=(0, .8 * wave(t, .5), 62), lean=14 + 5 * k, twist=3 * wave(t, .4), head=(-4 + 3 * wave(t, .5), -3 - 6 * k + nod, 6 * wave(t, .75) + 3), hands=((30, 25, 84 + 5 * wave(t, 1.6)), (30, -25, 84 - 5 * wave(t, 1.6))), palm=((0, -.3, 1), (0, .3, 1)), grip=(.15, .15), smile=1, open=m, brow=.5 + .6 * snap(t, .73), lid=.02 + .95 * blink(t, .55, 1.28), st=.2); extra(F, 'hr', o); grin(F, o['head'], 'hr', o=m, jaw=1, h=1.6)
    put('hr', f, .105, 1.62, .02, -92)
    back_ = snap(t, .10) * .4 + snap(t, .47) * .3 + snap(t, .76) * .3
    put('hero', lambda F: hero7(F, .5, st=.05, open=0, roll=7 * back_, head=(66 - 62 * snap(t, 1.10), 2 - 10 * back_, 12 * back_), hx=(-3 * back_, 0), lid=.36 - .26 * back_ + .30 * snap(t, 1.14) + .9 * blink(t, 1.10), sw=6 * wave(t, .9)), -.155 + .04 * snap(t, 1.08, .2), 1.24, .84, -90)
if __name__ == '__main__': import world as W; W.run(4, draw, cam, fill=(1.6, -32, 26))
