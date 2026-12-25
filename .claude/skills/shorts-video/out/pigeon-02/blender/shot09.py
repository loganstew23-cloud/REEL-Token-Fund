"""09: Then I land (.05-.35) at this new spot (.7-1.1): bounce, somersault, long slide on the chest to the front, beak in the grass; head pops up."""
import world as W; from world import *; from kit_p2 import *
H1, H2, END = .30, .56, .98; K = [(0, -.80, 2.75, 1.42), (H1, -.50, 2.35, .0), (H2, -.30, 1.90, .0), (END, -.13, 1.20, .0)]       # t, x, y, z of his chest
def path(t):
    if t < H1: k = max(0, t) / H1; a, b = K[0], K[1]; return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] * (1 - k ** 1.35)
    if t < H2: k = (t - H1) / (H2 - H1); a, b = K[1], K[2]; return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, .52 * 4 * k * (1 - k)
    k = 1 - (1 - min(1, (t - H2) / (END - H2))) ** 1.8; a, b = K[2], K[3]; return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, .025 * abs(math.sin(9 * k)) * (1 - k)
def draw(t):
    x, y, z = path(t); up_ = snap(t, 1.10, .12); us = snap(t, 1.36, .12)
    if t < H1: rot = 6 + 26 * wave(t, 4.4); u, uf = beat(t, 8), beat(t, 8, .4); head = -10 + 14 * wave(t, 7); key = 'fA'; legs = True
    elif t < H2: k = (t - H1) / (H2 - H1); rot = 30 + 350 * k; u, uf = .7, -.6; head = 10; key = 'fA'; legs = True
    else:
        k = min(1, (t - H2) / (END - H2)); rot = 20 + 42 * k - 16 * ease((t - 1.08) / .2) + 5 * pop(t, END, .05, .02, .12); u, uf = .85 - .45 * k + .1 * wave(t, 9) * (1 - k), .7 - .1 * k; head = 30 + 14 * k - 104 * up_ + 14 * us; key = 'fA'; legs = True
    # chest stays on the ground: the figure turns about the body, so find the height of the lowest point
    s = .42; a = math.radians(rot); low = max(-26 + px * math.sin(a) + py * math.cos(a) for px, py in ((-46, 6), (-34, 28 - 26), (14, 11), (34, 0), (44, -18), (43, -38)))
    def over(F):
        if t > 1.02:                                                                        # a dandelion and some lawn stayed on his head
            m = chain(F.head, T(-2, -70), Rot(-18 + 10 * pop(t, 1.12, .05, .05, .2)), S(2.0)); [F.draw(M('p2tu%d' % j, [(-1, .5), (1, .5), (.5, -5), (0, -8 - j)], '#6fa23c', puff=.5, rings=1), chain(m, Rot(-40 + 26 * j))) for j in range(4)]; daisy(F, chain(m, T(1, -7)), .8, '#ffd21c')
    turn = 1 - .32 * us
    hero2(x, y, z + (low + 1.5) * s / 100 - (.02 if t > H2 else 0), up=u, upf=uf, rot=rot, head=head, turn=turn, gaze=(1 - .6 * us, .1), lid=.10 + .26 * snap(t, 1.36), key=key + ('T' if t > 1.02 else ''), legs=legs, over=over)
    # torn lawn: a skid behind him, dirt and grass at each hit and while he slides
    if t > H1: strip('sk0', [(K[1][1] + .05 * j, K[1][2] - .10 * j) for j in range(-1, 3)], .08, (.075, .045, .025))
    if t > H2: strip('sk1', [path(H2 + (min(t, END) - H2) * j / 14)[:2] for j in range(15)], .095, (.075, .045, .025))
    blades(t, H1, K[1][1], K[1][2] - .1, n=16, v=(.9, 2.2), seed=1, key='ba'); blades(t, H2, K[2][1], K[2][2] - .1, n=16, v=(.9, 2.2), seed=2, key='bb')
    for j, q in enumerate((.64, .73, .82, .92)): X, Y, _ = path(q); blades(t, q, X + .16, Y - .12, n=9, v=(.9, 1.6), seed=3 + j, key=f'bc{j}')
    for q, s0 in ((H1, 1), (H2, 2)):
        d = t - q; X, Y, _ = path(q)
        if 0 < d < .5: [cloud(f'du{s0}{n}', X + (-.3 + .2 * n) * (1 - math.exp(-6 * d)), Y - .05, .06 + .12 * d * (1 + n % 2), .06 + .16 * d ** .5, .45 * (1 - d / .5), (.52, .42, .30), n, 1, .1) for n in range(4)]
    if t < 1.3: v = max(0, t - H1); f = v; [feather2(K[1][1] + .1 + .25 * n * f + .05 * math.sin(6 * f + n), 2.6, max(.02, .3 + (1.7 - .3 * n) * f - 1.9 * f * f), 200 * f + 90 * n, key=f'fe{n}') for n in range(3) if v > 0]
    # the hippies, far and soft: not one of them hurries
    w = wave(t, .35)
    person('moss', -1.05, 9.0, 1.8, key='mo', **{**HIGH, **sit(lean=-4 + 4 * w, head=4 * w, armF=40, elbF=-60, armB=30, elbB=-50, gaze=(1, 0))}); person('sunny', 1.15, 9.2, 1.7, key='su', flip=True, **{**HIGH, **sit(lean=-2 - 4 * w, head=-5 * w, armF=150 + 12 * w, elbF=-20, armB=140 - 12 * w, elbB=-30, gaze=(1, 0))})
def cam(t): k = ease((t - .15) / .8); aim((.02, -.42, .74 - .04 * k), (-.12 + .19 * k, 2.2, .74 - .43 * k), 46 + 22 * k, 2.9 - 1.3 * k, 5.6)
def props(): grass([(-.95, 1.75, .8), (.72, 1.6, .9), (.85, 2.6, 1), (-1.15, 2.9, 1), (.30, 3.3, .9), (-.62, 4.0, 1), (1.3, 3.9, 1.1), (-.60, 1.3, .6), (.52, 1.25, .5), (.1, 4.8, 1), (-1.6, 4.8, 1.1)])
if __name__ == '__main__': W.run(9, draw, cam, 'woods', props=props)
