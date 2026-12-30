"""17: Fuck Gary. Straight up from the street: a hole in the clouds, the hero's giant face hangs over the edge and stares down at us with one evil eye; on 'Gary' (.32) the halo slips over the eye"""
from world import *; from kit_r3 import *
T0 = 24.58
def rim(F):
    q = np.random.RandomState(4)
    for i in range(15): a = 2 * math.pi * i / 15; r = 34 + 7 * q.uniform(-1, 1); F.blob((84 * math.cos(a), 112 * math.sin(a), 6 * q.uniform(-1, 1)), (r, r, r * .8), CLOUD, 4, .012, seed=i)
    for i in range(18): a = 2 * math.pi * i / 18 + .2; r = 62; F.blob((160 * math.cos(a), 195 * math.sin(a), 20 + 8 * q.uniform(-1, 1)), (r, r, r * .7), CLOUD, 3, .012, seed=30 + i)
def draw(t):
    m = talk(T0 + t)['open']; a = snap(t, .04, .12); b = snap(t, .34, .11); c = snap(t, .72, .12)
    put('rim', rim, 0, 2.6, 2.75, 0, tilt=0, roll=62)
    def h(F): return hero8(F, 1.0, roll=10 + 20 * b, pitch=-8 + 8 * b, up=1.55 - .32 * b, head=(-10 + 62 * a - 6 * b + 6 * c, 30 - 14 * a, 6 * a + 14 * b - 5 * c), hx=(8 * a + 5 * c, 0), lid=.58 - .22 * a + .12 * b + .5 * blink(t, .86), open=m, st=.045, puff=1.04, legs=False)
    put('hero', h, -.03, 2.16, 1.34, -90); put('lip', lambda F: [F.blob(p, (r, r, r * .8), CLOUD, 4, .012, seed=i) for i, (p, r) in enumerate((((-24, 0, -4), 32), ((26, 4, -6), 34), ((2, -14, -20), 34), ((58, 10, -4), 28), ((-58, 8, -2), 30)))], 0, 1.86, 1.62)
def cam(t): u = t; aim((.06 - .06 * u, .35 + .16 * ease(u), 1.45), (.025 + .02 * ease(u), 1.92, 2.13), 103 + 12 * ease(u), 1.9, 8)
if __name__ == '__main__': import world as W; W.run(17, draw, cam, fill=(.9, -32, 10))
