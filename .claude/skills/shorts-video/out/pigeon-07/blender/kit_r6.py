"""kit r6: shots 32 to 37. newb = the dark red wet bird, bchair = big red boss chair"""
from world import *
RED = (1.75, .30, .22)                                                      # dark red (NEW of world.py comes out pink)
def lerp1(a, b, k): return a + (b - a) * k
def newb(t, at, yaw=-84, f=None, drip=14, burst=0, pud=17, name='newb', s=.5, tilt=0, roll_=0, **k):
    """new bird: dark red, soaked, no lanyard"""
    q = {}
    def g(F): q['o'] = hero(F, s, **k); f and f(F, q['o'])
    put(name, g, *at, yaw, cast=RED, tilt=tilt, roll=roll_); put(name + 'w', lambda F: (wet(F, q['o'], t, drip, burst=burst), pud and puddle(F, pud)), *at, yaw, tilt=tilt, roll=roll_); return q['o']      # water is its own figure: no red tint
def bchair(x, y, yaw=-90, spin=0, up=20, k=1.2, col='#e0342e', name='bch'): put(name, lambda F: swivel(F, spin, col, k, up), x, y, 0, yaw)
def held(o, F): return F.M
BOXH = dict(hands=((31, 17, 84), (31, -17, 84)), palm=((0, -1, 0), (0, 1, 0)))
def box_(z=70, stuff=1): return lambda F, o: carton(F, Tr(33, 0, z) @ Sc(.82), stuff)
def cactus(F, M):
    F.tube([(0, 0, 0), (0, 0, 13)], (6, 8), '#ff7a1e', 12, M=M, lump=0); F.blob((0, 0, 12.6), (7, 7, 1.5), '#4a3020', 1, .05, M); F.tube([(0, 0, 12), (0, 0, 24), (0, 0, 37)], (4.8, 5.6, 4.6), '#2f9a4a', 9, M=M, lump=.03)
    for s in (1, -1): F.tube([(0, 4 * s, 22 + 3 * s), (0, 10.5 * s, 23 + 3 * s), (0, 11 * s, 31 + 3 * s)], (2.6, 2.8, 2.4), '#3fb55c', 7, M=M, lump=.03)
    q = np.random.RandomState(3)
    for i in range(34): a, z = q.uniform(0, 6.28), q.uniform(15, 40); u = A3((math.cos(a), math.sin(a), .1)); p = A3((0, 0, z)) + 5 * u; F.tube([p, p + 2.4 * u], (.28, .06), '#fff4c8', 4, M=M, lump=0)
    F.blob((0, 0, 42), (3, 3, 2.4), '#ff4f9a', 1, .1, M)
def with_M(F, M, g): m = F.M; F.M = m @ M; g(); F.M = m
# ------------------------------------------------------------------ the corner office: copy of office() in kit_r4.py (+ open_ = window that stands open)
CARPET = '#7a5aa6'; DESK = (0, 2.2); CHAIR = (0, 3.0); CK = 1.3; TOP = .765
def seat(up=0): return (48.0 + up) * CK / 100                              # top of the red chair's seat in metres
def desklamp(F): F.tube([(0, 0, 0), (0, 0, 2.5)], (9, 8), GOLD, 14, lump=0, mat='horn'); F.tube([(0, 0, 2), (0, 0, 30)], 1.2, GOLD, 8, lump=0, mat='horn'); F.tube([(0, 0, 28), (0, 0, 41)], (13, 8), '#1f9a5a', 16, lump=0, mat='horn')
def office(t, desk=DESK, chair=CHAIR, spin=0, up=22, wy=4.0, wx=2.3, pencil=1, lamp=1, rain=1, plants=1, open_=None):
    floor(CARPET); back('win', wy, t, n=4, rain=rain, top=300, open_=open_); side(1, wx, 'win', t, y=wy - 3.5, n=4, rain=rain, top=300)
    if desk: put('bd', bossdesk, *desk, 0, -90)
    if chair: put('redchair', lambda F: swivel(F, spin, '#e0342e', CK, up), *chair, 0, -90)
    if desk and pencil: put('pcl', lambda F: pencil_(F, Tr(0, 0, 77.6) @ Rz(25)), desk[0] + .45, desk[1] - .2, 0, 0)
    if desk and lamp: put('lmp', desklamp, desk[0] - 1.05, desk[1] + .15, TOP, 0)
    put('rug', lambda F: [F.blob((0, 0, h), (r, r * .62, .5), c, 3, .01) for h, r, c in ((.9, 150, GOLD), (1.3, 142, '#ff4f9a'), (1.7, 104, '#5b2f8a'))], 0, desk[1] - 1.25 if desk else 1, 0, 0)
    if plants: put('pla', lambda F: plant(F, 1.7), wx - .5, wy - .55, 0); put('plb', lambda F: plant(F, 1.5, 4), -1.9, wy - .5, 0)
