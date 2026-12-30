"""03: They put a string around my neck and said (T0 4.25, 2 s). HR man behind the hero: big hands bring a giant lanyard from above, over his head on 'neck' (1.25); far too big, the badge drops on his feet and swings"""
from kit_r1 import *
T0 = 4.25; NECK = 1.25; H = (0, 1.40, .78); P0 = (.03, 1.91, .19, -90)
def cam(t): k = t / 2.0; aim((.30 - .10 * k, .02 + .05 * k, 1.24 + .04 * k), (.01, 1.62, 1.235), 60 + 5 * k, 1.42, 6)
def rope_(F, a, b, bot):
    """string: from his neck side up to hand a, down to the badge at bot, up to hand b and round behind. world cm in F"""
    for p in (a, b): F.tube([p, (A3(p) + bot) / 2 + [0, 0, -2], bot], .75, '#2f63e0', 7, lump=0)
    F.tube([a, (A3(a) * 3 + b) / 4 + [0, .6, -3.8], (A3(a) + b) / 2 + [0, 1, -5], (A3(a) + A3(b) * 3) / 4 + [0, .6, -3.8], b], .75, '#2f63e0', 7, lump=0)
def draw(t):
    floor(); back('wall', 4.6); put('ds', lambda F: desk(F, 260, 56, 78), 0, 1.38, 0, -90); m = talk(T0 + t)['open']; O = {}
    stroll(t, 'jogger', .9, 3.5, 180, v=.7, p=.3); stander(t, 'gran', -.62, 3.9, -60, p=.4); cubes(t, 4.3, 1, x0=.75, seed=2)
    on = snap(t, NECK, .06); land = t - NECK; sw = 26 * math.exp(-3.2 * max(0, land)) * math.sin(2 * math.pi * 1.7 * land) if land > 0 else 0; duck = snap(t, NECK - .12, .14) * (1 - snap(t, NECK + .12, .16))
    look = snap(t, .16) * (1 - snap(t, NECK - .15)); down = snap(t, NECK + .30) * (1 - snap(t, NECK + .58))
    def h(F):
        o = hero7(F, .56, badge=t >= NECK, sw=sw, open=m, st=.05, head=(-22 * look * (1 - snap(t, .7)) + 24 * snap(t, .7) * (1 - snap(t, NECK - .15)), 2 - 6 * m - 16 * look + 14 * duck + 36 * down, 9 * snap(t, .7) * (1 - snap(t, NECK - .15)) - 12 * snap(t, 1.86)), hx=(0, -4 * duck), lid=.36 - .28 * look + .9 * blink(t, NECK + .02, 1.84), puff=1.02 + .02 * wave(t, .7)); O['h'] = o['head']
    put('hero', h, *H, -90)
    # the loop: two hands hold it, wide open, high over him, then down round his neck
    e = ease(t / .55); u = snap(t, NECK - .24, .24); z = 1.52 - .06 * e + .012 * wave(t, 1.1) - .30 * u; w = .155 + .01 * wave(t, .9) - .02 * u; y = 1.41; off = snap(t, NECK + .10, .30)
    if t < NECK: put('string', lambda F: (rope_(F, A3((-w * 100, 0, z * 100)), A3((w * 100, 0, z * 100)), A3((1.5 * wave(t, 1.0), -24 - 2 * u, z * 100 - 36 + 7 * u))), bx(F, (1.5 * wave(t, 1.0), -25 - 2 * u, z * 100 - 41 + 7 * u), (9.5, .8, 11.8), '#ffffff', seed=3), bx(F, (1.5 * wave(t, 1.0), -25.6 - 2 * u, z * 100 - 39.4 + 7 * u), (5, .4, 5), '#9fc4e8', seed=4), bx(F, (1.5 * wave(t, 1.0), -25.6 - 2 * u, z * 100 - 44.2 + 7 * u), (6, .4, .8), '#c9ccd6', seed=5)), 0, y, 0, 0)
    hd = []
    for s in (1, -1): g = A3((s * w, y, z)); r = A3((s * .27 + .03, 1.58, 1.20 + .05 * wave(t, 2.2, .3 * s))); hd.append(loc(lerp3(g, r, off), *P0))
    def f(F): o = person(F, 'hr', hip=(0, 1.2 * wave(t, .3), 62), lean=8 + 6 * u * (1 - off), head=(5 * wave(t, .5), 14 + 5 * u * (1 - off), 7 * wave(t, .7)), hands=hd, knees=(1, 1), palm=[lerp3((0, -1, -.25), (1, -.3, 0), off), lerp3((0, 1, -.25), (1, .3, 0), off)], grip=(.75 - .65 * off,) * 2, smile=1, brow=.6, lid=.05 + .9 * blink(t, .5, 1.7), st=.26); extra(F, 'hr', o); grin(F, o['head'], 'hr')
    put('hr', f, *P0)
if __name__ == '__main__': import world as W; W.run(3, draw, cam, fill=(1.7, -32, 26))
