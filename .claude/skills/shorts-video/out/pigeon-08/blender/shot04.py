"""04: He gave me the keys (T0 5.00, 1.17 s). God's big hand holds out a ring with thirty golden keys and drops it on him on 'keys' (.62): only the feet stick out"""
from kit_r1 import *
T0 = 5.0; X, Y = 0, 2.1; REL = .43; LAND = .66
def cam(t): k = ease(t / 1.1); view(1.02 - .05 * k, (-.30 + .06 * k, .10, 1.22), (.02, Y, 1.36 - .05 * k), 2.0, 9)
_q = np.random.RandomState(3); N = 70; HOLD = A3((4, 0, 186))
def hang(i, t):
    a = 2 * math.pi * i / 30; sw = 5 * wave(t, .9) ; b = HOLD + [9.5 * math.sin(a), 3 * math.cos(a * 2), -15 - 9.5 * math.cos(a)]; return Tr(*b) @ Ry(-34 * math.sin(a) * (1 if math.cos(a) > 0 else .7) + sw + 9 * math.sin(7 * i)) @ Rx(16 * math.sin(5 * i)) @ Rz(77 * i)
def rest(i):
    q = np.random.RandomState(50 + i); a = 2.39996 * i; h = .02 + .93 * ((i + .5) / N) ** 1.3; r = 27 * math.sqrt(max(0, 1 - h * h)) + 3; n = unit(A3((math.cos(a) * r, math.sin(a) * r, 34 * h))); p = A3((r * math.cos(a), r * math.sin(a), 2.5 + 33 * h)); d = unit(np.cross(n, A3((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-.2, .6))))); z = -d; y = unit(np.cross(n, z)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = n, y, z, p - d * 13 + n * 1.5; m[2, 3] = max(m[2, 3], 2.5); return m
def draw(t):
    heaven(hole=(0, 420, 230)); desk_(0, 2.15); m = talk(T0 + t)['open']; tvs(t, -.78, 4.2, .55, cols=2, rows=4, who=('teen', 'gran', 'lady', 'gary', 'staff', 'poopman', 'auntie', 'jogger'), dx=.43, st=.6)
    op = snap(t, REL, .09); dn = 5 * ease(t / .3) - 5 + 8 * op * (1 - snap(t, LAND, .3))
    def hd(F):                                                                 # God's arm comes in from the top right, back of the hand up
        x = unit(A3((-.92, -.10, -.32))); z = unit(A3((-.32, -.10, .92))); z = unit(z - x * (x @ z)); R = np.stack([x, np.cross(z, x), z], 1); k = 2.5; w = (HOLD + [18, 1, 9 + dn]) / k; F.M = Sc(k); hand1(F, w, R, '#a86e4c', 1, .80 - .72 * op)
        F.tube([w + x * 1.5, w - x * 5, w - x * 12], (3.5, 4.2, 5), '#a86e4c', 12); F.tube([w - x * 7, w - x * 20 + [0, 0, 1], w - x * 44 + [0, 0, 6]], (7.0, 9.0, 11), '#fbf8f2', 16, lump=.03, seed=4); F.tube([w - x * 6.2, w - x * 8.4], (7.3, 7.6), '#ffd24a', 16, lump=.02)
    put('arm', hd, X, Y, 0)
    lit = snap(t, LAND - .02, .05)
    def ks(F):
        for i in range(N):
            if i >= 30 and t < REL: continue
            H, R_ = hang(i % 30, t), rest(i); R_ = Tr(0, 0, DTOP * 100) @ R_; e = LAND + .10 * ((i * 7) % 11) / 11 - .06; u = clamp((t - REL) / (e - REL)); M = mlerp(H, R_, u); M[2, 3] = H[2, 3] + (R_[2, 3] - H[2, 3]) * u * u + 5 * math.exp(-9 * max(0, t - e)) * abs(math.sin(14 * max(0, t - e))) * (u >= 1)
            key_(F, M, 1.5, (GOLD, '#ffd24a', '#e0a020')[i % 3])
        v = clamp((t - REL) / (LAND - REL)); c = HOLD + [0, 0, -15 + dn * (v <= 0)]; c = c + (A3((-30, -26, DTOP * 100 + 3)) - c) * [v, v, v * v]; ring(F, (0, 0, 0), 11, 1.1, '#ffd24a', 'y', Tr(*c) @ Rx(84 * v), n=22)
        if lit > 0: F.blob((0, 0, DTOP * 100), (29, 27, 35), '#d99a18', 4, .02, mat='horn')
    put('keys', ks, X, Y, 0)
    if lit < 1:
        up = snap(t, .06); look = (4 - 14 * snap(t, .24) + 12 * snap(t, .40), -16 - 22 * up, 0)
        put('hero', lambda F: hero8(F, .54, head=look, lid=.36 - .30 * snap(t, .40), gaze=(0, .8), open=m, st=.05, hx=(-2 * up, 0), wings=(-20, -20) if t > REL else None), X, Y, DTOP - .22 * lit, -84)
    else:
        u = t - LAND
        def ft(F):                                                             # upside down in the heap: two pink feet kick
            for i, s in enumerate((1, -1)):
                k = 5 * math.sin(2 * math.pi * 3.1 * u + 2.4 * i) * math.exp(-1.0 * u); b = A3((7 * s, -10, 20)); kn = b + [3 * s, -5, 24]; f = kn + [4 * s + k, -3 + .6 * k, 15]; F.tube([b, kn, f], (4.0, 2.7, 2.4), '#e8697a', 8, seed=i); q = 1 + .5 * math.sin(2 * math.pi * 2.3 * u + i)
                for a, l in ((-35, 10), (0, 11), (35, 10), (180, 6)): a = math.radians(a); d = A3((math.sin(a), -abs(math.cos(a)) * .7 if l > 6 else .8, .55 * q)); d = unit(d); F.tube([f, f + d * l * .6, f + d * l + [0, 0, 1]], (2.1, 1.9, 1.1), '#e8697a', 7, seed=i, lump=.06)
            sp = 1 - math.exp(-3.5 * u); M = Tr(3, -9, 41 + 14 * math.exp(-7 * u)) @ Rx(-14 + 40 * math.exp(-4 * u) * math.sin(18 * u)) @ Ry(9) @ Rz(300 * sp) @ Sc(7.75); halo(F, M, up=0, roll=0, pitch=0)
        put('feet', ft, X, Y, DTOP); put('ft', lambda F: feathers(F, t, LAND, (0, -20, 25), 12, 190, k=1.3), X, Y, DTOP)
if __name__ == '__main__': W.run(4, draw, cam)
