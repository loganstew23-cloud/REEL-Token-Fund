"""05: Whoever sit the highest run this bitch (T0 7.67, 2.17 s). Tilt up the bench, higher and higher: the judge cranks his chair up on 'highest' (.77). The hero stretches his neck to be taller"""
from kit_r1 import *
T0 = 7.67; Y = 2.2; H0 = (-.19, .86, .60)
def cam(t):
    k = ease((t - .05) / .80); d = t / 2.17; aim((.10 - .04 * d, -.05, .74 + .03 * d), (.02, 1.6, 1.04 + .34 * k), 37 + 2 * d, .97, 9)
def lift(t): return -.36 + .20 * ease((t - .10) / .12) + .22 * ease((t - .44) / .12) + .20 * ease((t - .62) / .12) + .36 * ease((t - .78) / .28) + .07 * ease((t - 1.66) / .10) + .008 * wave(t, 7) * (.1 < t < 1.1)
def draw(t):
    u = lift(t); m = talk(T0 + t)['open']; court(y=Y, chair=0); put('throne', throne, 0, Y + .55, .98 + u, -90)
    put('screw', lambda F: ([F.tube([(-16, 0, z), (-16, 0, z + 2.5)], 6.5, GOLD, 12, lump=0, mat='horn') for z in range(0, 60, 5)], F.tube([(-16, 0, -10), (-16, 0, 60)], 4.5, BRASS, 10, lump=0, mat='horn')), 0, Y + .55, .55 + u, -90)
    def jd(F):
        o = person(F, 'judge', hip=(0, 0, 47), lean=9 + 3 * ease((t - 1.1) / .2), hands=((25, 6, 84), hold), palm=((-1, 0, .1), None), grip=(.3, .9), head=(8 * wave(t, .3), 24 + 3 * wave(t, .5), 0), lid=.30 + .9 * blink(t, 1.5), brow=-.5, smile=-.4, st=.3); extra(F, 'judge', o); hammer(F, Tr(*o['hold'][1]) @ Rz(16) @ Ry(-68)); return o
    hold = (36, -24, 92 + 3 * wave(t, 1.2)); put('judge', jd, 0, Y + .48, .98 + u, -90)
    # typist at her desk, bailiff looks on
    sitter(t, 'typist', -1.62, Y - .30, -90, st=.45, f=lambda F, o: nails(F, o), hands=((26, 8, 80 + 2 * wave(t, 3.5)), (26, -8, 80 - 2 * wave(t, 3.5))))
    put('ty', lambda F: typer(F, (0, 0, 74), t, .5), -1.62, Y - .75, 0, -90)
    # hero on a stack of books in front: neck grows in three steps
    n = 4 * snap(t, .47) + 8 * snap(t, .78) + 16 * snap(t, 1.21, .2) + 12 * snap(t, 1.80, .15)
    up = -16 * snap(t, .13) - 12 * snap(t, .78); side = 100 - 46 * snap(t, .13) + 40 * snap(t, 1.42) - 40 * snap(t, 1.72)
    def h(F): o = hero(F, .5, st=.045, open=m, head=(-side, up, 0), hx=(0, n), pitch=-10 * snap(t, 1.21), puff=1 - .05 * snap(t, 1.21), lid=.36 - .12 * snap(t, .8)); crumbs(F, o['body'])
    put('hero', h, *H0, 60)
    put('books', lambda F: [bx(F, (0, 0, -4 - 8 * i), (34 - i, 44 + 2 * (i % 2), 7), ('#c8264a', '#2f63e0', '#f0b428')[i % 3], Rz(6 * (-1) ** i), seed=i) for i in range(6)], *H0, 90)
if __name__ == '__main__': import world as W; W.run(5, draw, cam, place='bench', yaw=66)
