"""Space / night-sky sets for every-volcano.   import space as S  (after import world as W)
S.setup('space')            black-violet space with a nebula band; call instead of W.setup for shots 12-13.
st = S.stars(F, ...)        thousands of round stars on a dome around the origin, all moving together: S.drift(st, F, deg) slides them past.
S.star_wall(...)            shot 14: far stars that blink off one after another as the black edge grows: S.blackout(st, f0, f1)
e = S.earth(R, F)           engine planet: dark-red ash + oceans, city-light dots, ~60 volcanoes on the +X side; S.engines(e, f0, f1) fires the jets (toward +X), so Earth flies toward -X.
S.moon(loc, R), S.ringed(loc, R)   passing worlds.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, noise
import world as W
T, B, A, M = W.T, W.B, W.A, W.M; rad = math.radians

def setup(mode='space', spp=16, pct=100):
    s = W.K.setup('none', spp, pct, False); W.H.clear(); W._P.clear(); W.H['mode'] = 'above'; s.render.use_motion_blur = False
    w = bpy.data.worlds.new('Space'); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); am = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord')
    def nz(sc, det, dist, off):
        m = N.new('ShaderNodeMapping'); m.inputs['Location'].default_value = off; L.new(tc.outputs['Generated'], m.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dist; L.new(m.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    def rp(v, st):
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c) in zip(e, st): q.position = p; q.color = (*B.lin(c), 1)
        L.new(v, r.inputs[0]); return r.outputs[0]
    a = rp(nz(1.5, 5, .7, (0, 0, 0)), [(.36, '#070a26'), (.50, '#1b1a5c'), (.60, '#4a2590'), (.72, '#a23a9c')]); b = rp(nz(2.1, 4, .5, (4, 2, 1)), [(.48, '#000000'), (.66, '#0f5a86'), (.8, '#23a3b8')]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.inputs['Factor'].default_value = .7; L.new(a, mx.inputs[6]); L.new(b, mx.inputs[7]); L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = T.gain() * .75
    am.inputs[0].default_value = (*B.lin('#6f7ae0'), 1); am.inputs[1].default_value = .35; lp = N.new('ShaderNodeLightPath'); ms = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], ms.inputs[0]); L.new(am.outputs[0], ms.inputs[1]); L.new(bg.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], o.inputs[0])
    T.HAZE[:] = [B.lin('#3a2a80'), 1e6, 2e6, 0.0]; W.H['sun'] = T.sun(elev=28, azim=-55, energy=4.2, color=(1, .93, .82), angle=.6); return s

SC = ['#ffffff', '#cfe4ff', '#ffe9b8', '#ffc7d8', '#b9f3ff']
def stars(n=2600, D=9000.0, size=(5, 17), seed=1, up=None, name='Stars', big=60, ax=0):
    """Dome of round glowing stars (5 colour meshes under one empty). up = only above this elevation (deg). Big ones get 4 rays."""
    r = random.Random(seed); root = B.empty(name); rows = [[] for _ in SC]
    for k in range(n + big):
        while True:
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            if up is None or d.z > math.sin(rad(up)): break
        rows[r.randrange(5)].append((d, (r.uniform(*size) * (1 if r.random() > .12 else 1.8)) if k < n else size[1] * r.uniform(2.0, 3.6), k >= n))
    for c, L in zip(SC, rows):
        bm = bmesh.new()
        for d, s, bg in L:
            u = d.orthogonal().normalized(); v = d.cross(u); p = d * D; ring = [bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * s) for a in [j * math.tau / 8 for j in range(8)]]; bm.faces.new(ring)
            if bg:
                for a in range(4): e = u * math.cos(a * math.pi / 2) + v * math.sin(a * math.pi / 2); g = v * math.cos(a * math.pi / 2) - u * math.sin(a * math.pi / 2); q = p * .999; bm.faces.new([bm.verts.new(q + g * s * .28), bm.verts.new(q + e * s * 4.2), bm.verts.new(q - g * s * .28)])
        o = T.mesh_obj(name + c, bm, B.glow(f'Star{c}', c, 1.7)); o.parent = root; T.camera_only(o)
    root['D'] = D; return root

def drift(st, F, deg=10, axis=1):
    """All stars slide past: the dome turns deg over the shot (axis 0 x, 1 y, 2 z)."""
    r = [0, 0, 0]; A.key_obj(st, 1, rot=tuple(r)); r[axis] = deg; A.key_obj(st, F, rot=tuple(r)); A.linear([st])

def star_wall(n=1500, D=9000.0, centre=(0, 1, .25), spread=48, size=(9, 26), seed=3, f0=8, f1=40, order='edge'):
    """Shot 14: single stars in a cone around `centre`; each blinks off at its own frame between f0 and f1, from the middle outward (a black shape with no edge light grows)."""
    r = random.Random(seed); c = Vector(centre).normalized(); u = c.orthogonal().normalized(); v = c.cross(u); out = []; groups = {}
    for k in range(n):
        a, t = r.uniform(0, 6.283), rad(spread) * math.sqrt(r.random()); d = c * math.cos(t) + (u * math.cos(a) + v * math.sin(a)) * math.sin(t); q = t / rad(spread) + .10 * noise.noise(d * 6); f = f0 + (f1 - f0) * max(0, min(1, q)) ** .8; groups.setdefault((int(f * 2) / 2, r.randrange(5)), []).append((d, r.uniform(*size) * (2.2 if r.random() < .06 else 1)))
    for (f, ci), L in groups.items():
        bm = bmesh.new()
        for d, s in L: a_, b_ = d.orthogonal().normalized(), d.cross(d.orthogonal().normalized()); bm.faces.new([bm.verts.new(d * D * .98 + (a_ * math.cos(j * .7854) + b_ * math.sin(j * .7854)) * s) for j in range(8)])
        o = T.mesh_obj(f'sw{f}{ci}', bm, B.glow(f'Star{SC[ci]}', SC[ci], 1.7)); T.camera_only(o); out.append(o); B.show(o, 1, True); B.show(o, f, False)
    return out

def _sph(name, R, sub, disp, mats, pick=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts: v.co = v.co * (R * (1 + disp(v.co.copy())))
    o = T.mesh_obj(name, bm, None, smooth=True); [o.data.materials.append(m) for m in mats]; return o

def earth_mat():
    g = W.mk('EarthM'); P = g.tc.outputs['Object']; n = g.N.new('ShaderNodeVectorMath'); n.operation = 'NORMALIZE'; g.L.new(P, n.inputs[0]); D = n.outputs[0]; ld = g.noise(D, 1.55, 6, .25); land = g.rng(ld, .475, .49)
    sea = g.mix(g.rng(g.noise(D, 3, 4), .35, .65), '#123a8c', '#1f6fc4'); la = g.ramp(g.math('ADD', ld, g.math('MULTIPLY', g.noise(D, 9, 4), .10)), [(.50, '#e0b063'), (.55, '#58a84c'), (.64, '#3d8a4a'), (.72, '#b57a4c')], 'LINEAR'); c = g.mix(land, sea, la)
    x = g.xyz(D)['X']; burn = g.rng(g.math('ADD', x, g.math('MULTIPLY', g.math('SUBTRACT', g.noise(D, 4, 4), .5), .5)), .05, .45); c = g.mix(burn, c, g.mix(land, '#3a1a5a', '#5a2440')); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .6
    vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 6.0; mv = g.N.new('ShaderNodeVectorMath'); mv.operation = 'ADD'; nn = g.N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 5; g.L.new(D, nn.inputs['Vector']); g.L.new(D, mv.inputs[0]); sc = g.N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = .25; g.L.new(nn.outputs['Color'], sc.inputs[0]); g.L.new(sc.outputs[0], mv.inputs[1]); g.L.new(mv.outputs[0], vo.inputs['Vector'])
    crack = g.math('MULTIPLY', g.rng(vo.outputs['Distance'], .055, .012), burn); em = g.N.new('ShaderNodeEmission'); g.L.new(g.ramp(vo.outputs['Distance'], [(0, '#fff0a0'), (.02, '#ffb01f'), (.05, '#f0401c')]), em.inputs[0]); em.inputs[1].default_value = T.gain() * 1.2; ms = g.N.new('ShaderNodeMixShader'); g.L.new(crack, ms.inputs[0]); g.L.new(g.p.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface'])
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; b.inputs['Distance'].default_value = 1.2; g.L.new(g.noise(D, 14, 5), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); return g.m

def _fib(n, xmin):
    out = []; k = 0; N_ = int(n * 2 / (1 - xmin))
    for k in range(N_):
        x = 1 - 2 * (k + .5) / N_
        if x < xmin: break
        a = k * 2.39996; r = math.sqrt(1 - x * x); out.append(Vector((x, r * math.cos(a), r * math.sin(a))))
    return out

def _jet_mesh(k):
    key = f'P_jet{k}'
    if key not in W._P:
        bm = bmesh.new(); rows = []; sg = 22; n = 26; o = []
        for i in range(n + 1):
            t = i / n; R = (.40 + .78 * math.sin(math.pi * min(1, t * 1.3) * .75) ** .8) * (1 - t) ** .62 * (1 + .10 * math.sin(t * 17 + k * 2)); rows.append([bm.verts.new((math.cos(a) * R * (1 + .13 * math.sin(3 * j * .9 + k + t * 9) * t), math.sin(a) * R * (1 + .13 * math.cos(2 * j + k * 2 + t * 7) * t), t * 9)) for j, a in enumerate([q * math.tau / sg for q in range(sg)])])
        for i in range(n): [bm.faces.new((rows[i][j], rows[i][(j + 1) % sg], rows[i + 1][(j + 1) % sg], rows[i + 1][j])) for j in range(sg)]
        o.append(T.mesh_obj('j', bm, jet_mat(), smooth=True))
        W._P[key] = W.join(o, key); W._P[key].shade_smooth()
    return W._P[key]
def jet_mat():
    """One-shell flame: white-gold in the middle near the vent, orange, then red; soft at the rim and the tail."""
    if 'JetM' in B._M: return B._M['JetM']
    g = W.mk('JetM'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; fc = lw.outputs['Facing']; P = g.tc.outputs['Object']; z = g.math('DIVIDE', g.xyz(P)['Z'], 9.0)
    st = g.N.new('ShaderNodeMapping'); st.name = 'Flow'; st.inputs['Scale'].default_value = (2.2, 2.2, .55); g.L.new(P, st.inputs['Vector']); nz = g.math('SUBTRACT', g.noise(st.outputs[0], 1.6, 3), .5); h = g.math('ADD', g.math('ADD', g.math('MULTIPLY', fc, .85), g.math('MULTIPLY', z, .62)), g.math('MULTIPLY', nz, .55))
    c = g.ramp(h, [(.10, '#fffbe0'), (.28, '#ffe15a'), (.48, '#ffa01a'), (.70, '#ff5418'), (.95, '#d3204a')]); f = g.math('MULTIPLY', g.rng(fc, .97, .55), g.rng(g.math('ADD', z, nz), 1.0, .45)); em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs[0]); em.inputs[1].default_value = T.gain() * 1.25; tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(f, ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m

def earth(R=100.0, n=58, xmin=.12):
    """Returns dict(root, dirs, jets, spin). Volcanoes lean toward +X; jets start tiny (S.engines fires them)."""
    root = B.empty('Earth'); sp = B.empty('EarthSpin', parent=root); o = _sph('EarthB', R, 7, lambda d: .010 * noise.noise(d * 6) + .012 * max(0, noise.noise(d * 1.55 * 1.0)), [earth_mat()]); o.parent = sp; e = dict(root=root, spin=sp, jets=[], R=R)
    at = _sph('Atmo', R * 1.035, 5, lambda d: 0, [atmo_mat()]); at.parent = sp; T.camera_only(at); r = random.Random(5)
    cl = W.puff_mat('SpaceAsh', '#4a2f6a', '#c98aa0', None, .06)
    for k, d in enumerate(_fib(n, xmin)):
        up = (d + Vector((.55, 0, 0))).normalized(); q = up.to_track_quat('Z', 'Y').to_euler(); s = R * r.uniform(.075, .125) * (1.25 if d.x > .8 else 1); W.put(_cone(k % 3), d * R * .985, q, s, sp); j = W.put(_jet_mesh(k % 4), d * R * .985 + up * s * .98, q, .001, sp, f'jet{k}'); e['jets'].append((j, s, k, d))
    for k in range(90):                                                                    # ash swirls around the engine side
        d = Vector((r.uniform(-.15, .75), r.gauss(0, 1), r.gauss(0, 1))); d.normalize(); s = R * r.uniform(.035, .075); W.put(W.puff_mesh(k, cl), d * R * 1.035, d.to_track_quat('Z', 'Y').to_euler(), (s * 1.6, s * 1.2, s * .45), sp)
    for k in range(70):                                                                    # white weather on the clean side
        d = Vector((-abs(r.gauss(.7, .5)), r.gauss(0, 1), r.gauss(0, .8))).normalized(); s = R * r.uniform(.03, .08); W.put(W.puff_mesh(k, W.puff_mat('SpaceCloud', '#b9cbe8', '#ffffff', None, .15)), d * R * 1.03, d.to_track_quat('Z', 'Y').to_euler(), (s * 2.0, s, s * .35), sp)
    return e
def _cone(k):
    key = f'P_cone{k}'
    if key not in W._P:
        bm = bmesh.new(); rows = []; n = 26
        for i, (r_, z) in enumerate(((1.35, -.12), (1.0, .10), (.70, .36), (.46, .68), (.33, .97), (.25, 1.0), (.16, .84))): rows.append([bm.verts.new((math.cos(a) * r_ * (1 + .12 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z + k * 4)))), math.sin(a) * r_ * (1 + .12 * noise.noise(Vector((math.cos(a) * 2 + 3, math.sin(a) * 2, z + k * 4)))), z)) for a in [j * math.tau / n for j in range(n)]])
        for i in range(6):
            for j in range(n): bm.faces.new((rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j])).material_index = 1 if i >= 4 or (i in (2, 3) and j % 9 == k) else 0
        bm.faces.new(rows[-1]).material_index = 1; o = T.mesh_obj(key, bm, W.two(f'Cone{k}', ['#8f4f68', '#a8574e', '#6a4a92'][k], ['#5a3158', '#6d3450', '#43306c'][k], 3.0, .85), smooth=True); o.data.materials.append(B.glow('ConeL', '#ffb01f', 1.3)); W._P[key] = W.join([o], key)
    return W._P[key]
def atmo_mat():
    g = W.mk('Atmo'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; f = g.math('MULTIPLY', g.math('POWER', lw.outputs['Facing'], 2.2), g.rng(lw.outputs['Facing'], 1.0, .86)); x = g.xyz(g.tc.outputs['Generated'])['X']; em = g.N.new('ShaderNodeEmission'); g.L.new(g.mix(g.rng(x, .45, .75), '#69b8ff', '#ff7a3a'), em.inputs[0]); em.inputs[1].default_value = T.gain() * 1.3; tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(f, ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m

def engines(e, f0=1, f1=8, F=60, length=1.0, every=2):
    """Jets light up one after another between f0 and f1, then flicker (scale changes every 2 frames)."""
    r = random.Random(3)
    for j, s, k, d in e['jets']:
        f = f0 + (f1 - f0) * r.random(); w = s * .42
        for t in range(1, F + every, every): g = 0 if t < f else min(1.15, (t - f) / 4) if t < f + 5 else 1; v = 1 + .16 * math.sin(t * 2.1 + k * 1.7) + .08 * math.sin(t * 3.7 + k); A.key_obj(j, t, scale=(max(.001, w * g * (1 + .08 * math.sin(t * 2.9 + k))),) * 2 + (max(.001, w * 1.0 * length * g * v),))

def tail(e, F=60, L=9.0, n=70):
    """Long fire + ember trail behind Earth (toward +X), for the fly-past."""
    R = e['R']; r = random.Random(9); root = B.empty('Tail', parent=e['root'])
    for k in range(5):
        o = W.put(_jet_mesh(k % 4), (R * .45, 0, 0), (0, rad(90), 0), (R * (.86 - .13 * k),) * 2 + (R * L / 9 * (1 - .13 * k),), root); o.rotation_mode = 'ZYX'
        for t in range(1, F + 3, 2): A.key_obj(o, t, rot=(0, 90, k * 57 + t * 7), scale=(R * (.86 - .13 * k),) * 2 + (R * L / 9 * (1 - .13 * k) * (1 + .05 * math.sin(t * 1.9 + k * 2)),))
    for k in range(n):
        o = T.sphere(f'emb{k}', R * r.uniform(.008, .03), (0, 0, 0), B.glow(f'LvB{k % 4}', ['#fff0a0', '#ffc21f', '#ff7a12', '#ff3f1c'][k % 4], 1.5), seg=8, ring=6); o.parent = root; a, q, v, ph = r.uniform(0, 6.28), R * r.uniform(.15, .75), R * r.uniform(.16, .3), r.uniform(0, 1)
        for t in range(1, F + 3, 3): x = (ph + t * v / (R * L)) % 1; sp = 1 + 1.2 * x; o.location = (R * (.7 + L * x), math.cos(a) * q * sp, math.sin(a) * q * sp); o.keyframe_insert('location', frame=t); o.scale = (max(.001, math.sin(math.pi * x)),) * 3; o.keyframe_insert('scale', frame=t)
    return root

def moon(loc, R=27.0):
    r = random.Random(4); cr = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.06, .26)) for _ in range(70)]
    def f(d):
        h = .02 * noise.noise(d * 5)
        for c, s in cr: q = (d - c).length / s; h += (-.10 * s * 3 * (1 - q * q) if q < 1 else .05 * s * 3 * max(0, 1 - (q - 1) * 4)) if q < 1.25 else 0
        return h
    o = _sph('Moon', R, 6, f, [W.two('MoonM', '#f0ecff', '#a9a4cc', .10, .9)]); o.location = loc; return o

def ringed(loc, R=70.0, tilt=(24, -18)):
    """Banded gas planet with wide rings."""
    root = B.empty('Ringed', loc, rot=(rad(tilt[0]), rad(tilt[1]), 0)); g = W.mk('GasM'); P = g.tc.outputs['Object']; z = g.math('ADD', g.math('DIVIDE', g.xyz(P)['Z'], R), g.math('MULTIPLY', g.math('SUBTRACT', g.noise(P, 2.2 / R, 4, .8), .5), .22)); c = g.ramp(g.math('ADD', g.math('MULTIPLY', z, .5), .5), [(.08, '#c96a7a'), (.22, '#f7b27a'), (.34, '#ffe0a8'), (.44, '#e0885e'), (.52, '#fff0c8'), (.60, '#d9728a'), (.72, '#ffc98a'), (.88, '#b45a90')], 'LINEAR'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .8; _sph('Gas', R, 6, lambda d: 0, [g.m]).parent = root
    r = random.Random(2)
    for k in range(17):
        a = R * (1.32 + k * .062); w = R * .052 * (1 if k not in (6, 11) else .3); bm = bmesh.new(); p = [[bm.verts.new((math.cos(j * math.tau / 160) * q, math.sin(j * math.tau / 160) * q, 0)) for j in range(160)] for q in (a, a + w)]; [bm.faces.new((p[0][j], p[1][j], p[1][(j + 1) % 160], p[0][(j + 1) % 160])) for j in range(160)]; T.mesh_obj(f'rg{k}', bm, M(f'Ring{k % 5}', ['#ffe3b0', '#e8a98a', '#fff4dc', '#c98fb0', '#f7c98f'][k % 5], .7)).parent = root
    for k in range(150): a, q = r.uniform(0, 6.28), R * r.uniform(1.28, 2.5); W.put(W.K.rock_mesh(k % 6), (math.cos(a) * q, math.sin(a) * q, r.uniform(-.02, .02) * R), (k, k * 2, 0), R * r.uniform(.006, .020), root)
    return root
