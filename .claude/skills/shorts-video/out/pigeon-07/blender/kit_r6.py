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
