"""30: Tony went home. (T0 58.67, 1.08 s). The doors fly open, Tony runs out into the light, arms up, sweeps a lawyer off his feet on 'home' (.57)"""
from world import *; from kit_r5 import *
T0 = 58.67; GR = .56; OX, OY = -.38, 2.02
def draw(t):
    put('door', lambda F: doorwall(F, 8 + 80 * ease((t + .10) / .22) + 5 * wave(t, 2) * math.exp(-4 * t)), 0, 4, 0, 90)
    v = 2.75; ts = min(t, .62); y = 3.80 - v * ts; g = ease((t - .47) / .12); a = max(0, t - GR); hz = .21 * abs(math.sin(math.pi * a / .46)); x = .22 - .10 * g; ph = t * v / (stride(40) / 100) + .35; w = walk(ph, 40, 15, 9, 63); q = pose(w)
    air = clamp(hz / .08) * g; jf = ((-6 - 10 * air, 13, 5 * air, 25 * air), (-2 - 16 * air, -12, 11 * air, 35 * air)); ft = tuple(tuple((1 - g) * A3(c) + g * A3(d)) for c, d in zip(q['feet'], jf)); q['feet'] = ft; q['lean'] = 9 * (1 - g) - 4 * g; q['hip'] = (0, 0, q['hip'][2] * (1 - g) + 62.5 * g)
    up = lambda s: (6 + 5 * wave(t, 3, .2 * s), 47 * s, 150 + 6 * wave(t, 3, .3 * s)); hr = A3(up(-1)) * (1 - g) + A3((30, -46, 92)) * g
    def tn(F): o = person(F, 'tony', **(q | dict(hands=(up(1), tuple(hr)), palm=((1, 0, 0), (1 - 1.9 * g, 0, -.1)), grip=(.1, .2), head=(-6 * wave(t, 1.4) - 8 * g, -6, 9 * wave(t, 1.9)), smile=1.9, lid=.10 + .22 * g, brow=.1, st=.26, elbow=((-.2, 1, -.2), (-.3, -1, -.2))) | dress('tony'))); extra(F, 'tony', o)
    put('tony', tn, x, y, hz, -90)
    oz = 0 if t < GR else .16 * ease(a / .12) + hz; kk = a * 3.2; l = snap(t, GR, .1); fo = ((2 + 16 * l * wave(kk, 1), 9, 3 * l * (1 + wave(kk, 1, .3)), 24 * l), (-2 - 16 * l * wave(kk, 1), -9, 3 * l * (1 + wave(kk, 1, .8)), 24 * l))
    def og(F):
        b = l * wave(a, 3.3); o = person(F, 'orange', hip=(0, 0, 62.5), lean=2 + 6 * l, twist=4 * l, feet=fo, hands=((26, 11, 84), (26, -9, 84)) if t < GR else ((27, 17, 74 + 5 * b), (16, -44, 128 - 10 * b)), palm=((0, 0, 1), (0, 0, 1)) if t < GR else ((-1, 0, -.3), (1, 0, 0)), grip=(.3, .3) if t < GR else (.05, .05), head=(-6 + 12 * l, 20 - 24 * l, 13 * l), brow=1.0 * l, lid=.35 * (1 - l) + .02, st=.26, hat=toupee if t < GR else (lambda F, M: None)); extra(F, 'orange', o)
        if t < GR: sheet(F, (31, 1, 87), 0, -14, 0, 1.05, w=24)
    put('orange', og, OX - .09 * l, OY + (y - OY) * .25 * g, oz, -90, roll=-6 * l + 3 * l * wave(a, 2))
    if t >= GR:
        put('toup', lambda F: toupee(F, Sc(1.95) @ Tr(0, 0, -9)), OX - .10 - .25 * a, OY - .05, 1.62 + 1.55 * a - 2.3 * a * a, -90 + 260 * a, tilt=300 * a)
        put('pap', lambda F: [sheet(F, (26 + 30 * a, -34 - 95 * a * rnd(i, 2), 82 + 210 * a * (.3 + .9 * rnd(i, 3)) - 260 * a * a), 300 * rnd(i, 4) + 200 * a, 60 * wave(a, 2, rnd(i, 5)), 60 * wave(a, 1.7, rnd(i, 6)), .9, seed=i) for i in range(7)], OX, OY, 0, -90)
    cl = abs(wave(t, 2.4)); stander(t, 'gran', -.98, 3.35, -62, st=.45, p=.2, smile=.8, hands=((27, 3 + 9 * cl, 92), (27, -3 - 9 * cl, 92)), palm=((0, -1, 0), (0, 1, 0)), grip=(.05, .05))
    stander(t, 'bailiff', .98, 3.2, -112, st=.45, p=.9, smile=.7, hands=(None, (18, -27, 142 + 3 * wave(t, 3))), palm=(None, (1, 0, 0)), grip=(.45, .1))
def cam(t): k = t / 1.08; q = ease(t / .6); aim((.12 - .05 * k, -.62 + .05 * k, 1.25), (-.06 + .03 * q, 2.4, .97 + .05 * q), 55 + 2 * k, 2.65, 5.6)
if __name__ == '__main__': import world as W; W.run(30, draw, cam, place='hall', fill=(1.5, -32, 26))
