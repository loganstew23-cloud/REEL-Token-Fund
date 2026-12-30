"""23: through her damn roof (T0 33.58, 1.33 s). The sign smashes through the ceiling and stands in the floor beside the kneeling lady on 'roof' (.70), plaster and dust, sun from the hole; she jumps, her cat too, then she beams and gives it both thumbs"""
from kit_r4 import *
T0 = 33.58; HIT = .70; SX, SY = HOLE[0] - .06, HOLE[1] - .10
def cam(t): k = t / 1.33; j = math.exp(-7 * max(0, t - HIT)) * (t > HIT) * .012 * math.sin(48 * (t - HIT)); aim((-.50 + .08 * k, -.36 + .22 * k, 1.12), (.10, 2.6, 1.30 + j), 60 + 2 * k, 2.7, 11)
def draw(t):
    u = t - HIT; tr = HIT - .20; hole = clamp((t - tr) / .06); livingroom(t, hole); fz = 2.62 + 2.2 - (t - tr + .0) * 0
    z0 = 1.62; z = z0 + max(0, (HIT - t)) / .20 * 2.35 if t < HIT else z0; wb = 9 * math.exp(-5 * u) * math.sin(26 * u) if u > 0 else 0
    if t > tr - .02: put('sign', lambda F: (about(F, (0, 0, -165), 0, .4 * wb, 7 + wb), stopsign(F, np.eye(4), 1.12)), SX, SY, z, -92)
    q = np.random.RandomState(5)
    if t > tr:                                                              # bits of the ceiling, laths, dust
        g = t - tr
        def bits(F):
            for i in range(34): a, r, s_, v = q.uniform(0, 6.28), q.uniform(5, 42), q.uniform(2.0, 7.5), q.uniform(20, 95); zz = 258 - q.uniform(20, 160) * g - 490 * g * g * q.uniform(.55, 1); d = min(1.0, g) ; zz = max(zz, s_ * .5); M = Tr((r + v * d) * math.cos(a), (r + v * d) * math.sin(a) - 10 * d, zz) @ Rz(60 * i) @ Rx(400 * g * q.uniform(-1, 1) * (zz > s_ * .5) + 50 * i) ; bx(F, (0, 0, 0), (s_ * 2, s_ * 1.4, s_ * .5) if i % 3 else (s_ * 4.5, 3, 1.6), ('#f6efe0', '#efe4cc', '#d9a066')[(i + 1) % 3], M, seed=i)
        put('bits', bits, HOLE[0], HOLE[1], 0, 0)
    if u > -.02:
        def dust(F):
            for i in range(15): a = i * 2.4 + .3; v = 34 + 40 * ((i * 7) % 5) / 4; e = 1 - math.exp(-5 * (u + .02)); r = (9 + 7 * (i % 3)) * (1 - ease((u - .12) / .5)) * min(1, .4 + 4 * u); r > .6 and F.blob((v * e * math.cos(a), v * e * math.sin(a) * .8, 5 + (14 + 6 * (i % 4)) * e), (r, r, r * .85), '#efe6d6', 2, .06, seed=i)
        put('dust', dust, SX, SY, .02, 0); put('crack', lambda F: [F.tube([(6 * math.cos(a), 6 * math.sin(a), .6), (16 * math.cos(a + .2), 16 * math.sin(a + .2), .6), (30 * math.cos(a - .1), 30 * math.sin(a - .1), .4)], (3.4, 2.0, .3), '#4a2a18', 5, .3, side=(0, 0, 1), seed=int(a * 3)) for a in np.arange(0, 6.28, .8)], SX, SY, .03, 0)
    j = snap(t, HIT, .07); hop = 15 * math.sin(math.pi * clamp(u / .20)); hp = ease((t - .92) / .16); look = snap(t, HIT + .02, .12); b = wave(t, 1.9) * (1 - j)
    def f(F):
        A = [(30 + b, 1.6, 86 + 2 * b), (30 + b, -1.6, 80 + 2 * b)]; B = [(24, 40, 118), (24, -40, 118)]; C_ = [(37, 27, 100 + 2 * wave(t, 3)), (37, -27, 100 - 2 * wave(t, 3))]
        mx = lambda i: tuple(A3(A[i]) * (1 - j) + (A3(B[i]) * (1 - hp) + A3(C_[i]) * hp) * j + A3((0, 0, hop if u > 0 else 0)))
        P0 = ((0, -1, .1), (0, 1, .1)); P1 = ((1, .1, .3), (1, -.1, .3)); P2 = ((-.1, -1, 0), (-.1, 1, 0)); pl = [tuple(A3(P0[i]) * (1 - j) + (A3(P1[i]) * (1 - hp) + A3(P2[i]) * hp) * j) for i in (0, 1)]
        ft = [(x, y, z_ + (max(0, hop) if u > 0 else 0), tp) for x, y, z_, tp in KNEEL['feet']]
        o = person(F, 'signlady', hip=(0, 0, 34 + (hop if u > 0 else 0)), feet=ft, lean=-4 + 3 * b - 6 * j * (1 - hp), twist=10 * look * (1 - hp), hands=(mx(0), mx(1)), palm=pl, grip=(.12 + .83 * hp, .12 + .83 * hp), head=(58 * look * (1 - hp) + (-4 + 5 * wave(t, 1.5)) * hp, -24 * (1 - look) - 14 * look * (1 - hp) + 2 * hp, 6 * wave(t, .8) * (1 - j) + 7 * hp), brow=1 - 1.1 * hp, smile=.35 * (1 - j) - .2 * j * (1 - hp) + 1.0 * hp, lid=.92 * (1 - snap(t, .47, .08)) + .25 * hp, gaze=(0, .3 * (1 - j)), st=.2, **dress('signlady')); extra(F, 'signlady', o)
        if hp > .3:
            for i, s in enumerate((1, -1)): w = A3(o['hold'][i]); F.tube([w + [-1.5, 0, 2.5], w + [-1.0, 0, 7], w + [-1.8, 0, 7 + 5.5 * hp]], (2.2, 2.0, 1.6), clay.WHO['signlady']['skin'], 7, seed=i)          # the thumbs
    put('lady', f, LADY[0] - .10, LADY[1], .03, -86)
    ch = 26 * math.sin(math.pi * clamp((u - .02) / .30)); put('cat', lambda F: cat(F, dogpose('cat', 'sit') if u < .02 or u > .32 else dogpose('cat', 'stand'), head=(-10 + 46 * look, -30 + 34 * j, 0), wag=wave(t, 1 + 3 * j), lid=.4 - .4 * j, collar='#ff4f9a', st=.3), -.56, 2.25, .03 + max(0, ch) / 100, -72)
if __name__ == '__main__': import world as W; W.run(23, draw, cam, place='room', fill=(2.5, -20, 10))
