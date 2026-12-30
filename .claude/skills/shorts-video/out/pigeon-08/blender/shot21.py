"""21: lady asked me for a sign. God's view: from the ceiling straight down on her face; curlers, folded hands, a ring of candles, her cat waits too. She rocks and begs; on 'sign' (.97) both eyes go huge (before that she peeks with one), hands open up to us"""
from world import *; from kit_r3 import *
T0 = 30.83
def draw(t):
    livingroom(t); j = snap(t, .95, .14); b = wave(t, 1.9) * (1 - j); w = wave
    def f(F):
        h = [(30 + b, 1.6, 86 + 2.2 * b), (30 + b, -1.6, 80 + 2.2 * b)]; g = [(42, 22, 90 + w(t, 3)), (42, -22, 90 - w(t, 3))]; H = [tuple(A3(p) * (1 - j) + A3(q) * j) for p, q in zip(h, g)]; pl = [tuple(A3(p) * (1 - j) + A3(q) * j) for p, q in (((0, -1, .1), (-.35, -.1, 1)), ((0, 1, .1), (-.35, .1, 1)))]
        o = person(F, 'signlady', **KNEEL, **dress('signlady'), lean=-6 + 3 * b + 3 * j, twist=2 * w(t, .5), hands=H, palm=pl, grip=(.12, .12), head=(3 * w(t, .7) , -42 - 3 * b - 5 * j, 5 * w(t, .6) * (1 - j)), brow=.8 + .2 * j, smile=.35 + .55 * j, peek=snap(t, .30, .12) * (1 - snap(t, .74, .1)), lid=1 - 1.12 * j, gaze=(0, .35), st=.2); extra(F, 'signlady', o)
    put('lady', f, *LADY, .03, -90)
    put('cat', lambda F: cat(F, dogpose('cat', 'sit'), head=(-8 * w(t, .4), -52 - 8 * j, 14 * w(t, .5)), wag=w(t, .8), lid=.1 + .8 * blink(t, .5), collar='#ff4f9a', st=.3), .43, 2.56, .03, -112)
def cam(t): u = t / 1.5; aim((-.10 + .07 * u, 1.42 + .05 * u, 2.44 - .10 * ease(u)), (-.05, 2.30, .90), 70 + 6 * ease(u), 1.5, 9)
if __name__ == '__main__': import world as W; W.run(21, draw, cam, place='room', fill=(2.5, -20, 10))
