"""20: He said, "Do you see the thief in this room?" (T0 39.33, 2.42 s). Blue nose to beak with the hero, who eats the proof off his own chest"""
from kit_r4 import *
T0 = 39.33
def draw(t):
    m = talk(T0 + t)['open']; q = ease((t - .55) / .3); say = m * q; bird = m * (1 - q); lean_ = 10 + 13 * ease((t - .50) / .35) + 2 * wave(t, .5); sw = ease((t - 1.60) / .25); X, Y = .30, 1.55
    put('stand', stand, X + .26, Y + .27, 0, -90)
    with slide(-.55, 1.2): put('bench', bench_, 0, BY, 0, -90); put('throne', throne, 0, BY + .55, .98, -90); judge(t, up=.2, st=.4, lean=10 + 8 * ease((t - .8) / .6), brow=.5, head=(20, 4, 0))
    stander(t, 'blue', -.385, Y - .02, -16, st=.2, lean=lean_, twist=-4 - 8 * sw, hip=(0, 0, 62), head=(-24 - 16 * sw + 2 * wave(t, .8), -6 - 5 * say + 5 * ease((t - 1.3) / .2) * (1 - sw), 5 - 9 * sw), open=say, round=.25 * say, brow=-.7 + 1.2 * sw, lid=.02 + .9 * blink(t, .5, 1.62), gaze=(.5 - .7 * sw, 0),
        hands=((49, 21, 97), (44 + 4 * wave(t, 2) * q, -30 - 12 * sw, 80 + 9 * sw)), palm=((0, 0, -1), (.2, .5, 1)), grip=(.4, .15))
    pk = snap(t, 1.34, .10) - snap(t, 1.62, .10); pk2 = snap(t, 1.78, .09) - snap(t, 1.98, .10); p = pk + pk2; back = ease((t - .55) / .25); us = snap(t, .1) - snap(t, .58) + snap(t, 2.08)
    def h(F): o = hero(F, .5, pitch=5 * back + 6 * -p, head=(14 + 48 * us, -2 + 74 * p - 6 * bird, 6 * us), hx=(-7 * back + 7 * p, -10 * p), lid=.36 + .9 * blink(t, .58, 2.08), gaze=(-.3 * back, 0), st=.05, open=max(bird, .5 * abs(wave(t, 5)) * (pk > .5 or pk2 > .5), .22 * abs(wave(t, 4)) * snap(t, 2.0))); crumbs(F, o['body'], 9 - int(2 * snap(t, 1.45)) - int(2 * snap(t, 1.9)))
    put('hero', h, X, Y, .935, 200)
def cam(t): k = t / 2.42; aim((.05 + .05 * k, -.12 + .06 * k, 1.40), (-.005, 1.5, 1.262 + .006 * k), 80 + 4 * k, 1.58, 7)
if __name__ == '__main__': import world as W; W.run(20, draw, cam, fill=(1.7, -32, 26))
