"""11: Lady in the corner just pecking (T0 22.0, 1.67 s). Typist: nails and head hammer in one beat like a hen"""
from kit_r2 import *
T0 = 22.0
def draw(t):
    go = ease((t + .1) / .15); station(t, .05, 1.52, -90, paper=.22 + .17 * t, st=.2, dw=110, bob=26, lid=.18 + .35 * peck(t) + .9 * blink(t, .84))
    court(y=4.3, witness=0, desk_=0); judge(t, y=4.3, st=.36, hands=((36, 17, 63), (31, -4, 82)), palm=((0, 0, -1), (-.4, 0, 1)), lean=12, head=(4, 14 + 6 * abs(wave(t, .4)), -14), lid=.96); put('blk', lambda F: block(F, (0, 0, 0)), -.5, 4.2, 1.58)
    stander(t, 'bailiff', -.95, 3.3, -60, p=.3, head=(10, 14, 10), lid=.8); stander(t, 'blue', .95, 3.2, -130, p=.8, hands=((22, 12, 92), (24, -10, 100)))
def cam(t): k = t / 1.67; aim((.36 - .10 * k, .32 + .06 * k, 1.42), (.04, 1.4, 1.045), 50 + 2 * k, 1.12, 5)
if __name__ == '__main__': import world as W; W.run(11, draw, cam)
