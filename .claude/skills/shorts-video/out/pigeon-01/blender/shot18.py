"""18: the alley. The fat coat waddles off, looks back (the pigeon goes flat), then close: a wing tip comes out of the coat and pops one gold button."""
from kit_q5 import *
CUT, POP = 2.12, 2.60; GOLD, BR = '#ffc93a', '#a87a68'
def disc(r, n=10): return [(r * math.cos(j * 2 * math.pi / n), r * math.sin(j * 2 * math.pi / n)) for j in range(n)]
def button(F, m):
    F.draw(M('bt1', disc(2.1), lambda a, b: mix('#ffe07a', '#c98512', min(1, max(0, (b + 2) / 4))), puff=.9, rings=2), m); F.draw(M('bt2', disc(1.35), '#e8a51f', puff=.1), m, decal=True)
    for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)): F.draw(M('bt3', disc(.27, 6), '#5a3608', puff=.05), m @ T(a, b), decal=True)
def wide(t):
    bk = ease((t - 1.36) / .16) - ease((t - 1.92) / .16); w = min(t, 1.36) + .0 * bk; d = 1.0 * w; yw = 6; x, y = -.30 + d * .42, 2.75 + d * .9
    if bk < .5: waddle('tall', x, y, 2.0, d, yw, turn=max(.2, 1 - 1.6 * bk))                                       # turns towards us like a pigeon: first half
    else: waddle('tallb', x, y, 2.0, d, 4, True, turn=max(.2, 1.6 * bk - .6), look=14 * snap(t, 1.62, .08) - 8 * snap(t, 1.78, .08))
    fr = snap(t, 1.40, .08); run = min(t, 1.40); s = run * 2.6; hop = abs(math.sin(math.pi * s * 2)); px = -.42 + .24 * run
    hero(px, 1.2, 0, yaw=12, step=s if fr < 1 else 0, bob=7 + 1.5 * hop * (1 - fr) + 9 * fr, rot=10 + 18 * fr, head=(-4 + 9 * ((s * 2) % 1 < .5)) * (1 - fr) + 6 * fr, gaze=(1, -.4), lid=.32 * (1 - fr), tail=-6 - 16 * fr, puff=1 - .1 * fr)
def close(t):
    p = t - POP; op = 0 if p < 0 else .62 * ease(p / .07) * (1 + .35 * math.exp(-p * 9) * math.cos(p * 30)); st = ease((t - 2.2) / .3) * (p < 0); wg = ease((t - 2.16) / .16); fl = pop(t, POP - .07, .07, .03, .22)
    def inner(F, b, sx):                                                                          # somebody in there
        E = chain(b, T(3.9, -19.5), S(1 / sx, 1)); bl = ease((p - .20) / .05) * (1 - ease((p - .27) / .05)); F.draw(M('ey0', disc(3.1), '#e9d3cc', puff=.5), E); F.draw(M('ey1', disc(2.5), '#ff8a1f', puff=.4), E); F.draw(M('ey2', disc(1.2), '#120d18', puff=.1), E @ T(.5, 0)); F.draw(M('ey3', disc(.4, 6), '#ffffff', puff=.1), E @ T(1.0, -.6)); F.push = 1; F.draw(M('ey4', [(-2.6, 0), (2.6, 0), (3.3, 2.6), (2.6, 5.4), (-2.6, 5.4), (-3.3, 2.6)], BR, puff=.3), E @ T(0, -3.1) @ S(1 if bl > .02 else .02, .02 + bl)); F.push = 0
    def over(F, b, sx):
        for n in range(4):                                                                        # straps and gold buttons
            y = -27.4 + 7.2 * n; q = n == 1 and p >= 0; m = chain(b, T([2.0, 3.2, 3.7, 3.6][n] * (1 - .55 * op), y), S(1 / sx, 1), Rot(5 * st * wave(t, 11) if n == 1 else 0)); F.draw(M('strap', [(-1.4, -1.0), (6.6, -.8), (7.4, 0), (6.6, .8), (-1.4, 1.0)], '#2b2140', puff=.5), m @ S(.02 if q else 1)); button(F, m @ S(.02 if q else 1.12 + .06 * st))
        W0 = chain(b, T(5.9, -6), S(1 / sx, 1), Rot(-20 + 5 * wave(t, 3) * (1 - fl) - 26 * fl), S(.02 + .98 * wg))   # wing tip out of the gap, flicks the button from below
        for n, (a, l) in enumerate(((22, 10.5), (2, 13), (-18, 14.6))): F.draw(M('wt%d' % n, [(-1.5, 1.5), (1.5, 1.5), (2.2, -l * .55), (1.3, -l * .92), (0, -l), (-1.6, -l * .8), (-2, -l * .4)], lambda i, j, l=l: '#5b4038' if j < -l * .72 else mix('#c99a86', BR, min(1, max(0, -j / l))), puff=1.1, rings=2), W0 @ Rot(a))
    F = big('tallc', 0, 1.95, 2.0, 0, fat=17 + .5 * wave(t, 1.6) + 1.2 * st, lumps=8, flap=round(op, 2), inner=inner, over=over, lean=2, bob=3, head=2 - 8 * snap(t, POP, .08), armF=-42, elbF=-10, armB=-20, wob=.4 + .8 * st, ph=t * 14)
    if p >= 0: B = Fig('btn'); button(B, chain(Rot(-700 * p), S(1, .35 + .65 * abs(math.cos(p * 17))))); B.build('btn', (.16 + .12 * p, 1.52 - 2.7 * p, 1.42 + .5 * p - 1.5 * p * p), 2.0)
def draw(t): (wide if t < CUT else close)(t)
def cam(t):
    if t < CUT: k = t / CUT; aim((.0 + .05 * k, -.15 + .1 * k, .85), (0, 3.2, .50), 34, 1.7, 9)
    else: k = (t - CUT) / .88; aim((.13, -.12 + .06 * k, 1.36), (.13, 1.95, 1.21), 100, 1.72, 5)
W.run(18, lambda t: draw(t), cam, place='alley')
