"""Kit of quarter 2 (shots 5-8): the baby SOCK, the STORM CASTLE with its gate and KEYHOLE, giant footprints, toy blocks, sleeping guards, my waving scarf.   import kit_q2 as Q
CASTLE  Q.castle() front wall on the plane y = Q.CY, facing -Y, centred on x = 0. Gate 16 wide, 34 high; keyhole: bottom lip z = Q.KZ, 4 m high, front of the brass plate y = Q.PLATE_Y.
        Q.flash(f, k, v): lightning inside the walls (k = 0 left, 1 right, 2 keep) | Q.gate_glow(v) light power in the keyhole.
GUARDS  g = Q.Guard(i): sits asleep left (0) or right (1) of the gate; g.breath(f, b): b = -1 full of air (sucking in) .. +1 blown empty.
SOCK    Q.sock() (open cuff at local x = 0, leg along +X, foot stands up at the far end) with shape key 'lift' on the cuff lip.
ME      Q.me() = W.me with a scarf tail that can wave: Q.wave(c, f, back, side) ; Q.hair(c, f, a).
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise, kdtree
import world as W
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
rad = math.radians; M = W.M; CY = 110.0; KZ = 2.3; PLATE_Y = CY - 2.6; S = {}

# ==================================================================================== cloud-stone meshes
def _append(dst, src, mx=None):
    me = bpy.data.meshes.new('tmp'); src.to_mesh(me); src.free()
    if mx: me.transform(mx)
    dst.from_mesh(me); bpy.data.meshes.remove(me)
def cloudify(bm, r=(1.6, 3.2), k=.42, seed=0, dens=1.0):
    """Turn any smooth closed mesh into frozen cumulus: round lobes stuck to its skin."""
    bm.verts.ensure_lookup_table(); bm.normal_update(); rr = random.Random(seed); vs = bm.verts; area = sum(f.calc_area() for f in bm.faces); n = int(max(6, dens * area / (((r[0] + r[1]) / 2) ** 2 * 1.25))); L = [(vs[rr.randrange(len(vs))].co.copy(), rr.uniform(*r)) for _ in range(n)]; kd = kdtree.KDTree(n)
    for i, (p, _) in enumerate(L): kd.insert(p, i)
    kd.balance(); out = []
    for v in vs:
        b = 0.0
        for p, i, d in kd.find_range(v.co, r[1]):
            q = L[i][1]
            if d < q: b = max(b, math.sqrt(q * q - d * d))
        out.append(v.co + v.normal * (b - r[0] * .5) * k)
    for v, c in zip(vs, out): v.co = c
    return bm
def lathe(prof, seg=64, step=.9, cx=0, cy=0, twist=None):
    """prof = [(radius, z)], resampled every `step` m."""
    pts = []
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        n = max(1, int(math.hypot(r1 - r0, z1 - z0) / step)); pts += [(r0 + (r1 - r0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    pts.append(prof[-1]); bm = bmesh.new(); rows = [[bm.verts.new((cx + max(r, .02) * math.cos(a), cy + max(r, .02) * math.sin(a), z)) for a in [math.tau * k / seg for k in range(seg)]] for r, z in pts]
    for a, b in zip(rows, rows[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(rows[-1]); return bm
def slab(x0, x1, y0, y1, z0, z1, step=1.0, rnd=.8):
    """Box with rounded edges and even grid faces."""
    bm = bmesh.new(); c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); h = Vector((x1 - x0, y1 - y0, z1 - z0)) / 2; n = [max(2, int(2 * q / step)) for q in h]; V_ = {}
    def vert(p):
        key = tuple(round(q, 4) for q in p)
        if key not in V_:
            q = Vector(p); i = Vector([max(-a + rnd, min(a - rnd, b)) for a, b in zip(h, q)]); d = q - i; V_[key] = bm.verts.new(c + i + (d.normalized() * rnd if d.length > 1e-6 else d))
        return V_[key]
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for s in (-1, 1):
            for i in range(n[u]):
                for j in range(n[v]):
                    def P(a, b): p = [0, 0, 0]; p[ax] = s * h[ax]; p[u] = -h[u] + 2 * h[u] * a / n[u]; p[v] = -h[v] + 2 * h[v] * b / n[v]; return vert(p)
                    f = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; bm.faces.new(f if s > 0 else f[::-1])
    return bm
def poly_solid(name, loops, y0, y1, m, bevel=.0, smooth=False):
    """Extruded XZ polygon with holes: loops[0] outline, others holes. Front at y0 (toward -Y)."""
    bm = bmesh.new(); ed = []
    for L in loops: v = [bm.verts.new((x, y0, z)) for x, z in L]; ed += [bm.edges.new((v[i], v[(i + 1) % len(v)])) for i in range(len(v))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=ed); f = list(bm.faces); r = bmesh.ops.extrude_face_region(bm, geom=f); [setattr(v.co, 'y', y1) for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj(name, bm, m)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = rad(40); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.data.shade_smooth()
    return o

# ==================================================================================== STORM MATERIALS
FL = [Vector((-24, CY - 4, 34)), Vector((25, CY - 4, 40)), Vector((2, CY + 16, 66))]
def storm(name='StormIce', top='#b9b2ff', side='#6a58cc', deep='#2c2180', crack='#ffcf6a'):
    """W.cloud_ice in storm colours + lightning that glows INSIDE the cloud (keyed with Q.flash)."""
    if name in B._M: return B._M[name]
    m = W.cloud_ice(name, top, side, deep, crack); g = W.NT.__new__(W.NT); g.m = m; g.N, g.L = m.node_tree.nodes, m.node_tree.links; p = g.p = g.N['Principled BSDF']; P = g.N.new('ShaderNodeNewGeometry').outputs['Position']; tot = None
    for k, c in enumerate(FL):
        d = g.N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; g.L.new(P, d.inputs[0]); d.inputs[1].default_value = c; q = g.math('MULTIPLY', g.rng(d.outputs['Value'], (24, 24, 30)[k], 2), g.val(f'Flash{k}', 0.0)); tot = q if tot is None else g.math('ADD', tot, q)
    ve = g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', g.noise(P, .085, 4, 1.4), .5)), .035, .004); br = g.math('MULTIPLY', tot, g.math('ADD', g.math('MULTIPLY', g.rng(g.noise(P, .11, 2), .30, .62), .34), g.math('MULTIPLY', ve, 1.25))); ec, es = p.inputs['Emission Color'].links[0].from_socket, p.inputs['Emission Strength'].links[0].from_socket
    g.L.new(g.mix(g.rng(br, .02, .10), ec, g.mix(g.rng(br, .30, .85), '#8f6cff', '#eaf6ff')), p.inputs['Emission Color']); g.L.new(g.math('ADD', es, g.math('MULTIPLY', br, T.gain())), p.inputs['Emission Strength']); return m
def flash(f, k, v):
    for n in ('StormIce', 'StormRoof'):
        if n in B._M: W.V.key_val(B._M[n], f'Flash{k}', f, v)
def additive(name, c, k, fn):
    """See-through light: emission k * fn(g) added to what is behind."""
    if name in B._M: return B._M[name]
    g = W.mk(name); em = g.N.new('ShaderNodeEmission'); tr = g.N.new('ShaderNodeBsdfTransparent'); ad = g.N.new('ShaderNodeAddShader'); col, a = fn(g)
    if col is not None: g.L.new(col, em.inputs['Color'])
    else: em.inputs['Color'].default_value = (*B.lin(c), 1)
    g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', a, g.val('Power', 1.0)), k * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], ad.inputs[0]); g.L.new(tr.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def _disc(name, loc, r, m, cam):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1.0); o = T.mesh_obj(name, bm, m); o.location = loc; o.scale = (r,) * 3; o.rotation_euler = (Vector(cam) - Vector(loc)).to_track_quat('Z', 'Y').to_euler(); T.camera_only(o); return o

# ==================================================================================== CASTLE
def _arch(hw, spring, n=20, z0=0.0): return [(-hw, z0)] + [(-hw * math.cos(math.pi * i / n), spring + hw * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(hw, z0)]
def keyhole_loop(grow=0.0, n=30):
    """(x, z) of the keyhole, z from its bottom lip: round head on a flared slot, 4 m high."""
    g = grow; r = 1.28 + g; cz, a = 2.72, .60 + g; t0 = math.asin(a / r); L = [(-1.0 - g, .12 - g), (-.86 - g, 0 - g), (.86 + g, 0 - g), (1.0 + g, .12 - g)]
    return L + [(r * math.sin(t), cz - r * math.cos(t)) for t in [t0 + (math.tau - 2 * t0) * i / n for i in range(n + 1)]]
def _merlons(bm, pts, s, seed):
    for i, (x, y, z, a) in enumerate(pts): q = slab(-s * .5, s * .5, -s * .42, s * .42, -s * .3, s * .95, s * .16, s * .20); cloudify(q, (s * .20, s * .34), .30, seed + i); _append(bm, q, Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z'))
def _tower(bm, roof, x, y, R, h, rh=0, seed=0, z0=-8.0, merl=9):
    q = lathe([(R * 1.22, z0), (R * 1.08, 5), (R, 10), (R, h - 6.5), (R * 1.20, h - 3.2), (R * 1.22, h), (R * .5, h), (.02, h)], 72, .8); cloudify(q, (R * .26, R * .50), .62, seed, 1.0); _append(bm, q, Matrix.Translation((x, y, 0)))
    q = lathe([(R * 1.10, h - 7.4), (R * 1.20, h - 6.9), (R * 1.10, h - 6.4)], 72, .4); _append(bm, q, Matrix.Translation((x, y, 0))); s = R * .52
    _merlons(bm, [(x + math.cos(a) * R * 1.04, y + math.sin(a) * R * 1.04, h, a + math.pi / 2) for a in [math.tau * (i + .5) / merl for i in range(merl)]], s, seed)
    r = random.Random(seed)                                              # cumulus skirts: a heap at the foot, a collar under the crown
    for n, zz, rr, sz in ((8, 1.5, R * 1.12, R * .46), (9, h - 8.2, R * 1.04, R * .24)):
        for i in range(n): a = math.tau * (i + r.uniform(-.2, .2)) / n; q = W.put(W.puff(r.randrange(5), storm()), (x + math.cos(a) * rr, y + math.sin(a) * rr, zz + r.uniform(-.3, .3) * sz), (0, 0, r.uniform(0, 6))); q.scale = Vector((1.15, 1, .85)) * sz * r.uniform(.75, 1.2)
    if rh:
        q = lathe([(R * .80, h), (R * .80, h + 2.6), (R * 1.02, h + 2.8), (R * .74, h + 2.8 + rh * .24), (R * .46, h + 2.8 + rh * .52), (R * .2, h + 2.8 + rh * .8), (.05, h + 2.8 + rh)], 64, .7)
        for v in q.verts:                                                # soft-serve swirl
            t = (v.co.z - h - 2.6) / rh
            if t > 0: a = math.atan2(v.co.y, v.co.x); k = 1 + .10 * abs(math.sin(a * .5 * 3 + t * 11)) ; v.co.x *= k; v.co.y *= k
        cloudify(q, (R * .16, R * .30), .42, seed + 7, .9); _append(roof, q, Matrix.Translation((x, y, 0)))
        G = W.Br(); T.sphere(f'fin{seed}', R * .13, (x, y, h + 3.2 + rh), G, seg=20, ring=12); st = W.star((x, y, h + 3.4 + rh + R * .34), R * .22, '#ffd84a')
def _window(x, y, z, w, h, lit=False, rz=0.0, parent=None):
    e = B.empty(f'win{x:.0f}{z:.0f}', (x, y, z), parent, (0, 0, rad(rz))); L = _arch(w / 2, h - w / 2, 14); Lf = _arch(w / 2 + .22 * w, h - w / 2, 14, -.22 * w)
    fr = poly_solid('wf', [Lf, L], -.9, 1.6, M('StormTrim', '#c9c0ff', .5), .12 * w); fr.parent = e
    if lit:
        g = W.mk('WinGold') if 'WinGold' not in B._M else None
        if g: em = g.N.new('ShaderNodeEmission'); q = g.xyz(g.tc.outputs['Object']); g.L.new(g.ramp(g.math('DIVIDE', q['Z'], h), [(0, '#ff9a2e'), (.45, '#ffc648'), (.9, '#fff0a8')]), em.inputs['Color']); em.inputs['Strength'].default_value = 1.5 * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
        pane = poly_solid('wp', [L], .2, .5, B._M['WinGold']); pane.parent = e; Br = M('StormBar', '#7a4a2e', .6)
        for k in (.36, .68): T.box('wb', (w, .3, .10 * w), (0, 0, h * k), Br).parent = e
        T.box('wb2', (.10 * w, .3, h), (0, 0, h / 2), Br).parent = e
    else: pane = poly_solid('wp', [L], .2, .5, M('StormDark', '#1d1658', .35, emit=.10)); pane.parent = e
    return e
def _pennant(x, y, z, c, F, seed, l=7.0):
    T.cyl('pole', .22, .14, 13, (x, y, z + 6.5), W.Br(), seg=8); nx, nz = 16, 5; bm = bmesh.new(); R = [[bm.verts.new((l * i / nx, 0, (j / nz - .5) * 3.0 * (1 - i / nx * .96))) for j in range(nz + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz): bm.faces.new((R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1]))
    o = T.mesh_obj(f'pen{seed}', bm, M('Penn' + c, c, .8, emit=.12), smooth=True); o.location = (x, y, z + 11); o.rotation_euler = (0, 0, rad(-20)); o.shape_key_add(name='b'); ks = [o.shape_key_add(name=f'w{k}') for k in range(2)]
    for k, s in enumerate(ks):
        for i, v in enumerate(o.data.vertices): u = v.co.x / l; s.data[i].co = v.co + Vector((0, math.sin(u * 7 + k * math.pi / 2) * .9 * u, math.cos(u * 6 + k * math.pi / 2) * .25 * u))
    for f in range(-1, F + 5, 2):
        for k, s in enumerate(ks): s.value = .5 + .5 * math.sin(f * .55 + seed + k * math.pi / 2); s.keyframe_insert('value', frame=f)
    return o
def gate(near=False, power=1.0):
    """Gold-studded giant door with the brass keyhole plate; a real hole goes through, warm light and coloured stars behind it."""
    Y = CY; hw, sp = 8.0, 26.0; arc = lambda x: sp + math.sqrt(max(hw * hw - x * x, 0)); Wd = [W.two('Oak1', '#c9824a', '#a9683a', .8, .75), W.two('Oak2', '#b8743f', '#965830', .8, .75)]; G = W.Br(); hz = 3.4; kz0, kz1 = KZ - .5, KZ + 4.6
    parts = []
    for i in range(8):
        x0, x1 = -hw + i * 2 + .05, -hw + (i + 1) * 2 - .05; top = [(x1 - (x1 - x0) * k / 5, arc(x1 - (x1 - x0) * k / 5)) for k in range(6)]
        if 3 <= i <= 4: parts += [poly_solid('pk', [[(x0, 0), (x1, 0), (x1, kz0), (x0, kz0)]], Y - 2.0, Y - .8, Wd[i % 2], .10), poly_solid('pk', [[(x0, kz1), (x1, kz1)] + top], Y - 2.0, Y - .8, Wd[i % 2], .10)]
        else: parts.append(poly_solid('pk', [[(x0, 0), (x1, 0)] + top], Y - 2.0, Y - .8, Wd[i % 2], .10))
    parts.append(poly_solid('pkb', [_arch(hw - .05, sp), [(-2.05, kz0 + .05), (2.05, kz0 + .05), (2.05, kz1 - .05), (-2.05, kz1 - .05)]], Y - .86, Y - .70, M('OakGap', '#7a4630' if S.get('close') else '#4a2a1c', .9)))      # dark board behind the gaps
    for z in (11.5, 19.0, 26.5):                                         # gold bands with studs
        parts.append(B.rbox('bnd', (15.6, .5, 1.3), (0, Y - 2.1, z), M('GateBand', '#e0a83a', .35, .5), None, .15)); parts += [T.sphere('std', .46, (x, Y - 2.4, z), G, (1, .7, 1), 16, 10) for x in (-7, -5, -3, -1, 1, 3, 5, 7)]
    parts += [T.sphere('std', .34, (x, Y - 2.05, z), G, (1, .7, 1), 14, 8) for x in (-7, -5, -3, 3, 5, 7) for z in (3.4, 7.4, 15.2, 22.8)]
    for s in (-1, 1): parts += [T.tube('rng', [(s * 4.6 + 1.25 * math.sin(a), Y - 2.7, 13.6 - 1.25 + 1.25 * math.cos(a)) for a in [math.tau * k / 24 for k in range(25)]], .20, G), T.sphere('rb', .5, (s * 4.6, Y - 2.6, 13.7), G, (1, .8, 1), 16, 10)]
    W.put(W.join([_bake(o) for o in parts], 'GateDoor'), (0, 0, 0))
    # brass plate with the hole
    poly_solid('KeyBack', [[(-2.15, KZ - .75), (2.15, KZ - .75), (2.15, KZ + 4.85), (-2.15, KZ + 4.85)], [(x, z + KZ) for x, z in keyhole_loop(.10)]], Y - 1.95, Y - .7, M('Brass2', '#f7b52e', .26, .45))
    pl = [(2.35 * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), 2.05 + 3.0 * math.copysign(abs(math.sin(t)) ** .62, math.sin(t))) for t in [math.tau * k / 56 for k in range(56)]]; up = lambda L: [(x, z + KZ) for x, z in L]
    poly_solid('KeyPlate', [up(pl), up(keyhole_loop(.10))], PLATE_Y, Y - 1.9, M('Brass2', '#f7b52e', .26, .45), .12); poly_solid('KeyRim', [up(keyhole_loop(.34)), up(keyhole_loop(.0))], PLATE_Y - .22, PLATE_Y + .2, M('BrassRim', '#ffd76a', .22, .4), .09)
    lp = [(2.0 * math.cos(t) , 2.05 + 2.62 * math.sin(t)) for t in [math.tau * k / 12 for k in range(12)]]
    for k, (x, z) in enumerate(((-1.85, -.15), (1.85, -.15), (-1.95, 4.1), (1.95, 4.1), (-2.02, 2.0), (2.02, 2.0))): T.sphere(f'riv{k}', .20, (x, PLATE_Y - .02, z + KZ), M('BrassRim', '#ffd76a', .22, .4), (1, .65, 1), 18, 12)
    # tunnel: gold walls that glow more the deeper they are
    L = up(keyhole_loop(-.025)); bm = bmesh.new(); D = [0, .8, 1.8, 3.0, 4.4]; cl = S.get('close'); rows = ([[bm.verts.new((x, PLATE_Y + .01, z)) for x, z in up(keyhole_loop(.12))]] if cl else []) + [[bm.verts.new((x, PLATE_Y + (.03 if cl else .06) + d, z)) for x, z in L] for d in D]      # close-up (shot 08): first ring is buried in the rim, no dark gap
    for a, b in zip(rows, rows[1:]):
        for i in range(len(L)): j = (i + 1) % len(L); bm.faces.new((a[i], a[j], b[j], b[i]))
    g = W.mk('KeyTunnel'); d = g.math('SUBTRACT', g.xyz(g.g.outputs['Position'])['Y'], PLATE_Y); g.p.inputs['Base Color'].default_value = (*B.lin('#e09a2a'), 1); g.L.new(g.ramp(g.math('DIVIDE', d, 4.4), [(0, '#c8701c'), (.4, '#ffa22e'), (1, '#ffe27a')]), g.p.inputs['Emission Color']); g.L.new(g.rng(d, 0, 4.4, .10 * T.gain(), 1.1 * T.gain()), g.p.inputs['Emission Strength']); T.mesh_obj('KeyTunnel', bm, g.m)
    g = W.mk('KeyGlow'); em = g.N.new('ShaderNodeEmission'); q = g.xyz(g.g.outputs['Position']); dz = g.math('SUBTRACT', q['Z'], KZ + 2.3); r = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', dz, dz))); nz = g.noise(g.g.outputs['Position'], .8, 2); g.L.new(g.ramp(g.math('ADD', g.math('DIVIDE', r, 4.2), g.math('MULTIPLY', g.math('SUBTRACT', nz, .5), .25)), [(0, '#fff3b0'), (.30, '#ffd34a'), (.55, '#ff9a3a'), (.80, '#ff6aa8'), (1, '#8a5cf0')]), em.inputs['Color']); em.inputs['Strength'].default_value = 1.35 * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
    o = T.box('KeyGlowBack', (9, .1, 9), (0, PLATE_Y + 7.0, KZ + 2.3), g.m); o.visible_shadow = False
    for k, (x, z, d, c, s_) in enumerate(((-.62, 3.3, 5.0, '#5fe0ff', .30), (.55, 2.5, 5.4, '#ff7ac8', .26), (-.25, 1.3, 4.8, '#8fff9a', .22), (.62, 3.75, 6.0, '#b79bff', .28), (.30, .7, 5.6, '#ffffff', .18), (-.8, 2.2, 6.2, '#ff7ac8', .2))): S.setdefault('kstars', []).append(W.star((x, PLATE_Y + d, KZ + z), s_, c))
    S['keylight'] = W.light('KeyL', (0, PLATE_Y - 1.0, KZ + 2.4), 900 * power, '#ffc252', .8)
def _bake(o):
    """Apply modifiers so W.join keeps the bevels."""
    if o.type != 'MESH' or not o.modifiers: return o
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = W.put(me, o.location, o.rotation_euler, tuple(o.scale)); bpy.data.objects.remove(o); return q
def castle(F, cam=(0, 0, 4), power=1.0, back=True, wisps=True):
    """Whole storm-cloud castle. cam = where the lens is (window glow turns to it)."""
    St, Rf = storm(), storm('StormRoof', '#5f8cff', '#3450c4', '#1a2278', '#7fe6ff'); Y = CY; bm, rf = bmesh.new(), bmesh.new()
    for x0, x1, z0, z1, sd in ((-36, -8.6, -6, 44, 1), (8.6, 36, -6, 44, 2), (-9.5, 9.5, 35.2, 44, 3)): _append(bm, cloudify(slab(x0, x1, Y - .6, Y + 7, z0, z1, .8, 1.0), (1.9, 3.6), .60, sd, 1.0))
    for sd, x0, x1 in ((4, -36, -9), (5, 9, 36)): _append(bm, cloudify(slab(x0, x1, Y - 2.4, Y + 1, -4, 5.5, 1.0, 1.2), (1.2, 2.4), .40, sd))       # plinth
    _append(bm, cloudify(slab(-36, 36, Y - 1.8, Y + 7.6, 42.2, 45.0, .8, 1.0), (.9, 1.5), .30, 6))                                              # cornice
    _merlons(bm, [(x, Y - .1, 45, 0) for x in [-15.0 + 5.0 * i for i in range(7)] + [-32.5, 32.5]], 3.1, 40)
    for i in range(17):                                                  # arch of round cloud stones round the gate
        t = i / 16
        if t < .36: s, a = -1, None; x, z = -9.9, 1.6 + t / .36 * 24
        elif t > .64: x, z = 9.9, 1.6 + (1 - t) / .36 * 24
        else: q = math.pi * (t - .36) / .28; x, z = -9.9 * math.cos(q), 26 + 9.9 * math.sin(q)
        an = 0 if t < .36 or t > .64 else math.pi * (t - .36) / .28 - math.pi / 2
        q = slab(-1.75, 1.75, -1.9, 1.9, -1.75, 1.75, .45, .7); cloudify(q, (.7, 1.2), .30, 60 + i); _append(bm, q, Matrix.Translation((x, Y - 2.0, z)) @ Matrix.Rotation(an, 4, 'Y'))
    for x, y, R, h, rh, sd in ((-22, Y + 1, 7.6, 60, 20, 11), (22, Y + 1, 7.6, 57, 20, 12), (-37, Y + 7, 6.4, 50, 17, 13), (37, Y + 7, 6.4, 53, 17, 14), (0, Y + 22, 10.5, 82, 27, 15)) + (((-15, Y + 26, 6.2, 66, 17, 16), (15.5, Y + 28, 6.2, 70, 17, 17)) if back else ()): _tower(bm, rf, x, y, R, h, rh, sd)
    T.mesh_obj('StormCastle', bm, St, smooth=True).data.shade_smooth(); T.mesh_obj('StormRoofs', rf, Rf, smooth=True).data.shade_smooth()
    _window(0, Y + 9.0, 59.5, 7.0, 13.5, True); fill('WinL', (0, Y + 5, 66), 6500, '#ffb84a', 2)
    S['winhalo'] = _disc('WinHalo', (0, Y + 7.6, 66), 18, additive('WinHaloM', '#ffb03a', .55, lambda g: (None, (lambda q: g.math('POWER', g.math('MAXIMUM', g.math('SUBTRACT', 1.0, g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Y'], q['Y'])))), 0.0), 2.4))(g.xyz(g.tc.outputs['Object'])))), cam)
    for x, z in ((-22, 44), (-22, 30), (22, 41), (22, 27)): _window(x, Y - 8.9, z, 3.4, 7.2)
    for x, z in ((-37, 36), (37, 38)): _window(x, Y - 1.0, z, 2.9, 6.0)
    for k, (x, y, z, c) in enumerate(((-12.6, Y + 2, 45, '#ff5a7a'), (12.6, Y + 2, 45, '#ffb03a'))): _pennant(x, y, z + 2, c, F, k)
    gate(power=power)
    r = random.Random(8)                                                 # storm heaps along the foot of the wall and on the battlements
    for i in range(16):
        u = -34 + i * 68 / 15
        if abs(u) > 13.5: q = W.put(W.puff(i, St), (u, Y - 3.4 + r.uniform(-1, 1), r.uniform(.5, 2.5)), (0, 0, r.uniform(0, 6))); q.scale = Vector((1.3, 1, .9)) * r.uniform(2.2, 4.0)
    for sx in (-1, 1):
        T.tube(f'larm{sx}', [(sx * 12.6, Y - 3, 25.5), (sx * 12.6, Y - 6.2, 26.6), (sx * 12.6, Y - 6.2, 25.0)], .22, W.Br()); W.star((sx * 12.6, Y - 6.2, 22.6), 2.1, '#ffc84a'); fill(f'lan{sx}', (sx * 12.6, Y - 8.6, 22.4), 5200, '#ffb04a', 1.2)
    if wisps:                                                            # storm scraps drift round the towers
        r = random.Random(4)
        for k in range(9):
            a0 = r.uniform(-.5, 3.6); R = r.uniform(38, 50); z = r.uniform(50, 88); q = W.put(W.puff(k, St), (0, 0, 0)); sz = r.uniform(3.0, 5.6); q.scale = (sz * 1.35, sz, sz * .85)
            for f in (1, F + 3): a = a0 + f * .006; q.location = (math.cos(a) * R, Y + 14 + math.sin(a) * R * .55, z); q.keyframe_insert('location', frame=f)
def bolt(pts, r=.35, c='#e9dcff', seed=0, name='Bolt'):
    """Jagged lightning; hidden until keyed with B.show-like scale (see shot 6)."""
    rr = random.Random(seed); P = [Vector(p) for p in pts]; out = [P[0]]
    for a, b in zip(P, P[1:]):
        for i in range(1, 6): out.append(a.lerp(b, i / 6) + Vector((rr.uniform(-1, 1), 0, rr.uniform(-1, 1))) * (b - a).length * .09)
        out.append(b)
    o = T.tube(name, out, r, B.glow('BoltGlow', c, 2.2)); o.data.splines[0].type = 'POLY'; return o

# ==================================================================================== TOYS + FOOTPRINTS
TOY = ['#ff9ec4', '#8fe3c8', '#ffe08a', '#9cc8ff', '#c9a8ff', '#ffb58a']
def toy_block(loc, s=6.0, k=0, rot=(0, 0, 0)):
    """Giant wooden baby block: pastel cube, raised frame on every side, a simple shape (never a letter) in the middle."""
    e = B.empty(f'toy{len(bpy.data.objects)}', loc, None, tuple(rad(a) for a in rot)); c, c2 = TOY[k % 6], TOY[(k + 2) % 6]; ma, mb = M('Toy' + c, c, .55), M('Toy' + c2, c2, .5); Cr = M('ToyCream', '#fff3dc', .6); B.rbox('tb', (s, s, s), (0, 0, 0), Cr, e, s * .07)
    for n, R in enumerate(((0, 0, 0), (0, 0, 90), (0, 0, 180), (0, 0, 270), (90, 0, 0), (-90, 0, 0))):
        q = B.empty('tf', (0, 0, 0), e, tuple(rad(a) for a in R)); h = s * .5; fr = poly_solid('fr', [[(-h * .94, -h * .94), (h * .94, -h * .94), (h * .94, h * .94), (-h * .94, h * .94)], [(-h * .72, -h * .72), (-h * .72, h * .72), (h * .72, h * .72), (h * .72, -h * .72)]], -h - s * .035, -h + .05, ma, s * .02); fr.parent = q
        if (n + k) % 3 == 0: L = [(h * .52 * math.sin(a) * (1 if i % 2 == 0 else .5), h * .52 * math.cos(a) * (1 if i % 2 == 0 else .5)) for i, a in enumerate([math.pi * j / 5 for j in range(10)])]
        elif (n + k) % 3 == 1: L = [(h * .46 * math.sin(a), h * .46 * math.cos(a)) for a in [math.tau * j / 32 for j in range(32)]]
        else: L = [(h * .030 * 16 * math.sin(a) ** 3, h * .030 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) + h * .04) for a in [math.tau * j / 40 for j in range(40)]]
        poly_solid('sh', [L], -h - s * .035, -h + .05, mb, s * .015).parent = q
    return e
def ball(loc, R=3.0, rot=(20, 0, 30), c='#59d6c4'):
    """Rubber toy ball: mint with raised yellow stars all over (NOT a striped beach ball)."""
    e = B.empty('toyball', loc, None, tuple(rad(a) for a in rot)); o = T.sphere('tbl', R, (0, 0, 0), M('ToyBall', c, .3), seg=56, ring=32); o.parent = e; p = (1 + 5 ** .5) / 2
    for v in [Vector(q) for a in (-1, 1) for b in (-p, p) for q in ((0, a, b), (a, b, 0), (b, 0, a))]:
        st = poly_solid('bs', [[(R * .26 * math.sin(a) * (1 if i % 2 == 0 else .5), R * .26 * math.cos(a) * (1 if i % 2 == 0 else .5)) for i, a in enumerate([math.pi * j / 5 for j in range(10)])]], -R * 1.015, -R * .9, M('ToyStar', '#ffd84a', .4), R * .015); st.parent = e; st.rotation_euler = v.to_track_quat('-Y', 'Z').to_euler()
    return e
def foot_loops(s=4.6, left=True):
    """Outline of a bare foot, heel at y = 0, toes to +Y, as (centre, [points]) loops: sole + 5 toes. s = length."""
    m = -1 if left else 1; out = []                                      # big toe on the inner side
    key = [(0, 0), (.12, .035), (.155, .15), (.135, .30), (.15, .44), (.205, .57), (.215, .69), (.15, .785), (0, .81), (-.14, .775), (-.21, .67), (-.195, .55), (-.155, .43), (-.135, .30), (-.145, .15), (-.105, .035)]
    n = len(key); L = []
    for i in range(n):                                                   # Catmull-Rom
        p = [Vector((*key[(i + j) % n], 0)) for j in (-1, 0, 1, 2)]
        for q in range(5): t = q / 5; L.append(.5 * ((2 * p[1]) + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3))
    out.append((Vector((0, .4, 0)), L))
    for x, y, r in ((-.200, .905, .080), (-.050, .975, .060), (.075, .965, .053), (.178, .912, .049), (.252, .835, .045)): out.append((Vector((x, y, 0)), [Vector((x + math.sin(a) * r, y + math.cos(a) * r * 1.05, 0)) for a in [-math.tau * k / 24 for k in range(24)]]))
    return [(Vector((c.x * m * s, c.y * s, 0)), [Vector((p.x * m * s, p.y * s, 0)) for p in L]) for c, L in out]
PRINTS, _FT = [], {}
def _bowl(t, dp): return -dp * (1 - min(1.0, t) ** 5)
def _foot_table(s, left):
    k = (round(s, 3), left)
    if k not in _FT:
        _FT[k] = []
        for c, L in foot_loops(s, left):
            q = sorted((math.atan2(p.y - c.y, p.x - c.x), math.hypot(p.x - c.x, p.y - c.y)) for p in L); R = []
            for i in range(72):
                a = -math.pi + math.tau * i / 72; R.append(min(q, key=lambda e: abs((e[0] - a + math.pi) % math.tau - math.pi))[1])
            _FT[k].append((c, R, .75 if len(L) < 30 else 1.0))
    return _FT[k]
def print_dent(x, y):
    """How far the cloud ground is pushed down at (x, y) by Q.PRINTS: it follows the bowls a little lower, so nothing pokes through."""
    d = 0.0
    for px, py, rz, s, left in PRINTS:
        dx, dy = x - px, y - py
        if abs(dx) > s * .6 or not -.6 * s < dy < s * 1.3: continue
        c, sn = math.cos(-rz), math.sin(-rz); u, v = dx * c - dy * sn, dx * sn + dy * c
        for ce, R, k in _foot_table(s, left):
            r = math.hypot(u - ce.x, v - ce.y); t = r / R[int((math.atan2(v - ce.y, u - ce.x) + math.pi) / math.tau * 72 + .5) % 72]
            if t < 1.03: d = max(d, -_bowl(t, DEPTH * k) + .50 * W.sm(1.03, .84, t))
    return d
DEPTH = .80
def print_mesh(px, py, rz, s, left):
    """One pressed footprint: smooth ice-blue bowls with a glowing rim, lying in the hole of the ground."""
    g = None
    if 'PrintIce' not in B._M:
        g = W.mk('PrintIce'); at = g.N.new('ShaderNodeAttribute'); at.attribute_name = 'ring'; r = at.outputs['Fac']; g.L.new(g.ramp(r, [(0, '#6f86ff'), (.6, '#4f63e6'), (.88, '#5f8cf0'), (1, '#e6e2ff')]), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .35; g.p.inputs['Coat Weight'].default_value = .4; g.L.new(g.ramp(r, [(0, '#2f5cff'), (.8, '#2f8cff'), (.97, '#7ff0ff')]), g.p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', g.rng(r, .86, .97), g.rng(r, 1.09, 1.02)), g.math('MULTIPLY', g.rng(r, 1.0, .1), .14)), .95 * T.gain()), g.p.inputs['Emission Strength']); T.add_haze(g.N, g.L, g.p)
    bm = bmesh.new(); la = bm.verts.layers.float.new('ring'); R = Matrix.Rotation(rz, 4, 'Z')
    for c, L in foot_loops(s, left):
        toe = len(L) < 30; dp = DEPTH * (.75 if toe else 1); prof = [(q, _bowl(q, dp)) for q in (.2, .4, .55, .68, .78, .86, .92, .965)] + [(1.0, .03), (1.05, .11), (1.10, .10), (1.15, .0), (1.17, -.30)]; rows = []
        for t, z in prof:
            row = []; t = 1 + (t - 1) * .75 if toe and t > 1 else t
            for p in L: q = R @ (c + (p - c) * t); v = bm.verts.new((px + q.x, py + q.y, z + W.cz0(px + q.x, py + q.y) if hasattr(W, 'cz0') else z)); v[la] = min(t, 1.2); row.append(v)
            rows.append(row)
        q = R @ c; v0 = bm.verts.new((px + q.x, py + q.y, -dp)); n = len(L)
        for i in range(n): bm.faces.new((v0, rows[0][i], rows[0][(i + 1) % n]))
        for a, b in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return T.mesh_obj('Print', bm, B._M['PrintIce'], smooth=True)
def set_prints(lst):
    """lst = [(x, y, rz deg, size, left)]. Call BEFORE W.cloudland: patches W.cz so the ground gives way."""
    PRINTS[:] = [(x, y, rad(r), s, l) for x, y, r, s, l in lst]
    if not hasattr(W, 'cz0'): W.cz0 = W.cz; W.cz = lambda x, y, *a, **k: W.cz0(x, y, *a, **k) - print_dent(x, y)
    return [print_mesh(*p) for p in PRINTS]

# ==================================================================================== ME: scarf that waves, hair that flies
def me(name='me'):
    c = W.me(name, scarf_=False); U = c.U; W.scarf(c, tail=False); col = W.two('Scarf#ff3f55', '#ff3f55', '#ff3f55', 9, .9); Wh = M('ScarfW', '#fff3dc', .9); p = c.pelvis; J = []; loc = Vector((.42 * U, -.70 * U, 2.0 * U)); l = .27 * U
    for k in range(6): e = B.empty(f'{name}sj{k}', loc, p); B.rbox(f'{name}st_{k}', ((.42 - .012 * k) * U, .15 * U, l * 1.22), (0, 0, -l / 2), Wh if k in (2, 4) else col, e, .05 * U); J.append(e); p = e; loc = Vector((0, 0, -l))
    c.scarf = J; c.tufts = [(o, o.rotation_euler.copy(), o.location.copy()) for o in c.head.children if 'tuft' in o.name or 'fringe' in o.name]; wave(c, None, 0, 0); return c
def wave(c, f, lift=0.0, side=0.0, flap=0.0, ph=0.0):
    """Scarf tail: lift 0 hangs, 90 flies straight out in FRONT of the chest, -150.. over the shoulder to the back; side = degrees to my left; flap = ripple size."""
    for k, e in enumerate(c.scarf):
        a = (lift * (.55 if k == 0 else .16 if k < 3 else .04)) + flap * math.sin(ph + k * 1.1) * (.4 + .2 * k); b = side * (.5 if k == 0 else .12) + flap * .5 * math.cos(ph * .8 + k); e.rotation_euler = (rad(-a), rad(-b), 0)
        if k == 0:                                                       # knot slides over the shoulder when the tail streams to the back
            q = W.sm(-15, -60, lift); U = c.U; e.location = (.42 * U, (-.70 + 1.36 * q) * U, (2.0 + .22 * math.sin(q * math.pi) + .08 * q) * U)
            if f is not None: e.keyframe_insert('location', frame=f)
        if f is not None: e.keyframe_insert('rotation_euler', frame=f)
def hair(c, f, a=0.0, side=0.0):
    """Tufts lean: a > 0 blown to the front of my face, < 0 swept to the back (degrees)."""
    for i, (o, r, l) in enumerate(c.tufts):
        k = 1 + .15 * math.sin(i * 2.1); o.rotation_euler = (r.x + rad(a * k), r.y + rad(side * k), r.z) if 'fringe' in o.name else (r.x * .4 + rad(a * k), r.y * .4 + rad(side * k), r.z * .3); o.location = l + Vector((0, -a / 90 * .10, 0)) * c.U
        if f is not None: o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('location', frame=f)

# ==================================================================================== THE BABY SOCK (11 m)
def _path(k, P):
    """Catmull-Rom point + tangent at k in 0..len(P)-1."""
    i = min(int(k), len(P) - 2); t = k - i; g = lambda j: P[max(0, min(len(P) - 1, j))]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), (.5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * t + 3 * (3 * b - a - 3 * c + d) * t * t)).normalized()
LIFT = .56
def _sock_mat():
    g = W.mk('SockKnit'); p = g.p; uv = g.N.new('ShaderNodeUVMap'); uv.uv_map = 'knit'; q = g.xyz(uv.outputs[0]); u, v = q['X'], q['Y']; at = g.N.new('ShaderNodeAttribute'); at.attribute_name = 'patch'; pa = at.outputs['Fac']
    fv = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('DIVIDE', v, .20)), .5)); ph = g.math('ADD', g.math('DIVIDE', u, .17), g.math('MULTIPLY', fv, 1.5)); fu = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', ph), .5)); h = g.math('MULTIPLY', g.rng(fu, .5, .12), g.rng(fv, .50, .34)); h = g.math('MULTIPLY', h, g.rng(fv, .02, .12, .55, 1))
    st = g.math('FRACT', g.math('DIVIDE', g.math('ADD', u, .02), 1.56)); red = g.math('MULTIPLY', g.rng(st, .495, .505), g.rng(st, .999, .990)); c = g.mix(red, '#fff6ec', '#ff4462'); c = g.mix(g.rng(pa, .49, .51), c, '#ffd23a'); at2 = g.N.new('ShaderNodeAttribute'); at2.attribute_name = 'cuff'; c = g.mix(g.rng(at2.outputs['Fac'], .45, .55), c, '#ff4462')
    c = g.mix(g.rng(h, .55, 0, 0, .75), c, '#b0709c', 'MULTIPLY'); fz = g.noise(g.tc.outputs['Object'], 9, 4); c = g.mix(g.rng(fz, .5, .75, 0, .16), c, '#ffffff'); g.L.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .95; p.inputs['Specular IOR Level'].default_value = .15; p.inputs['Sheen Weight'].default_value = .35
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .75; b.inputs['Distance'].default_value = .07; g.L.new(g.math('ADD', h, g.math('MULTIPLY', fz, .25)), b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .16 * T.gain(); T.add_haze(g.N, g.L, p); return g.m
def sock(loc=(0, 0, 0), rz=0.0, F=39):
    """The missing baby sock on its back: cuff mouth at local x = 0 (upper lip z ~1.2, + Q.LIFT when 'lift' = 1), leg along +X, foot standing 5.4 m high at x 7. Loose thread waves at the cuff. Returns the root."""
    e = B.empty('Sock', loc, None, (0, 0, rad(rz))); P = [Vector(p) for p in ((0, 0, .95), (2.0, 0, 1.0), (4.0, 0, 1.08), (5.7, 0, 1.22), (6.75, 0, 1.85), (7.12, 0, 3.1), (7.02, 0, 4.3), (6.62, 0, 5.35))]; N_ = 150; SG = 176; bm = bmesh.new(); la, lc, ll = (bm.verts.layers.float.new(n) for n in ('patch', 'cuff', 'lift')); uvl = bm.loops.layers.uv.new('knit'); rows = []; U_ = []
    # rings: (path k, radial offset, inside?) : inner lining first, over the lip, then the outside
    pl = [_path(k * (len(P) - 1) / 400, P)[0] for k in range(401)]; cum = [0.0]
    for a, b in zip(pl, pl[1:]): cum.append(cum[-1] + (b - a).length)
    L = cum[-1]; k_at = lambda s_: next((i for i, q in enumerate(cum) if q >= s_), 400) * (len(P) - 1) / 400
    rings = [(d, -.17, 1) for d in (3.2, 2.4, 1.7, 1.1, .6, .25)] + [(.06, -.13, 1), (-.04, -.02, 1), (-.06, .10, 1), (0, .20, 1), (.10, .25, 1)] + [(.1 + .1 * i, .25, 1) for i in range(1, 14)] + [(1.50, .20, 1), (1.54, .08, 1), (1.54, 0, 0)] + [(1.54 + (L - 1.54) * i / N_, 0, 0) for i in range(1, N_ + 1)]
    for d, off, cf in rings:
        s_ = max(0.0, d); C, tn = _path(k_at(s_), P); C = C + tn * min(0.0, d); up = Vector((0, 1, 0)).cross(tn) * -1; up = up if (up.z > 0 or tn.z > .5) else up; row = []; t = s_ / L; w = 1.52 - .10 * W.sm(3, 6, s_) + .10 * W.sm(8, 9.6, s_); h = .98 + .10 * W.sm(3, 6.4, s_); end = max(0.0, (s_ - (L - 1.45)) / 1.45); cap = math.sqrt(max(0.0, 1 - end ** 2.3)) if end else 1.0
        for k in range(SG):
            a = math.tau * k / SG; ca, sa = math.cos(a), math.sin(a); rib = (.055 * (1 if math.cos(a * 44) > 0 else -1) * min(1, abs(math.cos(a * 44)) * 2.2)) if cf and off > .1 else 0.0; o_ = off + rib; y = (w * math.copysign(abs(sa) ** .92, sa)) * cap + sa * o_ * cap; z = (h * ca) * cap + ca * o_ * cap; back = max(0.0, -ca); heel = math.exp(-((s_ - 6.35) / 1.0) ** 2)
            z -= .62 * heel * back ** 1.5; wr = .085 * math.sin(s_ * 6.4 + .8 * math.sin(a * 2)) * (math.exp(-((s_ - 5.9) / 1.15) ** 2)) * max(0, ca * .8 + .35) + .035 * math.sin(s_ * 3.1 + a * 2) * W.sm(1.6, 2.6, s_); z += wr * ca; y += wr * sa * .6
            p = C + up * z + Vector((0, y, 0)); lf = max(0.0, 1 - s_ / 3.0) ** 1.4; topw = W.sm(-.35, 1.0, ca); p.z -= lf * topw * .98; p.z += .06 * math.sin(a * 3 + 1) * lf; v = bm.verts.new(p); pt = math.exp(-((s_ - 6.35) / 1.02) ** 2 * (1.0 if back > .02 else 9)) * W.sm(-.30, .55, back * 1.2 - abs(sa) * .25); v[la] = max(min(1, pt * 1.15) if back > 0 else 0, W.sm(L - 1.66, L - 1.52, s_)); v[lc] = 1.0 if cf else 0.0; v[ll] = lf * topw; row.append(v)
        rows.append(row); U_.append(s_ if not cf else s_)
    for i in range(len(rows) - 1):
        for k in range(SG):
            j = (k + 1) % SG; f = bm.faces.new((rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k])); f.smooth = True
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))): lp[uvl].uv = (U_[ii], kk / SG * 8.0)
    tip = bm.verts.new(sum((v.co for v in rows[-1]), Vector()) / SG + _path(len(P) - 1, P)[1] * .02); tip[la] = 1.0
    for k in range(SG): f = bm.faces.new((rows[-1][k], rows[-1][(k + 1) % SG], tip)); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); lifts = [v[ll] for v in bm.verts]; o = T.mesh_obj('SockMesh', bm, _sock_mat(), smooth=True); o.parent = e; o.shape_key_add(name='b'); sk = o.shape_key_add(name='lift')
    for v, l in zip(o.data.vertices, lifts): sk.data[v.index].co = v.co + Vector((-.10 * l, 0, LIFT * l))
    S['sock'], S['lift'] = o, sk; sk.value = 0
    n = 44; bt = bmesh.new(); rr = []                                    # loose thread at the cuff
    for i in range(n + 1):
        t = i / n; c = Vector((-.05 - .30 * math.sin(t * 5) - .9 * t, -1.62 - .55 * t - .28 * math.sin(t * 9), 1.05 + .95 * math.sin(t * 2.6) + .5 * t)); rr.append([bt.verts.new(c + Vector((math.cos(a) * .036, 0, math.sin(a) * .036)).lerp(Vector((0, math.cos(a) * .036, math.sin(a) * .036)), .5)) for a in [math.tau * k / 6 for k in range(6)]])
    for a, b in zip(rr, rr[1:]):
        for k in range(6): bt.faces.new((a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]))
    bt.faces.new(rr[-1]); th = T.mesh_obj('SockThread', bt, M('SockRed', '#ff4462', .9), smooth=True); th.parent = e; th.shape_key_add(name='b'); ks = [th.shape_key_add(name=f'w{k}') for k in range(2)]
    for k, q in enumerate(ks):
        for i, v in enumerate(th.data.vertices): t = (i // 6) / n; q.data[i].co = v.co + Vector((.30 * math.cos(t * 6 + k * math.pi / 2), .45 * math.sin(t * 5 + k * math.pi / 2), .22 * math.cos(t * 7 + k * math.pi / 2))) * t ** 1.2
    for f in range(-1, F + 5, 2):
        for k, q in enumerate(ks): q.value = .5 + .5 * math.sin(f * .42 + k * math.pi / 2); q.keyframe_insert('value', frame=f)
    return e
def bus(loc, rz=0.0, tilt=(0, 0)):
    """Round yellow toy bus, frozen stiff: snow on the roof, icicles, no writing. 10.5 m long, front to -X (local)."""
    e = B.empty('Bus', loc, None, (rad(tilt[0]), rad(tilt[1]), rad(rz))); Y_ = M('BusY', '#ffc21f', .35); Wt = M('BusW', '#fff3dc', .5); K = M('BusK', '#2a2540', .6); Gl = M('BusGlass', '#8fd8ff', .08, emit=.18); Rd = M('BusRed', '#ff4f5f', .4); Ice = W.ice_mat(); Sn = M('BusSnow', '#eef2ff', .8)
    B.rbox('b', (10.5, 2.9, 2.0), (0, 0, 1.55), Y_, e, .35, seg=5); B.rbox('b2', (10.2, 2.74, 1.35), (.05, 0, 2.95), Wt, e, .35, seg=5); B.rbox('b3', (10.1, 2.7, .55), (.05, 0, 3.72), Y_, e, .25, seg=4); B.rbox('st', (10.56, 2.96, .22), (0, 0, 1.55), Rd, e, .08)
    for sy in (-1, 1):
        for k in range(6): B.rbox('w', (1.22, .12, .95), (-3.9 + k * 1.52, sy * 1.36, 2.95), Gl, e, .05)
        for x in (-3.3, 3.2): T.cyl('wh', .62, .62, .5, (x, sy * 1.30, .55), K, seg=28, rot=(rad(90), 0, 0)).parent = e; T.cyl('wc', .30, .30, .56, (x, sy * 1.31, .55), Wt, seg=20, rot=(rad(90), 0, 0)).parent = e
        T.sphere('hl', .26, (-5.22, sy * .95, 1.35), B.glow('BusLamp', '#fff0b0', 2.0), (.5, 1, 1), 16, 10).parent = e
    B.rbox('ws', (.12, 2.3, 1.05), (-5.05, 0, 2.95), Gl, e, .05); B.rbox('bp', (.3, 2.9, .32), (-5.25, 0, .72), Wt, e, .1); r = random.Random(3)
    for k in range(9): q = W.put(W.puff(k, W.cloud_ice()), (-4.4 + k * 1.1, r.uniform(-.5, .5), 3.95), (0, 0, k), 1, e); q.scale = (.95, 1.0, .30)
    ic = [T.cyl('i', r.uniform(.05, .10), .01, (l := r.uniform(.4, 1.1)), (-4.8 + k * .40, sy * 1.33, 3.58 - l / 2), Ice, seg=7, rot=(math.pi, 0, 0)) for sy in (-1, 1) for k in range(25)]; W.put(W.join(ic, 'BusIce'), (0, 0, 0), parent=e); return e

# ==================================================================================== ACTING: arms that reach a point
def _hand(c, sd, a, bend):
    """Hand centre in pelvis space for arm angles a = (fwd, out, twist) and elbow bend (pure maths, no depsgraph)."""
    sx = 1 if sd == 'L' else -1; U = c.U; R = Euler((rad(-a[0]), rad(-sx * a[1]), rad(sx * a[2]))).to_matrix(); return c.sh[sd].location + R @ (Vector((0, 0, -.75 * U)) + Euler((rad(-bend), 0, 0)).to_matrix() @ Vector((0, 0, -.88 * U)))
def ik(c, sd, target, start=(70, 5, 0), bend=40, lim=((-60, 190), (-60, 170), (-70, 70), (0, 140))):
    """Turn arm `sd` so its hand lands on the world point `target` (nearest possible). Root and pelvis must be set. Returns (miss, angles)."""
    pm = Matrix.LocRotScale(c.root.location, c.root.rotation_euler, None) @ Matrix.LocRotScale(c.pelvis.location, c.pelvis.rotation_euler, None); t = pm.inverted() @ Vector(target); x = [*start, bend]; pen = lambda q: sum(((q[i] - (*start, bend)[i]) / 90) ** 2 for i in range(4)) * .004 * c.U; cost = lambda q: (_hand(c, sd, q[:3], q[3]) - t).length + pen(q); best = cost(x); st = 40.0
    while st > .4:
        hit = False
        for i in range(4):
            for d in (st, -st):
                y = list(x); y[i] = max(lim[i][0], min(lim[i][1], y[i] + d)); q = cost(y)
                if q < best - 1e-7: x, best, hit = y, q, True
        if not hit: st *= .5
    sx = 1 if sd == 'L' else -1; c.sh[sd].rotation_euler = (rad(-x[0]), rad(-sx * x[1]), rad(sx * x[2])); c.el[sd].rotation_euler = (rad(-x[3]), 0, 0); return (_hand(c, sd, x[:3], x[3]) - t).length, x
def act(c, f, loc, rz, ex=None, pose='stand', ground=None, L=None, R=None, Ls=((70, 5, 0), 40), Rs=((70, 5, 0), 40), free=False, **over):
    """A.plant + hands on world points L / R. free = do not solve the feet (jumping, hanging). Prints a miss > 6 cm."""
    def post(c):
        for sd, t, s0 in (('L', L, Ls), ('R', R, Rs)):
            if t is not None:
                d, _ = ik(c, sd, t, *s0)
                if d > .06: print(f'reach miss {c.name} {sd} f{f}: {d:.2f} m')
    if free: c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.P(pose, **over); post(c); c.key(f); ex and c.face(f, ex); return c
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.P(pose, **over); c.pelvis.location.z += (loc[2] if ground is None else ground) - A.sole_z(c); post(c); c.key(f); ex and c.face(f, ex); return c
def fill(name, loc, power, c='#ffd2a0', r=1.0, parent=None):
    """Soft light that leaves no white blob on the ice."""
    o = W.light(name, loc, power, c, r, parent); o.visible_glossy = False; o.data.specular_factor = 0; return o

# ==================================================================================== COURTYARD + SLEEPING GUARDS
def courtyard():
    """Flat ground in front of the gate (y 58+, |x| < 48). Call BEFORE W.cloudland."""
    if not hasattr(W, 'cz1'): W.cz1 = W.cz; W.cz = lambda x, y, *a, **k: W.cz1(x, y, *a, **k) * (1 - W.sm(40, 58, y) * W.sm(64, 48, abs(x)))
def clear(boxes):
    """Remove W.cloudland's loose puffs from (x0, x1, y0, y1) boxes."""
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.data.name.startswith('P_cot') and o.parent is None and any(a < o.location.x < b and c < o.location.y < d for a, b, c, d in boxes): bpy.data.objects.remove(o)
def bubble_mat():
    if 'SnotBubble_' in B._M: return B._M['SnotBubble_']
    g = W.mk('SnotBubble_'); p = g.p; lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .30; p.inputs['Base Color'].default_value = (*B.lin('#bff4ff'), 1); p.inputs['Roughness'].default_value = .05; g.L.new(g.rng(lw.outputs['Facing'], .10, .80, .14, .85), p.inputs['Alpha']); g.L.new(g.mix(lw.outputs['Facing'], '#8fe8ff', '#ff9ae0'), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .30 * T.gain(); return g.m
class Guard:
    """Sleeping guard, back to the wall, legs straight out, one hand round a giant spoon (0) or spear (1). i = 0 left of the gate, 1 right."""
    def __init__(s, i, x=18.8, y=None, h=34.0):
        s.i, s.sg = i, (-1 if i == 0 else 1); s.c = c = W.giant(f'guard{i}', h, 'guard', i); U = s.U = c.U; s.y = y or CY - 14.5; s.x = s.sg * x; s.rz = -s.sg * 7; c.neck.scale = (1.28,) * 3; s.arm = 'L' if i == 0 else 'R'; s.free = 'R' if i == 0 else 'L'
        zc = c.hh / 2 + .04 * U; mz = zc - .20 * U; y0 = -c.hr; Lp = M('GiantLip', '#8f66e6', .45); Nm = M('GiantNose', '#b99bff', .5); Bk = M('FaceInk', B.INK, .35, haze=False)
        s.m = B.empty(f'g{i}m', (0, y0 + .02 * U, mz), c.head); s.hole = T.sphere(f'g{i}h', 1.0, (0, 0, 0), Bk, (.2 * U, .10 * U, .1 * U), 24, 14); s.hole.parent = s.m; s.up = T.sphere(f'g{i}u', 1.0, (0, 0, 0), Lp, (.3 * U, .13 * U, .08 * U), 24, 14); s.lo = T.sphere(f'g{i}l', 1.0, (0, 0, 0), Lp, (.27 * U, .13 * U, .08 * U), 24, 14); s.up.parent = s.lo.parent = s.m
        T.sphere(f'g{i}n', .17 * U, (0, y0 - .10 * U, zc + .02 * U), Nm, (1.15, 1, .9), 24, 14).parent = c.head
        for sx in (-1, 1): T.sphere(f'g{i}ns{sx}', .045 * U, (sx * .08 * U, y0 - .20 * U, zc - .075 * U), Bk, (1, 1, .8), 12, 8).parent = c.head
        for sx in (-1, 1): T.tube(f'g{i}br{sx}', [(sx * .10 * U, y0 - .015 * U, zc + .36 * U), (sx * .26 * U, y0 + .03 * U, zc + .42 * U), (sx * .42 * U, y0 + .15 * U, zc + .36 * U)], .055 * U, M('GiantBeard' if i == 0 else 'GiantBrow1', '#ffa24a' if i == 0 else '#e9e4ff', .9), c.head)
        s.bub = B.empty(f'g{i}b', (s.sg * -.08 * U, y0 - .21 * U, zc - .09 * U), c.head); q = T.sphere(f'g{i}bb', .5 * U, (0, -.32 * U, -.30 * U), bubble_mat(), seg=32, ring=20); q.parent = s.bub; q.visible_shadow = False
        So, Hl = M('GiantSole', '#c79a68', .8), M('GiantHeel', '#8a5a3a', .8)
        for sd in 'LR':                                                  # boot soles (they face the lens): plate, heel, ridges, gold nails
            k_ = c.kn[sd]; B.rbox(f'g{i}so{sd}', (.90 * U, 1.04 * U, .08 * U), (0, -.06 * U, -1.0 * U), So, k_, .04 * U); B.rbox(f'g{i}hl{sd}', (.80 * U, .34 * U, .12 * U), (0, .27 * U, -1.05 * U), Hl, k_, .05 * U)
            for j in range(4): B.rbox(f'g{i}rd{sd}{j}', (.72 * U, .07 * U, .07 * U), (0, (-.46 + j * .15) * U, -1.05 * U), Hl, k_, .03 * U)
            for j in range(4): T.sphere(f'g{i}nl{sd}{j}', .035 * U, ((-1) ** j * .27 * U, (.19 + .16 * (j // 2)) * U, -1.115 * U), W.Br(), seg=10, ring=6).parent = k_
        # weapon: stands on the ground on the gate side, outside the thigh
        a = rad(s.rz); sx = 1 if s.arm == 'L' else -1; off = Vector((sx * 1.70 * U, -1.45 * U, 0)); off.rotate(Euler((0, 0, a))); s.foot = Vector((s.x, s.y, 0)) + off; e = s.w = B.empty(f'g{i}w', s.foot); W_ = W.two('SpoonWood', '#d99a55', '#b9763a', .5, .7); G = W.Br()
        T.cyl('sh', .13 * U, .11 * U, 4.6 * U, (0, 0, 2.2 * U), W_, seg=20).parent = e
        if i == 0:                                                       # wooden spoon, bowl up
            q = T.sphere('sb', 1.0, (0, 0, 4.95 * U), W_, (.52 * U, .17 * U, .72 * U), 32, 20); q.parent = e; q = T.sphere('sb2', 1.0, (0, -.09 * U, 4.98 * U), M('SpoonIn', '#a5632e', .8), (.40 * U, .13 * U, .58 * U), 28, 18); q.parent = e
        else:
            T.cyl('sp', .34 * U, .0, 1.05 * U, (0, 0, 5.0 * U), M('GiantSteel', '#9fb2dc', .3, .6), seg=4, smooth=False).parent = e; T.cyl('sc', .24 * U, .24 * U, .18 * U, (0, 0, 4.45 * U), G, seg=20).parent = e; B.rbox('tas', (.10 * U, .10 * U, .9 * U), (.16 * U, -.12 * U, 3.95 * U), M('GiantTassel', '#ff5a7a', .8), e, .03 * U)
        for z in (.12, 2.95): T.cyl('rg', .17 * U, .17 * U, .12 * U, (0, 0, z * U), G, seg=20).parent = e
        c.set_face('smile', 'eyes_shut', None, f=1); c.faces['smile'].scale = (.001,) * 3; c.faces['smile'].keyframe_insert('scale', frame=1)
    def breath(s, f, b, flap=0.0, bub=None, sway=0.0):
        """b -1 = lungs full (chest up, head back, round sucking mouth) .. +1 = blown empty (chest down, head sunk, lips flap). flap 0..1 = lips open at this key."""
        c, U = s.c, s.U; k = (1 - b) / 2; Lg = dict(ll=(86, 13), rl=(86, 13), lk=2, rk=2); rest = {('la' if s.free == 'L' else 'ra'): (34, 2, 0), ('le' if s.free == 'L' else 're'): 34}
        c.sit_at((s.x, s.y, -.10 * U), s.rz, 'sit', None, None, **{**dict(la=(40, 0), ra=(40, 0), le=40, re=40, body=(4 - 9 * k, 0, s.sg * 2.5), head=(20 - 17 * k, s.sg * -4, s.sg * (9 + sway))), **Lg, **rest}); c.root.location.z = 0; bpy.context.view_layer.update(); c.root.location.z = -c.pelvis.location.z + .42 * U
        ik(c, s.arm, s.foot + Vector((0, .13 * U, 2.05 * U + .16 * U * k)), (62, 4, 0), 50); c.key(f)
        for sd in 'LR': c.sh[sd].location.z = (1.75 + .13 * k) * U; c.sh[sd].keyframe_insert('location', frame=f)
        c.torso.scale = (1 + .06 * k, 1 + .20 * k, 1 + .07 * k); c.torso.keyframe_insert('scale', frame=f); c.neck.location.z = (2.0 + .10 * k) * U; c.neck.keyframe_insert('location', frame=f)
        r = .15 + .10 * k if b < 0 else .10; w, h = (r, r * 1.15) if b < 0 else (.21 + .10 * flap, .025 + .21 * flap)
        for o, sc, z in ((s.hole, (w * U, .10 * U, h * U), 0), (s.up, ((w + .10) * U, .13 * U, .07 * U), h + .02), (s.lo, ((w + .09) * U, .14 * U, .075 * U), -h - .02)): o.scale = sc; o.location = (0, -.05 * U * flap, z * U); o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
        s.m.rotation_euler = (0, rad(6 * math.sin(f * 2.1) * flap), 0); s.m.keyframe_insert('rotation_euler', frame=f)
        q = bub if bub is not None else .25 + .75 * (1 - k); s.bub.scale = (max(q, .02),) * 3; s.bub.keyframe_insert('scale', frame=f)
    def mouth(s, f):
        sc = bpy.context.scene; sc.frame_set(int(f)); bpy.context.view_layer.update(); return s.m.matrix_world.translation.copy()
