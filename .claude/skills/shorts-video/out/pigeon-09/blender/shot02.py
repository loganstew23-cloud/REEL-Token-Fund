"""02: and now this bitch wanna eat me (T0 1.42, 2.0 s). The hawk's face fills the picture, she sharpens the knife on the fork right over his head, sparks; on 'eat' (1.08) her pupils blow up, the beak opens, a drop of drool lands on his head"""
from kit_r1 import *
T0 = 1.42; EAT = 1.08; HIT = 1.62; HX, HY = -.03, 2.02; HAWK = (.03, 2.84); S = 1.12
STROKES = (.06, .28, .50, .72, .94)
def cam(t): k = ease(t / 2); aim((-.16 + .10 * k, .62 + .06 * k, 1.20), (.0, 2.4, 1.325 + .015 * k), 88 + 6 * k, 1.62, 9)
def slide(t):
    """knife on fork: quick push, slower back"""
    for h in STROKES:
        a = (t - h) / .22
        if 0 <= a < 1: return ease(a / .42) if a < .42 else 1 - ease((a - .42) / .58)
    return 0
def draw(t):
    dinner(t, vase=0, men=0, plate=0); guests(t, ((1.45, 5.0, 1), (-1.25, 5.2, 0)))
    e = snap(t, EAT, .16); op = ease((t - EAT + .06) / .5); s_ = slide(t); d0 = unit(A3((0, -.85, .42))); d1 = unit(A3((-.05, .80, .50))); C = A3((57, 1, 121)); out = ease((t - EAT + .04) / .22)
    k = C - d0 * (18 - 13 * s_) + A3((-3, 17, -4)) * out; f = C - d1 * 24 - A3((1.6, 0, 0)) + d1 * 1.5 * s_ + A3((-3, -15, -4)) * out
    def dr(F, o):
        HM = o['head']; J = 32 * lop; tip = A3((1.64, 0, -.58))
        if t > EAT + .10:
            u = clamp((t - EAT - .10) / .24); hang = t < HIT - .20; p = ap(HM, tip)
            if hang: r = .3 + 1.5 * u; F.tube([p + [0, 0, 1.0], p + [0, 0, -1.2 * u], p + [0, 0, -1 - 3.2 * u]], (.9, .5 + .6 * u, r * 1.5), '#bfe4f5', 10, lump=0, mat='wet')
            elif t < HIT: a = t - HIT + .20; drop(F, p + [0, 0, -4.2 - (p[2] - 4.2 - 131.0 / 1.0) * 0 - 100 * 4.9 * a * a], 2.6, 1.3, '#bfe4f5')
    lop = .10 + .10 * abs(wave(t, 1.1)) * (1 - e) + .62 * op + .05 * wave(t, 3) * op
    lady(t, bib_=1, x=HAWK[0], y=HAWK[1], s=S, lean=5 + 5 * op, hands=(tuple(k), tuple(f)), tool=(tuple(d0 * (1 - .75 * out) + A3((0, .15, .9)) * out), tuple(d1 * (1 - .75 * out) + A3((0, -.15, .9)) * out)), head=(-3 + 3 * wave(t, .7) + 3 * s_, 9 + 5 * op, -7 + 5 * s_ + 7 * op + 2 * wave(t, .5)), gaze=(-.05, -.55), brow=-.8 + .5 * e, lid=max(.20 * (1 - e), 0), pup=.30 + .42 * e + .03 * bounce(t, EAT, 1, 5, 6), open=lop, crest=.15 + .5 * e, st=.045,
         f=lambda F, o: (knife(F, o['face'][0] @ Tr(0, 0, 9), 1.5), fork_(F, o['face'][1] @ Tr(0, 0, 15), 1.7), dr(F, o)))
    w = lambda p: (HAWK[0] + S * p[1] / 100, HAWK[1] - S * p[0] / 100, S * p[2] / 100)
    sparks(t, [h + .03 for h in STROKES], w(C + A3((2, 0, 0))), n=13, v=1.5, r=.34); sparks(t, [h + .08 for h in STROKES], w(C + A3((2, 0, 0))), seed=41, n=8, v=1.1, r=.26, name='spk2')
    m = talk(T0 + t)['open']; fl = sum(1 - abs(t - h - .06) / .10 for h in STROKES if abs(t - h - .06) < .10); sp = snap(t, HIT, .05) * (1 - snap(t, HIT + .22, .2)); duck_ = .55 + .25 * fl + .2 * e + .3 * sp
    def hr(F):
        o = hero(F, .5, pitch=9 + 5 * duck_, head=(-6 + 22 * snap(t, .32) - 30 * snap(t, .74) + 14 * snap(t, 1.14) + 1.5 * wave(t, 9) , 8 - 12 * m * .6 + 6 * sp, 10 * snap(t, .32) - 16 * snap(t, .74) + 6 * e), hx=(3 + 3 * duck_, 1 - 5 * duck_), lid=max(0, .9 * blink(t, .55, 1.68)), gaze=(.1, .9 - 1.1 * snap(t, .32) + 1.1 * snap(t, 1.14)), open=m, puff=.96 + .02 * wave(t, 9), st=.045, tuft=.4 * fl, feet=((-2, 9, 0), (6, -8, 0)))
        tie_(F, o, 6.0 + 2.5 * duck_, -2); HM = o['head']
        if t >= HIT:
            a = t - HIT; F.blob((.12, 0, .93), (.30 + .12 * min(1, a * 8), .30 + .16 * min(1, a * 8), .17), '#9fd0ea', 3, .03, HM, mat='wet'); u = clamp(a / .3); F.tube([(.36, .1, .98), (.66 + .1 * u, .15, .84 - .15 * u), (.76 + .2 * u, .17, .74 - .34 * u)], (.16, .13, .15), '#9fd0ea', 7, M=HM, lump=.03, mat='wet')
            for i in range(9): q = np.random.RandomState(50 + i); b = q.uniform(0, 6.28); l = q.uniform(.12, .3); a < l and F.blob((.2 + 3.6 * a * math.cos(b) * q.uniform(.6, 2), 3.6 * a * math.sin(b) * q.uniform(.6, 2), 1.1 + 7 * a * q.uniform(.4, 1.2) - 26 * a * a), (.075 * q.uniform(.6, 1.4),) * 3, '#dff3fb', 1, 0, HM, mat='wet')
    put('hero', hr, HX, HY, TOP, -84)
if __name__ == '__main__': W.run(2, draw, cam)
