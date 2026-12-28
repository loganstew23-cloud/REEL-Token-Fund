"""13: so I ATE it. (T0 25.08) two gulps, the paper slides up into the beak; the cop still holds out an empty hand"""
from kit_r3 import *
T0 = 25.08; H = (-.13, .95, .45, -46)
def draw(t):
    x = T0 + t; m = talk(x)['open']; g1 = math.sin(math.pi * clamp((t - .06) / .22)); g2 = math.sin(math.pi * clamp((t - .42) / .24)); eat = .50 * ease((t - .10) / .10) + .50 * ease((t - .46) / .12); g = max(g1, g2)
    base(-.10, 1.05, 0, -90)
    def f(F):
        op = max(m * .8, .55 * g, .10 * (eat < .98)); o = hero(F, .5, z=1.2 * wave(t, 1) - 2 * g, pitch=-2 - 5 * g, head=(-6 + 22 * snap(t, .78), 2 - 26 * g, 0), hx=(-3 * g, 5 * g), lid=.34 + .62 * max(g2 * .75, g1 * .4) + .3 * blink(t, .86), feet=((-2, 7, 0), (4, -7, 0)), st=.045, open=op, puff=1 + .05 * snap(t, .66, .2), tail=-6 * g)
        bulge(F, o, (t - .22) / .24); bulge(F, o, (t - .60) / .28, 6.4)
        if eat < .97: tip = ap(o['head'], (1.95, 0, -.22)); L_ = 20 * (1 - eat); ticket(F, Tr(tip[0] - .3, 0, tip[2] - L_ + .6) @ Rz(0) @ Rx(180 + 5 * wave(t, 3)), eat)
    put('hero', f, *H)
    look = snap(t, .5, .2)
    def cop(F): person(F, 'cop', hat=police_cap, hip=(0, 0, 48), lean=34 + 1.5 * snap(t, .44, .2), feet=((6, 12, 0, 0), (-14, -12, 0, 20)), hands=((38, 13, 66 + wave(t, .8)), (16, -22, 48)), palm=((0, .2, 1), None), grip=(.35, .4), head=(-2 + 2 * wave(t, .7), 17 - 5 * look, 7 * snap(t, .62, .16)), gaze=(.15, -.45 + .15 * look), lid=-.05 + .95 * blink(t, .30, .80), brow=.6 + .9 * look, st=.22); 
    put('cop', cop, .50, 1.62, 0, -124)
    stroll(t, 'tourist', -1.5, 6.4, 4, .8, p=.3); stander(t, 'gran', -.85, 5.4, -60); birds(t, .9, 6, 3)
def cam(t): aim((.02 - .03 * t, -.42 + .05 * t, .98), (.045, 1.1, .96), 76, 1.42, 5)
if __name__ == '__main__': import world as W; W.run(13, draw, cam)
