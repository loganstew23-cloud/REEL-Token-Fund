"""34: Now we do this shit every Saturday. (T0 61.83) unc pushes the box up the aisle of another church, hero rides in front like a captain"""
from world import *; from kit_r6 import *
T0 = 61.83; V_ = .52
def draw(t):
    y = 3.02 - V_ * t; at = (-.05, y, 0, 90); rock = .5 * wave(t, 1.45)
    put('box', lambda F: (coffin(F, lid=0, flowers=0, wheels=1), spray(F, (-34, 0, 98), .82)), *at)
    ph = t * V_ / (stride(17) / 100) + .1; w = walk(ph, 17, lift=6)
    def u(F): o = person(F, 'unc', **(pose(w) | dict(lean=13, hands=((39, 17, 90.5), (39, -17, 90.5)), palm=((.35, 0, -1), (.35, 0, -1)), grip=(.35, .35), head=(-12 + 14 * snap(t, .9, .3) + 3 * wave(t, .4), -7, 5 * wave(t, .7)), lid=.12 + .9 * blink(t, .55, 1.5), smile=.95, gaze=(.1, 0), st=.24))); suit(F, o['torso'], fork=1)
    put('unc', u, at[0], y + 1.40, 0, -90)
    salute = 1 - snap(t, .95, .16)
    def f(F):
        tip = key(t, (.95, (41, -15, 53)), (1.12, (52, -34, 38)))
        hero_arm(F, .56, (None, tip), back=(-.5, -.6, -.7) if salute > .5 else (-.9, -.2, -.35), pitch=-9 + 1.5 * wave(t, 1.45), roll=2.5 * wave(t, .72), head=(26 * snap(t, .15) - 48 * snap(t, .55) + 22 * snap(t, .95), 2, 2 * wave(t, .72)), hx=(0, 2), feet=((-4, 9, 0), (9, -8, 0)), lid=.36 + .6 * blink(t, .5, 1.3), st=.045, open=talk(T0 + t)['open'])
    put('hero', f, *bp(-72, 0, 101 + .3 * rock, at), -90 + 8)
    for i, (x, yy, who) in enumerate(((-1.42, 3.0, 'niece'), (-1.0, 3.02, 'deacon'), (1.02, 3.0, 'sister'), (1.5, 3.02, 'cousin'), (-1.1, 4.2, 'mother'), (1.08, 4.2, 'niece'))):
        c = (1, 0, .9, 0, .8, 1)[i]; sitter(t, who, x, yy, -90 + (12 if x < 0 else -12), .45, .4 * i, name=f'm{i}', cry=c, **({} if c else dict(head=((18 if x < 0 else -18) + 8 * snap(t, .5 + .2 * i, .3), 2, 0))))
    for x in (-1.42, 1.42): put(f'p{x}', lambda F: pew(F, 150), x, 3.0, 0, -90); put(f'q{x}', lambda F: pew(F, 150), x, 4.2, 0, -90)
def cam(t): k = t / 2; aim((.62 - .06 * k, -.30 - .42 * k, 1.58 + .03 * k), (.07, 2.6 - 1.04 * k, 1.26), 98, 2.75 - .6 * k, 5.6)
if __name__ == '__main__': import world as W; W.run(34, draw, cam, place='church2', fill=(1.6, -32, 26))
