"""37: whole restaurant dropped they forks (T0 54.25). All the heads whip round to us, forks stop in the air; the waiter pours on and on over the glass; on 'forks' (1.35) the forks fall one after the other and bounce; one mouth stays open with the noodles in it"""
from world import *; from kit_r5 import *
T0 = 54.25; TZ = .72; FY = 1.30
# who, x, y, z, yaw, head snap at, fork falls at, chat head (yaw, pitch), hand, lean
P = (('tourist', -.37, 1.98, 0, -84, .16, 1.27, (38, 8), (31, 23, 90), 4), ('auntie', .38, 1.94, -.02, -97, .07, 1.36, (-46, 14), (31, -23, 86), 6),
     ('gran', -.47, 2.62, .49, -78, .26, 1.32, (50, 4), (31, -20, 95), 5), ('teen', .55, 2.66, .51, -103, .32, 1.42, (-40, 10), (31, -21, 97), 5))
FOOD = ('noodle', 'steak', 'pea', 'broc')
def bite(F, kind, t, g):
    """what sits on the tines (figure cm at the tines' middle, upright)"""
    if kind == 'noodle': F.blob((0, 0, .5), (3.6, 3.8, 3.2), '#f2cf74', 2, .10, seed=3, mat='horn'); g and spaghetti(F, (0, 0, -1), t, 8, 12, 4)
    if kind == 'steak': bx(F, (.6, 0, 1), (4.5, 6.5, 4.0), '#7a3320', seed=2); bx(F, (.7, 0, 2.9), (4.0, 6.0, .8), '#a8452c', seed=3)
    if kind == 'pea': [F.blob((.8 * math.cos(i * 2.4) + .5, 1.9 * math.sin(i * 2.4), 1.2 + .8 * (i % 3)), (1.1,) * 3, '#5fbf34', 2, .02, seed=i, mat='horn') for i in range(7)]
    if kind == 'broc': F.tube([(0, 0, -1.5), (.4, 0, 2.5)], (1.2, 1.6), '#8fcf5a', 7); [F.blob((.4 + 1.9 * math.cos(i * 1.3), 2.1 * math.sin(i * 1.3), 4 + .8 * (i % 2)), (1.9, 1.9, 1.8), '#3f9a38', 2, .16, seed=i) for i in range(5)]
def draw(t):
    put('table', lambda F: (rtable(F, 62, 72), candle(F, (-46, 2, 72), t, 0, 10), dish(F, (-2, 31, 72), 15), dish(F, (-2, -31, 72), 15), F.blob((-2, 31, 75), (8, 9, 3.4), '#7a3320', 2, .12), [F.blob((-2 + 6 * math.cos(a), 31 + 7 * math.sin(a), 75), (1.8, 1.8, 1.6), '#5fbf34', 2, .1, seed=int(a * 3)) for a in (2.2, 3.0, 3.9, 4.6)], F.blob((-2, -31, 74.5), (8, 8.5, 3.6), '#f2cf74', 2, .16, mat='horn'), F.blob((-1, -31, 78), (3, 3, 2.6), '#c8321c', 2, .1)), 0, FY, 0, -90)
    for i, (who, x, y, z, yw, sn, dr, chat, hd, ln) in enumerate(P):
        k = snap(t, sn, .14); over = 1.12 * k - .12 * snap(t, sn + .14, .14); toc = math.degrees(math.atan2(-.0 - y, .02 - x)) - yw; far = i > 1; G = []
        h0 = (chat[0] * (1 - over) + toc * over + 1.5 * wave(t, .4, .3 * i), chat[1] * (1 - over) + 2 * over + 1.2 * wave(t, .31, .2 * i), (3, -4, 6, -7)[i] * k + wave(t, .5, .4 * i)); chew = max(0, .32 * wave(t, 3.1, .3 * i)) * (1 - k); gone = t >= dr; u = t - dr
        hand = A3(hd) + [0, 0, 6 * (1 - k) + .5 * wave(t, .9, .27 * i) - 1.5 * ease(u / .15) * gone]
        opn = (max(chew, .75 * ease((t - sn - .10) / .12)) if i == 0 else chew + .14 * ease((t - 1.45 - .1 * i) / .1) * (i != 2)); H = 0 if i == 0 else 1; gr = .85 if not gone else .85 - .7 * ease(u / .08); face = dict(open=opn, brow=1.0 * k + .15 * wave(t, .8, .3 * i) * k, lid=max(.10 - .16 * k, .95 * blink(t, (.86, .62, 1.05, .74)[i], 1.78 + .02 * i)), smile=-.3 * k, gaze=(0, 0))
        def f(F, o):
            M = o['torso']; w = A3(o['hold'][H]); d = unit((-.12, .10 if H else -.10, 1)); B = basis(w, d, (1, 0, 0)); G.append(ap(Tr(x, y, z) @ Rz(yw) @ Sc(.01), w))
            if i == 0: spaghetti(F, ap(o['head'], (10.6, 0, -7.4)), t + .3, 7, 15, 9)                           # he forgot to bite off
            if not gone: m_ = F.M; fork_(F, B @ Tr(0, 0, 11), 1.3); F.M = m_ @ Tr(*ap(B, (0, 0, 17.5))); bite(F, FOOD[i], t, 1); F.M = m_
        sitter(t, who, x, y, yw, .34 if far else .27, .3 * i, f, name='pp%d' % i, z=z, lean=ln - 5 * k + 2 * damp(t - sn, 4, 7), hands=((26, 17, 76), tuple(hand)) if H else (tuple(hand), (27, -15, 77)), palm=((0, 0, -1), (-.15, 1, .1)) if H else ((-.15, -1, .1), (0, 0, -1)), grip=(.3, gr) if H else (gr, .3), head=h0, **face)
        if gone:
            fl = TZ + .014 if not far else TZ + .32; w = G[0]; d = unit((-.12, .10 if H else -.10, 1)); h = w[2] + .10 - fl; zz, r = fallb(u, h); r = min(r, 1.6); ang = 260 * min(u, .42) * (1 if i % 2 else -1); flat = ease(r / 1.0)
            if not far or zz > .02:
                fw = unit(A3((.02, 0, 0)) - A3(w)); px = A3((w[0] + fw[0] * .22 * u + .05 * min(u, .5) * (-1) ** i, w[1] + fw[1] * (.12 + .30 * min(u, .6)), fl + zz + .012))
                put('fk%d' % i, lambda F: (setattr(F, 'M', Tr(*(px * 100)) @ Rz(yw + 90 * flat * (1 if i % 2 else -1)) @ Ry((90 + 12 * damp(u - .28, 7, 6)) * flat + (1 - flat) * ang)), fork_(F, Tr(0, 0, 3), 1.3)), 0, 0)
                q = A3((px[0] + .06 * (-1) ** i + .10 * u * (-1) ** i, px[1] - .02 - .12 * u, fl + fallb(max(0, u - .02), h + .12, .30)[0] + .025)); put('bt%d' % i, lambda F: (setattr(F, 'M', Tr(*(q * 100)) @ Rx(200 * min(u, .4))), bite(F, FOOD[i], t, 0)), 0, 0)
    # the waiter pours, looks at us and never stops
    k = snap(t, .40, .16); X, Y, Z, YW = .03, 2.50, .50, -91
    def w(F):
        o = person(F, 'waiter', hip=(0, 1.0 * wave(t, .3), 62.6), lean=3, hands=((29, 8, 90 + .5 * wave(t, 1.1)), (26, -26, 116 + .8 * wave(t, .8))), palm=((0, -.9, .4), (-.1, .9, -.3)), grip=(.75, .85), head=(24 * (1 - k) + 1.0 * k + 1.5 * wave(t, .4), 20 * (1 - k) + 5 * k + 1.2 * wave(t, .6), 6 * k), st=.34, brow=1.0 * k, lid=max(.30 - .36 * k, .95 * blink(t, 1.18)), open=.10 * k + .22 * ease((t - 1.5) / .12), gaze=(0, .1)); livery(F, o)
        g = A3(o['hold'][0]); b = A3(o['hold'][1]); gt = g + [2, 0, 8]; glass(F, gt - [0, 0, 17 * 1.35], 1.35); mouth = gt + [0, -5, 13]; ax = unit(mouth - (b + [2, 0, 3])); BB = basis(mouth, ax, (1, 0, 0)); F.tube([(0, 0, -34), (0, 0, -17), (0, 0, -11), (0, 0, -8), (0, 0, 0)], (5.4, 5.4, 4.2, 2.0, 1.7), '#1f4a2e', 12, M=BB, lump=0, mat='horn'); F.tube([(0, 0, -30), (0, 0, -20)], 5.55, '#f3e3c0', 12, M=BB, lump=0, ends=False)
        top = gt + [0, 0, 2.2]; F.tube([mouth, mouth + [0, 2.2, -2.5], mouth + [.4 * wave(t, 5), 4.0, -8], top], (1.0, .9, .75, .8), '#a3122c', 8, lump=.06, seed=int(t * 24) % 5, mat='wet')
        for j in range(9):                                                   # over the rim and down
            u = (t * 1.9 + j * .381) % 1; a = 1.1 * math.sin(j * 2.2); r = 5.4 + 1.2 * u; F.blob(gt + [r * math.cos(a), r * math.sin(a), 2.5 - 46 * u * u], (.9, .9, 1.5 + 1.6 * u), '#a3122c', 2, .04, seed=j, mat='wet')
        F.tube([gt + [5.6 * math.cos(a), 5.6 * math.sin(a), 2.4] for a in np.linspace(-1.5, 1.5, 9)], .8, '#a3122c', 6, lump=.12, seed=int(t * 12) % 4, mat='wet', side=(0, 0, 1))
    put('waiter', w, X, Y, Z, YW)
def cam(t): k = ease(t / 1.92); aim((.02, -.02 + .10 * k, 1.36), (.01, 2.2, 1.285), 52 + 3 * k, 2.0, 9)
if __name__ == '__main__': import world as W; W.run(37, draw, cam)
