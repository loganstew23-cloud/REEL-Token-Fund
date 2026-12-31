"""helpers of agent r1 (shots 02-09): bounce, sparks, flying feathers, drops, rain, flash"""
from world import *; import world as W; import numpy as np, bpy
def bounce(t, t0, a=1, f=3, d=5):
    """damped swing after a hit at t0"""
    return 0 if t < t0 else a * math.sin(2 * math.pi * f * (t - t0)) * math.exp(-d * (t - t0))
def aw(M, p): return tuple(ap(M, p))
def sparks(t, hits, p, seed=3, n=9, v=1.6, life=.34, to=(0, -.3, .5), r=.35, col=('#ffd95a', '#fff2b0', '#ff9a2e'), name='spk'):
    """loose glowing sparks (world metres) that fly off p at each time of hits and fall"""
    def g(F):
        for h, t0 in enumerate(hits):
            a = t - t0
            if a < 0 or a > life: continue
            for i in range(n):
                q = np.random.RandomState(seed + 97 * h + i); l = life * q.uniform(.45, 1)
                if a > l: continue
                d = unit(q.normal(0, 1, 3) + A3(to) * 1.6) * v * q.uniform(.4, 1.1); pos = A3(p) + d * a + [0, 0, -4.0 * a * a]; vel = d + [0, 0, -8 * a]; ln = .016 * np.linalg.norm(vel) * q.uniform(.5, 1.2); u = unit(vel); w = r * (1 - a / l) ** .5 * q.uniform(.6, 1.3)
                F.tube([(pos - u * ln) * 100, pos * 100, (pos + u * ln * .4) * 100], (w * .2, w, w * .3), col[(i + h) % 3], 5, lump=0, mat='glow')
    put(name, g, 0, 0)
def drop(F, p, r=1.0, long=1.0, col='#d4ecf7', M=None):
    """one drop of water, middle p, tail up"""
    p = A3(p); F.tube([p + [0, 0, 2.6 * r * long], p + [0, 0, .9 * r], p, p - [0, 0, .7 * r]], (.06 * r, .55 * r, .95 * r, .6 * r), col, 9, M=M, lump=0, mat='wet')
def feathers_(t, t0, p, n=9, seed=5, v=(1.2, .6, 1.2), k=.35, cols=('#8f9bb8', '#5d6884', '#c4cbe0'), fall=.5, name='fth'):
    """feathers knocked loose at t0 at p (world m): burst out, then sail down swinging"""
    a = t - t0
    if a < 0: return
    for i in range(n):
        q = np.random.RandomState(seed * 13 + i); d = q.uniform(-1, 1, 3) * v; e = (1 - math.exp(-5 * a)) / 5; s_ = .06 * min(1, a * 3)
        put(f'{name}{i}', lambda F: feather(F, (0, 0, 0), (0, 0, 0), k * q.uniform(.6, 1.15), cols[i % len(cols)]), p[0] + d[0] * e * 3 + s_ * wave(a, .9, i * .37), p[1] + d[1] * e * 3, p[2] + abs(d[2]) * e * 2.6 - fall * q.uniform(.6, 1.2) * a * a / (.35 + a), q.uniform(0, 360) + 200 * a * q.uniform(-1, 1), tilt=40 * wave(a, .9, i * .37 + .25), roll=q.uniform(-60, 60) + 160 * a * q.uniform(-1, 1))
def rain(t, seed=1, n=130, box=(-1.6, 1.6, .7, 6.0, 0, 3.4), v=6.5, slant=.10, col='#c8dcf0'):
    """loose rain in a box (world m) + little splashes on the ground"""
    x0, x1, y0, y1, z0, z1 = box; H = z1 - z0
    def g(F):
        for i in range(n):
            q = np.random.RandomState(seed * 1000 + i); vv = v * q.uniform(.85, 1.15); u = (t * vv / H + q.rand()); c = int(u); u -= c; q2 = np.random.RandomState(seed * 7000 + i * 31 + c); x, y = q2.uniform(x0, x1), y0 + (y1 - y0) * q2.rand() ** 1.3; z = z1 - H * u; l = q.uniform(.05, .13); w = .10 + .05 * y
            F.tube([((x + slant * l) * 100, y * 100, (z + l) * 100), (x * 100, y * 100, z * 100)], (w * .3, w), col, 4, lump=0, mat='horn')
            if u < .12 and c > 0:
                q3 = np.random.RandomState(seed * 7000 + i * 31 + c - 1); xx, yy = q3.uniform(x0, x1), y0 + (y1 - y0) * q3.rand() ** 1.3; a = u / .12
                for j in range(4): b = q3.uniform(0, 6.28); F.blob((xx * 100 + 4.5 * a * math.cos(b), yy * 100 + 4.5 * a * math.sin(b), 1 + 9 * a * (1 - a) * q3.uniform(.5, 1.3)), (.42 * (1 - .6 * a),) * 3, col, 1, 0, mat='horn')
    put('rain', g, 0, 0)
def tie_(F, o, out=2.5, up=0, k=1.0):
    """bow tie pushed out a little, for poses with a sunk head"""
    bowtie(F, {**o, 'body': o['body'] @ Tr(out, 0, up)}, k=k)
def poof(t, t0, p, r=7, n=7, seed=2, life=.45, spread=16, up=.4, col='#f4efe8', name='poof'):
    """dust that jumps out of a hit at p (world m), grows and is gone after life"""
    a = (t - t0) / life
    if not 0 <= a < 1: return
    def g(F):
        for i in range(n): q = np.random.RandomState(seed * 17 + i); b = q.uniform(0, 6.28); e = 1 - (1 - a) ** 3; d = spread * e * q.uniform(.6, 1.2); F.blob((d * math.cos(b), d * .5 * q.uniform(-1, 1), d * math.sin(b) * .8 + up * 14 * e), (r * q.uniform(.6, 1.2) * math.sin(math.pi * min(1, .18 + a * .82)) ** .7,) * 3, col, 3, .03, seed=i)
    put(name, g, *p)
def butterfly(F, flap, k=1.0, col='#ff86c4', col2='#ffe07a'):
    """small butterfly, flies towards +x, flap = wing angle in degrees above level"""
    m = Sc(k); F.tube([(-2.4, 0, 0), (0, 0, .2), (1.8, 0, .3)], (.25, .5, .4), '#2a1c30', 7, M=m, lump=0); [F.tube([(1.8, .2 * s, .5), (3.4, 1.0 * s, 1.8)], (.12, .16), '#2a1c30', 5, M=m, lump=0) for s in (1, -1)]
    for s in (1, -1):
        w = m @ Rx(flap * s)
        for (cx, cy, rx, ry, c) in ((1.0, 3.6, 2.9, 3.6, col), (-1.9, 2.7, 2.2, 2.5, mix(col, '#7a2fd0', .35))): F.tube([(cx, s * cy, -.06), (cx, s * cy, .06)], 1, c, 12, M=w @ Tr(cx, s * cy, 0) @ np.diag([rx, ry, 1, 1]) @ Tr(-cx, -s * cy, 0), lump=0, ends=False)
        for (cx, cy, r) in ((1.5, 4.8, 1.05), (-2.0, 3.3, .75)): F.blob((cx, s * cy, 0), (r, r, .17), col2, 2, 0, w)
def blown(F, HM, t, k, d=(-1, 0, .25), n=16, seed=4, l=1.0, cols=('#8493bd', '#5f6f9c', '#a9b6dc', '#4e5c86')):
    """long head feathers that a gust k 0..1 blows back along d (head space), they flap loosely"""
    if k < .02: return
    for i in range(n):
        q = np.random.RandomState(seed * 57 + i); a = q.uniform(-1.25, 1.25); e = q.uniform(.15, 1.2); p = A3((.10 - .35 * q.rand(), .90 * math.sin(a), .12 + .84 * math.cos(a) * q.uniform(.7, 1.0))); u = unit(A3(d) + .28 * q.normal(0, 1, 3) * [.2, 1, 1] + [0, .5 * math.sin(a), .35 * math.cos(a)]); L_ = l * k * q.uniform(.55, 1.15); w = .16 * L_ * math.sin(2 * math.pi * (t * q.uniform(6, 10) + q.rand())); s_ = unit(np.cross(u, (0, .3, 1)) + 1e-6)
        F.tube([p, p + u * L_ * .5 + s_ * w * .4, p + u * L_ + s_ * w + [0, 0, .08]], (.09, .10, .015), cols[i % 4], 5, .4, HM, lump=.02, seed=i)
KERB = 9                                                                     # cm, top of the kerb he sits on (shots 05-07)
def kerb(y=1.98, depth=46, name='kerb'):
    """row of worn granite kerb stones across the picture, top z KERB, front edge at y - .12"""
    def g(F):
        q = np.random.RandomState(8); x = -190
        while x < 190: w = q.uniform(42, 64); c = q.uniform(-.06, .06); bx(F, (x + w / 2, depth / 2 - 12 + q.uniform(-.8, .8), KERB / 2 - 1), (w - 1.2, depth, KERB + 2), mix('#8c8a92', '#ffffff' if c > 0 else '#000000', abs(c)), seed=int(x + 300)); x += w
    put(name, g, 0, y)
def case_stand(x, y, z, yaw=8, col='#c8643a', name='case'): put(name, lambda F: suitcase(F, Tr(0, 0, 14.2) @ Sc(.35), col), x, y, z, yaw)
def lamppost(x, y, h=2.5, name='lamp', on=1, yaw=0):
    """old street lamp, warm glass"""
    def g(F):
        F.tube([(0, 0, 0), (0, 0, 10), (0, 0, 24)], (11, 9, 5), '#23262e', 10, lump=0, mat='horn'); F.tube([(0, 0, 20), (0, 0, h * 100)], (3.4, 2.4), '#23262e', 9, lump=0, mat='horn'); F.tube([(0, 0, h * 100), (0, 0, h * 100 + 5)], (6, 9), '#23262e', 8, lump=0, mat='horn', ends=False)
        F.tube([(0, 0, h * 100 + 5), (0, 0, h * 100 + 30)], (8, 13), '#ffc978', 6, lump=0, mat='glow' if on else 'horn', ends=False); [F.tube([(8.4 * math.cos(a), 8.4 * math.sin(a), h * 100 + 4), (13.4 * math.cos(a), 13.4 * math.sin(a), h * 100 + 31)], .8, '#23262e', 5, lump=0) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]; F.tube([(0, 0, h * 100 + 30), (0, 0, h * 100 + 42), (0, 0, h * 100 + 47)], (16, 6, 1.5), '#23262e', 8, lump=0, mat='horn')
    put(name, g, x, y, 0, yaw)
def bigfone(F, M=None, k=3.4, on=0, badge=1, pic=None, lens=0):
    """the phone that is bigger than he is: foot at z 0, screen +x, 32 wide 64 high at k 3.4. on 0..1 = screen light pink above, orange below; badge = size of the fork-and-knife badge; pic(F, m) = what the screen shows (units before k, middle at 0); lens 0..1 = flash lamp at the top"""
    m = seg(M) @ Sc(k) @ Tr(0, 0, 9.35); bx(F, (0, 0, 0), (1.0, 9.4, 18.6), INK, m, mat='horn'); [bx(F, (0, 4.75 * s, 2 + 3 * j), (.4, .3, 1.8), '#33363f', m) for s, j in ((1, 0), (1, 1), (-1, .6))]
    n = 9; z = np.linspace(-8.4, 8.4, n + 1)
    for i in range(n):
        c = mix('#a83c12', '#8f2f5c', i / (n - 1)) if on else '#0c0e18'; c = mix('#0c0e18', c, on) if 0 < on < 1 else c; a, b = z[i], z[i + 1]; F.add([(.56, -4.2, a), (.56, 4.2, a), (.56, 4.2, b), (.56, -4.2, b)], [(0, 1, 2), (0, 2, 3)], c, 'glow' if on else 'horn', m)
    F.tube([(.5, 0, 8.72), (.62, 0, 8.72)], .28 + .25 * lens, '#ffffff' if lens else '#2a2f3c', 12, M=m, lump=0, ends=False, mat='glow' if lens else 'horn')
    if on and badge > .02: icon(F, m @ Tr(.75, 0, .4) @ Sc(1), 3.1 * badge)
    if on and badge > .02: heart(F, m @ Tr(.8, 2, -6.4), 1.25 * min(1, badge)); cross_(F, m @ Tr(.8, -2, -6.4), 1.05 * min(1, badge))
    icon(F, m @ Tr(-.8, 0, 3.0) @ Rz(180), 3.0); pic and pic(F, m @ Tr(.62, 0, 0)); return m
def flash(t, *at, base=0.0, amp=1.9, d=.13):
    """camera flash: lifts the exposure of the whole picture at the times at, then it dies away"""
    v = 0
    for a in at: v = max(v, 0 if t < a - .02 else math.exp(-((t - a) / d) * 1.4) if t > a else .6)
    bpy.context.scene.view_settings.exposure = base + amp * v; return v
def pecks(t, t0, wind=.13, hit=.06, back=.16):
    """-1..1: draw back, strike at t0, let go"""
    if t < t0 - wind - hit: return 0
    if t < t0 - hit: return -ease((t - t0 + wind + hit) / wind)
    if t < t0: return -1 + 2 * ((t - t0 + hit) / hit) ** 1.6
    return 1 - ease((t - t0 - .04) / back)
def chili(F, M=None, l=60, col='#e3172e', flame=0, t=0, seed=0):
    """fat red chili that hangs from its green stem (top middle at 0), curved, l long; flame 0..1 = it burns at the tip"""
    m = seg(M) @ Sc(l / 60); P = [(0, 0, -1), (0, .6, -6), (0, 1.6, -18), (0, 1.0, -32), (0, -3.5, -46), (0, -11, -57), (0, -15, -60)]; F.tube(P, (6.0, 10.5, 11.5, 9.6, 6.6, 3.0, .5), col, 18, .92, m, side=(1, 0, 0), lump=.012, seed=seed, mat='horn'); F.tube([(0, 0, 1.6), (0, .2, -2), (0, .4, -6.5)], (3.2, 8.6, 9.6), '#3f9a38', 12, M=m, lump=.06, seed=seed); F.tube([(0, 0, 0), (0, -.8, 7), (0, -4.5, 13)], (2.4, 1.8, 2.3), '#4fae3a', 9, M=m, lump=.03)
    F.tube([(10.2, 4, -14), (10.6, 4.2, -22), (8.8, 3.4, -31)], (.4, 1.3, .3), '#ff8f96', 7, .4, m, side=(1, 0, 0), lump=0, mat='horn')
    if flame > .02: fire(F, m @ Tr(2, -15, -62), t, 10.5 * flame, seed)
def fire(F, M, t, r=8, seed=0, n=6, up=(0, 0, 1)):
    """licking flame, root at 0, about 3 r high along up"""
    u = A3(up)
    for i in range(n):
        q = np.random.RandomState(seed * 9 + i); w = 2 * math.pi * (t * q.uniform(2.2, 3.6) + q.rand()); a = q.uniform(0, 6.28); d = r * (.45 if i else 0) * A3((math.cos(a), math.sin(a), 0)); h = r * (3.0 if i == 0 else q.uniform(1.3, 2.3)) * (1 + .22 * math.sin(w)); s_ = r * .28 * A3((0, math.sin(w * .7), 0)); F.tube([d - u * r * .3, d + u * h * .22, d + u * h * .55 + s_ * .6, d + u * h + s_ * 1.6], (r * .35, r * (.72 if i == 0 else .46), r * .40, r * .03), ('#8a2a04', '#a85008', '#8a2a04')[i % 3], 8, .8, M, lump=.03, seed=i, mat='glow')
    F.tube([-u * r * .1, u * r * .5, u * r * 1.5], (r * .3, r * .46, r * .03), '#c8a040', 8, .8, M @ Tr(r * .5, 0, 0), lump=0, mat='glow')
_LAMP = {}
def lamp_setup(name, col, size=.4):
    """soft area light that shots switch with lamp_set(); call inside props= of run"""
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = size * 1.6; ld.color = col; ld.energy = 0; o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = False; _LAMP[name] = o
def lamp_set(name, p, at, e):
    from mathutils import Vector
    o = _LAMP[name]; o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = e
PUD = '#46505f'
def puds(y, *q):
    """dark street puddles: (x, dy, rx, ry) in cm"""
    put('pud', lambda F: [F.blob((x, dy, -.05), (rx, ry, .32), PUD, 4, .05, mat='wet', seed=3 + i) for i, (x, dy, rx, ry) in enumerate(q)], 0, y)
def cutout(F, g, m, col, x=0, th=1.2, edge='#d9b27c', back='#c99a5e', grow=0):
    """thick cardboard from a shapely shape (y, z in cm), front at x, printed col on the front"""
    import shapely
    for part in getattr(g, 'geoms', [g]):
        V, T_ = [], []
        for tr in shapely.constrained_delaunay_triangles(part).geoms:
            k = list(tr.exterior.coords)[:3]; a = (k[1][0] - k[0][0]) * (k[2][1] - k[0][1]) - (k[1][1] - k[0][1]) * (k[2][0] - k[0][0]); k = k if a > 0 else k[::-1]; n = len(V); V += [(x, y, z) for y, z in k]; T_.append((n, n + 1, n + 2))
        F.add(V, T_, col, 'hair', m); F.add([(x - th, y, z) for _, y, z in V], [t[::-1] for t in T_], back, 'hair', m)
        for r_ in [part.exterior] + list(part.interiors):
            c = np.array(r_.coords)[:-1]; s_ = 1 if r_.is_ccw else -1; c = c[::s_] if r_ is part.exterior else c[::-s_]; n = len(c); V = [(x, *p) for p in c] + [(x - th, *p) for p in c]; F.add(V, [t for i in range(n) for j in [(i + 1) % n] for t in ((i, n + i, j), (j, n + i, n + j))], edge, 'hair', m)
def boardhawk(F, sag=0, look=0):
    """HIS PROFILE PICTURE, big version of flatpic(): cardboard hawk 129 high, 164 wide, faces +x, foot at z 0; hole for the face: middle (0, 0, 80), radius 13.5. Its left wing (+y) hangs on one rivet: sag = degrees it has dropped"""
    from shapely.geometry import Polygon, Point
    R_ = [(0, 0), (21, 0), (19, 9), (27, 26), (29, 48), (26, 68), (25.5, 90), (25, 101), (21, 110), (16, 113.5), (17, 120), (9.5, 116.5), (7.5, 125), (2.5, 118.5), (0, 129)]; body = Polygon(R_ + [(-y, z) for y, z in R_[::-1]]).buffer(1.2).buffer(-.4)
    W_ = [(14, 46), (14, 74), (30, 88), (48, 102), (66, 112), (84, 114), (77, 101), (86, 95), (75, 86), (81, 77), (69, 73), (73, 63), (60, 62), (61, 52), (47, 54), (44, 45), (30, 48)]
    eye = lambda p, r: Point(p).buffer(r); hole = Point(0, 80).buffer(13.5, 24); m = np.eye(4)
    for s in (1, -1):                                                         # wings: separate pieces behind the body
        w = m @ Tr(-1.6 - (.3 if s > 0 else 0), 0, 0) @ Tr(0, 22 * s, 66) @ Rx(-sag if s > 0 else 0) @ Tr(0, -22 * s, -66); g = Polygon([(y * s, z) for y, z in W_]); cutout(F, g.buffer(1.4), w, '#e2bd88'); cutout(F, g.buffer(-.8), w, '#5c3620', x=.25, th=.2)
        for j, (a, b, c_) in enumerate((((26, 78), (46, 90), '#8a5530'), ((44, 88), (76, 108), '#7a4a2a'), ((44, 80), (76, 95), '#8a5530'), ((40, 72), (71, 78), '#7a4a2a'), ((34, 64), (63, 65), '#8a5530'), ((28, 56), (50, 55), '#7a4a2a'))): F.tube([(.5, s * a[0], a[1]), (.7, s * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1), (.5, s * b[0], b[1])], (1.8, 4.0, .8), c_, 8, .14, w, side=(1, 0, 0), lump=.04, seed=j, mat='hair')
    cutout(F, body.buffer(1.4).difference(hole), m, '#e2bd88'); cutout(F, body.buffer(-.8).difference(Point(0, 80).buffer(14.6, 24)), m, '#8a5530', x=.25, th=.2)
    bl = Polygon([(18 * math.cos(a), 35 + 27 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]]).difference(Point(0, 80).buffer(17)); cutout(F, bl, m, CREAM, x=.55, th=.2); cutout(F, Point(0, 80).buffer(19.5, 24).difference(Point(0, 80).buffer(14.6, 24)), m, '#efd9ae', x=.5, th=.2)
    [F.tube([(.8, y - 2.8, z), (1.0, y, z - 4), (.8, y + 2.8, z)], .9, '#8f4a24', 5, .5, m, side=(1, 0, 0), mat='hair', lump=0) for i, z in enumerate((55, 47, 39, 31, 23, 15)) for y in (np.arange(-8 if i % 2 == 0 else -4, 9, 8)) if abs(y) < 15 * math.sqrt(max(0, 1 - ((z - 37) / 27) ** 2)) - 1]
    for s in (1, -1):                                                         # painted angry face over the hole, legs with claws
        cutout(F, eye((12.5 * s, 103.6), 5.0), m, '#ffc400', x=.6, th=.2); cutout(F, eye((11.4 * s, 103.0), 2.3), m, '#120c0a', x=.85, th=.2); cutout(F, eye((10.6 * s, 104.2), .7), m, '#ffffff', x=1.05, th=.2); cutout(F, Polygon([(4.0 * s, 104.5), (21 * s, 112.5), (20.5 * s, 106.5), (6.5 * s, 102.8)][::s]), m, '#33190c', x=1.1, th=.3)
        F.tube([(.6, 9 * s, 13), (.7, 10 * s, 3)], (3.6, 3.0), '#ffc21e', 7, .22, m, side=(1, 0, 0), lump=0, mat='hair'); [F.tube([(.8, (10 + d) * s, 3.4), (.9, (10 + 1.7 * d) * s, -.0)], (1.6, .3), '#2a1c16', 5, .4, m, side=(1, 0, 0), lump=0, mat='hair') for d in (-3.4, 0, 3.4)]
    cutout(F, Polygon([(-6, 108), (6, 108), (6.4, 101), (4.4, 96), (1.2, 92.5), (.4, 88.5), (-1.6, 93), (-4.6, 96), (-6.4, 101)]), m, '#3a3540', x=1.3, th=.6); cutout(F, Polygon([(-5.6, 110.5), (5.6, 110.5), (7.2, 104.2), (3, 102.4), (-3, 102.4), (-7.2, 104.2)]), m, '#ffc21e', x=1.6, th=.3)
    F.blob((.6, 22, 66), (.7, 1.7, 1.7), '#c9ced8', 2, 0, m, mat='horn'); F.blob((.6, -22, 66), (.7, 1.7, 1.7), '#c9ced8', 2, 0, m, mat='horn')
import clay as _C
_mat0 = _C.material
def _mat(kind):
    """mat='water' = pale clear water, for add / tube / blob"""
    if kind != 'water': return _mat0(kind)
    m = bpy.data.materials.get('clay_water')
    if m: return m
    m = bpy.data.materials.new('clay_water'); m.use_fake_user = True; m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.80, .92, 1, 1); p.inputs['Emission Color'].default_value = (.45, .70, 1, 1); p.inputs['Emission Strength'].default_value = .10; p.inputs['Roughness'].default_value = .03; p.inputs['IOR'].default_value = 1.33; p.inputs['Transmission Weight'].default_value = .92; p.inputs['Specular IOR Level'].default_value = .8; return m
if 'water' not in _C.MATS: _C.MATS.append('water'); _C.material = _mat
def remat(F, i0, mat='water'):
    for j in range(i0, len(F.P)): v, tt, c, m, rest = F.P[j]; F.P[j] = (v, tt, c, _C.MATS.index(mat), rest)
