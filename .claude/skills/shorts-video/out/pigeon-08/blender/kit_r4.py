"""helpers of r4 (shots 23 to 29)"""
from world import *
def about(F, c, yaw=0, pitch=0, roll=0): F.M = Tr(*c) @ Rz(yaw) @ Ry(pitch) @ Rx(roll) @ Tr(-c[0], -c[1], -c[2])     # turns all that is drawn after it round the point c (cm)
def fcow(t, name, x, y, z, yaw=0, k=1.0, pitch=0, roll=0, f=None, legs=16, p=0, **kw):
    """floating cow: x, y, z = the middle of its BODY in m, turns round it. f(F, H) draws more on its head"""
    def g(F): about(F, (0, 0, 92), 0, pitch, roll); H = cow(F, None, t + p, legs=legs, **kw); f and f(F, H)
    put(name, g, x, y, z - .92 * k, yaw, k=.01 * k)
def moons(t, x=-1.6, y=9, z=5, R=60, dx=1.5, dz=.7): put('moonA', lambda F: moon(F, (0, 0, 0), R), x, y, z, -80); put('moonB', lambda F: moon(F, (0, 0, 0), R * .72), x + dx, y + .5, z + dz + .04 * wave(t, .4), -110)
def chunk(F, p, r, seed=1):                                                 # a loose bit of cloud
    q = np.random.RandomState(seed)
    for i in range(6): F.blob(A3(p) + q.uniform(-.62, .62, 3) * r * [1.2, 1, .7], (r * q.uniform(.5, .8),) * 3, CLOUD, 3, .04, seed=i)
def fridge(F, M, col='#8fe0d0', magnets=1):                                 # 58 x 60 x 120, front +x, foot at z 0
    bx(F, (0, 0, 60), (54, 60, 120), col, M, seed=1); [bx(F, (28.5, 0, z), (4, 57, h), mix(col, '#ffffff', .18), M, seed=2) for z, h in ((38, 72), (98, 42))]; [F.tube([(32, 22, a), (35, 22, a + 2), (35, 22, b - 2), (32, 22, b)], 1.6, '#e6e9ee', 7, M=M, lump=0, mat='horn') for a, b in ((44, 70), (82, 106))]
    if magnets: [F.blob((31, y, z), (1, 3.4, 3.4), c, 2, .04, M, seed=3) for y, z, c in ((-14, 104, '#ff4f9a'), (-4, 92, '#ffd24a'), (-18, 58, '#e0342e'), (4, 62, '#2f63e0'))]
def washer(F, M, t=0):                                                      # 56 x 58 x 58
    bx(F, (0, 0, 29), (54, 58, 58), '#f4f5f8', M, seed=1); bx(F, (27.6, 0, 52), (1.6, 54, 9), '#2f63e0', M, seed=2); ring(F, (28, 0, 25), 17, 3, '#aab2c0', 'x', M, 22); F.blob((27, 0, 25), (3, 15, 15), '#5a86b8', 3, .02, M, mat='horn'); [F.blob((29, 16 - 9 * i, 52), (1.6, 2.6, 2.6), c, 2, 0, M) for i, c in enumerate(('#ffd24a', '#ff4f9a'))]
def laundry(F, M, seed=1):                                                  # round basket, clothes hang over its rim
    F.tube([(0, 0, 0), (0, 0, 24)], (19, 24), '#f0c070', 14, M=M, lump=.02, ends=False); q = np.random.RandomState(seed)
    for i, c in enumerate(('#ff4f9a', '#2f63e0', '#ffd24a', '#ffffff', '#35c06a', '#8a4fd0', '#ff7a1e')): a = 2 * math.pi * i / 7 + .3; r = q.uniform(8, 16); F.blob((r * math.cos(a), r * math.sin(a), 25 + q.uniform(0, 8)), (12, 12, 9), c, 2, .14, M, seed=i)
    for i, (a, c) in enumerate(((.2, '#ffffff'), (-.75, '#ff4f9a'), (1.3, '#35c06a'))): d = A3((math.cos(a), math.sin(a), 0)); F.tube([d * 18 + [0, 0, 27], d * 27 + [0, 0, 24], d * 27.5 + [0, 0, 8]], (6, 8, 6.5), c, 8, .25, M, side=tuple(d), seed=i)
def bigswitch(F, a, w=96, h=150):
    """old brass and china light switch, middle of the plate at 0, front +x. a = lever, deg above level (+ up). Returns the point where the lever ends"""
    bx(F, (-3, 0, 0), (8, w, h), '#fff6e2', seed=1); [F.tube([(1, s * (w / 2 - 3), -h / 2 + 3), (1, s * (w / 2 - 3), h / 2 - 3)], 3.4, GOLD, 9, lump=0, mat='horn') for s in (1, -1)]; [F.tube([(1, -w / 2 + 3, s * (h / 2 - 3)), (1, w / 2 - 3, s * (h / 2 - 3))], 3.4, GOLD, 9, lump=0, mat='horn') for s in (1, -1)]
    for s in (1, -1): F.blob((2, 0, s * 58), (3, 6, 6), GOLD, 3, 0, mat='horn'); bx(F, (4.6, 0, s * 58), (1, 9.5, 1.6), '#8a5a12', None, Rx(35), seed=2)
    F.tube([(0, 0, 0), (7, 0, 0)], (31, 28), GOLD, 26, lump=0, mat='horn', ends=False); F.tube([(5, 0, 0), (9, 0, 0)], (23, 20), '#d8942a', 26, lump=0, mat='horn', ends=False); bx(F, (9.4, 0, 0), (1.5, 15, 34), '#3a2a18', seed=3)
    d = A3((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); F.tube([d * 2, d * 30, d * 48], (6, 8, 10), RED, 14, lump=0, mat='horn'); F.blob(d * 52, (12.5, 12.5, 12.5), RED, 4, 0, mat='horn'); F.tube([d * 38, d * 41], (10.4, 10.8), GOLD, 14, lump=0, mat='horn', ends=False); return d * 52
def hbird(F, s=.5, y=0, hroll=14, hpitch=-8, up=1.6, **k):
    """hero8 with free words for the halo (hroll, hpitch), so that roll / pitch stay the body's"""
    o = hero(F, s, **k); halo(F, o['head'], y, hroll, hpitch, up); return o
def flask(F, M, col, k=1.0, full=.6, kind=0):
    """lab glass, foot at 0: 0 = cone, 1 = round, 2 = tube. The glass is a solid pale shape with the coloured juice below"""
    M = M @ Sc(k); g = '#d5ecf2'
    if kind == 0: F.tube([(0, 0, 0), (0, 0, 14 * full)], (9, 9 - 6 * full), col, 14, M=M, lump=0, mat='horn'); F.tube([(0, 0, 14 * full), (0, 0, 14), (0, 0, 21)], (9 - 6 * full, 3, 2.8), g, 14, M=M, lump=0, mat='horn'); F.tube([(0, 0, 20.4), (0, 0, 22)], 3.6, g, 14, M=M, lump=0, mat='horn', ends=False)
    elif kind == 1: F.blob((0, 0, 8), (8.4, 8.4, 8.2), col, 3, 0, M, mat='horn'); F.tube([(0, 0, 14), (0, 0, 25)], 2.6, g, 12, M=M, lump=0, mat='horn'); F.tube([(0, 0, 24.4), (0, 0, 26)], 3.5, g, 12, M=M, lump=0, mat='horn', ends=False)
    else: F.tube([(0, 0, 1), (0, 0, 10)], 2.1, col, 10, M=M, lump=0, mat='horn'); F.tube([(0, 0, 10), (0, 0, 18)], 2.1, g, 10, M=M, lump=0, mat='horn'); F.tube([(0, 0, 17.6), (0, 0, 18.8)], 2.7, g, 10, M=M, lump=0, mat='horn', ends=False)
def goo(F, p, r, col, t, seed=1):                                           # wobbling ball of juice that hangs in the air
    a = 1 + .16 * math.sin(6 * t + seed); F.blob(p, (r * a, r / a, r * (1 + .12 * math.sin(5 * t + 2 * seed))), col, 3, 0, mat='wet'); q = np.random.RandomState(seed)
    for i in range(3): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); F.blob(A3(p) + d * r * (1.5 + .5 * t), (r * q.uniform(.14, .3),) * 3, col, 2, 0, mat='wet')
def sheet_(F, M, seed=1, bend=5):                                           # sheet of paper 21 x 29 with a drawing, both sides
    V = []; n = 6
    for i in range(n + 1): x = -14.5 + 29 * i / n; V += [(x, -10.5, bend * math.sin(.35 * i + seed)), (x, 10.5, bend * math.sin(.35 * i + seed + .5))]
    T_ = [t for i in range(n) for a in [2 * i] for t in ((a, a + 2, a + 1), (a + 1, a + 2, a + 3))]; F.add(V, T_ + [t[::-1] for t in T_], '#fffdf4', 'clay', M, seed=seed)
def bigrec(F, M, col=RED):
    """receiver() for close-ups: smooth, no pinch in the middle, holes in the cups. Lies along y, 28 long, cups look down (-z)"""
    F.tube([(0, 11.5 * math.sin(a), 2.6 * math.cos(a) - .8) for a in np.linspace(-1.35, 1.35, 11)], (2.3, 2.0, 1.75, 1.6, 1.6, 1.65, 1.6, 1.6, 1.75, 2.0, 2.3), col, 16, M=M, lump=0, mat='horn', side=(1, 0, 0)); d = mix(col, '#000000', .25)
    for s in (1, -1): F.tube([(0, 11 * s, 1.4), (0, 11.1 * s, .2), (0, 11.3 * s, -2.2), (0, 11.4 * s, -3.2)], (2.2, 3.5, 4.3, 4.4), col, 24, M=M, lump=0, mat='horn', side=(1, 0, 0), ends=False); F.tube([(0, 11.4 * s, -2.9), (0, 11.42 * s, -3.6)], (4.5, 4.2), d, 24, M=M, lump=0, mat='horn', side=(1, 0, 0), ends=False); [F.blob((2.1 * math.cos(a), 11.42 * s + 2.1 * math.sin(a), -3.65), (.42, .42, .2), '#1c1418', 1, 0, M) for a in np.linspace(0, 5.24, 6)]
