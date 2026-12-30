"""16: everybody but Gary. Same street, now empty: the last pair of legs leaves the picture, granny's bag drops beside him, feathers rain. On 'Gary' (.78) he looks up, flaps both arms once (briefcase and all), hops 5 cm, nothing"""
from world import *; from kit_r3 import *
T0 = 23.08; G = (-.06, 4.2)
def flap(t): u = clamp((t - .88) / .50); return math.sin(2 * math.pi * u) if 0 < u < 1 else 0            # up, down
def feathers(t, n=26, seed=5):
    q = np.random.RandomState(seed)
    for i in range(n):
        x, y, v, z0, p = q.uniform(-.95, .95), q.uniform(2.2, 5.6), q.uniform(.5, .85), q.uniform(.5, 3.1), q.uniform(0, 6); z = z0 - v * t; k = q.uniform(.7, 1.1)
        if abs(x - G[0]) < .42 and abs(y - G[1]) < .5: y -= .9
        z > .03 and put('fe%d' % i, lambda F: feather(F, (0, 0, 0), (50 * i + 60 * t, 24 * math.sin(3 * t + p), 30 * math.cos(2.6 * t + p)), k, ('#ffffff', '#eef2fb')[i % 2]), x + .09 * math.sin(3 * t + p), y, z)
def draw(t):
    lk = snap(t, .74, .13); f = flap(t); up = max(0, f); on = ease((t - .80) / .1) * (1 - ease((t - 1.36) / .1)); hop = max(0, math.sin(math.pi * clamp((t - 1.02) / .2))) * 5; w = wave; sg = snap(t, 1.36, .14)
    def g(F):
        a = math.radians(-34 + 62 * f); L_ = lambda s: (4, (19 + 44 * math.cos(a)) * s, 104 + 44 * math.sin(a)); r = lambda s: (6, 28 * s, 56 + w(t, .5)); H = [tuple(A3(r(s)) * (1 - on) + A3(L_(s)) * on) for s in (1, -1)]; pl = [tuple(A3((0, -s, 0)) * (1 - on) + A3((0, 0, -1)) * on + A3((.05, 0, 0))) for s in (1, -1)]
        o = person(F, 'gary', hip=(0, 1.0 * w(t, .4), 62.6 - 3 * max(0, -f) + hop), lean=2 - 5 * lk + 7 * sg, feet=((0, 9, hop, 0), (0, -9, hop, 0)), hands=H, palm=pl, grip=(.9, .15 * on + .3), head=(-20 * w(t, .55, .1) * (1 - lk), -26 * lk + 34 * sg, 5 * sg), smile=-.75, brow=-.9 + 1.5 * lk * (1 - sg), lid=.12 + .85 * blink(t, .42) + .25 * sg, gaze=(0, .5 * lk * (1 - sg)), st=.22, **dress('gary')); extra(F, 'gary', o); briefcase(F, Tr(*o['hold'][0]) @ Rz(80) @ Ry(0) @ Rx(-10 * f))
        feather(F, ap(o['head'], (6, 2, 9.5)) if t > .5 else A3((8, 2, 172 + 90 * (.5 - t))) + [0, 10 * math.sin(6 * t), 0], (30, 10, 8), 1.0)
    put('gary', g, *G, 0, -88)
    flyer_(t, 'jogger', .52, 4.9, 1.10 + 1.5 * t + 1.6 * t * t, -100, st=.4, open=.8)                       # the last one leaves
    u = clamp(t / .34); z = 1.9 * (1 - u * u) + .10 * abs(math.sin(math.pi * clamp((t - .34) / .22))) * (t > .34)
    def bag_(F): sq = 1 - .25 * math.exp(-((t - .38) / .05) ** 2); F.blob((0, 0, 13 * sq), (9, 15, 13 * sq), '#e0342e', 3, .04); F.tube([(0, -8, 24 * sq), (0, -5, 38 * sq), (0, 5, 38 * sq), (0, 8, 24 * sq)], 1.0, '#7a2fb8', 7, lump=0); F.blob((8.4, 0, 18 * sq), (1.4, 3, 2.2), GOLD, 2, 0, mat='horn')
    put('bag', bag_, -.62, 3.7, z, -70, roll=0 if t > .34 else 40 * (1 - u)); feathers(t)
def cam(t): u = t / 1.5; aim((.05 - .10 * u, -.35 + .25 * ease(u), .72), (-.05, 4.2, 1.19 + .03 * u), 84, None)
if __name__ == '__main__': import world as W; W.run(16, draw, cam, place='street')
