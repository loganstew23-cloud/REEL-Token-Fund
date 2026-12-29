"""r1 kit: hero lying beside unc, soft blanket over both, loose feathers (shots 02-07)"""
from world import *
import world as W
US = .09                                                                   # from 03 on unc lies this much (m) further back, hero has the front side
UAT = (0, 2.2 + US, 0, 0)
SPOT = (13, -23, 73, 27)                                                   # hero in bed: box cm of his feet end, y, z, recline deg. Same in 04, 05, 06
def lying(F, s=.56, at=SPOT, up=0, **k):
    """hero on his back, head on the pillow, beak up. up 0 lying .. 1 sitting upright, facing +x -> turned by yaw k 'turn'"""
    x, y, z, r = at; turn = k.pop('turn', 0); spin = k.pop('spin', 0); a = 90 - r - up * (90 - r)          # a = deg he is tipped back
    M = Tr(x, y, z) @ Rz(180 + turn) @ Ry(-a) @ Rz(spin); m = F.M; F.M = m @ M; o = hero(F, s, **k); F.M = m; o['M'] = M; return o
def feather(F, p, r=(0, 0, 0), k=1.0, col='#5d6884'):
    M = Tr(*p) @ Rz(r[0]) @ Ry(r[1]) @ Rx(r[2]) @ Sc(k); F.tube([(-5, 0, 0), (-1, 0, .9), (3, 0, .9), (6, 0, 0)], (.8, 2.0, 1.7, .3), col, 6, .25, M, side=(0, 0, 1), lump=.05); F.tube([(-8, 0, -.6), (-4, 0, .3)], .3, '#efe9e2', 4, M=M, lump=0)
def feathers(F, t, c, n=8, seed=1, v=70, g=60, col=('#5d6884', '#8f9bb8', '#454e68', '#f3efe6')):
    """burst at t = 0 from c, then they sail down"""
    if t <= 0: return
    q = np.random.RandomState(seed)
    for i in range(n):
        a = q.uniform(0, 6.28); w = q.uniform(.4, 1) * v; u = q.uniform(.7, 1.3) * v; f = (1 - math.exp(-3.2 * t)) / 3.2; sw = q.uniform(0, 6.28)
        feather(F, (c[0] + w * f * math.cos(a) + 4 * t * math.sin(5 * t + sw), c[1] + .7 * w * f * math.sin(a), c[2] + 1.7 * u * f - g * .35 * t), (q.uniform(0, 360) + 160 * t, 40 * math.sin(6 * t + sw), 50 * math.cos(5 * t + sw)), q.uniform(.7, 1.1), col[i % len(col)])
def cover(xu=34, xh=34, t=0, x0=-4.0, cap=(200, 200), hold=None, col='#fbf8f2', names=('unc', 'hero')):
    """white blanket draped over what is REALLY there: call it after unc and hero are put. Edge at xu over unc, xh over hero. cap = highest z it follows (unc, hero side); hold = (x, y, z) box cm: the edge hangs from this point (his beak)"""
    H, C, hy = 2.0, 95, SPOT[1]; hi = np.full((60, 44), 80.0)                 # height map, x from -8, y from -44, cells of 2 cm
    for o in bpy.data.objects:
        if o.name.split('.')[0] not in names or o.type != 'MESH': continue
        me = o.data; co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); tr = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', tr); tr = tr.reshape(-1, 3); mi = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('material_index', mi)
        tr = tr[mi != MATS.index('hair')]; m = np.array(o.matrix_basis); p = (co @ m[:3, :3].T + m[:3, 3]) * 100; p[:, 1] -= BOX[1] * 100; a, b, c = (p[tr[:, i]] for i in range(3)); lim = cap[o.name[:4] == 'hero']
        q = np.concatenate([(a * i + b * j + c * (6 - i - j)) / 6 for i in range(7) for j in range(7 - i)]); q = q[(q[:, 2] < lim) & (q[:, 0] > -8) & (q[:, 0] < 80)]; ix = np.clip(((q[:, 0] + 8) / H).astype(int), 0, 59); iy = np.clip(((q[:, 1] + 44) / H).astype(int), 0, 43); np.maximum.at(hi, (ix, iy), q[:, 2])
    def nb(f, a, r): return f(np.stack([np.roll(np.roll(a, i, 0), j, 1) for i in range(-r, r + 1) for j in range(-r, r + 1)]), 0)
    top = nb(np.max, hi, 1); s = top
    for _ in range(5): s = np.maximum(nb(np.mean, s, 1), top - .8 * (_ > 2))     # cloth: hangs in soft tents between the high points
    s = nb(np.mean, s, 1); s = np.maximum(s, hi) + 1.3
    nx, ny = 24, 36; V = []
    for i in range(nx + 1):
        for j in range(ny + 1):
            y = -35.5 + 71 * j / ny; e = ease((y - hy - 8) / 14); x1 = xh * (1 - e) + xu * e + .9 * math.sin(y * .33); u = i / nx; x = x0 + (x1 - x0) * u; w = math.exp(-((y - hold[1]) / 9) ** 2) if hold is not None else 0
            if w: x += (hold[0] - x1) * w * u * u
            fx, fy = clamp((x + 8) / H - .5, 0, 58), clamp((y + 44) / H - .5, 0, 42); a, b = int(fx), int(fy); fx -= a; fy -= b; h = (s[a, b] * (1 - fx) + s[a + 1, b] * fx) * (1 - fy) + (s[a, b + 1] * (1 - fx) + s[a + 1, b + 1] * fx) * fy
            h += .45 * math.sin(i * 1.1 + y * .17) * math.sin(y * .5 + 1) + 1.1 * (.9 < u < .98)
            if w: h += (hold[2] - h) * w * u ** 2
            V.append((x, y, h))
    n = ny + 1; T_ = [q for i in range(nx) for j in range(ny) for a in [i * n + j] for q in ((a, a + n, a + 1), (a + 1, a + n, a + n + 1))]; put('cover', lambda F: F.add(V, T_, col, 'clay', seed=4, jit=.02), *BOX)
def wisps(name, pts, t, h=34, x=0, y=0, z=0, yaw=0, k=1.0):
    """see-through steam: thin wavy ribbons rising from pts (cm)"""
    def f(F):
        for i, p in enumerate(pts):
            for w in range(3):
                u = (t * .45 + w / 3 + .377 * i) % 1; s = math.sin(math.pi * u); q = i * 1.7 + w * 2.1; n = 7
                P = [A3(p) + [7 * math.sin(q * 3) + (1.5 + 4 * a) * math.sin(5 * a + 4 * t + q), 9 * math.cos(q * 2) + 2.5 * math.cos(4 * a + 3 * t + q), h * (u * .7 + a * .55)] for a in np.linspace(0, 1, n)]
                F.tube(P, [max(.05, k * 2.6 * s * math.sin(math.pi * (.06 + .9 * a))) for a in np.linspace(0, 1, n)], '#ffffff', 8, .6, seed=w, lump=.02, mat='skin')
    put(name, f, x, y, z, yaw); o = bpy.data.objects[name]; m = bpy.data.materials.get('steam') or bpy.data.materials.new('steam')
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; out, mx, tr, em, lw, mt = N('ShaderNodeOutputMaterial'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission'), N('ShaderNodeLayerWeight'), N('ShaderNodeMath')
    lw.inputs['Blend'].default_value = .35; mt.operation = 'MULTIPLY_ADD'; mt.inputs[1].default_value = -.30; mt.inputs[2].default_value = .30; mt.use_clamp = True; em.inputs['Strength'].default_value = 1.1
    L_ = nt.links.new; L_(lw.outputs['Facing'], mt.inputs[0]); L_(mt.outputs[0], mx.inputs[0]); L_(tr.outputs[0], mx.inputs[1]); L_(em.outputs[0], mx.inputs[2]); L_(mx.outputs[0], out.inputs['Surface'])
    for i in range(len(o.data.materials)): o.data.materials[i] = m
    o.visible_shadow = False
def stool(F, h=56, c='#b06a34'):
    F.tube([(0, 0, h - 5), (0, 0, h - 2.5)], 19, c, 14, side=(1, 0, 0), lump=0); [F.tube([(12 * a, 12 * b, h - 5), (17 * a, 17 * b, 1)], 2.2, c, 7) for a in (1, -1) for b in (1, -1)]; [F.tube([(-15 * a, 15 * b, 20), (15 * a, 15 * b, 20)], 1.4, c, 6) for a, b in ((1, 1), (1, -1))]
