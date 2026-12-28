"""Character design test, photo world unchanged. DES=blob|wonky|kid  designs.py -- still 50 12 0"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../pigeon-02/blender'))
import world as W; from world import *; import shapely.geometry as G
D = os.environ.get('DES', 'blob'); K = '#17131c'
def ell(x, y, rx, ry, n=22, w=0, s=1): r = np.random.RandomState(s); return [(x + rx * math.cos(a) * (1 + r.uniform(-w, w)), y + ry * math.sin(a) * (1 + r.uniform(-w, w))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
def limb(p, w): return list(G.LineString(p).buffer(w, quad_segs=4).simplify(.15).exterior.coords)[:-1]
def fluff(x, y, rx, ry, n, d): return [(x + (rx + (d if i % 2 else 0)) * math.cos(i * math.pi / n), y + (ry + (d if i % 2 else 0)) * math.sin(i * math.pi / n)) for i in range(2 * n)]
class P(W.Fig):
    """p(points, colour): blob = smooth fat clay, wonky = crude big facets, kid = thin cut-out with a fat black line"""
    def p(s, pts, c, puff=8, line=True):
        if D == 'blob': m = mesh(pts, c, puff=puff, rings=5, jit=0)
        elif D == 'wonky': q = G.polygon.orient(G.Polygon(pts).buffer(.01).simplify(.9)); m = mesh(list(q.exterior.coords)[:-1], c, puff=puff, rings=1, jit=.03)
        else:
            m = mesh(pts, c, puff=.8, rings=1, jit=0)
            if line: s.draw(mesh(list(G.Polygon(pts).buffer(0).buffer(1.5).exterior.coords)[:-1], K, puff=.6, rings=1, jit=0))
        s.draw(m)
    def eye(s, x, y, r, a=0, lid=0, skin='#888'):
        if D == 'blob': s.p(ell(x, y, r * .5, r * .62), K, 1)
        else:
            s.p(ell(x, y, r, r), '#ffffff', 1.5); s.p(ell(x + .45 * r * math.cos(a), y + .45 * r * math.sin(a), r * .36, r * .36), K, .4, False)
            if lid: s.p([(x - r * 1.1, y - r * 1.1), (x + r * 1.1, y - r * 1.1), (x + r * 1.1, y - r * .1), (x - r * 1.1, y - r * .1)], skin, 1, False)
def pigeon(F):
    g, d = '#8f9bb8', '#5d6884'; L = 2.2 if D != 'wonky' else 1.3
    for x in (-4, 9): F.p(limb([(x, -26), (x, -2), (x + 9, -1)], L), '#e8697a', 2)
    F.p([(-26, -46), (-62, -30), (-60, -20), (-22, -26)], d, 4)
    F.p(ell(0, -40, 33, 22 if D != 'wonky' else 26), g, 16)
    F.p(limb([(20, -46), (24, -72)], 11 if D != 'wonky' else 6), '#22a07f', 9); F.p(limb([(17, -47), (27, -49)], 8 if D != 'wonky' else 5), '#8a4fd0', 5)
    F.p(ell(-7, -42, 20, 11), d, 6); r = 15 if D != 'wonky' else 19
    F.p([(26 + r * .7, -90), (26 + r * 1.9, -83), (26 + r * .7, -78)], '#f0b03c', 5); F.p(ell(26, -86, r, r), g, 11)
    for a in (-8, 0, 8): F.p(limb([(24 + a, -86 - r * .8), (22 + a * 1.5, -91 - r)], 1.3), d, 1)
    F.eye(32, -89, 7 if D != 'wonky' else 11, .4, 1, d)
    if D == 'wonky': F.eye(17, -93, 8, 2.4, 0)
def dog(F):
    c, w, o = '#f4ead6', '#e2cfa8', '#d99a52'
    for x in (-26, -14, 14, 26): F.p(limb([(x, -26), (x, -5), (x + 3, -4)], 6 if D != 'wonky' else 3), w, 5)
    F.p(fluff(-46, -62, 11, 11, 7, 5), c, 7); F.p(fluff(0, -46, 44, 27 if D != 'wonky' else 31, 15, 7), c, 20)
    if D == 'wonky': F.p(fluff(40, -74, 21, 19, 9, 5), c, 13)
    else: F.p(fluff(40, -72, 25, 23, 12, 5), c, 16)
    for a in (24, 52): F.p(limb([(a, -90), (a + (-7 if a < 40 else 8), -76)], 5), o, 4)
    F.p([(38, -66), (66, -68), (64, -50), (48, -47)], '#7a1f2e', 2); F.p(limb([(56, -56), (60, -40), (57, -34)], 5), '#ff7d92', 3); F.p(ell(53, -70, 15, 8), c, 7); F.p(ell(66, -74, 4.6, 3.6), K, 3)
    F.eye(38, -82, 6 if D != 'wonky' else 10, .3); F.eye(52, -84, 6 if D != 'wonky' else 7, 2.6)
def man(F):
    sk, sh, pt = '#8a5a3e', '#ffb52e', '#3a4a86'; n = 1 if D != 'wonky' else .55
    for x in (-6, 6): F.p(limb([(x, -36), (x * 1.2, -4)], 5 * n), pt, 4); F.p(ell(x * 1.2 + 3, -3, 7.5, 3.6), '#ffffff', 3)
    F.p(limb([(-9, -60), (-17, -44), (-13, -34)], 4 * n), sh, 3); F.p(ell(-13, -32, 3.8, 3.8), sk, 3)
    F.p([(-12, -66), (12, -66), (15, -32), (-15, -32)] if D != 'wonky' else [(-9, -62), (9, -62), (17, -30), (-17, -30)], sh, 9)
    F.p(limb([(9, -60), (20, -50), (27, -58)], 4 * n), sh, 3); F.p(ell(28, -60, 3.8, 3.8), sk, 3); F.p(limb([(26, -65), (35, -64)], 3), '#d99a4a', 2)
    q = 12 if D != 'wonky' else 16; y = -78
    F.p(ell(0, y, q, q * 1.06), sk, 9)
    F.p([(-q * 1.0, y - 3), (-q * 1.08, y + q * .6), (-q * .75, y + q * 1.25), (-q * .2, y + q * 1.6), (q * .45, y + q * 1.55), (q * .95, y + q * 1.05), (q * 1.02, y + q * .55), (q * .5, y + q * .48), (0, y + q * .55), (-q * .5, y + q * .35), (-q * .66, y - 3)], '#7f828e', 4)      # full grey beard with sideburns
    F.p(limb([(q * .2, y + q * .92), (q * .75, y + q * .84)], .9), '#3a1a22', .6, False)
    for bx in (2, 10): F.p(limb([(bx - 3, y - 6.2), (bx + 3, y - 6.8)], 1), '#7f828e', 1, False)
    F.p(ell(q * .95, y + 1, 4.5 if D != 'wonky' else 7, 3.4), '#7a4c33', 4); F.p([(-q * 1.05, y - 5), (-q * .8, y - q * 1.25), (q * .7, y - q * 1.3), (q * 1.0, y - 6)], '#c8343c', 6); F.p(limb([(q * .5, y - 6), (q * 1.7, y - 5)], 1.8), '#a3262e', 2)
    F.eye(2, y - 1, 3.6 if D != 'wonky' else 6, .3); F.eye(9.5, y - 1.4, 3.6 if D != 'wonky' else 4.4, 1.2)
def draw(t):
    for f, x, y, h in ((man, .60, 4.0, 1.75), (dog, -.52, 3.3, 1.2), (pigeon, .10, 1.75, .50)): F = P(); f(F); F.build(f.__name__, (x, y, 0), h)
if __name__ == '__main__': W.run({'blob': 1, 'wonky': 2, 'kid': 3}[D], draw, lambda t: aim((0, -.5, 1.05), (.04, 3.5, .78), 52, 3.4, 6), place='roof', yaw=float(os.environ.get('YAW', 0)))
