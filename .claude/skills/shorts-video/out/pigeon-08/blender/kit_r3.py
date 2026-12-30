"""kit of builder r3. SHARK: shark(F, ...). SOUP OCEAN: soupsea(t, ...), soupz(x, y, t). ROOM of the sign lady (21, 23): livingroom(t, hole). Import after world: from kit_r3 import *"""
from world import *; from clay import surf, ell, cap, sm, cut, ss, lerp
import clay as _C
f32 = np.float32
# ------------------------------------------------------------------ SHARK (cm, stands upright, faces +x; chest at z 0, crown about z 125; stand him so that the soup is at z -25 .. 10)
SKN, BEL = '#5f86b8', '#f2efe6'; _SH = {}
def _sharkf(o, frown):
    g = 11 * o
    def f(p, part=0):
        q = p.copy(); q[:, 1] = np.abs(q[:, 1]); y2 = (q[:, 1] / 22) ** 2
        d = sm(ell(q, (-4, 0, -4), (33, 39, 92)), ell(q, (2, 0, 92), (37, 37, 35)), 16); d = sm(d, cap(q, (16, 0, 104), (66, 0, 112), 26, 8.5, 1.12), 12)          # body, skull, snout
        d = sm(d, cap(q, (14, 0, 68 - g * .5), (41, 0, 66 - g), 27, 17, 1.12), 8); d = sm(d, cap(q, (40, 12, 122), (27, 30, 124), 8, 9), 7)                       # jaw, brow ridge
        d = cut(d, ell(q, (41, 24.5, 113), (10.5, 9.5, 8.5)), 3)
        w = q.copy(); w[:, 2] += frown * 7 * y2; m = ell(w, (44, 0, 80.5 - g * .55), (30, 25, 2.2 + g * .95)); d = cut(d, m, 1.6)
        return (d, m) if part else d
    return f
def shark(F, M=None, open=0, angry=1, gaze=(0, 0), lid=.25, turn=0, nod=0, fins='cross', st=3.0, t=0, col=SKN, tail=1, teeth=1):
    """angry, upright shark. open 0..1 mouth, angry -1 (happy: smile, brows up) .. 1, gaze -1..1, lid 0 awake .. 1 shut, turn / nod in deg = the WHOLE upper body turns (nod + = looks down), fins = 'cross' (over the chest, offended), 'up' (cheers) or ((elbow, tip), (elbow, tip)) points for left (+y) and right.
    st = mesh step (2.2 close, 3 normal, 4.5 far). Returns dict(head = matrix at the crown (0, 0, 0 = crown), tips = ends of the two fins, mouth = point in front of the mouth), all in the space of F"""
    M = (np.eye(4) if M is None else M) @ Rz(turn) @ Ry(nod); o = round(open * 10) / 10; fr = round(angry * 5) / 5; key = (o, fr, st, col); f = _sharkf(o, fr)
    if key not in _SH:
        len(_SH) > 30 and _SH.clear(); v, tr, _ = surf(f, (-44, -48, -100), (82, 48, 142), st); d, m = f(v.astype(f32), 1); y = np.abs(v[:, 1]); wob = 2.2 * np.sin(v[:, 2] * .19) + 1.5 * np.sin(v[:, 1] * .3)
        b = np.where(v[:, 2] < 58, ss(8, 13, v[:, 0] + wob - .012 * y * y), 1.0) * ss(97, 91, v[:, 2] + .12 * wob - .10 * np.maximum(0, v[:, 0] - 20)) * ss(-3, 3, v[:, 0] + wob * .6 - 4)                      # white belly, throat and under the snout
        c = lerp(np.tile(L(col), (len(v), 1)), L(BEL), np.clip(b, 0, 1)); c = c * (1 + .07 * _C.noise(v, .09, 3))[:, None]
        for i in range(3): c = lerp(c, L('#2c4468'), .9 * ss(1.7, .6, np.abs(v[:, 0] - (13 - 8 * i) - .10 * (v[:, 2] - 50))) * (np.abs(v[:, 2] - 48) < 13 - 1.5 * i) * (y > 25))   # gills
        c = lerp(c, L('#e58a92'), .9 * ss(2.4, .2, m) * (v[:, 0] > 14)); c = lerp(c, L('#5e121c'), ss(.6, -1.2, m) * (v[:, 0] > 5) * ss(66, 58, v[:, 0])); _SH[key] = v, tr, c
    v, tr, c = _SH[key]; F.add(v, tr, c, 'skin', M); g = 11 * o; fm = lambda p, u: F.tube([p, A3(p) + u * .5, A3(p) + u], (4.3, 2.7, .3), '#ffffff', 6, .55, M, side=(1, 0, 0), lump=.02, mat='horn')
    if teeth:
        for i in range(11):                                                 # two rows of triangles that sit on the edge of the mouth
            a = (i - 5) / 5 * 1.12; X, Y = 14 + 33 * math.cos(a), 24 * math.sin(a); z = 80.5 - g * .55 - fr * 7 * (Y / 22) ** 2; h = (2.2 + g * .95) * math.sqrt(max(.1, 1 - (Y / 27) ** 2)); fm((X + 5, Y, z + h + 1.5), A3((0, 0, -7.5 - 2 * o))); i % 2 and fm((X + 3.5, Y, z - h - 1.5), A3((0, 0, 7 + 2 * o)))
    for s in (1, -1):
        F.eyeball((38.5, 23.5 * s, 111.5), 9.2, (1, .30 * s + .5 * gaze[0], -.02 + .4 * gaze[1]), '#ffb01e', M, ir=.60, pr=.30, white='#fbf8f0'); z = 121 - 9 * lid; k = 5.5 * angry
        F.tube([(50, 12.5 * s, z + 1.0 - k), (49, 24 * s, z + 1.8), (36, 35 * s, z + .5 + k * .9)], (4.4, 5.6, 4.0), mix(col, '#1c2c48', .35), 9, M=M, seed=3, lump=.03)                      # heavy brow
        F.blob((61, 6.2 * s, 117), (2.6, 1.5, 1.8), '#2c4468', 2, .02, M)
    F.tube([(-30, 0, 30), (-52, 0, 52), (-78, 0, 62)], (26, 17, 3), col, 10, .20, M, side=(0, 1, 0), lump=.03); br = 2 * math.sin(2.6 * t); tips = []
    FN = dict(cross=(((32, 56, 4 + br), (49, -28, 36 + br)), ((36, -56, -2 + br), (56, 26, 27 + br))), up=(((14, 74, 40), (18, 92, 104)), ((14, -74, 40), (18, -92, 104))), down=(((10, 62, -12), (6, 78, -50)), ((10, -62, -12), (6, -78, -50)))); P = FN[fins] if isinstance(fins, str) else fins
    for i, s in enumerate((1, -1)):
        e, p = map(A3, P[i]); a = A3((4, 34 * s, 40)); sd = unit(np.cross(p - e, e - a)); F.tube([a, (a + e) / 2 + [3, 5 * s, 2], e, (e + p) / 2, p], (12, 14, 14.5, 12, 4.5), mix(col, '#1c2c48', .16), 12, .32, M, side=sd, seed=4 + i, lump=.03); tips.append(ap(M, p))
    if tail: F.tube([(-120, 0, -20), (-126, 0, 14), (-150, 0, 52)], (20, 15, 2), col, 9, .2, M, side=(0, 1, 0), lump=.03)
    return dict(head=M @ Tr(6, 0, 125), tips=tips, mouth=ap(M, (62, 0, 78 - g * .5)), M=M)
def noodlehat(F, HM, t=0, seed=1, n=9, k=1.0, col='#ffe08a'):
    """wet noodles that hang over a shark's head (HM = shark()['head'])"""
    q = np.random.RandomState(seed)
    for i in range(n):
        a = q.uniform(-1.0, 1.0); s = 1 if i % 2 else -1; l = q.uniform(22, 48) * k; w = 1.5 * math.sin(3 * t + i); x = q.uniform(-24, 14); z0 = q.uniform(1, 5)
        F.tube([(x - 6, -20 * s * k, -6 + z0 * .3), (x - 3, -9 * s * k, 1 + z0), (x, 4 * s * k, 3.5 + z0), (x + 4 * a, 20 * s * k, .5 + z0 * .5), (x + 5 * a, 34 * s * k, -13), (x + 6 * a + w, 41 * s * k, -20 - l * .5), (x + 6 * a + 1.8 * w, 41 * s * k, -20 - l)], 2.3, col, 8, M=HM, seed=i, lump=.03, mat='horn')
    for i in range(5): y = (-37, 36, -3, 7, 1)[i] * k; l = (26, 34, 14, 8, 19)[i]; w = 1.5 * math.sin(2.6 * t + 2 * i); F.tube([(-22, y * .4, 0), (-4, y * .8, 4), (16, y, 3), (36, y, 2), (44, y * 1.03, -4), (45, y * 1.04 + w, -11 - l * .5), (43, y * 1.04 + 2 * w, -10 - l)], 2.5, col, 8, M=HM, seed=20 + i, lump=.03, mat='horn')
# ------------------------------------------------------------------ THE SOUP OCEAN. x, y in cm in the world
def soupz(x, y, t, h=7.0):
    """height of the soup in cm over its level at (x, y)"""
    r = np.hypot(x, y); k = 1 + np.minimum(r / 900, 2.5); return h * k * (.50 * np.sin(x * .021 + 2.1 * t + .6) + .45 * np.sin(y * .024 - 1.7 * t + x * .006) + .30 * np.sin((x * .7 - y) * .043 + 2.9 * t)) 
CARR, PEA, NOOD = '#ff6a1e', '#58c03c', '#ffe08a'
def pea(F, p, r=9, seed=1): F.blob(p, (r, r, r), PEA, 4, .008, mat='horn', seed=seed); F.blob(A3(p) + [r * .1, -r * .2, r * .97], (r * .13, r * .13, r * .07), '#3c8a2c', 2, .02)
def carrot(F, M, r=16): F.tube([(0, 0, -r * .2), (0, 0, r * .2)], r, CARR, 18, M=M, side=(1, 0, 0), lump=.02, mat='horn', ends=False); F.tube([(0, 0, -r * .22), (0, 0, r * .22)], r * .55, '#ff9a3c', 12, M=M, side=(1, 0, 0), lump=.05, mat='horn', ends=False)
def noodle(F, P, r=2.6, seed=1): F.tube(P, r, NOOD, 8, seed=seed, lump=.03, mat='horn')
def soup_(F, t, seed=1, h=7.0, x=(-420, 420), y=(60, 1500), n=(26, 16, 22, 34), free=(), col='#f0720c', k=1.0):
    """the sea + everything that swims in it. n = (noodles, carrot slices, peas, fat eyes); x, y = where; free = [(x, y, r)] nothing swims there"""
    a = np.sinh(np.linspace(-6.2, 6.2, 150)); a = a / a.max() * 26000; g = np.linspace(0, 1, 170); b = -400 + 700 * g + 26000 * g ** 7; A, B = np.meshgrid(a, b, indexing='ij'); Z = soupz(A, B, t, h) * np.clip(1.5 - np.hypot(A, B) / 9000, 0, 1); V = np.stack([A, B, Z], -1).reshape(-1, 3); m = len(b); I = (np.arange(len(a) - 1)[:, None] * m + np.arange(m - 1)).ravel(); T_ = np.concatenate([np.stack([I, I + m, I + 1], 1), np.stack([I + 1, I + m, I + m + 1], 1)])
    c = lerp(np.tile(L(col), (len(V), 1)), L('#ffa030'), np.clip(.5 + V[:, 2] / (3 * h), 0, 1) * .5); F.add(V, T_, c, 'horn'); q = np.random.RandomState(seed); z = lambda x_, y_: float(soupz(np.float64(x_), np.float64(y_), t, h)); ok = lambda p, r: all(math.hypot(p[0] - f_[0], p[1] - f_[1]) > f_[2] + r for f_ in free)
    taken = []
    def spots(n_, r, solid=1):
        o = []
        for i in range(n_ * 4):
            p = (q.uniform(*x), y[0] + (y[1] - y[0]) * q.uniform() ** 1.5); p = (p[0] * (1 + p[1] / 900), p[1])
            if len(o) < n_ and ok(p, r) and not (solid and any(math.hypot(p[0] - a_[0], p[1] - a_[1]) < r + a_[2] + 8 for a_ in taken)): solid and taken.append((*p, r)); o.append((p[0] + 6 * math.sin(.8 * t + i), p[1] + 5 * math.cos(.7 * t + 2 * i), i))
        return o
    for px, py, i in spots(n[3], 14 * k, 0): r = (6 + 9 * ((i * 7) % 5) / 4) * k; F.blob((px, py, z(px, py) + .4), (r, r * .9, 1.0), '#ffc862', 3, .01, mat='horn')
    for px, py, i in spots(n[0], 30 * k):
        a0 = i * 1.7; dx, dy = math.cos(a0), math.sin(a0); P = [(px + (s_ * 34 * dx - 9 * math.sin(5 * s_ + i + 1.2 * t) * dy) * k, py + (s_ * 34 * dy + 9 * math.sin(5 * s_ + i + 1.2 * t) * dx) * k) for s_ in np.linspace(-1, 1, 13)]; noodle(F, [(u, w, z(u, w) + 1.2 + 2.0 * math.sin(3 * j + i)) for j, (u, w) in enumerate(P)], 2.7 * k, i)
    for px, py, i in spots(n[1], 20 * k): carrot(F, Tr(px, py, z(px, py) + 2.5) @ Rz(37 * i) @ Ry(9 * math.sin(2 * t + i)) @ Rx(12 * math.sin(1.7 * t + 2 * i)), (13 + 5 * (i % 3)) * k)
    for px, py, i in spots(n[2], 10 * k): pea(F, (px, py, z(px, py) + 3.0), (7 + 1.5 * (i % 3)) * k, i)
def soupsea(t, z=.25, name='soup', **k):
    """the whole ocean of soup to the horizon, level at z metres (place='cloud', no heaven()). Words of soup_()"""
    put(name, lambda F: soup_(F, t, **k), 0, 0, z)
def ripple(F, x, y, t, r=48, h=7.0, n=2, zz=0):
    """light rings on the soup round something that stands in it (F built at the soup's level, world cm)"""
    for i in range(n): u = (t * .55 + i / n) % 1; R = r * (1 + .5 * u); w = 2.2 * math.sin(math.pi * u); w > .2 and F.tube([(x + R * math.cos(a), y + R * math.sin(a), float(soupz(x + R * math.cos(a), y + R * math.sin(a), t, h)) + .4 + zz) for a in np.linspace(0, 2 * math.pi, 33)], w, '#ffc266', 6, lump=.02, mat='horn', ends=False, side=(0, 0, 1))
def splash(F, p, u, n=26, seed=1, k=1.0, col=SOUP, up=90):
    """drops thrown up at p. u = seconds since the hit (nothing before 0)"""
    if u <= 0: return
    q = np.random.RandomState(seed)
    for i in range(n):
        a = q.uniform(0, 6.283); v = q.uniform(25, 95) * k; w = q.uniform(.5, 1.0) * up * 2.6 * k; z = w * u - 330 * u * u; r = q.uniform(1.2, 4.2) * k; z > -8 and F.blob(A3(p) + [v * math.cos(a) * u * 1.6, v * math.sin(a) * u * 1.6, z], (r, r, r * 1.25), mix(col, '#ffc266', q.uniform(0, .5)), 2, .03, mat='horn')
# ------------------------------------------------------------------ LIVING ROOM of the sign lady (place='room'). 4 m wide, camera side open. She kneels at LADY; HOLE = where the sign comes through the ceiling (z CEIL)
LADY, HOLE, CEIL = (-.12, 2.55), (.78, 2.75), 2.62
def rug(F, r=105):
    for i, (k, c) in enumerate(((1, '#ff4f9a'), (.84, '#ffd24a'), (.66, '#18a08a'), (.48, '#ff7a3c'), (.30, '#fff4dc'))): F.tube([(0, 0, .6 + .5 * i), (0, 0, 1.4 + .5 * i)], r * k, c, 40, lump=0, side=(1, 0, 0), ends=False)
def ceiling_(F, hole=0, w=430, y0=-260, y1=470):
    """plates in the xy plane at z 0 with a ragged hole, radius 46 * hole, at HOLE; broken laths and crumbs of plaster hang from the edge"""
    hx, hy = HOLE[0] * 100, HOLE[1] * 100; q = np.random.RandomState(3); n = 48; A = 2 * math.pi * np.arange(n) / n; R = 46 * hole * (1 + .16 * np.sin(5 * A + 1) + q.uniform(-.13, .13, n)); I = np.stack([hx + R * np.cos(A), hy + R * np.sin(A)], 1); O = []
    for a in A:                                                             # ray from the hole to the edge of the room
        c, s = math.cos(a), math.sin(a); k = min(((w / 2 - hx) / c if c > 1e-6 else (-w / 2 - hx) / c if c < -1e-6 else 1e9), ((y1 - hy) / s if s > 1e-6 else (y0 - hy) / s if s < -1e-6 else 1e9)); O.append((hx + k * c, hy + k * s))
    O = np.array(O); V = [(*p, 0) for p in I] + [(*p, 0) for p in O] + [(*p, 9) for p in I]; T_ = []
    for i in range(n): j = (i + 1) % n; T_ += [(i, n + i, n + j), (i, n + j, j), (i, j, 2 * n + j), (i, 2 * n + j, 2 * n + i)]
    V += [(-w / 2, y1, 0), (w / 2, y1, 0), (w / 2, y0, 0), (-w / 2, y0, 0)]; F.add(V, T_, '#f6efe0', 'clay', jit=.02)
    for c in range(4): X, Y = ((-w / 2, y1), (w / 2, y1), (w / 2, y0), (-w / 2, y0))[c]; m = 4 * n + 0; k = np.argsort(np.hypot(O[:, 0] - X, O[:, 1] - Y))[:2]; F.add([(*O[k[0]], 0), (*O[k[1]], 0), (X, Y, 0)], [(0, 1, 2), (0, 2, 1)], '#f6efe0', 'clay', jit=.02)
    if hole > .05:
        for i in range(0, n, 3): a = A[i]; l = q.uniform(8, 20) * hole; p = A3((*I[i], 0)); F.tube([p + [6 * math.cos(a), 6 * math.sin(a), 1], p + [-l * .5 * math.cos(a), -l * .5 * math.sin(a), -2 - l * .25], p + [-l * math.cos(a), -l * math.sin(a), -4 - l * .8]], (2.2, 1.8, .5), ('#d9a066', '#f6efe0')[i % 2], 6, .5, seed=i)
def _beammat():
    m = bpy.data.materials.get('sunbeam')
    if not m:
        m = bpy.data.materials.new('sunbeam'); m.use_fake_user = True; m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; e, tr, x = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'); e.inputs[0].default_value = (1, .86, .5, 1); e.inputs[1].default_value = 2.2; f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .35; r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = -.16; r.inputs[2].default_value = .16
        K.new(f.outputs['Facing'], r.inputs[0]); K.new(r.outputs[0], x.inputs[0]); K.new(tr.outputs[0], x.inputs[1]); K.new(e.outputs[0], x.inputs[2]); K.new(x.outputs[0], N['Material Output'].inputs[0])
    return m
def beam(r=.44, dx=-.35, dy=-.25, name='beam'):
    """soft shaft of sunlight from HOLE down to the floor"""
    n = 40; V = []; [V.append((HOLE[0] + dx * u + r * (1 + .25 * u) * math.cos(a), HOLE[1] + dy * u + r * (1 + .25 * u) * math.sin(a), CEIL * (1 - u) + .03)) for u in (0, 1) for a in 2 * math.pi * np.arange(n) / n]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.polygons.foreach_set('use_smooth', [True] * n); me.materials.append(_beammat()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
def livingroom(t, hole=0, catlook=1):
    """whole room without the lady. hole 0 = whole ceiling, 1 = hole (r 46 cm) with laths, sky and a sunbeam. Floor z .01, back wall y 4.3, side walls x +-2.05, ceiling CEIL (it throws no shadow, so the room stays bright)"""
    floor('#b9774a'); put('bk', lambda F: wall(F, 440, 300, '#2fa8a0', '#ffd24a'), 0, 4.3, 0, -90); [put('sd%d' % s, lambda F: wall(F, 700, 300, '#38b4a8', '#ffd24a'), 2.05 * s, 1.0, 0, 180 if s > 0 else 0) for s in (1, -1)]
    put('ceil', lambda F: ceiling_(F, hole), 0, 0, CEIL); c = bpy.data.objects['ceil']; c.visible_shadow = False; c.visible_diffuse = False; hole > .05 and beam(.44 * hole)
    put('rug', rug, LADY[0], LADY[1], .012); put('couch', lambda F: couch(F, 170, '#ff7a3c'), -.25, 3.82, 0, -90); put('cush', lambda F: (cushion(F, (6, -50, 60), '#ffd24a'), cushion(F, (6, 48, 60), '#c85ae0')), -.25, 3.82, 0, -90)
    put('plant', lambda F: plant(F, 1.25, 3), -1.62, 3.75); put('pic', lambda F: bird_picture(F, np.eye(4)), -.25, 4.20, 1.75, -90)
    def lampf(F): F.tube([(0, 0, 0), (0, 0, 3)], (17, 15), '#8a4fd0', 16, lump=0, side=(1, 0, 0)); F.tube([(0, 0, 2), (0, 0, 138)], 1.8, GOLD, 8, lump=0, mat='horn'); F.tube([(0, 0, 122), (0, 0, 158)], (25, 14), '#ff9cc4', 16, lump=.01, side=(1, 0, 0), ends=False); F.blob((0, 0, 138), (6, 6, 8), '#fff0c0', 2, 0, mat='glow')
    put('lamp', lampf, 1.55, 3.85)
    for i, (x, y, h) in enumerate(((-.62, 2.20, 15), (-.52, 1.90, 9), (.18, 1.84, 11), (.38, 2.06, 17), (-.70, 2.55, 11))): put('cnd%d' % i, lambda F: (F.tube([(0, 0, 0), (0, 0, 1.6)], (6.5, 7.5), ('#8a4fd0', '#ffd24a', '#2f63e0')[i % 3], 14, lump=0, side=(1, 0, 0)), candle(F, (0, 0, 1.6), t, i, h)), x, y, .035)
KNEEL = dict(hip=(0, 0, 34), feet=((-25, 9, 1, 62), (-25, -9, 1, 62)), knees=(1, 1))
# ------------------------------------------------------------------ THE LITTLE GIRL with a child's head (bigger, rounder, big eyes). Same words as person()
def kid(F, who='girl', big=1.24, eyes=1.55, **k):
    import claybody as B
    h0, e0, y0, w0 = B.human_head, _C.ER, _C.EYE, _C.WHO[who]
    def hh(F, M, *a, **q): return h0(F, M @ Tr(-.4, 0, 1.4) @ np.diag([big, big * 1.05, big * .92, 1]), *a, **q)
    try: _C.WHO[who] = {**w0, 'fat': .4, 'jaw': .90, 'nose': .55, 'w': 1.02}; B.human_head, _C.ER, _C.EYE = hh, eyes, (6.75, 3.35, -.1); return person(F, who, **k)
    finally: B.human_head, _C.ER, _C.EYE = h0, e0, y0; _C.WHO[who] = w0
