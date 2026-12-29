"""23: Whole room gasped. (T0 46.33, 1.33 s). Three rows of jury, each at its own nonsense; GASP at .69: 12 mouths open, one faints on her neighbour, the sandwich falls"""
from kit_r4 import *
T0 = 46.33; HIT = .69; DX = .46; Y0 = 2.75; UP = .44
WHO3 = ('tourist', 'lady', 'poopman', 'gran', 'auntie', 'jogger', 'oldman', 'staff', 'niece', 'sculptor', 'cousin', 'teen')
IDLE = ((-6, 14, 0), (30, 4, 4), (0, 26, 12), (-24, 8, 0), (-34, 2, -4), (26, -6, 0), (4, 24, -8), (-20, 6, 6), (28, 2, 0), (-30, 8, 0), (14, -10, 6), (-8, 16, 0))
CH = lambda k=0: ((25, 20.5, 107 + k), (25, -20.5, 107 + k)); CHP = ((0, -1, .1), (0, 1, .1))
def draw(t):
    g = ease((t - HIT + .09) / .12); w = max(0, t - HIT); rec = g * (1 + .5 * math.exp(-7 * w) * math.sin(16 * w)); X0 = -1.5 * DX
    def box(F):
        panel_front(F, 60, 216, 0, 80, 4); bx(F, (60, 0, 82), (12, 224, 5), mix(WOOD, '#000000', .2), seed=5); pew(F, 208); m0 = F.M
        for r in (1, 2): bx(F, (-78 * r, 0, 100 * UP * r / 2), (78 + 6, 208, 100 * UP * r), WOOD2, seed=6); F.M = m0 @ Tr(-78 * r, 0, 100 * UP * r); pew(F, 208); F.M = m0
        for s in (1, -1): bx(F, (-8, s * 111, 45), (136, 6, 90), WOOD, seed=7); bx(F, (-116, s * 111, 72), (84, 6, 144), WOOD, seed=8); bx(F, (-194, s * 111, 92), (74, 6, 184), WOOD, seed=9)
    put('jbox', box, 0, Y0, 0, -90)
    ft = ease((t - .80) / .30)                                             # the lady faints
    for i, who in enumerate(WHO3):
        r, c = divmod(i, 4); a = IDLE[i]; u = min(1, g * (1 + .1 * (i % 3))); fw = 8 * ease((t - .2) / .4) * (1 - g)
        kw = dict(head=tuple(p * (1 - u) + q * u for p, q in zip((a[0] + 6 * wave(t, .9, .3 * i), a[1] + 3 * wave(t, 1.1, .2 * i), a[2]), ((c - 1.5) * -7, -7 - 3 * (i % 2), 5 * (-1) ** i))), lean=6 + fw - (11 + i % 3 * 2) * rec, open=(.80 + .06 * (i % 4)) * u, round=(.15, .7, .35, .55)[i % 4] * u, brow=.95 * u, lid=((.95 if i in (2, 6) else .1 + .9 * blink(t, .2 + .03 * i)) * (1 - u)), gaze=(0, 0), st=.32 if r == 0 else .38)
        up = u if i in (4, 7, 10) else 0; h0 = ((24, 11, 58), (24, -10, 58)); kw['hands'] = tuple(tuple(A3(p) * (1 - up) + A3(q) * up) for p, q in zip(h0, CH(3 * wave(t, 6, .2 * i) * up))); kw['palm'] = CHP if up > .5 else ((0, 0, -1), (0, 0, -1)); kw['grip'] = (.12, .12) if up > .5 else (.45, .45)
        if i in (8, 5, 11): kw['hands'] = ((26 + 6 * u, 26 * u + 9, 58 + 34 * u), (26 + 6 * u, -26 * u - 9, 58 + 34 * u)); kw['palm'] = ((0, 0, -1), (0, 0, -1)) if u < .5 else ((1, 0, .2), (1, 0, .2)); kw['grip'] = (.45 - .4 * u,) * 2
        f = None
        if i == 0:                                                         # sandwich almost in the mouth, then nobody holds it
            b = 1.5 * wave(t, 2); kw['hands'] = ((34 + 2 * u, 9 + 8 * u, 92 + b - 6 * u), (34 + 2 * u, -9 - 8 * u, 92 + b - 6 * u)); kw['palm'] = ((0, -1, 0), (0, 1, 0)); kw['grip'] = (.25, .25); z = max(48, 91 - 330 * w * w) if t > HIT else 91 + b
            f = lambda F, o: sandwich(F, Tr(36 + 14 * w, 0, z) @ Ry(160 * w) , 1.05)
        if i == 1: kw.update(lid=.95 * ft + kw['lid'] * (1 - ft), open=.75 * u, round=.2, brow=.9, head=(kw['head'][0], kw['head'][1] - 10 * ft, 14 * ft), hands=((28, 14 + 6 * ft, 58), (28 - 4 * u, -14 - 10 * u, 60 + 30 * u * (1 - ft))))
        if i == 6: kw['open'] = u
        if i == 3: kw.update(hands=((25, 7 + 2 * u, 58 + 26 * u), (27, -7 - 2 * u, 58 + 22 * u)), palm=((-1, 0, -.2 + .1 * u), (-1, 0, -.2)) if u > .5 else ((0, 0, -1), (0, 0, -1)), grip=(.2, .2))
        if i == 2: kw.update(head=(kw['head'][0] + 14 * ft, kw['head'][1], -4 * ft), twist=4 * ft)
        sitter(t, who, X0 + c * DX, Y0 + .78 * r, -90, p=.3 + .37 * i, name='g%02d' % i, z=UP * r, f=f, **kw)
    tip('g01', -23 * ft); tip('g02', -5 * ft)
def cam(t): g = ease((t - HIT + .06) / .16); k = t / 1.33; aim((.10 - .05 * k, -.62 + .10 * k + .22 * g, 1.76), (0, 3.1, 1.40), 61 + 2 * g, None)
if __name__ == '__main__': import world as W; W.run(23, draw, cam, place='jury', fill=(1.7, -32, 26))
