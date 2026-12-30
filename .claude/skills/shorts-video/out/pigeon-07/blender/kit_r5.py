"""kit r5 (shots 26 to 31): tired Kevin close up, wing that holds things, cake, lighter, office"""
from world import *
import bpy
from props7 import _chest
def raw(F, i0):
    """parts from i0 on keep their own colour (the cast= of Kevin would make a white mug yellow)"""
    for i in range(i0, len(F.P)): v, t, c, m, r = F.P[i]; F.P[i] = (v, t, np.asarray(c) / F.cast, m, r)
def arm(F, o, q, to, el=None, grip=.5, dirn=(1, 0, .15), n=4):
    """a wing (q = 1 left, -1 right) bent forward, its feather tips at `to` (body units) pointing along dirn"""
    B = o['body']; d, d2 = '#5d6884', '#454e68'; a = A3((4, 18 * q, 10)); b = A3(to); e = A3(el if el is not None else ((a + b) / 2 + [-5, 9 * q, -9])); F.tube([a, a * .45 + e * .55 + [0, 2 * q, 2], e, e * .4 + b * .6 + [0, 1.5 * q, -1], b], (8, 8.6, 7.6, 6.2, 4.8), d, 9, .62, B, seed=4, side=(0, 1, 0)); u = unit(dirn)
    for j in range(n): w = A3((0, 0, (j - (n - 1) / 2) * 3.3)); F.tube([b + w * .7 - u * 5, b + w + u * 4, b + w * 1.15 + u * 9 - A3((0, q, 0)) * 7 * grip], (3.0, 2.7, 1.0), (d2, d)[j % 2], 7, .55, B, seed=j, side=(0, 1, 0))
def bags(F, HM, k=1.0):
    """the bags under his eyes: two soft folds each"""
    i0 = len(F.P)
    for q in (1, -1):
        c = A3((.50, .60 * q, .16)); n = unit(A3((.75, .66 * q, -.04))); u = unit(np.cross(n, (0, 0, 1))); w = np.cross(u, n)
        for th, r, col in ((68, .075, '#8a5a6a'), (88, .062, '#6b4450')): th = math.radians(th); P = [c + (.365 if th < 1.4 else .40) * (n * math.cos(th) + math.sin(th) * (u * math.cos(a) + w * math.sin(a))) for a in np.radians(np.linspace(-158, -22, 9))]; F.tube(P, [.02] + [r * k] * 7 + [.02], col, 7, .8, HM, lump=.03, mat='skin')
    raw(F, i0)
def ktie(F, o, k=1.0, flip=0):
    """Kevin's tiny red tie, knot in front of the collar, blade over the chain. flip 0..1 lifts it"""
    B = o['body']; fx = lambda z: _chest(0, z) + 5.5 + max(0, z) * .16
    F.tube([(fx(z) + 1.3, 0, z) for z in (15.2, 12.8, 10.4)], (3.5 * k, 3.1 * k, 2.2 * k), '#c9241f', 8, .6, B, side=(1, 0, 0), lump=.03, seed=3); P = [(fx(z) + 15 * flip * u, 0, z + 18 * flip * u) for u, z in ((0, 11), (.25, 7.5), (.6, 1.5), (1, -4.5), (1.1, -7.5))]; F.tube(P, (2.0 * k, 2.8 * k, 3.7 * k, 4.4 * k, .7), '#e0342e', 8, .36, B, side=(1, 0, 0), lump=.02, seed=2)
def kev(F, s=.5, tie=1, face=1, k=1.0, flip=0, **kw):
    """Kevin close up: heavy lids, bags, sleepy flat head feathers, gold chain, tiny red tie"""
    o = pigeon(F, s, **(dict(chain=True, puff=1.12, lid=.60, tuft=-1.6) | kw)); face and bags(F, o['head']); i0 = len(F.P); tie and ktie(F, o, k, flip); raw(F, i0); return o
def gtie(F, o, flip=0, wob=0):
    """the hero's gold tie with a hinge at the knot: flip 0 hangs, 1 stands up to his beak. wob = curl of the tip"""
    B = o['body']; fx = lambda z: _chest(0, z) + 5.0 + max(0, z) * .16; F.tube([(fx(z) + 1.6, 0, z) for z in (16.5, 13.4, 10.6)], (4.4, 3.8, 2.8), '#e09a10', 8, .6, B, side=(1, 0, 0), lump=.03, seed=3); a0 = A3((fx(11) + .5, 0, 11)); P = []; hang = [(0, 11), (.3, 5), (.65, -4), (1, -12.5), (1.12, -16)]
    for u, z in hang: h = A3((fx(z), 0, z)); L_ = 11 - z; an = math.radians(-90 + 152 * flip + wob * u); v = a0 + L_ * A3((math.cos(an), 0, math.sin(an))); w = min(1, 6 * flip); P.append(h * (1 - w) + v * w)
    F.tube(P, (2.6, 3.6, 4.8, 5.8, .8), GOLD, 8, .36, B, side=(1, 0, 0), lump=.02, seed=2)
def kmug(F, o, p, yaw=0, tilt=0, k=1.35, roll=0, at=None):
    """his mug, bottom at p (body units), upright in the world: tilt = tips to his beak. his own picture on the front. at = bottom in cm instead of p"""
    i0 = len(F.P); _M = F.M; F.M = _M @ Tr(*(ap(o['body'], p) if at is None else at)) @ Rz(yaw) @ Ry(-tilt) @ Rx(roll) @ Sc(k); mug(F, (0, 0, 0), 0, '#ffffff', 0); selfie(F); F.M = _M; raw(F, i0)
def selfie(F):
    """drawing of himself on the mug (+x side): brown bird, green neck, gold chain, red tie, tired eyes"""
    def d(y, z, r, col, x=4.3): F.blob((math.sqrt(max(0, x * x - y * y)), y, z), (.32, r[0], r[1]), col, 2, .02, mat='horn')
    d(0, 2.6, (1.9, 1.9), '#8a5a34'); d(0, 4.7, (1.2, 1.0), '#22a07f', 4.4); d(0, 6.5, (1.55, 1.45), '#6f452a', 4.45)
    for q in (1, -1): d(.72 * q, 6.7, (.52, .5), '#ff9a2e', 4.6); d(.72 * q, 6.62, (.2, .22), '#17110f', 4.8); d(.72 * q, 7.0, (.56, .26), '#6f452a', 4.85)
    F.tube([(4.7, 0, 6.2), (5.1, 0, 5.75), (5.0, 0, 5.4)], (.36, .28, .08), '#2a2730', 6, lump=0, mat='horn'); F.tube([(4.62, y, 4.2 - .5 * (1 - (y / 1.3) ** 2)) for y in (-1.3, -.7, 0, .7, 1.3)], .17, '#f0b428', 5, lump=0, mat='horn'); F.tube([(4.75, 0, 3.5), (4.8, 0, 2.6), (4.75, 0, 1.6)], (.3, .42, .1), '#e0342e', 5, .5, lump=0, mat='horn', side=(1, 0, 0))
# ------------------------------------------------------------------ THE CORNER OFFICE, copied from kit_r4
CARPET = '#7a5aa6'; DESK = (0, 2.2); CHAIR = (0, 3.0); CK = 1.3; TOP = .765
def seat(up=0): return (48.0 + up) * CK / 100                              # top of the red chair's seat in metres
def desklamp(F): F.tube([(0, 0, 0), (0, 0, 2.5)], (9, 8), GOLD, 14, lump=0, mat='horn'); F.tube([(0, 0, 2), (0, 0, 30)], 1.2, GOLD, 8, lump=0, mat='horn'); F.tube([(0, 0, 28), (0, 0, 41)], (13, 8), '#1f9a5a', 16, lump=0, mat='horn')
def office(t, desk=DESK, chair=CHAIR, spin=0, up=22, wy=4.0, wx=2.3, pencil=1, lamp=1, rain=1, plants=1):
    """desk / chair / pencil = None or 0: leave it out. spin = deg, up = cm the seat is raised. wy / wx = distance of the back / right window wall"""
    floor(CARPET); back('win', wy, t, n=4, rain=rain, top=300); side(1, wx, 'win', t, y=wy - 3.5, n=4, rain=rain, top=300)
    if desk: put('bd', bossdesk, *desk, 0, -90)
    if chair: put('redchair', lambda F: swivel(F, spin, '#e0342e', CK, up), *chair, 0, -90)
    if desk and pencil: put('pcl', lambda F: pencil_(F, Tr(0, 0, 77.6) @ Rz(25)), desk[0] + .45, desk[1] - .2, 0, 0)
    if desk and lamp: put('lmp', desklamp, desk[0] - 1.05, desk[1] + .15, TOP, 0)
    put('rug', lambda F: [F.blob((0, 0, h), (r, r * .62, .5), c, 3, .01) for h, r, c in ((.9, 150, GOLD), (1.3, 142, '#ff4f9a'), (1.7, 96, '#ffd9ec'))], 0, desk[1] - 1.25 if desk else 1, 0, 0)
    if plants: put('pla', lambda F: plant(F, 1.7), wx - .5, wy - .55, 0); put('plb', lambda F: plant(F, 1.5, 4), -1.9, wy - .5, 0)
def loc(x, y, yaw, p, z=0):
    """world point p (m) -> local cm of a figure put at (x, y, z) with yaw"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); a, b = p[0] - x, p[1] - y; return (100 * (a * c + b * s), 100 * (-a * s + b * c), 100 * (p[2] - z))
