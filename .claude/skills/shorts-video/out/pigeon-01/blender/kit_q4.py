"""Helpers for shots 12-15: puckered lips, a kiss solver (lips meet, feet stay planted), music notes, nest, chick, gutter."""
import world as W; from world import *; from world import FK_c
HS = 1.16
def _lip(lean, head, px, py=-4.1):
    """tip of the lips for bob = 0, in figure units from the feet: (forward, up)"""
    p = chain(T(0, -48), Rot(lean), T(.4, -34.5), Rot(head), S(HS)) @ np.array([px, py, 1.0]); return p[0], -p[1]
def pucker(F, H, px, skin, fat=1.0, col='#d8405a'):
    """fish lips reaching out to px (head units; the nose ends at 8.7)"""
    lo, up = mix(skin, col, .72), mix(skin, col, .55); x0 = 4.7; n = px - x0; f = fat
    F.draw(M('pkb%.2f' % n + skin, [(x0 - .3, -5.2), (x0 + n * .55, -5.0), (x0 + n * .8, -4.9), (x0 + n * .8, -3.3), (x0 + n * .5, -3), (x0 - .1, -2.7)], mix(skin, col, .2), puff=1.1, rings=2), H)
    F.draw(M('pkl%.2f%.1f' % (n, f) + skin, [(px - 2.9, -4), (px - .3, -4.15), (px, -3.6), (px - .3, -2.7), (px - 1.4, -2.3), (px - 2.7, -2.9)], lo, puff=1.1 * f, rings=2), H)
    F.draw(M('pku%.2f%.1f' % (n, f) + skin, [(px - 2.8, -4), (px - 2.5, -5.4), (px - 1.2, -5.9), (px - .2, -5.4), (px, -4.6), (px - .3, -4.05)], up, puff=1.2 * f, rings=2), H)
def solve(K, h, flip, lean, head, px):
    """hip x and bob that put the lip tip on K = (x, z)"""
    u, v = _lip(lean, head, px); k = h / 100; return K[0] - (-1 if flip else 1) * u * k, v - K[1] / k
def kisser(who, hx, y, h, flip, lean, head, bob, px, feet, up=0, fat=1.0, over=None, **p):
    """feet = world x of front and back foot (planted while the hip moves); up = 0..1 lifts the back foot"""
    k = h / 100; g = -1 if flip else 1; f, b = ((q - hx) * g / k for q in feet); sk = WHO[who]['skin']
    def ov(F, r):
        pucker(F, r['head'], round(px, 2), sk, fat)
        if over: over(F, r)
    return person(who, hx, y, h, flip=flip, lean=lean, head=head, bob=bob, over=ov, **foot('F', f, 0, bob), **foot('B', b - 3 * up, 15 * up, bob, 55 * up), **p)
def note(x, y, z, s, r, two, col):
    F = Fig('note%d' % two); D = lambda n, p, m=np.eye(3): F.draw(M('nt' + n + col, p, col, puff=2.4, rings=2), m)
    ov = [(5 * math.cos(a * .785), 3.6 * math.sin(a * .785)) for a in range(8)]
    D('h', ov, Rot(-18)); D('s', [(3, 0), (4.9, 0), (4.9, -24), (3, -24)])
    if two: D('h', ov, T(17, 2) @ Rot(-18)); D('t', [(20, 2), (21.9, 2), (21.9, -22), (20, -22)]); D('b', [(3, -25), (21.9, -23), (21.9, -17.5), (3, -19.5)])
    else: D('f', [(4.5, -24), (10, -18), (12, -11), (8.5, -14.5), (4.5, -17)])
    F.build('note', (x, y, z), s, 0, tilt=r)
def burst(x, y, z, k, t, n=9, col=('#ffffff', '#ffd23c', '#ff5f8a'), r=(5, 20)):
    """little rays that shoot out of a point; t = 0..1, nothing outside"""
    if not 0 < t < 1: return
    F = Fig()
    for j in range(n): a = 360 / n * j + 11; d = r[0] + (r[1] - r[0]) * ease(t) * (1 if j % 2 else .72); w = 1.5 * (1 - t) + .15; F.draw(mesh([(-2.8, 0), (0, -w), (4.2, 0), (0, w)], col[j % len(col)], puff=.8, rings=1), chain(Rot(a), T(d, 0)))
    F.build('burst', (x, y, z), k)
def short_legs():
    """the tall man's shins start inside the coat hem (full ones poke through the coat as red dots)"""
    i = 'f' + str(sorted((a, str(b)) for a, b in WHO['tall'].items())); FK_c[i + 'bl'] = mesh([(-1, 8), (1, 8), (.8, 23), (-.8, 23)], '#e8697a', puff=.8)
# ---- shot 13: the nest
def gutter(x, y, z, k=1.0):
    """half-round zinc gutter, its lip at height z, on a warm plaster wall, clay roof tiles behind"""
    B = Fig('tiles'); G = Fig('gutter')
    for r in range(3):
        for j in range(-6, 7):
            c = '#%s' % ('d98352 c96f43 e09463 b96239'.split()[(j * 3 + r * 5) % 4]); B.draw(M('tile' + c, [(-9.6, 4), (-9.6, -16), (-5, -19), (5, -19), (9.6, -16), (9.6, 4), (5, 8), (-5, 8)], lambda a, b, c=c: mix(c, '#7a3524', min(.55, max(0, (b + 6) / 26))), puff=6, rings=3, seed=2), T(j * 18 + 9 * (r % 2), 2 - 15 * (2 - r)) @ S(1, .9))
    B.build('tiles', (x, y + .16, z - .03), k)
    G.draw(M('wall', [(-120, 13), (120, 13), (120, 90), (-120, 90)], '#e3b27c', puff=1, rings=1)); [G.draw(M('gst%d' % (j % 2), [(-23.6, -1), (23.6, -1), (23.6, 6), (22, 13), (0, 17 + j % 2), (-22, 13), (-23.6, 6)], lambda a, b: mix('#a9b7b9', '#5c6f78', min(1, max(0, b / 15))), puff=6, rings=3, seed=4 + j % 2), T(47 * j, 0)) for j in range(-2, 3)]
    [G.draw(M('gbr', [(-1.8, -3), (1.8, -3), (1.8, 14), (1.2, 21), (-1.2, 21), (-1.8, 14)], '#4c5a62', puff=1.6, rings=1), T(47 * j + 23.5, 0)) for j in range(-2, 2)]
    G.draw(M('glip', [(-120, -3.4), (120, -3.4), (120, .4), (-120, .4)], '#c3cfcf', puff=2.6, rings=1)); G.build('gutter', (x, y, z), k)
def nest(x, y, z, k, front, r0=(31, 13)):
    """bowl of twigs; draw it twice: the back half behind the chick, the front half over it. k = metres per 100 units"""
    F = Fig('nest%d' % front); rr = np.random.RandomState(5 + front); C = '#8a5f38 #a87a48 #6f4a2c #c39a62 #94693f #b98b55'.split()
    P = [(-r0[0], -9), (-r0[0] * .5, -10.5), (r0[0] * .5, -10.5), (r0[0], -9), (r0[0] * .84, 6), (r0[0] * .4, 13), (-r0[0] * .4, 13), (-r0[0] * .84, 6)]
    F.draw(M('nb%d' % front, P if front else [(a, b * .5 - 6) for a, b in P], '#5b3c26' if front else '#3f2a1e', puff=7 if front else 2, rings=3))
    for n in range(74 if front else 26):
        a = rr.uniform(-1, 1); b = rr.uniform(0, 1); w = math.sqrt(1 - (b * .62) ** 2); xx = a * r0[0] * .92 * w; yy = (-9 + 21 * b) if front else rr.uniform(-15, -9); sl = xx * -.55 * (b + .1) + rr.uniform(-24, 24); L = rr.uniform(6, 13)
        F.draw(mesh([(-L, -.5), (-L * .2, -1.1), (L, -.35), (L, .35), (0, 1.0), (-L, .5)], C[n % 6], puff=1.1, rings=1, seed=n), chain(T(xx, yy), Rot(sl)))
    F.draw(mesh([(-1, 0), (3, -3), (13, -4), (20, -1), (12, 1.6), (3, 2)], '#dfe6f4', puff=.8, rings=1), T(8, -6) @ Rot(14)) if front else None      # one soft feather in the wall
    F.build('nest', (x, y, z), k)
def _ov(rx, ry, n=10, j=.0, seed=1): rr = np.random.RandomState(seed); return [(rx * math.cos(i * 2 * math.pi / n) * (1 + rr.uniform(-j, j)), ry * math.sin(i * 2 * math.pi / n) * (1 + rr.uniform(-j, j))) for i in range(n)]
def _fluff(rx, ry, n, d, seed=1): rr = np.random.RandomState(seed); return [((rx + (d * rr.uniform(.6, 1.2) if i % 2 else 0)) * math.cos(i * math.pi / n), (ry + (d * rr.uniform(.6, 1.2) if i % 2 else 0)) * math.sin(i * math.pi / n)) for i in range(2 * n)]
YL = lambda a, b: mix('#fff08a', '#e8b83a', min(1, max(0, (b + 14) / 30)))
def chick(x, y, z, k, tip, ang, gape=1.0, lid=.32, flap=0, gulp=0, puff=1.0, gaze=(.6, -.6), build=True):
    """fluffy baby, looks left; tip = world (x, z) that sits in his open beak; ang turns the head (0 = beak to the left, + = up). gulp 0..1 = lump sliding down the neck"""
    if build and 'chick' not in W.PRIMED: W.PRIMED.add('chick'); chick(x, y, z, k, tip, ang, lid=.95, build=False)      # lid depth from a shut eye, as in world.bird
    F = Fig('chick'); tx, ty = (tip[0] - x) / k * 100, -(tip[1] - z) / k * 100
    H = chain(T(tx, ty), Rot(ang), T(17, 0)); hc = (H @ [0, 0, 1])[:2]; b0 = np.array([1.0, -13]); d = hc - b0; L = math.hypot(*d); an = math.degrees(math.atan2(d[0], -d[1]))
    Wg = lambda sg: chain(T(sg * 13, -13), S(sg, 1), Rot(-flap)); F.draw(M('cwg', [(-4, -4), (4, -6), (15, -3), (21, 2), (14, 4), (17, 8), (8, 7), (-3, 5)], '#eec15a', puff=3, rings=2), Wg(-1)); F.draw(M('cwg'), Wg(1))
    F.draw(M('cneck', [(-9, 3), (-7, -50), (-4, -100), (4, -100), (7, -50), (9, 3)], '#f3cb68', puff=5, rings=2), chain(T(*b0), Rot(an), S(1, L / 100)))
    F.draw(M('cbody', _fluff(17, 15, 13, 4.4, 3), YL, puff=12, rings=3, seed=4, jit=.07), chain(T(0, -9), S(puff, puff)))
    F.draw(M('cgulp', _ov(7.4, 5.4, 8), '#ffe08a', puff=4, rings=2), chain(T(*b0), Rot(an), T(0, -L * (.86 - .7 * gulp)), S(.45 + .55 * math.sin(math.pi * min(1, max(0, gulp))))))
    F.draw(M('cbib', _ov(9, 7, 9), '#fff0b4', puff=2.4, rings=2), T(-3, -5))
    up, dn = 30 * gape, -34 * gape; J = H @ T(-7, 1)
    for n, (a, l) in enumerate(((-34, 12), (-6, 16), (24, 12))): F.draw(M('ctf%d' % n, [(-3, 4), (3, 4), (3.4, -l * .6), (1, -l), (-2.4, -l * .6)], '#ffe9a0', puff=2, rings=1), chain(H, T(1.5, -10), Rot(a)))
    F.draw(mesh([(3, -5), (-15 * math.cos(math.radians(up)), -15 * math.sin(math.radians(up)) - 1), (-7, 0), (-15 * math.cos(math.radians(dn)), -15 * math.sin(math.radians(dn)) + 1), (3, 6)], '#b3263c', puff=.8, rings=1), J)      # red throat
    F.draw(M('cbl', [(3, -1), (-9, -1.5), (-18, 1.4), (-15, 4), (-4, 6), (3, 5)], '#f08f2e', puff=3, rings=2), J @ T(1, 2) @ Rot(dn * 1.0))
    F.draw(M('chead', _fluff(12, 11, 11, 2.6, 6), YL, puff=9, rings=3, seed=5, jit=.06), H @ T(2.5, 0))
    F.draw(M('cbu', [(3, 1.5), (-8, 2), (-20, .6), (-14, -4), (-5, -6.4), (3, -5)], '#ffab42', puff=3, rings=2), J @ T(1, -2) @ Rot(up * 1.0))
    F.draw(M('cwat', [(-2, -4), (2, -3), (2.4, 3.6), (-1.6, 4)], '#ffd9a0', puff=1.6, rings=1), J @ T(2, .4))
    E = H @ T(4.4, -3); F.draw(M('cri', _ov(6.2, 6.2), '#fff6dc', puff=1.4, rings=1), E); F.draw(M('cir', _ov(5, 5), '#ff8a1f', puff=1.2, rings=1), E); F.draw(M('cpu', _ov(2.5, 2.5, 8), '#120d18', puff=.4, rings=1), E @ T(1.5 * -gaze[0], 1.5 * gaze[1])); F.draw(M('csp', _ov(.95, .95, 4), '#ffffff', puff=.2, rings=1), E @ T(-1.5 * gaze[0] - 1, 1.5 * gaze[1] - 1.2))
    h = -6.6 + 13.2 * lid; pts = [(6.6 * math.cos(math.radians(a)), 6.6 * math.sin(math.radians(a))) for a in range(0, 360, 15)]; q = [(a, min(b, h)) for a, b in pts]
    F.draw(mesh(q if lid > .05 else [(-.1, -6.5), (.1, -6.5), (0, -6.3)], '#e2b04e', puff=1.4, rings=1), E)
    if lid > .8: F.draw(M('cshut', [(-5.4, -.6), (0, 2.4), (5.4, -.6), (5.2, .8), (0, 3.9), (-5.2, .8)], '#3a2418', puff=.3, rings=1), E, decal=True)
    return F.build('chick', (x, y, z), k) if build else None
