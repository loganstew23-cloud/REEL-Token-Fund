"""Helpers for shots 24-27: a nest of real 3D curls for the macro view, one long white hair, a yellow measuring tape."""
import world as W; from world import *; from world import FK_c
def hairmat():
    m = bpy.data.materials.get('hair3')
    if m: return m
    m = bpy.data.materials.new('hair3'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; L.new(a.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .36; p.inputs['Specular IOR Level'].default_value = .6; return m
def tube(P, r, sides=5):
    """points (n, 3) -> vertices and faces of a thin tube, thinner at both ends"""
    P = np.asarray(P, float); n = len(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; u = np.cross(D, [.31, .22, .92]); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; v = np.cross(D, u)
    w = r * np.minimum(1, .25 + np.minimum(np.arange(n), np.arange(n)[::-1]) / 5.0); a = np.arange(sides) * 2 * np.pi / sides
    V = (P[:, None] + w[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None])).reshape(-1, 3)
    return V, [(j * sides + i, j * sides + (i + 1) % sides, (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i) for j in range(n - 1) for i in range(sides)]
def solid(name, parts, material):
    """parts = [(V, F, hex colour)] -> one mesh object"""
    vs, fs, cs, n = [], [], [], 0
    for V, F, c in parts: vs.append(V); fs += [tuple(i + n for i in f) for f in F]; n += len(V); l = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb(c)]; cs += [(*l, 1)] * sum(map(len, F))
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(vs).tolist(), [], fs); me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.array(cs, 'f').ravel()); me.materials.append(material); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
DARK = '#2a1d1c #1d1514 #3a2723 #150f10 #4a3029 #241a1c #33231f'.split()
def nest3d(x, y, z, rx=.21, ry=.13, r=.075, n=1100, seed=4, name='nest3d'):
    """ring of real coils (props, built once). z = height of the rim. Same place and size as hairnest(k=.75)."""
    rr = np.random.RandomState(seed); parts = []; cz = z - r
    R_ = lambda f, a, q: np.array([(rx + q * math.cos(a)) * math.cos(f), (ry + q * math.cos(a)) * math.sin(f), q * math.sin(a)])
    V = [R_(2 * math.pi * i / 40, 2 * math.pi * j / 14, r * .86) for i in range(40) for j in range(14)]; parts.append((np.array(V), [(i * 14 + j, i * 14 + (j + 1) % 14, ((i + 1) % 40) * 14 + (j + 1) % 14, ((i + 1) % 40) * 14 + j) for i in range(40) for j in range(14)], '#0c090a'))
    for q in range(n):
        f = rr.uniform(0, 2 * math.pi) if q % 4 == 0 else rr.uniform(math.pi, 2 * math.pi); a = rr.uniform(-.9, 2.6); p0 = R_(f, a, r * rr.uniform(.92, 1.10)); nn = R_(f, a, 1) - R_(f, a, 0); t1 = np.cross(nn, rr.normal(size=3)); t1 /= np.linalg.norm(t1); t2 = np.cross(nn, t1)
        kind = q % 5; R = rr.uniform(.006, .013); tr = rr.uniform(.0013, .0021); m = 46; s = np.linspace(-.5, .5, m)
        if kind < 3: L, tn = rr.uniform(.035, .075), rr.uniform(3, 5.5); th = 2 * math.pi * tn * s; P = p0 + np.outer(s * L, t1) + R * (np.outer(np.cos(th), t2) + np.outer(np.sin(th), nn)) + np.outer(-(s * L) ** 2 / (2 * r), nn)      # spring
        elif kind == 3: th = 2 * math.pi * 2.2 * (s + .5); RR = R * (1.7 - 1.3 * (s + .5)); P = p0 + np.outer(np.cos(th) * RR, t1) + np.outer(np.sin(th) * RR, t2) + np.outer(.012 * (s + .5), nn)                                   # snail
        else: L = rr.uniform(.05, .09); P = p0 + np.outer(s * L, t1) + np.outer(.009 * np.sin(2 * math.pi * 2.3 * s + q), t2) + np.outer(.004 * np.cos(9 * s) - (s * L) ** 2 / (2 * r) + .003, nn)                                   # wave
        c = '#8e4526' if q % 61 == 7 else '#c79a4b' if q % 97 == 11 else DARK[q % 7]; V, F = tube(P, tr); parts.append((V, F, c))
    o = solid(name, parts, hairmat()); o.location = (x, y, cz); return o
def whitehair(name, p0, p1, bend=.02, r=.0022, col='#f2f2f7', k=0):
    """one straight-ish white hair from p0 (root, thick) to p1"""
    a, b = np.array(p0, float), np.array(p1, float); s = np.linspace(0, 1, 16)[:, None]; P = a + (b - a) * s + np.array([[bend, 0, 0]]) * np.sin(math.pi * s) + np.array([[k, 0, 0]]) * s ** 2; V, F = tube(P, r); return solid(name, [(V, F, col)], hairmat())
def hair_in_beak(F, l=44, bend=8, an=0):
    """over= for a bird: unc's white hair held crosswise in the beak, l bird units long"""
    m = chain(F.head, T(31, -48), Rot(an)); F.draw(M('p6wh%d%d' % (l, bend), [(-1.6, 11), (-1.9, 0), (bend * .3 - 1.7, -l * .45), (bend - .5, -l), (bend + .5, -l), (bend * .3 + 1.7, -l * .45), (1.9, 0), (1.6, 11)], '#fbfbff', puff=.9, rings=1), m)
def beak_at(F, loc, s, yaw=0, p=(29, -49), d=.05):
    """world point of a spot on the head (bird built at loc, scale s, yaw degrees); use inside over= to catch F"""
    q = F.head @ np.array([*p, 1.0]); a = math.radians(yaw); x, y = q[0] * s / 100, -d; return np.array([loc[0] + x * math.cos(a) - y * math.sin(a), loc[1] + x * math.sin(a) + y * math.cos(a), loc[2] - q[1] * s / 100])
def tapecase(x, y, z, yaw=0):
    """yellow case of the measuring tape, z = its foot"""
    box('tpc', (x, y, z + .035), (.075, .034, .07), '#ffc814', (0, 0, yaw), .012, .35); a = math.radians(yaw); cyl('tpd', (x + .018 * math.sin(a), y - .018 * math.cos(a), z + .036), .022, .006, '#2a2a30', (90, 0, yaw), 20, .4)
def tape(a, b, w=.018, sag=.012, step=.02):
    """the pulled out blade from a to b, black ticks every 2 cm, no numbers"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(4, int(L / .012)); s = np.linspace(0, 1, n + 1); P = a + np.outer(s, b - a); P[:, 2] -= sag * 4 * s * (1 - s); up = np.array([0, 0, w / 2]); parts = []
    V = np.concatenate([P - up, P + up, P - up + [0, .0016, 0], P + up + [0, .0016, 0]]); m = n + 1; F = [(i, i + 1, i + 1 + m, i + m) for i in range(n)] + [(i + 2 * m, i + 3 * m, i + 1 + 3 * m, i + 1 + 2 * m) for i in range(n)]; parts.append((V, F, '#ffd21f')); d = (b - a) / (L + 1e-9); nrm = np.array([d[1], -d[0], 0]); nrm = nrm / (np.linalg.norm(nrm) + 1e-9) * .0012
    for j in range(1, int(L / step)):
        q = j * step / L; c = a + (b - a) * q - [0, 0, sag * 4 * q * (1 - q)]; h = w * (.62 if j % 5 == 0 else .36); t0 = c + nrm + [0, 0, w / 2]; e = d * .0011; parts.append((np.array([t0 - e, t0 + e, t0 + e - [0, 0, h], t0 - e - [0, 0, h]]), [(0, 1, 2, 3)], '#1b1a22'))
    return solid('tape', parts, hairmat())
