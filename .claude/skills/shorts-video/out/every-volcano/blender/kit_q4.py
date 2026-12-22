"""q4 helpers (shots 12-15): hero engine volcanoes on the globe, two-stage jets, fire tail, speed dust, dying star field, black hole in the sky, lights that go out."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
import world as W, space as S
T, B, A, M = W.T, W.B, W.A, W.M; rad = math.radians
ease = lambda t: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, t)))
def lerp(a, b, t): return a + (b - a) * t
def track(rows, f):
    """Piecewise smooth value: rows [(f, v)], monotone cubic (no stops at the keys)."""
    n = len(rows); 
    if f <= rows[0][0]: return rows[0][1]
    if f >= rows[-1][0]: return rows[-1][1]
    d = [(rows[i + 1][1] - rows[i][1]) / (rows[i + 1][0] - rows[i][0]) for i in range(n - 1)]; m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if f <= rows[i + 1][0]: h = rows[i + 1][0] - rows[i][0]; t = (f - rows[i][0]) / h; return (2 * t ** 3 - 3 * t * t + 1) * rows[i][1] + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * rows[i + 1][1] + (t ** 3 - t * t) * h * m[i + 1]

# ==================================================================================== ENGINE PLANET
def ray_dir(loc, tgt, lens, sx, sy):
    """World direction through screen point (sx, sy in -1..1, 9:16 frame)."""
    q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); return (q @ Vector((sx * 18 * 9 / 16 / lens, sy * 18 / lens, -1))).normalized()
def on_globe(loc, d, R):
    b = loc.dot(d); q = b * b - loc.dot(loc) + R * R; return None if q < 0 else (loc + d * (-b - math.sqrt(q)))

def clear_globe(e, c, ang, cones=True, puffs=True):
    """Drop the stock cones / jets / ash puffs of S.earth within `ang` rad of direction c (hero cones go there)."""
    c = Vector(c).normalized(); keep = []
    for j in e['jets']:
        if cones and j[3].angle(c) < ang: bpy.data.objects.remove(j[0])
        else: keep.append(j)
    e['jets'] = keep
    for o in list(e['spin'].children):
        n = o.data.name if o.data else ''
        if ((cones and n.startswith('P_cone')) or (puffs and n.startswith('P_puff'))) and Vector(o.location).length > 1 and Vector(o.location).angle(c) < ang: bpy.data.objects.remove(o)

def _nt(nt):
    g = W.NT.__new__(W.NT); g.N, g.L = nt.nodes, nt.links; return g
def earth_detail():
    """Sharper ground for close views: ragged crust plates, small side cracks, fine stains (stock EarthM is soft up close)."""
    nt = bpy.data.materials['EarthM'].node_tree; g = _nt(nt); N, L = g.N, g.L; p = N['Principled BSDF']; vo = next(n for n in N if n.type == 'TEX_VORONOI'); D = next(n for n in N if n.type == 'VECT_MATH' and n.operation == 'NORMALIZE').outputs[0]; dist = vo.outputs['Distance']; to = [l.to_socket for l in dist.links]
    fine = g.math('SUBTRACT', g.noise(D, 46, 6, .3), .5); d2 = g.math('ADD', dist, g.math('MULTIPLY', fine, .050)); [L.new(d2, s_) for s_ in to]
    for s_ in to:
        if s_.node.type == 'MAP_RANGE': s_.node.inputs['From Min'].default_value = .034; s_.node.inputs['From Max'].default_value = .022
    ms = next(n for n in N if n.type == 'MIX_SHADER'); cr = ms.inputs[0].links[0].from_socket; L.new(g.rng(cr, .10, .26), ms.inputs[0]); bs = g.rng(g.xyz(D)['X'], -.02, .28)
    src = p.inputs['Base Color'].links[0].from_socket; c = g.mix(g.math('MULTIPLY', bs, g.rng(g.noise(D, 30, 7, .4), .42, .62, 0, .55)), src, '#1c1030'); c = g.mix(g.math('MULTIPLY', bs, g.rng(g.noise(D, 75, 5, .2), .55, .68, 0, .50)), c, '#d98a7a'); c = g.mix(g.math('MULTIPLY', bs, g.rng(d2, .13, .05, 0, .75)), c, '#160a1e'); L.new(c, p.inputs['Base Color'])
    v2 = N.new('ShaderNodeTexVoronoi'); v2.feature = 'DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value = 34; dv = N.new('ShaderNodeVectorMath'); dv.operation = 'ADD'; nn = N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 40; L.new(D, nn.inputs['Vector']); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = .03; L.new(nn.outputs['Color'], sc.inputs[0]); L.new(D, dv.inputs[0]); L.new(sc.outputs[0], dv.inputs[1]); L.new(dv.outputs[0], v2.inputs['Vector'])
    x = g.xyz(D)['X']; m = g.math('MULTIPLY', g.math('MULTIPLY', g.rng(v2.outputs['Distance'], .055, .015), g.rng(g.noise(D, 7, 3), .50, .60)), g.rng(x, .0, .25)); p.inputs['Emission Color'].default_value = (*B.lin('#ff6a1c'), 1); L.new(g.math('MULTIPLY', m, T.gain() * .9), p.inputs['Emission Strength'])
    em = next(n for n in N if n.type == 'EMISSION'); ec = em.inputs[0].links[0].from_socket; cr2 = g.rng(g.noise(D, 95, 5, 1.2), .46, .56); L.new(g.mix(g.math('MULTIPLY', cr2, .8), ec, g.mix(g.rng(g.noise(D, 60, 4), .4, .6), '#ff7a12', '#e0381c')), em.inputs[0])
    b = next(n for n in N if n.type == 'BUMP'); b.inputs['Strength'].default_value = .9; L.new(g.math('ADD', g.noise(D, 14, 5), g.math('MULTIPLY', g.noise(D, 60, 6), .5)), b.inputs['Height'])
def atmo_key(rows):
    """Fade the air glow shell: rows (f, 0..1)."""
    nt = bpy.data.materials['Atmo'].node_tree; g = _nt(nt); ms = next(n for n in g.N if n.type == 'MIX_SHADER'); src = ms.inputs[0].links[0].from_socket; v = g.val('Air', 1.0); g.L.new(g.math('MULTIPLY', src, v), ms.inputs[0])
    for f, k in rows: v.default_value = k; v.keyframe_insert('default_value', frame=f)
def mini(e, d, s, k):
    d = Vector(d).normalized(); up = (d + Vector((.55, 0, 0))).normalized(); W.put(W._P[f'P_cone{k % 3}'], d * e['R'] * .985, up.to_track_quat('Z', 'Y').to_euler(), s, e['spin']); j = W.put(S._jet_mesh(k % 4), d * e['R'] * .985 + up * s * .98, up.to_track_quat('Z', 'Y').to_euler(), .001, e['spin'], f'mj{k}'); e['jets'].append((j, s, k, d))

def better_cones():
    """Call BEFORE S.earth: the stock little cones become real mini mountains (ridges, lava streams, lit crater), already bent."""
    for k in range(3):
        v = W.volcano(f'MC{k}', (0, 0, 0), 1.0, 1.15, k + 3, (1, 0, 2)[k], cap=False, ns=60, nr=22, ground=lambda x, y: -.055 * (x * x + y * y)); me = v['mesh'].data.copy(); me.name = f'P_cone{k}'
        if me.shape_keys: o = bpy.data.objects.new('t', me); o.shape_key_clear()
        for q in me.vertices: q.co = W._bend(q.co, max(0, q.co.z), 1.0).lerp(q.co, .55)
        n = v['mat'].node_tree.nodes; n['Reach'].outputs[0].default_value = .8; W._P[f'P_cone{k}'] = me
        for o in [v['light'], v['mesh'], v['top'], v['root']]: bpy.data.objects.remove(o)

def hero_cone(e, d, h, seed, look=2, light=False, lean=((1, 1.0),), plume=.4, F=60):
    """Detailed leaning volcano (W.volcano) standing on the globe at direction d, its nozzle turned to +X; adds its jet to e['jets']."""
    R = e['R']; d = Vector(d).normalized(); x = Vector((1, 0, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); Q = Matrix((x, y, d)).transposed()
    v = W.volcano(f'HV{seed}', (0, 0, 0), h, h * 1.02, seed, look, cap=False, ns=108, nr=40, ground=lambda x, y: -(x * x + y * y) / (2 * R)); root = v['root']; root.parent = e['spin']; root.location = d * (R * .992); root.rotation_euler = Q.to_euler(); [W.lean(v, f, q) for f, q in lean]; lean = lean[-1][1]
    W.erupt(v, -40, plume=plume, F=F, n=16, power=.0 if not light else 26.0, reach=.62)
    for fc in B._fcurves(v['fount'].animation_data.action):
        for kp in fc.keyframe_points: kp.co.y *= .62
    if not light: bpy.data.objects.remove(v['light'])
    a = rad(62) * lean; p = W._bend(Vector((0, 0, h)), 1, h).lerp(Vector((0, 0, h)), 1 - lean); ax = Q @ Vector((math.sin(a), 0, math.cos(a))); s = h * .9
    j = W.put(S._jet_mesh(seed % 4), root.location + Q @ p - ax * h * .10, ax.to_track_quat('Z', 'Y').to_euler(), .001, e['spin'], f'hjet{seed}'); e['jets'].append((j, s, seed, d)); v['jet'] = j; return v

def fire(e, f0, f1, F, L0=.9, L1=1.8, f2=None, every=2):
    """Jets light up in a wave f0..f1 (left edge of the engine side first), then all double their length at f2."""
    r = random.Random(3); xs = [q[3].x for q in e['jets']]; x0, x1 = min(xs), max(xs)
    for j, s, k, d in e['jets']:
        f = f0 + (f1 - f0) * min(1, max(0, .8 * (d.x - x0) / (x1 - x0) + r.uniform(0, .2))); w = s * .42
        for t in range(1, F + every, every):
            g = 0 if t < f else min(1.12, (t - f) / 3) if t < f + 4 else 1; L = L0 if not f2 or t < f2 else L0 + (L1 - L0) * min(1.12, (t - f2) / 3) if t < (f2 or 0) + 4 else L1; v = 1 + .13 * math.sin(t * 2.1 + k * 1.7) + .07 * math.sin(t * 3.7 + k); q = 1 + .22 * (L - L0) / max(.01, L1 - L0) if f2 else 1
            A.key_obj(j, t, scale=(max(.001, w * g * q * (1 + .07 * math.sin(t * 2.9 + k))),) * 2 + (max(.001, w * L * g * v),))

def tongue_mat(name='TongM', bright=1.05):
    """Fire with streaks: gold core only near the root, orange body, red-violet ragged tips."""
    if name in B._M: return B._M[name]
    g = W.mk(name); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; fc = lw.outputs['Facing']; P = g.tc.outputs['Object']; z = g.math('DIVIDE', g.xyz(P)['Z'], 9.0); oi = g.N.new('ShaderNodeObjectInfo').outputs['Random']
    st = g.N.new('ShaderNodeMapping'); st.name = 'Flow'; st.inputs['Scale'].default_value = (3.0, 3.0, .42); g.L.new(P, st.inputs['Vector']); nz = g.math('SUBTRACT', g.noise(st.outputs[0], 1.7, 4, .6), .5)
    h = g.math('ADD', g.math('ADD', g.math('MULTIPLY', fc, .40), g.math('MULTIPLY', z, .72)), g.math('ADD', g.math('MULTIPLY', nz, 1.25), g.math('MULTIPLY', oi, .16)))
    c = g.ramp(h, [(.10, '#fff2a8'), (.22, '#ffd23a'), (.40, '#ff9414'), (.62, '#f7481a'), (.84, '#c41f3e'), (1.0, '#6a1f6a')]); f = g.math('MULTIPLY', g.rng(fc, .98, .62), g.rng(g.math('ADD', z, g.math('MULTIPLY', nz, 1.1)), 1.0, .55)); em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs[0]); em.inputs[1].default_value = T.gain() * bright; tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(f, ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def tongue_mesh(k):
    key = f'P_tong{k}'
    if key not in W._P:
        bm = bmesh.new(); rows = []; sg = 18; n = 30
        for i in range(n + 1):
            t = i / n; Rr = (.55 + .55 * math.sin(math.pi * min(1, t * 1.25) * .8)) * max(.02, 1 - t) ** .75 * (1 + .13 * math.sin(t * 15 + k * 2)); cx, cy = .30 * math.sin(t * 6 + k) * t, .30 * math.cos(t * 5 + k * 2) * t
            rows.append([bm.verts.new((cx + math.cos(a) * Rr * (1 + .18 * math.sin(3 * a + k + t * 7)), cy + math.sin(a) * Rr * (1 + .18 * math.cos(2 * a + k * 2 + t * 6)), t * 9)) for a in [q * math.tau / sg for q in range(sg)]])
        for i in range(n): [bm.faces.new((rows[i][j], rows[i][(j + 1) % sg], rows[i + 1][(j + 1) % sg], rows[i + 1][j])) for j in range(sg)]
        W._P[key] = W.join([T.mesh_obj('j', bm, tongue_mat(), smooth=True)], key); W._P[key].shade_smooth()
    return W._P[key]
def fire_tail(e, F, L=6.0, n=22, boost=None):
    """Fire + embers streaming back (+X local) from the engine side: a bundle of separate streaky tongues. boost(f) scales the length."""
    R = e['R']; r = random.Random(12); root = B.empty('Tail', parent=e['root']); boost = boost or (lambda f: 1)
    for k in range(n):
        q = math.sqrt((k + .5) / n) * .80; a = k * 2.4; x = math.sqrt(max(0, 1 - q * q)); w = R * r.uniform(.15, .24) * (1.25 if q < .4 else 1); ln = R * L * (1.05 - .75 * q) * r.uniform(.75, 1.1) / 9; b = Vector((R * (x * .9), math.cos(a) * q * R, math.sin(a) * q * R)); d = Vector((1, -math.cos(a) * q * .16, -math.sin(a) * q * .16)); o = W.put(tongue_mesh(k % 4), b, d.to_track_quat('Z', 'Y').to_euler(), .001, root, f'tg{k}'); T.camera_only(o)
        for t in range(1, F + 3, 2): A.key_obj(o, t, scale=(w * (1 + .10 * math.sin(t * 2.3 + k)), w * (1 + .10 * math.cos(t * 1.9 + k * 2)), ln * boost(t) * (1 + .11 * math.sin(t * 1.7 + k * 1.3))))
    EM = [B.glow(f'LvB{j}', c, s) for j, (c, s) in enumerate((('#fff0a0', 1.6), ('#ffc21f', 1.4), ('#ff7a12', 1.3), ('#ff3f1c', 1.2)))]
    for k in range(110):
        o = T.sphere(f'emb{k}', R * r.uniform(.008, .026), (0, 0, 0), EM[k % 4], (1, 1, 1), seg=7, ring=5); o.parent = root; T.camera_only(o); a, q, v, ph = r.uniform(0, 6.28), R * r.uniform(.2, .8), R * r.uniform(.14, .30), r.uniform(0, 1)
        for t in range(1, F + 3, 2): x = (ph + t * v / (R * L)) % 1; sp = 1 + .9 * x; o.location = (R * (.6 + L * 1.15 * x), math.cos(a) * q * sp, math.sin(a) * q * sp); o.keyframe_insert('location', frame=t); o.scale = (max(.001, math.sin(math.pi * x) ** .5),) * 3; o.keyframe_insert('scale', frame=t)
    return root

def dust(n, x, y, z, F, v, size=(.5, 1.2), stretch=lambda f: 1, seed=7, name='Dust', cols=('#cfe4ff', '#ffe9b8', '#b9a4ff')):
    """Speed dust: small glowing grains that run to +X (v units per frame) and stretch into streaks: stretch(f)."""
    r = random.Random(seed); g = [B.empty(f'{name}{k}') for k in range(4)]
    for k in range(n): s = r.uniform(*size); o = T.sphere(f'{name}s{k}', s, (r.uniform(*x), r.uniform(*y), r.uniform(*z)), B.glow(f'Du{k % 3}{name}', cols[k % 3], .9), seg=8, ring=6); o.parent = g[k % 4]; T.camera_only(o); [A.key_obj(o, f, scale=(max(1, stretch(f)), .55 if stretch(f) > 1.5 else 1, .55 if stretch(f) > 1.5 else 1)) for f in range(1, F + 3, 3)]
    for j, e in enumerate(g):
        p = 0
        for f in range(1, F + 3): A.key_obj(e, f, (p, 0, 0)); p += v(f) * (.8 + .15 * j)

# ==================================================================================== SKY THAT DIES
def sky_extra(centre=None, hole=None, neb=.8, black='#04030b', soft=(-9, 8)):
    """Adds a nebula band to the 'above' sky and (optional) a soft-edged black hole around `centre`: hole = [(f, radius deg)]."""
    w = bpy.context.scene.world; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND' and n.inputs[0].is_linked); src = bg.inputs[0].links[0].from_socket; tc = N.new('ShaderNodeTexCoord'); g = _nt(nt)
    nr = N.new('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nr.inputs[0]); D = nr.outputs[0]; dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(D, dt.inputs[0]); dt.inputs[1].default_value = Vector((.55, .10, .83)).normalized(); band = g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', dt.outputs['Value'], .30)), .42, .02); n1 = g.noise(D, 2.6, 6, .9); n2 = g.noise(D, 6.0, 5, .4)
    c = g.ramp(g.math('ADD', g.math('MULTIPLY', n1, .75), g.math('MULTIPLY', n2, .25)), [(.36, '#000000'), (.47, '#2a2a8c'), (.56, '#7a3cc0'), (.66, '#ee6fb0'), (.80, '#ffd0a8')]); k = g.math('MULTIPLY', band, neb); out = g.mix(k, src, c, 'SCREEN')
    if centre is not None:
        d2 = N.new('ShaderNodeVectorMath'); d2.operation = 'DOT_PRODUCT'; L.new(D, d2.inputs[0]); d2.inputs[1].default_value = Vector(centre).normalized(); ang = g.math('MULTIPLY', g.math('ARCCOSINE', d2.outputs['Value']), 57.2958); ang = g.math('ADD', ang, g.math('MULTIPLY', g.math('SUBTRACT', g.noise(D, 3.4, 4, .5), .5), 20)); H = g.val('Hole', hole[0][1]); m = g.rng(g.math('SUBTRACT', ang, H), soft[0], soft[1]); out = g.mix(m, black, out)
        for f, v in hole: H.default_value = v; H.keyframe_insert('default_value', frame=f)
    L.new(out, bg.inputs[0])

def star_field(n=3200, D=9000.0, size=(4, 14), up=-4, centre=(0, 1, .3), die=None, big=50, seed=2, cone=None):
    """Round stars; die(angle deg) -> frame the star blinks off (None = stays). Grouped per half frame. cone = (dir, deg): only build stars the lens can see."""
    r = random.Random(seed); c = Vector(centre).normalized(); G = {}; k = 0
    while k < n + big:
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        if d.z < math.sin(rad(up)) or (cone and math.degrees(d.angle(Vector(cone[0]))) > cone[1]): continue
        k += 1; bg = k > n; s = size[1] * r.uniform(1.6, 2.8) if bg else r.uniform(*size) * (1.8 if r.random() < .12 else 1); f = die(math.degrees(d.angle(c)), r) if die else None; f = None if f is None else round(f * 2) / 2; G.setdefault((f, r.randrange(5)), []).append((d, s, bg))
    for (f, ci), L in G.items():
        bm = bmesh.new()
        for d, s, bg in L: star_verts(bm, d * D, d, s, bg)
        o = T.mesh_obj(f'sf{f}{ci}', bm, B.glow(f'Star{S.SC[ci]}', S.SC[ci], 1.7)); T.camera_only(o)
        if f is not None: B.show(o, 1, True); B.show(o, max(2, f), False)
def star_verts(bm, p, d, s, rays):
    u = d.orthogonal().normalized(); v = d.cross(u)
    if rays: z = Vector((0, 0, 1)); u = d.cross(z).normalized(); v = u.cross(d)
    bm.faces.new([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * s) for a in [j * math.tau / 10 for j in range(10)]])
    if rays:
        for a in range(4): e = u * math.cos(a * math.pi / 2) + v * math.sin(a * math.pi / 2); g = v * math.cos(a * math.pi / 2) - u * math.sin(a * math.pi / 2); q = p * .999; bm.faces.new([bm.verts.new(q + g * s * .30), bm.verts.new(q + e * s * 4.4), bm.verts.new(q - g * s * .30)])
def last_star(d, s, f, c='#fff4d0', D=8800.0, F=50):
    """One big star: calm twinkle, flares up, then dies exactly at frame f."""
    d = Vector(d).normalized(); bm = bmesh.new(); u = d.cross(Vector((0, 0, 1))).normalized(); v = u.cross(d)
    for q, k, R_ in ((0, 12, s),): bm.faces.new([bm.verts.new((math.cos(a) * R_, math.sin(a) * R_, 0)) for a in [j * math.tau / k for j in range(k)]])
    for a in range(8): L_ = 5.2 if a % 2 == 0 else 2.2; e = Vector((math.cos(a * math.pi / 4), math.sin(a * math.pi / 4), 0)); g = Vector((-e.y, e.x, 0)); bm.faces.new([bm.verts.new(g * s * .30 + Vector((0, 0, 4))), bm.verts.new(e * s * L_ + Vector((0, 0, 4))), bm.verts.new(-g * s * .30 + Vector((0, 0, 4)))])
    o = T.mesh_obj(f'last{f}', bm, B.glow(f'LStar{c}', c, 2.0)); T.camera_only(o); o.location = d * D; o.rotation_euler = Matrix((u, v, -d)).transposed().to_euler()
    for t in range(1, int(f - 4), 2): A.key_obj(o, t, scale=1 + .14 * math.sin(t * 1.1 + f))
    for t, k in ((f - 3.5, 1.0), (f - 2, .62), (f - 1, 1.75), (f, 1.2), (f + 1, .001), (F + 2, .001)): A.key_obj(o, t, scale=k)
    return o

# ==================================================================================== LIGHTS THAT GO OUT
def dim_win(key, f_off, on=1.5, F=50):
    """Warm window material of its own that goes dark at f_off (small flicker first)."""
    n = f'WinQ{key}'
    if n in B._M: return B._M[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .25; p.inputs['Emission Color'].default_value = (*B.lin('#ffd27a'), 1); B._M[n] = m; a, b = (*B.lin('#ffd27a'), 1), (*B.lin('#2b3468'), 1)
    for f, k in ((1, 1), (f_off - 1.5, 1), (f_off - .8, .55), (f_off - .3, .95), (f_off + .4, 0), (F + 2, 0)):
        if f < 1 and k == 1: continue
        e = p.inputs['Emission Strength']; e.default_value = on * k * T.gain(); e.keyframe_insert('default_value', frame=f); q = p.inputs['Base Color']; q.default_value = tuple(b[i] + (a[i] - b[i]) * k for i in range(4)); q.keyframe_insert('default_value', frame=f)
    return m
def own_windows(o, key, f_off, **kw):
    """Give this object (shared mesh) its own window material."""
    for i, sl in enumerate(o.material_slots):
        if sl.material and sl.material.name.startswith('WinWarm'): sl.link = 'OBJECT'; sl.material = dim_win(key, f_off, **kw)
def out_glow(name, c, strength, f_off, off='#3a2a4a', F=50):
    """Glow material that goes out at f_off."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*B.lin(off), 1); p.inputs['Emission Color'].default_value = (*B.lin(c), 1); B._M[name] = m; e = p.inputs['Emission Strength']
    for f, k in ((1, 1), (f_off - 1, 1), (f_off - .5, 1.25), (f_off + .5, 0), (F + 2, 0)): e.default_value = strength * k * T.gain(); e.keyframe_insert('default_value', frame=f)
    return m
def key_light(l, rows):
    for f, e in rows: l.data.energy = e; l.data.keyframe_insert('energy', frame=f)
def flutter(c, F, amp=14, base=-20):
    for f in range(1, F + 3, 3): A.key_obj(c.tail, f, rot=(base - amp * math.sin(f * .7), 0, 10 * math.sin(f * .5)))

# ==================================================================================== BACK DECK (shot 14)
def back_deck(root=None):
    """Our back porch at the torn garden edge: planks (z .5) x -3.4..3.4, y -5.6..1.2, white rail at y 1.1 with corner posts, flower pots, an old chair, a watering can. Origin = where the narrator stands."""
    root = B.empty('BackDeck', (0, 0, 0), root); Wt, Wd = M('TrimW', '#fffdf6', .5), W.two('Deck2', '#d99a5e', '#b97a45', 1.6, .75); o = []; r = random.Random(3)
    for k in range(13): o.append(T.box('d', (.52, 6.8, .12), (-3.24 + k * .54, -2.2, .44), Wd))
    o += [T.box('sk', (7.0, .12, .5), (0, 1.22, .22), Wt)]
    for x in (-3.3, -1.1, 1.1, 3.3): o += [T.box('ps', (.14, .14, 1.12), (x, 1.1, 1.04), Wt), T.sphere('kn', .11, (x, 1.1, 1.66), Wt, seg=12, ring=8)]
    for a, b in ((-3.3, -1.1), (-1.1, 1.1), (1.1, 3.3)): o += [T.box('rl', (b - a, .10, .09), ((a + b) / 2, 1.1, z), Wt) for z in (1.44, .74)] + [T.box('bl', (.06, .06, .68), (a + (b - a) * (j + .5) / 6, 1.1, 1.08), Wt) for j in range(6)]
    for sx in (-1, 1): o += [T.box('ps', (.18, .18, 3.6), (sx * 3.3, 1.1, 2.2), Wt), T.box('arm', (1.7, .10, .10), (sx * 2.5, 1.1, 3.62), Wt)]
    W.put(W.join(o, 'BackDeckM'), (0, 0, 0), parent=root); W.put(W.chunk_mesh(15.0, 13.0, 2, -3.6), (0, 0, 0), parent=root)
    for k, x in enumerate((-2.75, 2.75)):
        T.cyl(f'pot{k}', .15, .22, .32, (x, .62, .66), M('PotO', '#ff7f3f', .6), seg=16).parent = root; W.put(W.tree_leaf(), (x, .62, .84), parent=root, s=1.15); W.flowers([(x + .07 * j, .62 + .05 * (-1) ** j) for j in (-1, 0, 1)], .74, root)
    W.flowers([(-3.4 + .42 * k, 1.75 + .25 * (k % 3)) for k in range(17)], 0, root); W.tufts(120, (-5, 5), (1.4, 2.7), 4, 0, root, 0, (1.0, 1.9))
    return root
def warm_lamps(e, F, L, base):
    """Small living flicker for a point light."""
    for f in range(1, F + 3, 3): L.data.energy = base * (1 + .06 * math.sin(f * 1.7) + .04 * math.sin(f * 2.9)); L.data.keyframe_insert('energy', frame=f)
def fix_looks(c):
    """W.goggles strap sinks into the square back hair and W.scarf's tail hangs inside the torso: rebuild the strap round the hair, move the tail outside the back."""
    U = c.U; g = c.gog; old = bpy.data.objects.get(f'{c.name}gs'); old and bpy.data.objects.remove(old); P = []; sq = lambda v, n: math.copysign(abs(v) ** n, v)
    for x in range(28, 333, 8): a = rad(x); b = max(0, min(1, (x - 28) / 40, (332 - x) / 40)); P.append((sq(math.sin(a), 1 - .55 * b) * (.70 + .02 * b) * U, -sq(math.cos(a), 1 - .55 * b) * (.735 + (.02 if 90 < x < 270 else 0) * b) * U, -.24 * math.cos(a) * U * b))
    T.tube(f'{c.name}gs2', P, .075 * U, M('GogF', '#8a4a2a', .5), g)
    if hasattr(c, 'tail'): c.tail.location = (.36 * U, .62 * U, 1.98 * U)
def flutter(c, F, amp=9, base=13):
    """Scarf tail swings OUT from the back (positive x rotation), never into the torso."""
    for f in range(1, F + 3, 3): A.key_obj(c.tail, f, rot=(base + amp * math.sin(f * .7), 0, 10 * math.sin(f * .5)))
def paper_mat(name='Paper', core='#ffe9a0', rim='#ff8a2a', on=1.35, f_off=None, F=50, flare=1.3):
    """Paper lantern skin: bright warm middle, orange rim, thin ribs. f_off = frame it goes dark (flares just before)."""
    if name in B._M: return B._M[name]
    g = W.mk(name); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; z = g.xyz(g.tc.outputs['Generated'])['Z']; rib = g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', z, 7.0)), .5)), .40, .47); c = g.mix(g.rng(lw.outputs['Facing'], .10, .85), core, rim); c = g.mix(g.math('MULTIPLY', rib, .45), c, '#c4501c'); g.L.new(c, g.p.inputs['Emission Color']); g.p.inputs['Base Color'].default_value = (*B.lin('#5a4a78'), 1); e = g.p.inputs['Emission Strength']; e.default_value = on * T.gain()
    if f_off is not None:
        for f, k in ((1, 1), (f_off - 1.2, 1), (f_off - .5, flare), (f_off + .5, 0), (F + 2, 0)): e.default_value = on * k * T.gain(); e.keyframe_insert('default_value', frame=f)
    return g.m
def skin(e, m):
    for c in e.children: (c.name.endswith('_g') and c.data.materials.__setitem__(0, m))

# ==================================================================================== HIDING IN THE DARK (shot 15)
def night_eyes(c, f, blink=None, F=50):
    """White eyeballs behind the ink pupils that show from frame f on (eyes in the dark); blink = frame."""
    U, hr = c.U, c.hr; zc = c.hh / 2 + .20 * U; W_ = M('EyeW', '#e8efff', .4, emit=.75, haze=False)
    for s_ in (1, -1):
        x = s_ * .26 * U; y = -math.sqrt(hr * hr - x * x) + .035 * U; o = T.sphere(f'{c.name}nw{s_}', 1, (x, y, zc + .02 * U), W_, (1, 1, 1), seg=18, ring=12); o.parent = c.head; T.camera_only(o); full = (.215 * U, .06 * U, .325 * U)
        for t, k in [(1, 0), (f - 1, 0), (f + .5, 1)] + ([(blink - 1, 1), (blink, .08), (blink + 1.2, 1)] if blink else []) + [(F + 2, 1)]: A.key_obj(o, t, scale=(.001,) * 3 if k == 0 else (full[0], full[1] * (1 if k == 1 else .5), full[2] * k))
def wisp(p, f, F, h=1.0, n=18, parent=None):
    """Thin curling smoke after a candle is blown out at frame f."""
    m = W.puff_mat('Wisp', '#6f7ac0', '#c3cdf8', None, .16); p = Vector(p)
    for k in range(n):
        o = W.put(W.puff_mesh(k, m), p, (k, k * 2, 0), .001, parent, f'wsp{k}'); f0 = f + k * .42; T.camera_only(o)
        A.key_obj(o, 1, p, None, .001); A.key_obj(o, max(2, f0 - .2), p, None, .001)
        for t in range(0, 13, 2): u = t / 12; A.key_obj(o, f0 + t, p + Vector((.16 * math.sin(u * 6 + k * .7) * u + .10 * u, .05 * math.cos(u * 5 + k) * u, h * (.06 + u) * .9)), None, (.026 + .075 * u) * (.75 + .25 * math.sin(k * 2.3)) * (1 if t < 12 else .3))
def breath(p, d, f, n=7):
    """Little puff of air from a mouth."""
    m = W.puff_mat('Wisp', '#6f7ac0', '#c3cdf8', None, .16); p, d = Vector(p), Vector(d)
    for k in range(n): o = W.put(W.puff_mesh(k, m), p, (k, k, 0), .001, None, f'br{p.x:.2f}{k}'); T.camera_only(o); q = Vector((math.sin(k * 2.1), math.cos(k * 1.7), math.sin(k * 3.3))) * .05; [A.key_obj(o, t, p + d * u + q * u, None, sc) for t, u, sc in ((1, 0, .001), (f - .5 + k * .12, 0, .001), (f + .6 + k * .12, .5, .05), (f + 2 + k * .12, .95, .045), (f + 3 + k * .12, 1.1, .001))]
def finger(c, side='R'):
    e = B.rbox(f'{c.name}fg', (.24 * c.U, .24 * c.U, .46 * c.U), (0, 0, -1.24 * c.U), bpy.data.objects[f'{c.name}.hand{side}'].data.materials[0], c.el[side], .08 * c.U); return e
def solve_shh(c, side='L', head=(0, 0, 0)):
    """Arm angles that put the raised finger on c's lips (pure maths, body space). Returns dict(la/ra, le/re)."""
    from mathutils import Euler
    U = c.U; sx = 1 if side == 'L' else -1; S_ = Vector((sx * 1.5, 0, 1.75)); N = Euler((rad(head[0]), rad(head[2]), rad(head[1]))).to_matrix(); mo = Vector((0, 0, 2.0)) + N @ Vector((sx * .02, -.86, .42)); best = (9e9,)
    for f in range(10, 121, 5):
        for o in range(-70, 31, 5):
            for tw in range(-90, 91, 15):
                R = Euler((rad(-f), rad(-sx * o), rad(sx * tw))).to_matrix(); e = S_ + R @ Vector((0, 0, -.75))
                for b in range(40, 146, 7):
                    q = R @ Euler((rad(-b), 0, 0)).to_matrix(); tip = e + q @ Vector((0, 0, -1.34)); hand = e + q @ Vector((0, 0, -.86)); d = q @ Vector((0, 0, -1)); cost = (tip - mo - Vector((0, 0, .10))).length + .55 * max(0, .75 - d.z) + 1.5 * max(0, hand.y + .75)
                    if cost < best[0]: best = (cost, f, o, tw, b, (tip - mo).length, d.z)
    print('DBG shh', [round(x, 2) for x in best]); k = 'l' if side == 'L' else 'r'; return {k + 'a': best[1:4], k + 'e': best[4]}
