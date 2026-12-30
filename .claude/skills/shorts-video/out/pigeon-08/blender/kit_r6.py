"""r6 helpers (37 to 43). holiday(F, ...) = God on holiday: flower shirt, straw hat, sunglasses, sunburnt; the same in 37 to 41"""
from world import *
import clay, claybody
def lerp1(a, b, u): return a + (b - a) * u
def mixd(a, b, u):
    """blend two person() pose dicts: numbers and tuples of numbers"""
    f = lambda x, y: tuple(f(p, q) for p, q in zip(x, y)) if isinstance(x, (tuple, list)) else x + (y - x) * u
    return {k: f(a[k], b[k]) if k in a else b[k] for k in b} | {k: v for k, v in a.items() if k not in b}
def sun_(burn):
    """name of God's skin, burnt 0..1 in 8 steps (0 = 'god' itself)"""
    b = round(clamp(burn) * 8)
    if not b: return 'god'
    n = f'godsun{b}'; clay.WHO.setdefault(n, dict(clay.WHO['god'], skin=mix('#a86e4c', '#bf6446', b / 8))); claybody.WEAR.setdefault(n, claybody.WEAR['god']); return n
def shades(F, H, down=0, up=0): sunglasses(F, H @ Tr(1.1 * down, 0, -2.5 * down) @ Ry(8 * down), up)                       # down 1 = slid to the tip of the nose, eyes free
def rednose(F, H, k=1.0): F.blob((11.35, 0, -2.7), (1.35 * k, 1.45 * k, 1.25 * k), '#e2503a', 3, .02, H, mat='skin')
def holiday(F, burn=1, hat=1, glasses_=1, down=0, up=0, robe=None, st=.3, **kw):
    """person() 'god' + holiday look. glasses_ 0/1, down / up of them; robe None or 0..1 = the white bathrobe slides on from behind"""
    o = person(F, sun_(burn), **(dict(hat=strawhat if hat else False, st=st) | kw)); H = o['head']; beard(F, H); godhair(F, H); T0 = o['torso']
    if robe is None or robe < .97: flowershirt(F, T0)
    if robe is not None: u = 1 - robe; bathrobe(F, T0 @ Tr(-30 * u, 0, -14 * u) @ Ry(-16 * u) @ Rz(12 * u))
    if burn > .1: rednose(F, H, min(1, .5 + burn / 2))
    if glasses_: shades(F, H, down, up)
    return o
def coconut(F, M, k=1.0):
    """coconut with a straw and a little umbrella, middle at M"""
    m = M @ Sc(k); F.blob((0, 0, 0), (8.6, 8.6, 8.2), '#6a4024', 3, .05, m, seed=3); F.tube([(0, 0, 5.6), (0, 0, 7.4)], (7.0, 6.2), '#fffaf0', 14, M=m, lump=.02, ends=False); F.blob((0, 0, 7.0), (5.8, 5.8, .8), '#e8f4f0', 2, 0, m)
    F.tube([(2, 1, 5), (3.2, 2.0, 15), (6.4, 2.6, 19)], .8, '#ff3f8e', 7, M=m, lump=0); F.tube([(-2, -2, 5), (-4.4, -4, 19)], .35, '#d9b27a', 5, M=m, lump=0); F.tube([(-4.0, -3.7, 15.5), (-4.5, -4.1, 19.5)], (7.4, .5), '#ffd24a', 9, M=m, lump=0, ends=False)
def tofig(p, pos, yaw, k):
    """world point (m) -> cm of a figure put at pos, yaw, k"""
    a = math.radians(-yaw); d = (A3(p) - A3(pos)) / k; return (d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), d[2])
def toworld(p, pos, yaw, k): a = math.radians(yaw); x, y, z = p; return A3(pos) + k * A3((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))
def sky(t, cows=1, moons=1):
    """the crazy world far behind: two moons, one cow, one flying gran"""
    if moons: put('moon1', lambda F: moon(F, (0, 0, 0), 90), -2.6, 13, 6.6, -80); put('moon2', lambda F: moon(F, (0, 0, 0), 62, col='#f4d9c0'), -.3 + .05 * t, 13, 7.6, -100)
    if cows: put('cowfar', lambda F: cow(F, np.eye(4), t, turn=-30, legs=14), 2.2 - .15 * t, 9, 3.4 + .06 * wave(t, .4), -165 + 6 * t, tilt=10 * wave(t, .2))
def handR(o, i, tg, pl, who='god'):
    """3x3 of hand i as person() turns it when it holds tg with palm pl"""
    s = 1 if i == 0 else -1; sh = ap(o['torso'], (-.5, (17.5 + claybody.WEAR[who]['fat'] * .3) * s, 41)); z = -unit(pl); fw = unit(A3(tg) - sh + [14, 0, 0]); x = unit(fw - z * (fw @ z)); return np.stack([x, np.cross(z, x), z], 1)
FY = 3.1                                                                   # side of the pointing finger
def tipto(hip, twist, lean, i, tip, pl):
    """hands[i] so that the pointing finger (finger()) ends at tip"""
    o = dict(torso=Tr(*hip) @ Rz(twist) @ Ry(lean)); s = 1 if i == 0 else -1; tg = A3(tip)
    for _ in range(6): tg = A3(tip) - handR(o, i, tg, pl) @ A3((10.8, -FY * s, 3.0))
    return tuple(tg)
def finger(F, o, i, tg, pl, skin, wet=None):
    """long pointing finger on a fist (grip .95). Returns the tip"""
    s = 1 if i == 0 else -1; R = handR(o, i, tg, pl); w = o['wrist'][i]; P = [w + R @ A3(p) for p in ((6.5, -FY * s, .4), (11, -FY * s, .9), (15, -FY * s, .6), (19, -FY * s, -.2))]; F.tube(P, (1.75, 1.7, 1.6, 1.25), skin, 9, seed=2); wet and F.tube([P[2], P[3], P[3] + R @ A3((.8, 0, 0))], (1.8, 1.6, 1.0), wet, 9, seed=3, mat='wet'); return P[3]
