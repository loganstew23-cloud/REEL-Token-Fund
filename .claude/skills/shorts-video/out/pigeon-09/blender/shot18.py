"""18: a real hawk (T0 25.75). Giant phone: the hawk lady turns her head over her shoulder in slow motion, wind in her crest and scarf, lashes down and up on 'hawk' (.63), sparkles"""
from kit_r3 import *
T0 = 25.75; X, S = -33, 1.12
def cam(t): u = ease(t / 1.17); aim((.14 - .20 * u, -.55, 1.12), (.01, 2.6, .80 + .07 * u), 91 + 21 * u, None)
def inside(F, t):
    for i in range(14): a = i * math.pi / 7 + .12 * t; F.add([(-66, 0, 96), (-66, 150 * math.cos(a - .11), 96 + 150 * math.sin(a - .11)), (-66, 150 * math.cos(a + .11), 96 + 150 * math.sin(a + .11))], [(0, 1, 2)], '#ffd9a8', 'hair')
def lady18(F, t):
    F.M = Tr(X, 0, 0); turn = ease((t - .02) / .62); sh = snap(t, .40, .16) * (1 - snap(t, .66, .14)); g = wave(t, 1.6)
    o = hawk(F, S, hip=(0, -2, -12 + .6 * wave(t, .5)), twist=78 - 10 * turn, lean=-4, roll=-3, legs=0, head=(28 - 98 * turn, 2 + 6 * (1 - turn), -9 * turn), hk=1.06, st=.045, lid=max(.20, .98 * sh), gaze=(.25 * (1 - turn), .1), brow=.35, pup=.40 + .14 * snap(t, .66, .2), open=.10 + .16 * snap(t, .70, .2), crest=.45 + .3 * g)
    n = o['neck']; F.tube([n + (27 * math.cos(a), 27 * math.sin(a), 3 + 2.5 * math.sin(2 * a)) for a in np.linspace(math.pi, 3 * math.pi, 31)], [5.2 + math.sin(5 * a) for a in np.linspace(math.pi, 3 * math.pi, 31)], '#ff4fb0', 10, 1.35, lump=.08, ends=False, side=(0, 0, 1), seed=3)
    k0 = n + (27 * math.cos(-.75), 27 * math.sin(-.75), 1); F.blob(k0 + (1, 0, 0), (7, 7.5, 7.5), '#ff3fa4', 3, .07, seed=4)
    for k, (l, c) in enumerate(((66, '#ff4fb0'), (52, '#ff7ac8'))):         # two ends fly out of the phone
        q = np.linspace(0, 1, 18); P = [k0 + (2 + 44 * min(1, u * 2.2) - 5 * u * k, -l * u, (1 - 2 * k) * 4 * min(1, 4 * u) + 14 * u * (1 - 1.3 * k) + 6 * u * math.sin(7 * u - 9 * t + k)) for u in q]; ribbon(F, P, [5 + 13 * min(1, 2.5 * u) for u in q], c, seed=k)
def stars(F, t):
    for i in range(16):
        r = np.random.RandomState(70 + i); u = (t * r.uniform(.8, 1.3) + r.rand()) % 1; a = r.uniform(-.5, 3.7); k = r.uniform(1.0, 1.25); sparkle(F, (5 + 6 * r.rand(), 37 * k * math.cos(a), 95 + 36 * k * math.sin(a) + 5 * u), r.uniform(2, 6) * math.sin(math.pi * u) ** 2, turn=30 * u)
    b = snap(t, .62, .08) * (1 - snap(t, .82, .2)); sparkle(F, (24, -25, 124), 13 * b, turn=50 * t)
def draw(t):
    def f(F): inside(F, t)
    appland(t, f=f, bg='#ff5f9e', deep=68, press=0); put('lady', lambda F: lady18(F, t), 0, 2.6, 0, -90); put('stars', lambda F: stars(F, t), 0, 2.6, 0, -90)
    [hearts(t + .4 * s, .46 * s, 2.42, .30, n=4, seed=3 + s, w=.10, k=.9) for s in (1, -1)]
if __name__ == '__main__': import world as W; W.run(18, draw, cam, place='cloud')
