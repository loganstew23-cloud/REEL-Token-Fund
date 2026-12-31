"""r3 helpers (18 to 25): sparkles, ribbons, sheets of stills"""
from world import *
def sparkle(F, p, r=4, col='#fff6c8', turn=0, mat='glow'):
    """four-point star, flat, faces +x"""
    if r < .15: return
    P = [(r if i % 2 == 0 else r * .20) * A3((0, math.sin(a), math.cos(a))) for i, a in enumerate(np.arange(8) * math.pi / 4 + math.radians(turn))]; V = [A3(p) + (r * .14, 0, 0), A3(p) - (r * .14, 0, 0)] + [A3(p) + q for q in P]
    F.add(V, [t for i in range(8) for j in [(i + 1) % 8] for t in ((0, 2 + j, 2 + i), (1, 2 + i, 2 + j))], col, mat)
def ribbon(F, pts, w, col, up=(0, 0, 1), M=None, seed=2, cup=.12):
    """thin cloth strip along pts, w wide (number or list) along `up`, both sides, slightly cupped"""
    P = A3(pts); n = len(P); W = np.broadcast_to(np.array(w, float), (n,)); V = []; T_ = []; m = 5
    for i in range(n):
        d = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); u = unit(A3(up) - d * (A3(up) @ d)); s = np.cross(d, u)
        for j in range(m): a = 2 * j / (m - 1) - 1; V.append(P[i] + u * W[i] * a * .5 + s * W[i] * cup * (1 - a * a))
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; T_ += [(a, a + m, a + 1), (a + 1, a + m, a + m + 1)]
    F.add(V, T_ + [t[::-1] for t in T_], col, 'clay', M, seed=seed)
def puffs(F, p, t, seed=0, k=1.0, n=7, h=34, col='#ffffff'):
    """steam: loose soft puffs, each its own size, speed and way"""
    for i in range(n):
        r = np.random.RandomState(seed * 57 + i); u = (t * r.uniform(.35, .8) + r.rand()) % 1; s = k * r.uniform(1.6, 4.6) * math.sin(math.pi * u ** .7) ** .8; a = r.uniform(0, 6.28)
        s > .25 and F.blob(A3(p) + k * A3((3.5 * math.cos(a) + 3 * math.sin(4 * u + a), 7 * math.sin(a) + 4 * u * math.sin(5 * u + 2 * a), h * u * r.uniform(.7, 1.2))), (s, s * r.uniform(.9, 1.3), s * r.uniform(.8, 1.2)), col, 3, .035, seed=i, mat='hair')
def kitchen(t, y=3.75, wall='#d9a24a', stripe='#c98c36', sx=-.62, sz=0):
    """her flat: striped wallpaper, wooden floor, stove with two pots that cook over (middle x = sx), a framed roast chicken. Closed box, so nothing of the photo shows"""
    def w(F):
        bx(F, (-6, 0, 150), (10, 640, 330), wall); [bx(F, (-.8, -300 + 30 * i, 165), (1, 13, 300), stripe, seed=i) for i in range(21)]; bx(F, (.6, 0, 9), (3, 640, 16), '#fbf1dd'); bx(F, (120, 0, -3), (260, 640, 6), '#8a5a34'); [bx(F, (120, -300 + 22 * i, .2), (258, .8, .8), '#6b4226', seed=i) for i in range(28)]
    put('kwall', w, 0, y, 0, -90)
    def st(F):
        bx(F, (28, 0, 42), (56, 76, 82), '#f6f1e6', seed=1); bx(F, (57, 0, 34), (3, 60, 42), '#e8dfcd', seed=2); bx(F, (58.8, 0, 32), (1.4, 46, 26), '#23242e', mat='horn'); F.tube([(61, -24, 60), (61, 24, 60)], 1.5, '#c9ced8', 8, lump=0, mat='horn'); [F.tube([(56, y_, 72), (60, y_, 72)], 3.2, RED, 12, lump=0, ends=False) for y_ in (-26, -13, 0, 13, 26)]; bx(F, (28, 0, 84), (58, 79, 3), '#3a3c46', mat='horn'); bx(F, (3, 0, 100), (5, 76, 32), '#f6f1e6', seed=3)
        for i, (y_, r, h, c) in enumerate(((-17, 16, 25, '#2f8f86'), (20, 14, 17, RED))):
            F.tube([(30, y_, 85.6), (30, y_, 87)], r * .8, '#ff6a1e', 18, lump=0, ends=False, mat='glow'); F.tube([(30, y_, 87.4), (30, y_, 87.4 + h)], (r * .97, r), c, 20, lump=.004, ends=False, mat='horn'); [F.tube([(30, y_ + (r + 1) * s, 87 + h * .75), (30, y_ + (r + 5) * s, 87 + h * .8)], 1.8, INK, 7, lump=0) for s in (1, -1)]
            u = (t * 2.3 + .4 * i) % 1; j = 4.5 * abs(math.sin(math.pi * u)); m = Tr(30, y_, 88 + h + j) @ Rx((9 if i else -9) * math.sin(2 * math.pi * u)); F.tube([(0, 0, 0), (0, 0, 1.4), (0, 0, 4)], (r + .8, r + .8, r * .4), mix(c, '#ffffff', .18), 20, M=m, lump=0, ends=False, mat='horn'); F.blob((0, 0, 6), (2.2, 2.2, 2.0), INK, 2, 0, m)
            [F.blob((30 + r * math.cos(a), y_ + r * math.sin(a), 87.5 + h + .5 * math.sin(7 * t + a)), (2.6, 2.6, 2.0), '#fff6e6', 2, .08, seed=k) for k, a in enumerate(np.linspace(-1.3, 1.3, 5) + i)]; puffs(F, (30, y_, 92 + h), t * 1.3, i + 3, 1.7, 8)
    put('stove', st, sx, y, sz, -90)
    def pic(F):
        bx(F, (1, 0, 0), (3, 44, 36), GOLD, seed=1, mat='horn'); bx(F, (2.2, 0, 0), (2, 37, 29), '#bfe3ea', seed=2); F.blob((3.6, 0, -4), (1.2, 15, 3.5), '#ffffff', 3, 0); F.blob((4, 0, 0), (1.6, 10, 6.5), '#c8742c', 3, .03); [F.tube([(4.6, 7 * s, 1), (4.8, 11 * s, 6)], (3.2, 1.6), '#b86424', 8, .5, seed=3, side=(1, 0, 0)) for s in (1, -1)]; [F.blob((5, 12.5 * s, 8), (1.4, 1.8, 1.8), '#ffffff', 2, 0) for s in (1, -1)]
    put('kpic', pic, .66, y, 1.92, -90)
def aimhead(f, up):
    """(yaw, pitch, roll) for head= so the face looks along f with the crown towards up (body space)"""
    f = unit(f); l = unit(np.cross(up, f)); u = np.cross(f, l); return tuple(math.degrees(v) for v in (math.atan2(f[1], f[0]), math.asin(-max(-1, min(1, f[2]))), math.atan2(l[2], u[2])))
def wing_to(F, B, q, tip, pole=(-.3, 0, -1), back=(-1, 0, -.1), seed=4, k=1.0, spread=1.0):
    """one open wing of the pigeon whose tip reaches `tip` (body units, B = o['body']). q = 1 left, -1 right, pole = where the elbow goes, back = where the long feathers hang"""
    d, d2 = '#5d6884', '#454e68'; r0 = A3((9, 14 * q, 8)); r1, r2 = ik(r0, tip, 30, 34, (pole[0], pole[1] * q, pole[2])); F.tube([r0, r1, r2], (6.5, 5.5, 3), d, 8, .8, B, seed=seed); bk = A3((back[0], back[1] * q, back[2]))
    for j in range(11):
        u = j / 10; b_ = r0 + (r1 - r0) * min(1, u * 2) if u < .5 else r1 + (r2 - r1) * (u * 2 - 1); an = math.radians(178 - 66 * spread * u ** 1.6); l = (25 + 6 * u) * k; out = unit(r2 - r1 if u > .5 else r1 - r0); b2 = unit(bk - out * (bk @ out)); e = b_ + l * (b2 * abs(math.cos(an)) + out * abs(math.sin(an)))
        F.tube([b_, (b_ + e) / 2 + [0, 0, .8], e], (4.4, 5.2, 2.2), (d2, d, mix(d, '#ffffff', .15))[j % 3], 7, .34, B, seed=j, side=np.cross(out, b2))
    return r2
def armhero(F, tips=(None, None), poles=((-.3, 0, -1),) * 2, backs=((-1, 0, -.1),) * 2, tie=1, folded=(0, 0), spread=1.0, **k):
    """hero whose open wings reach for points (body units). folded[i] = 1: that wing stays folded. Returns o with o['tips'] (body units)"""
    i0 = len(F.P); L_ = k.get('legs', True); o = hero(F, .5, **(k | dict(wings=None))); a = i0 + (10 if L_ else 0) + 7; keep = []
    for i in range(2):
        if folded[i]: keep += F.P[a + 4 * i:a + 4 * i + 4]
    F.P[a:a + 8] = keep; o['tips'] = [None if folded[i] else wing_to(F, o['body'], 1 - 2 * i, tips[i], poles[i], backs[i], spread=np.broadcast_to(spread, (2,))[i]) for i in range(2)]; tie and bowtie(F, o); return o
def lights(F, a, b, sag, t, n=9, cols=('#ffd27a', '#ff8fc0', '#9fe0ff'), r=1.5):
    """string of little bulbs from a to b that breathe one after the other"""
    a, b = A3(a), A3(b); P = [a + (b - a) * u - [0, 0, sag * 4 * u * (1 - u)] for u in np.linspace(0, 1, 2 * n + 1)]; F.tube(P, .3, '#23242e', 5, lump=0); [F.blob(P[2 * i + 1] - [0, 0, 1.8], (r, r, r * 1.3), mix(cols[i % len(cols)], '#5a3a20', .35 + .3 * math.sin(3 * t + 2.3 * i)), 2, 0, mat='glow') for i in range(n)]
def burst(F, p, t, n=9, seed=1, v=60, g=-40, r=(2, 4.5), col=('#ff3f6e', '#ff9cc0'), life=1.0, shape=heart, dirz=.6, diry=0):
    """little hearts (or other shapes) that shoot out of p at t = 0, slow down and shrink. F faces the camera with +x"""
    if not 0 < t < life: return
    for i in range(n): q = np.random.RandomState(seed * 41 + i); d = unit((q.uniform(-.1, .7), diry + q.uniform(-1.1, 1.1), dirz + q.uniform(-1, 1))); s = v * q.uniform(.5, 1.1) * (1 - math.exp(-3 * t)) / 3; shape(F, Tr(*(A3(p) + d * s - [0, 0, .5 * g * t * t])) @ Rx(q.uniform(-35, 35)), q.uniform(*r) * min(1, t * 9) * (1 - (t / life) ** 3), col[i % len(col)])
def face_m(p, x, z=(0, 0, 1)):
    """matrix at p: x axis (screen side) along x, z near z"""
    x = unit(x); z = unit(A3(z) - x * (A3(z) @ x)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, p; return m
def tie_at(F, M, col=RED, spin=0):
    """his bow tie anywhere: M = middle, x = to the front (units of M)"""
    m = M @ Rx(spin); [F.tube([(0, 1.0 * s, 0), (.6, 6.0 * s, .3), (.4, 10.4 * s, .3)], (2.2, 4.6, 5.6), col, 8, .42, m, seed=3, lump=.04, side=(1, 0, 0)) for s in (1, -1)]; F.blob((1.0, 0, 0), (2.4, 2.5, 3.0), mix(col, '#000000', .22), 2, .03, m)
def armkev(F, tips=(None, None), poles=((-.3, 0, -1),) * 2, backs=((-1, 0, -.1),) * 2, helm=1, folded=(0, 0), spread=1.0, **k):
    """Kevin (closed helmet) whose wings reach for points (body units), like armhero"""
    i0 = len(F.P); o = pigeon(F, .5, **(dict(chain=True, puff=1.12, lid=.5) | k | dict(wings=None))); a = i0 + (10 if k.get('legs', True) else 0) + 7; keep = []
    for i in range(2):
        if folded[i]: keep += F.P[a + 4 * i:a + 4 * i + 4]
    F.P[a:a + 8] = keep; o['tips'] = [None if folded[i] else wing_to(F, o['body'], 1 - 2 * i, tips[i], poles[i], backs[i], spread=spread) for i in range(2)]; dye(F, i0, KEVIN); helm and helmet(F, o['head']); return o
def rosebeak(F, HM, k=1.0):
    """a red rose across his beak (HM = o['head'])"""
    F.tube([(1.42, -.95, -.22), (1.46, -.3, -.12), (1.46, .4, -.13), (1.42, .95, -.02)], (.05, .06, .06, .06), '#2f8a3a', 7, M=HM, lump=.04); c = A3((1.42, 1.16, .02)); [F.blob(c + k * A3((.12 * math.cos(a), .12 * math.sin(a), .16 * math.sin(a))), (.24 * k, .24 * k, .22 * k), RED if j % 2 else '#ff4f63', 2, .07, HM, seed=j) for j, a in enumerate(np.linspace(0, 2 * math.pi, 7)[:-1])]; F.blob(c + (.08 * k, .06 * k, .10 * k), (.17 * k,) * 3, '#a80f22', 2, .06, HM)
    [F.tube([(1.44, y, -.13), (1.48, y - .16, .10 * s - .12), (1.46, y - .36, .16 * s - .10)], (.03, .12, .01), '#3fae4a', 6, .3, HM, side=(1, 0, 0), lump=.03) for y, s in ((-.55, 1), (-.7, -1))]
def leg_to(F, h, f, l=15, M=None, pole=(-1, 0, 0), toes=0, seed=0):
    """one pigeon leg (units of s=.5) from hip h to sole f; l = length of each half, toes = deg the foot points up"""
    K = Sc(.5) if M is None else M @ Sc(.5); h, f = A3(h), A3(f); k, f2 = ik(h, f + [0, 0, 2.0], l, l, pole); F.tube([h, k, f2], (4.0, 2.6, 2.3), '#e8697a', 7, M=K, seed=seed); m = K @ Tr(*f2) @ Ry(-toes)
    for a, L_ in ((-32, 12), (0, 14), (32, 12), (180, 7)): a = math.radians(a); F.tube([(0, 0, 0), (math.cos(a) * L_ * .6, math.sin(a) * L_ * .6, -.1), (math.cos(a) * L_, math.sin(a) * L_, -.8)], (2.0, 1.7, 1.0), '#e8697a', 6, M=m, seed=seed, lump=.08)
def quilt(F, M, w, h, s=13, b=2.2, col='#e6e2dc', st=1.0):
    """silver padded wall of the delivery bag, w along y, h along z, middle at the origin of M, faces +x"""
    ny, nz = int(w / st), int(h / st); y, z = np.meshgrid(np.linspace(-w / 2, w / 2, ny + 1), np.linspace(-h / 2, h / 2, nz + 1)); x = b * np.sqrt(np.abs(np.sin(math.pi * (y + z) / s) * np.sin(math.pi * (y - z) / s))); V = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(ny * (nz + 1)).reshape(nz + 1, ny)[:-1] ; i = (np.arange(nz)[:, None] * (ny + 1) + np.arange(ny)).ravel(); n = ny + 1
    F.add(V, np.concatenate([np.stack([i, i + 1, i + n], 1), np.stack([i + 1, i + n + 1, i + n], 1)]), tone(mix(col, '#7a5a3a', .45), col, np.clip(x.ravel() / b * 1.25, 0, 1)), 'horn', M)
def fry(F, p, d, l=9, w=1.15, seed=1):
    m = basis(A3(p), d); bx(F, (0, 0, l / 2), (w, w, l), ('#ffcf4a', '#ffc02e', '#ffda6e')[seed % 3], m, seed=seed); bx(F, (0, 0, l), (w * .9, w * .9, .5), '#e89a2a', m, seed=seed)
def friesbox(F, M=None, k=1.0, n=17, skip=()):
    """red box of fries, striped, front +x, foot z 0, fries stick out to z 24"""
    m = seg(M) @ Sc(k); P = lambda t_, s: [(4.2 * s, y * (1 + .22 * t_), 15 * t_ + (0 if t_ < 1 else (2.2 * (abs(y) / 6.5) ** 2 + (0 if s > 0 else 4)))) for y in np.linspace(-6.5, 6.5, 14)]
    for s in (1, -1):
        V = P(0, s) + P(1, s); T_ = [t for i in range(13) for t in ((i, i + 1, 14 + i), (i + 1, 15 + i, 14 + i))]
        for i in range(13): a = [2 * i, 2 * i + 1]; F.add([V[i], V[i + 1], V[14 + i], V[15 + i]], [(0, 1, 2), (1, 3, 2), (0, 2, 1), (1, 2, 3)], RED if i % 2 == 0 else '#fff6ea', 'clay', m, seed=i, jit=.01)
    [F.add([(-4.2, -6.5 * q, 0), (4.2, -6.5 * q, 0), (-4.2, -7.93 * q, 17), (4.2, -7.93 * q, 17)], [(0, 1, 2), (1, 3, 2), (0, 2, 1), (1, 2, 3)], RED, 'clay', m) for q in (1, -1)]
    for i in range(n):
        r = np.random.RandomState(300 + i); i in skip or fry(F, ap(m, (r.uniform(-2.8, 2.8), -5.6 + 11.2 * i / (n - 1), 5)), (r.uniform(-.12, .12), .028 * (i - n / 2) + r.uniform(-.1, .1), 1), k * r.uniform(12, 19), 1.25 * k, i)
def soupcup(F, t, M=None, k=1.0):
    """paper soup cup, lid pushed aside, orange soup with a noodle; steam"""
    m = seg(M) @ Sc(k); F.tube([(0, 0, 0), (0, 0, 19)], (7.4, 9.2), '#fff3e0', 26, M=m, lump=0, ends=False); F.tube([(0, 0, 5), (0, 0, 13)], (8.05, 8.8), '#2f8f86', 26, M=m, lump=0, ends=False); ring(F, (0, 0, 19), 9.3, .8, '#ffffff', 'z', m, n=30); F.blob((0, 0, 18.6), (8.8, 8.8, .7), '#ff9a2e', 3, .02, m, mat='wet'); icon(F, m @ Tr(8.6, 0, 9), 3.4)
    for i in range(4): r = np.random.RandomState(i); a = r.uniform(0, 6); F.tube([(5 * math.cos(a + q * .5), 5 * math.sin(a + q * .5), 19.2 + .5 * math.sin(q + 3 * t)) for q in range(4)], .7, '#ffe08a', 6, M=m, lump=.05)
    [F.blob((4.5 * math.cos(a), 4.5 * math.sin(a), 19.2), (1.5, 1.5, .8), c, 2, .03, m) for a, c in ((1, '#ff6a1e'), (3.1, '#6cc448'), (5.2, '#ff6a1e'))]
def pizzabox(F, M=None, k=1.0):
    """closed pizza box standing on its edge: 34 wide (y) and high (z), 5 thick, front +x, foot at z 0; cheese runs out of the slit"""
    m = seg(M) @ Sc(k); bx(F, (-1.4, 0, 17), (2.4, 34, 34), '#f3e6cf', m, seed=1); bx(F, (1.4, 0, 17), (2.6, 34.6, 34.6), '#fff6e6', m, seed=2); icon(F, m @ Tr(3.0, 0, 17), 9); [F.tube([(2.9, 14 * q, 3), (2.9, 14 * q, 31)], .7, RED, 5, .4, m, side=(1, 0, 0), lump=0) for q in (1, -1)]
def tablelight(e=55, at=(0, 2.2, .8), frm=(.35, 1.5, 3.0), size=22, col=(1, .84, .60)):
    """one warm lamp over the table (call it through props= of run, it stays for the whole shot)"""
    from mathutils import Vector
    l = bpy.data.lights.new('lamp', 'SPOT'); l.energy = e; l.spot_size = math.radians(size); l.spot_blend = .7; l.shadow_soft_size = .10; l.color = col; o = bpy.data.objects.new('lamp', l); bpy.context.scene.collection.objects.link(o); o.location = frm; o.rotation_euler = (Vector(at) - Vector(frm)).to_track_quat('-Z', 'Y').to_euler()
def cloche9(F, k=1.0, M=None):
    """polished silver cloche: mirrors the room, dark inside"""
    m = seg(M) @ Sc(k); a = np.linspace(0, math.pi / 2, 15); n = 48
    for r_, c, flip in ((17, '#aab2be', 0), (16.6, '#6a6f7a', 1)):
        V = [(r_ * math.cos(b) ** .8 * math.cos(q), r_ * math.cos(b) ** .8 * math.sin(q), 16 * r_ / 17 * math.sin(b)) for b in a[:-1] for q in np.linspace(0, 2 * math.pi, n + 1)[:-1]] + [(0, 0, 16 * r_ / 17)]; T_ = []
        for g in range(len(a) - 2):
            for i in range(n): j = (i + 1) % n; T_ += [(g * n + i, g * n + j, (g + 1) * n + i), (g * n + j, (g + 1) * n + j, (g + 1) * n + i)]
        g = (len(a) - 2) * n; T_ += [(g + i, g + (i + 1) % n, len(V) - 1) for i in range(n)]; F.add(V, T_ if not flip else [t[::-1] for t in T_], c, 'wet', m)
    F.tube([(17 * math.cos(q), 17 * math.sin(q), .3) for q in np.linspace(0, 2 * math.pi, 49)], .8, GOLD, 8, M=m, lump=0, ends=False, side=(0, 0, 1), mat='horn'); F.tube([(0, 0, 15.6), (0, 0, 17)], 1.0, GOLD, 10, M=m, lump=0, mat='horn'); F.blob((0, 0, 18), (2.2, 2.2, 2.0), GOLD, 3, 0, m, mat='horn')
def special(kind):
    """'mist' = soft see-through steam (thin at the edge), 'metal' = polished silver; both keep the vertex colour"""
    m = bpy.data.materials.get('r3_' + kind)
    if m: return m
    m = bpy.data.materials.new('r3_' + kind); m.use_fake_user = True; m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; K.new(a.outputs[0], p.inputs['Base Color'])
    if kind == 'metal': p.inputs['Metallic'].default_value = 1; p.inputs['Roughness'].default_value = .16
    else:
        p.inputs['Roughness'].default_value = 1; p.inputs['Specular IOR Level'].default_value = 0; w = N.new('ShaderNodeLayerWeight'); w.inputs['Blend'].default_value = .5; q = N.new('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; K.new(w.outputs['Facing'], q.inputs[1]); r = N.new('ShaderNodeMath'); r.operation = 'POWER'; r.inputs[1].default_value = 2.2; K.new(q.outputs[0], r.inputs[0]); u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = .42; K.new(r.outputs[0], u.inputs[0]); K.new(u.outputs[0], p.inputs['Alpha'])
    return m
def putas(kind, src, name, f, *a, **k):
    """put(), but every part made with material src ('hair', 'wet', ...) gets special(kind)"""
    F = Fig(); f(F)
    if not F.P: return
    x, y, z, yaw = (list(a) + [0] * 4)[:4]; o = F.build(name, (x, y, z), .01, yaw); o.data.materials[[m.name for m in o.data.materials].index('clay_' + src)] = special(kind); return o
