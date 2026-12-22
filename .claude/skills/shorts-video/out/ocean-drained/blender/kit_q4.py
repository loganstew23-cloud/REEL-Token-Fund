"""Kit of build agent q4 (shots 13-15): storm sky, lightning, the dressed sea giant, the pouring ocean, underwater light.   import kit_q4 as K
  K.node_value(name) shared animated number for many materials (key with K.key_value) | K.sun_dir(...) sun shining along a vector, optional receivers
  K.storm_cloud(...) crisp violet thunder clouds that light up with K.FLASH | K.bolt(...) jagged lightning | K.rain(...) seamless looping rain (D.rain only builds 1 of its 6 groups)
  K.giant(...) D.giant + big head, brow ridges, slit eyes that open (E['eye']), pursed lips, lure, glow spots, a cargo ship on the shoulder, veil (0 clear .. 1 hidden in the dark)
  K.pour(...) curved ocean stream from a point, grows with K.pour_grow | K.wave(...) wall of water | K.gobo() moving caustic light | K.bubble / K.weed
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise
import deep as D, world as W
from deep import T, B, BT, A, M, H, two, put, join, n2, sm
rad = math.radians
E = {}

def lean(s):
    if os.environ.get('RTHREADS'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['RTHREADS'])
    s.render.use_motion_blur = False; A.lean_paths(s, 1)
    return s

# ------------------------------------------------------------------ shared animated numbers
def node_value(name, v=0.0):
    """Node group with one Value output: every material that uses it follows the same keys."""
    if name in bpy.data.node_groups: return bpy.data.node_groups[name]
    g = bpy.data.node_groups.new(name, 'ShaderNodeTree'); g.interface.new_socket('V', in_out='OUTPUT', socket_type='NodeSocketFloat')
    o = g.nodes.new('NodeGroupOutput'); q = g.nodes.new('ShaderNodeValue'); q.name = 'Val'; q.outputs[0].default_value = v; g.links.new(q.outputs[0], o.inputs[0]); return g
def key_value(name, keys):
    q = node_value(name).nodes['Val'].outputs[0]
    for f, v in keys: q.default_value = v; q.keyframe_insert('default_value', frame=f)
    lin_tree(node_value(name))
def lin_tree(t):
    if t.animation_data and t.animation_data.action:
        for fc in B._fcurves(t.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def use_value(N, name): q = N.new('ShaderNodeGroup'); q.node_tree = node_value(name); return q.outputs[0]
def math_(N, L, op, a, b=0.0, c=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b) if c is None else (a, b, c)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]

def sun_dir(name, d, energy, color, angle=4.0, only=None):
    """Sun lamp shining along vector d. only = list of objects that alone receive it."""
    l = bpy.data.lights.new(name, 'SUN'); l.energy = energy; l.color = color; l.angle = rad(angle); o = bpy.data.objects.new(name, l); T.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
    if only is not None:
        c = bpy.data.collections.get('lk_' + name) or bpy.data.collections.new('lk_' + name)
        for q in only:
            if q.type != 'EMPTY': c.objects.link(q)
        o.light_linking.receiver_collection = c
    return o
def key_energy(o, keys):
    for f, v in keys: o.data.energy = v; o.data.keyframe_insert('energy', frame=f)
    for fc in B._fcurves(o.data.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def key_sky(s, keys):
    """Brightness of the visible sky (factor on the D.setup level)."""
    t = s.world.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND' and n.inputs[0].is_linked); v0 = bg.inputs[1].default_value
    for f, v in keys: bg.inputs[1].default_value = v0 * v; bg.inputs[1].keyframe_insert('default_value', frame=f)
    lin_tree(t)

# ------------------------------------------------------------------ storm sky
def storm_mat(name='StormC', lo='#2e2a78', hi='#8f8ae6', emit=.21, flash=1.05):
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 1; p.inputs['Specular IOR Level'].default_value = 0
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .12; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = (*B.lin(lo), 1); r.color_ramp.elements[1].color = (*B.lin(hi), 1); L.new(sp.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color'])
    L.new(r.outputs[0], p.inputs['Emission Color']); L.new(math_(N, L, 'MULTIPLY_ADD', use_value(N, 'Flash'), flash * T.gain(), emit * T.gain()), p.inputs['Emission Strength'])
    g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .055; n.inputs['Detail'].default_value = 4; L.new(g.outputs['Position'], n.inputs['Vector']); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = 9; L.new(n.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p); m.cycles.emission_sampling = 'NONE'; B._M[name] = m; return m
def _puffs(m):
    out = []
    for j in range(4):
        key = f'P_puff{m.name}{j}'
        if key not in W._P:
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
            for v in bm.verts: v.co *= 1 + .16 * noise.noise(v.co * 1.9 + Vector((j * 9, 0, 0))) + .07 * noise.noise(v.co * 4.5 + Vector((j * 5, 3, 0)))
            W._P[key] = join([T.mesh_obj(key, bm, m, smooth=True)], key); W._P[key].shade_smooth()
        out.append(W._P[key])
    return out
def storm_cloud(name, loc, size, seed=0, n=9, m=None, flat=.62):
    """Cumulus of n crisp puffs; returns its empty (key its location to part the clouds)."""
    r = random.Random(seed); e = B.empty(name, loc); P = _puffs(m or storm_mat())
    for k in range(n):
        x = r.uniform(-1, 1); q = 1 - abs(x) * .75; s = size * (.22 + .34 * q) * r.uniform(.85, 1.15); o = put(P[r.randrange(4)], (x * size, r.uniform(-.35, .35) * size, q * size * r.uniform(-.05, .30)), (r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(0, 6)), (s, s * .9, s * flat), e); o.visible_shadow = False
    return e
def bolt(name, a, b, r=2.2, seed=1, jag=.075, n=13, forks=3, c='#e9deff'):
    """Jagged lightning from a to b with forks; key visibility with B.show."""
    rr = random.Random(seed); m = B.glow('BoltG', c, 3.0); a, b = Vector(a), Vector(b); L_ = (b - a).length; e = B.empty(name)
    def line(p, q, R, k, tag):
        pts = [p.lerp(q, i / k) + (Vector((rr.uniform(-1, 1), rr.uniform(-.3, .3), rr.uniform(-.4, .4))) * L_ * jag * (0 if i in (0, k) else (q - p).length / L_)) for i in range(k + 1)]
        for i in range(k): d = pts[i + 1] - pts[i]; o = T.cyl(f'{name}{tag}{i}', R * (1 - .6 * i / k), R * (1 - .6 * (i + 1) / k), d.length * 1.04, (pts[i] + pts[i + 1]) / 2, m, seg=6); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.parent = e; o.visible_shadow = False
        return pts
    P = line(a, b, r, n, 'm')
    for j in range(forks): p = P[2 + j * 2]; line(p, p + (b - a) * rr.uniform(.18, .32) + Vector((rr.choice((-1, 1)) * L_ * rr.uniform(.10, .22), 0, 0)), r * .5, 5, f'f{j}')
    return e
def flicker(e, spans):
    """Bolt e is visible only inside spans [(f0, f1)]."""
    B.show(e, 1, False)
    for a, b in spans: B.show(e, a, True); B.show(e, b, False)

def rain(centre, area=(26, 40), top=24, n=420, speed=17, f1=60, r0=.010, length=.75, seed=1, near=0.0, name='rq', parent=None):
    """Seamless rain: the drop set is stacked twice, slides down by its height and wraps. speed m/s. near = keep this radius round the centre free. Call before B.finish, then K.rain_linear() after."""
    rr = random.Random(seed); m = M('RainW', '#cfeaff', .2, emit=.25); per = top / speed * 12; g = H.setdefault('rainq', [])
    for q in range(2):
        bm = bmesh.new()
        for _ in range(n // 2):
            x, y = rr.uniform(-area[0], area[0]), rr.uniform(0, area[1]); z = rr.uniform(0, top); L_ = length * rr.uniform(.7, 1.3); R = r0 * (1 + y / 16)
            if math.hypot(x, y) < near: continue
            for dz in (0, top):
                v = [bm.verts.new((x + R * math.cos(a) + (.05 * L_ if h else 0), y + R * math.sin(a), z + dz + h * L_)) for h in (0, 1) for a in (0, 2.1, 4.2)]
                for i in range(3): bm.faces.new((v[i], v[(i + 1) % 3], v[3 + (i + 1) % 3], v[3 + i]))
        o = T.mesh_obj(f'{name}{q}', bm, m); o.visible_shadow = False; o.visible_diffuse = False; o.parent = parent; f = 1 - per * (.5 * q + .13)
        while f < f1 + per:
            for fr, z in ((f, 0), (f + per - .02, -top)): o.location = (centre[0], centre[1], centre[2] + z); o.keyframe_insert('location', frame=fr)
            f += per
        g.append(o)
def rain_linear(): A.linear(H.get('rainq', []))

# ------------------------------------------------------------------ rocks
def pillar(name, x, y, top, R, seed=0, corals=14, cs=(3, 8), base=-20, flare=.35, mat=None):
    """Banded rock tower with a coral garden on its flat top."""
    us = [k * math.tau / 72 for k in range(73)]; hs = [0, .001, .02, .25] + [.8 + (top - base - .8) * k / 46 for k in range(47)]; HT = top - base
    def f(u, h):
        t = h / HT; c, s = math.cos(u), math.sin(u); q = R * (1 + flare * t + .16 * n2(c * 40, s * 40 + h * .25, 26., seed) + .07 * n2(c * 60, s * 60 + h, 11., seed + 3)) + W._terr(h + 5 * n2(c * 30, s * 30, 20., seed), HT / 4.2, R * .10); q *= 0 if h == 0 else (.5 if h == .001 else .90 + .10 * sm(0, .03, t)); return (x + c * q, y + s * q, top - h)
    W._wall(name, f, us[::-1], hs, mat or D.rock_mat()); r = random.Random(seed)
    for k in range(corals): a, d = r.uniform(0, 6.28), R * .82 * math.sqrt(r.random()); put(W.coral_mesh(r.choice(W.KINDS), r.randrange(8)), (x + math.cos(a) * d, y + math.sin(a) * d, top - .1), (0, 0, r.uniform(0, 6)), r.uniform(*cs))

# ------------------------------------------------------------------ THE GIANT
def _slab(name, size, loc, rot, m, parent, bev): o = B.rbox(name, size, loc, m, parent, bev, rot); return o
def _curved(name, w, h, zc, hr, off, m, parent, n=24, x0=0.0, k=1.0):
    """Ellipse decal wrapped on the head cylinder (radius hr) at height zc, half size w x h."""
    bm = bmesh.new(); rows = []
    for j in range(7):
        q = j / 6; rows.append([bm.verts.new((x0 + w * q * math.cos(a), -math.sqrt(max(1e-6, hr * hr * k - (x0 + w * q * math.cos(a)) ** 2)) - off - .02 * hr * math.sqrt(1 - q * q), zc + h * q * math.sin(a))) for a in [i * math.tau / n for i in range(n)]])
    for j in range(1, 6):
        for i in range(n): bm.faces.new((rows[j][i], rows[j][(i + 1) % n], rows[j + 1][(i + 1) % n], rows[j + 1][i]))
    bm.faces.new(rows[1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj(name, bm, m, smooth=True); o.parent = parent; return o

def giant(h=830.0, loc=(0, 540, -4), head=1.32, ship=True, veil=True):
    """Returns the Blocky. E: eye (list of eye empties, scale z = open), lips, gape (open mouth, scale z), lure, skin list."""
    c = D.giant('giant', h); U = c.U; c.place(loc, 0); c.neck.scale = (head,) * 3; hd = c.head; r = random.Random(9); hr = c.hr
    sk, dk = B._M['GSkin'], two('GDark', '#127a86', '#1fa39a', .012, .5)
    for g in ('eyes', 'eyes_wide'):
        for o in list(c.faces[g].children_recursive): bpy.data.objects.remove(o)
    for o in c.parts:                                       # legs + forearms a shade darker than the skin: the blocks read
        if any(k in o.name for k in ('uleg', 'lleg', 'larm')) and o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(dk)
    for q in (sk, dk): q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .26      # wet
    ZE, XE = .90 * U, .285 * U; E['eye'] = []; gl = B.glow('GEye', '#ffe04a', 1.5); ink = M('GInk', '#0d1030', .35); wh = B.glow('GGl', '#ffffff', 1.6)
    for s in (-1, 1):
        T.sphere(f'gsock{s}', 1, (s * XE, -.56 * U, ZE), M('GSock', '#0b2c4a', .7), (.255 * U, .10 * U, .235 * U), seg=28, ring=18).parent = hd
        e = B.empty(f'geye{s}', (s * XE, -.60 * U, ZE), hd); T.sphere(f'gey{s}', 1, (0, 0, 0), gl, (.205 * U, .10 * U, .19 * U), seg=28, ring=18).parent = e; T.sphere(f'gpu{s}', 1, (-s * .035 * U, -.055 * U, -.02 * U), ink, (.052 * U, .062 * U, .155 * U), seg=18, ring=12).parent = e; T.sphere(f'ggl{s}', .032 * U, (-s * .035 * U + .05 * U, -.10 * U, .07 * U), wh, seg=10, ring=8).parent = e; E['eye'].append(e)
        b = _slab(f'gbrow{s}', (.60 * U, .30 * U, .17 * U), (s * .30 * U, -.60 * U, 1.115 * U), (rad(12), rad(s * -21), rad(s * 16)), dk, hd, .06 * U)
        for k in range(4): T.cyl(f'gbs{s}{k}', .035 * U, .004 * U, .13 * U, (s * (.12 + .125 * k) * U, -.70 * U, (1.135 + .048 * k) * U), two('PierBarn', '#e8dcc4', '#b7b09a', 9., .9), seg=8, rot=(rad(30), 0, 0)).parent = hd
    mz = B.empty('gmuz', (0, -.42 * U, .37 * U), hd); T.sphere('gmuzs', .36 * U, (0, 0, 0), sk, (1.0, 1, .92), seg=28, ring=18).parent = mz; H['cheeks'].append(mz)
    lm = two('GLip', '#0b4f68', '#127a86', .02, .4); E['lips'] = B.empty('glips', (0, -.352 * U, .02 * U), mz)
    for s, th in ((1, .020), (-1, .030)): T.tube(f'glip{s}', [(x * U, .22 * x * x * U, (s * .017 * math.cos(x * 5.0) + .75 * x * x + .05 * x) * U) for x in [-.27 + .054 * k for k in range(11)]], th * U, lm, E['lips'])
    dr = M('GDrip', '#46d8ff', .12, emit=.35)
    for s, l in ((-1, .30), (1, .18)): T.tube(f'gdrip{s}', [(s * .27 * U, .0, .05 * U), (s * .275 * U, -.02 * U, -.05 * U), (s * .27 * U, .02 * U, -l * U)], .020 * U, dr, E['lips']); T.sphere(f'gdropb{s}', .034 * U, (s * .27 * U, .02 * U, -l * U), dr, (1, 1, 1.4), seg=12, ring=10).parent = E['lips']
    for s, ck in zip((-1, 1), H['cheeks'][:2]):
        for k in range(9):
            a_ = rad(r.uniform(-70, 60)); b_ = rad(r.uniform(-25, 55)); n_ = Vector((s * math.sin(a_ + rad(20)) * math.cos(b_), -math.cos(a_ + rad(20)) * math.cos(b_), math.sin(b_))); T.sphere(f'gfr{s}{k}', r.uniform(.022, .05) * U, n_ * .355 * U, two('GFreck', '#7ff0c8', '#b8ffd8', .03, .5) if k % 3 else two('PierBarn', '#e8dcc4', '#b7b09a', 9., .9), (1, 1, 1), seg=12, ring=8).parent = ck
    # open mouth (hidden until K.gape)
    E['gape'] = g = B.empty('ggape', (0, 0, .36 * U), hd); T.tube('ggl', [(.40 * U * math.cos(a), -math.sqrt(hr * hr - (.40 * U * math.cos(a)) ** 2) - .07 * U, .37 * U * math.sin(a)) for a in [k * math.tau / 28 for k in range(30)]], .062 * U, lm, g); o = _curved('ggm', .40 * U, .37 * U, 0, hr, .05 * U, M('GMaw', '#3a0f3f', .6), g); g.scale = (.001,) * 3
    for k in range(5): T.cyl(f'gto{k}', .045 * U, .012 * U, .13 * U, ((k - 2) * .125 * U, -math.sqrt(hr * hr - ((k - 2) * .125 * U) ** 2) - .10 * U, (.285 - .028 * (k - 2) ** 2) * U), M('GTooth', '#fff3d6', .4), seg=8, rot=(rad(180), 0, 0)).parent = g
    # angler lure
    L_ = [(0, -.05 * U, 1.18 * U), (0, -.12 * U, 1.62 * U), (0, -.55 * U, 1.80 * U), (0, -1.0 * U, 1.66 * U), (0, -1.12 * U, 1.46 * U)]; T.tube('glure', L_, .035 * U, dk, hd); E['lure'] = T.sphere('glureb', .125 * U, (0, -1.12 * U, 1.38 * U), M('GLure', '#6ff5ea', .3, emit=.75), seg=20, ring=14); E['lure'].parent = hd
    # glowing spots like a deep-sea fish: chest rows, arms
    for s in (-1, 1):
        for k in range(6): T.sphere(f'gsp{s}{k}', (.075 - .006 * k) * U, (s * (.30 + .09 * k) * U, -.50 * U, (1.62 - .22 * k) * U), B.glow('GSpot', '#5ff5ff', 1.6), (1, .35, 1), seg=14, ring=8).parent = c.pelvis
        for k in range(3): T.sphere(f'gsa{s}{k}', .07 * U, (0, -.49 * U, (.05 - .26 * k) * U), B.glow('GSpot2', '#ff6bd6', 1.5), (1, .35, 1), seg=14, ring=8).parent = c.sh['L' if s > 0 else 'R']
    if ship:                                                # a whole cargo ship stuck in the coral on its shoulder = scale
        q = W.cargo('gship', 150); q.parent = c.pelvis; q.location = (-1.52 * U, -.30 * U, 2.42 * U); q.rotation_euler = (rad(-6), rad(10), rad(66)); q.scale = (1.2,) * 3; E['ship'] = q
        put(D.galleon_mesh(1), (1.52 * U, -.30 * U, 2.42 * U), (rad(-4), rad(12), rad(-60)), 5.2, c.pelvis)
        for k in range(20): s = r.choice((-1, 1)); put(W.coral_mesh(r.choice(['branch', 'tubes', 'table', 'brain', 'anemone', 'fan']), r.randrange(8)), (s * r.uniform(1.1, 1.95) * U, r.uniform(-.45, -.2) * U, 2.30 * U), (rad(-16), 0, r.uniform(0, 6)), U * r.uniform(.13, .26), c.pelvis)
    allo = [o for o in [c.root] + list(c.root.children_recursive) if o.type in ('MESH', 'CURVE')]; E['parts'] = allo
    if veil: _veil(allo)
    return c

def _veil(objs, col='#1d1a5c'):
    """Give every part an own material copy that melts into dark storm colour with the shared value 'Veil' (1 = hidden)."""
    done = {}
    for o in objs:
        for s in o.material_slots:
            m = s.material
            if m is None: continue
            if m.name not in done:
                n = m.copy(); n.name = 'V_' + m.name; nt = n.node_tree; N, L = nt.nodes, nt.links; out = next(q for q in N if q.type == 'OUTPUT_MATERIAL'); src = out.inputs['Surface'].links[0].from_socket
                em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*B.lin(col), 1); em.inputs[1].default_value = T.gain() * .9; ms = N.new('ShaderNodeMixShader'); L.new(use_value(N, 'VeilEye' if m.name in ('GEye', 'GInk', 'GGl') else 'Veil'), ms.inputs[0]); L.new(src, ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs['Surface']); n.cycles.emission_sampling = 'NONE'; done[m.name] = n
            s.link = 'OBJECT'; s.material = done[m.name]
def key_scale(os_, keys):
    for o in os_:
        for f, v in keys: o.scale = v if not isinstance(v, (int, float)) else (v,) * 3; o.keyframe_insert('scale', frame=f)

def sky_colors(s, z='#6f78ea', m='#5a57cf', h='#3b3690'):
    r = next(n for n in s.world.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements
    for e, c in zip(r, (h, m, z)): e.color = (*B.lin(c), 1)

def puddle(name, x, y, z, R, seed=0, gz=None, dome=.035):
    """Wavy rain puddle, glossy. gz = ground function: the sheet follows it (else flat at z)."""
    m = M('Puddle', '#8a63b8', .03, .15); bm = bmesh.new(); g = gz or (lambda a_, b_: z); rows = []; n = 48
    for q in (.15, .45, .75, 1.0):
        rows.append([])
        for k in range(n): a = k * math.tau / n; w = q * R * (1 + q * (.22 * math.sin(3 * a + seed) + .12 * math.sin(5 * a + seed * 2))); px, py = x + 1.3 * w * math.cos(a), y + .75 * w * math.sin(a); rows[-1].append(bm.verts.new((px, py, g(px, py) + (dome if gz and q < 1 else -.004 if gz else 0))))
    bm.faces.new(rows[0])
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(n): bm.faces.new((r0[k], r1[k], r1[(k + 1) % n], r0[(k + 1) % n]))
    return T.mesh_obj(name, bm, m, smooth=True)
def ndc(cam, p):
    """Screen position (0..1 from left, bottom) + depth of a world point at the current frame."""
    from bpy_extras.object_utils import world_to_camera_view as f
    return tuple(round(v, 3) for v in f(bpy.context.scene, cam, Vector(p)))

# ------------------------------------------------------------------ THE OCEAN COMES BACK
def sea_mat(name='SeaPour', cols=('#0b5fd0', '#1fa6e8', '#7fe9f7', '#ffffff'), pos=(.34, .47, .58, .66), emit=.22, speed=True, sc=(1, 1, 1)):
    """Bright toy water with white streaks; coordinates come from the mesh attribute 'flow' (x, y round the stream, z along it) and slide with the value 'Flow'."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'flow'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; L.new(at.outputs['Vector'], mp.inputs[0])
    if speed: cb = N.new('ShaderNodeCombineXYZ'); L.new(use_value(N, 'Flow'), cb.inputs[2]); L.new(cb.outputs[0], mp.inputs['Location'])
    q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 1; q.inputs['Detail'].default_value = 4; q.inputs['Distortion'].default_value = .4; L.new(mp.outputs[0], q.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
    while len(el) < len(cols): el.new(.5)
    for x, t, c in zip(el, pos, cols): x.position = t; x.color = (*B.lin(c), 1)
    L.new(q.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); L.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit * T.gain(); p.inputs['Roughness'].default_value = .18
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = 4; L.new(q.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p); m.cycles.emission_sampling = 'NONE'; B._M[name] = m; return m
def _keyed_mesh(name, stages, faces, flow, m):
    """Mesh whose shape runs through `stages` (lists of points); returns (object, key_fn) with key_fn([(frame, stage position)])."""
    me = bpy.data.meshes.new(name); me.from_pydata(stages[-1], [], faces); me.shade_smooth(); me.materials.append(m); me.attributes.new('flow', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', [c for v in flow for c in v]); o = bpy.data.objects.new(name, me); T.link(o); o.shape_key_add(name='Basis'); ks = []
    for j, st in enumerate(stages[:-1]): k = o.shape_key_add(name=f's{j}'); k.data.foreach_set('co', [c for v in st for c in v]); ks.append(k)
    def key(keys):
        for f, t in keys:
            for j, k in enumerate(ks): k.value = max(0.0, 1 - abs(t - j)); k.keyframe_insert('value', frame=f)
        lin_tree(me.shape_keys)
    return o, key
def pour(M0, land, r0=(60, 44), r1=(105, 80), n=64, seg=72):
    """Ocean stream: ballistic arc from the mouth point M0 to the ground point land. Returns (object, grow, path). grow([(f, 0..1)])."""
    M0, G0 = Vector(M0), Vector(land); fr = [0.012, .12, .25, .40, .55, .70, .85, 1.0]
    P = lambda u: Vector((M0.x + (G0.x - M0.x) * u, M0.y + (G0.y - M0.y) * (.35 * u + .65 * (1 - (1 - u) ** 1.7)), M0.z + (G0.z - M0.z) * u ** 1.9))
    def ring(u, k):
        p, t = P(u), (P(min(1, u + .01)) - P(max(0, u - .01))).normalized(); up = Vector((1, 0, 0)).cross(t).normalized(); a = k * math.tau / seg; e = sm(.45, 1, u); w = (1 + .05 * math.sin(7 * a + 5 * u) + .035 * math.sin(13 * a - 9 * u)) * (1 + .10 * math.sin(u * 9) * (1 - u)); return p + Vector((1, 0, 0)) * math.cos(a) * w * (r0[0] + (r1[0] - r0[0]) * e) + up * math.sin(a) * w * (r0[1] + (r1[1] - r0[1]) * e)
    st = [[ring(i / n * q, k) for i in range(n + 1) for k in range(seg)] for q in fr]; fs = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n) for k in range(seg)] + [tuple(n * seg + k for k in range(seg))]
    flow = [(math.cos(k * math.tau / seg) * 5.5, math.sin(k * math.tau / seg) * 5.5, -i / n * 3.6) for i in range(n + 1) for k in range(seg)]; o, key = _keyed_mesh('oceanpour', st, fs, flow, sea_mat())
    def grow(keys): key([(f, next((j + (g - a) / (b - a) for j, (a, b) in enumerate(zip(fr, fr[1:])) if a <= g <= b), 0 if g < fr[0] else len(fr) - 1)) for f, g in keys])
    return o, grow, P
def wave(C, R0, R1, h=58, a0=-100, a1=100, n=150, seed=3):
    """Expanding ring of water round C (angle 0 = toward -Y): curling lip + flat sea behind. key([(f, 0..1)])."""
    C = Vector(C); prof = [(10, -4), (3, 8), (-2, 24), (-1, 40), (7, 52), (12, 57), (6, 62), (-8, 62), (-30, 52), (-70, 42), (-130, 34)]; w = n + 1
    def st(R):
        out = []
        for d, z in prof:
            for i in range(w):
                a = rad(a0 + (a1 - a0) * i / n); q = n2(a * 60, 0, 13., seed) * 9 + n2(a * 60, 5, 3., seed) * 5; rr = max(2, R + d * min(1, R / 130) + q); out.append(C + Vector((math.sin(a) * rr, -math.cos(a) * rr, z * h / 60 * (1 + .22 * n2(a * 60, 9, 9., seed)))))
        return out
    fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(prof) - 1) for i in range(n)]; flow = [(i * .34, 0, -j * .30) for j in range(len(prof)) for i in range(w)]
    o, key = _keyed_mesh('floodwave', [st(R0), st((R0 + R1) / 2), st(R1)], fs, flow, sea_mat('SeaWave', ('#0a56c4', '#1590e0', '#4fd6f2', '#ffffff'), (.32, .46, .57, .66), .16, sc=(1, 1, 1)))
    E['lip'] = lambda an, R: C + Vector((math.sin(an) * (R + 6), -math.cos(an) * (R + 6), 61 * h / 60 * (1 + .22 * n2(an * 60, 9, 9., seed))))
    return o, (lambda keys: key([(f, 2 * t) for f, t in keys]))
def foam_mat():
    if 'FoamQ' in B._M: return B._M['FoamQ']
    m = bpy.data.materials.new('FoamQ'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = .7; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); el = r.color_ramp.elements; el.new(.5)
    for x, (t, c) in zip(el, [(.05, '#7fd2f6'), (.40, '#d2f5ff'), (.70, '#ffffff')]): x.position = t; x.color = (*B.lin(c), 1)
    L.new(sp.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); L.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .20 * T.gain(); T.add_haze(N, L, p); m.cycles.emission_sampling = 'NONE'; B._M['FoamQ'] = m; return m
def _foam_mesh():
    if 'P_foam' not in W._P:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: v.co *= 1 + .15 * noise.noise(v.co * 2.2)
        W._P['P_foam'] = join([T.mesh_obj('fo', bm, foam_mat(), smooth=True)], 'P_foam'); W._P['P_foam'].shade_smooth()
    return W._P['P_foam']
def foam_ball(name, keys):
    """keys = [(f, loc, scale)]"""
    o = put(_foam_mesh(), (0, 0, 0), name=name); o.visible_shadow = False
    for f, l, s in keys: o.location = l; o.scale = (max(s, .001),) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    return o

# ------------------------------------------------------------------ UNDER WATER (shot 15)
def gobo(z=58, size=260, cell=.16, lo=.22):
    """Invisible sheet that turns the sun into moving caustic light nets (value 'Caus' moves them)."""
    m = bpy.data.materials.new('Gobo'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; g = N.new('ShaderNodeNewGeometry'); ad = N.new('ShaderNodeVectorMath'); cb = N.new('ShaderNodeCombineXYZ'); L.new(use_value(N, 'Caus'), cb.inputs[2]); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .12; L.new(g.outputs['Position'], ns.inputs['Vector']); a2 = N.new('ShaderNodeVectorMath'); a2.operation = 'MULTIPLY_ADD'; L.new(ns.outputs['Color'], a2.inputs[0]); a2.inputs[1].default_value = (2.6, 2.6, 0); L.new(g.outputs['Position'], a2.inputs[2]); L.new(a2.outputs[0], ad.inputs[0]); L.new(cb.outputs[0], ad.inputs[1])
    v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = cell; L.new(ad.outputs[0], v.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L.new(v.outputs['Distance'], r.inputs['Value']); r.inputs['From Min'].default_value = .02; r.inputs['From Max'].default_value = .16; r.inputs['To Min'].default_value = 1; r.inputs['To Max'].default_value = lo
    t = N.new('ShaderNodeBsdfTransparent'); L.new(r.outputs[0], t.inputs[0]); L.new(t.outputs[0], next(q for q in N if q.type == 'OUTPUT_MATERIAL').inputs['Surface']); o = T.box('Gobo', (size, size, .05), (0, 0, z), m); o.data.materials[0] = m
    for k in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission'): setattr(o, k, False)
    return o
def shaft(name, top, foot, w0, w1, a=.30, c='#bff8ff'):
    """Soft sun shaft (camera-facing sheet is up to you: it is two crossed sheets)."""
    if 'Shaft' not in B._M:
        m = bpy.data.materials.new('Shaft'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'flow'; s = N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'], s.inputs[0]); e1 = math_(N, L, 'POWER', math_(N, L, 'SINE', math_(N, L, 'MULTIPLY', s.outputs[0], math.pi)), 1.6); e2 = math_(N, L, 'POWER', s.outputs[1], 1.3); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*B.lin(c), 1); em.inputs[1].default_value = T.gain() * .9; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', e1, e2), a), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], next(q for q in N if q.type == 'OUTPUT_MATERIAL').inputs['Surface']); m.cycles.emission_sampling = 'NONE'; B._M['Shaft'] = m
    top, foot = Vector(top), Vector(foot); vs, fl = [], []
    for j in range(9):
        t = j / 8; p = top.lerp(foot, t); w = w0 + (w1 - w0) * t
        for i in range(7): vs.append((p.x + (i / 6 - .5) * w, p.y, p.z)); fl.append((i / 6, 1 - t, 0))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(8) for i in range(6)]); me.materials.append(B._M['Shaft']); me.attributes.new('flow', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', [c_ for v in fl for c_ in v]); o = bpy.data.objects.new(name, me); T.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; return o
def bubble_mesh():
    if 'P_bub' not in W._P:
        m = bpy.data.materials.new('Bub'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*B.lin('#dffcff'), 1); em.inputs[1].default_value = T.gain() * .95; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(math_(N, L, 'MULTIPLY_ADD', math_(N, L, 'POWER', lw.outputs['Facing'], 1.7), .85, .10), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], next(q for q in N if q.type == 'OUTPUT_MATERIAL').inputs['Surface']); m.cycles.emission_sampling = 'NONE'
        W._P['P_bub'] = join([T.sphere('bb', 1, (0, 0, 0), m, seg=28, ring=18), T.sphere('bg', .16, (-.42, -.62, .50), B.glow('BubGl', '#ffffff', 1.6), seg=10, ring=8)], 'P_bub'); W._P['P_bub'].shade_smooth()
    return W._P['P_bub']
def bubbles(name, p, n, f1, rise=2.2, size=(.05, .16), spread=.25, seed=0, period=16):
    """Endless rising chain of bubbles from p (rise m per second)."""
    r = random.Random(seed); H.setdefault('bubq', [])
    for k in range(n):
        o = put(bubble_mesh(), p, name=f'{name}{k}'); o.visible_shadow = False; s = r.uniform(*size); a = r.uniform(0, 6.28); f = -period * k / n; Hh = rise * period / 12
        while f < f1 + 1:
            for j in range(5): t = j / 4 * .998; o.location = Vector(p) + Vector((math.cos(a + 5 * t) * spread * (.3 + t), math.sin(a + 4 * t) * spread * (.3 + t), Hh * t)); o.scale = (s * min(1, .15 + 4 * t),) * 3; o.keyframe_insert('location', frame=f + t * period); o.keyframe_insert('scale', frame=f + t * period)
            f += period
        H['bubq'].append(o)
def weed(name, loc, h=4.0, seed=0, n=5, frames=46):
    """Standing kelp that sways with the current (4 shared meshes, shape keys)."""
    key = f'P_weed{seed % 4}'
    if key not in W._P:
        r = random.Random(seed % 4); c = [('#2f9e54', '#7cc242'), ('#1f8f7a', '#4fc48c'), ('#8aa82e', '#c9d24a'), ('#c0508f', '#ff9ab8')][seed % 4]; vs, sw, fs = [], [], []
        for q in range(n):
            a = r.uniform(0, 6.28); d = r.uniform(.05, .35); L_ = r.uniform(.65, 1.0); x0, y0 = math.cos(a) * d, math.sin(a) * d; w0 = r.uniform(.05, .08); b = len(vs)
            for i in range(17):
                t = i / 16; ph = t * 7 + q; w = w0 * (1 - t) ** .5 * (1 + .35 * math.sin(t * 26)) + .004
                for g, out in ((0, vs), (1, sw)): x = x0 + .10 * math.sin(ph + 2.2 * g) * t + (.16 if g else -.10) * t * t; y = y0 + .06 * math.cos(ph + 2 * g) * t; out += [(x - w, y - w * .4, L_ * t), (x + w, y + w * .4, L_ * t)]
                if i: fs.append((b + 2 * i - 2, b + 2 * i - 1, b + 2 * i + 1, b + 2 * i))
        me = bpy.data.meshes.new(key); me.from_pydata(vs, [], fs); me.shade_smooth(); me.materials.append(two(f'Weed{seed % 4}', *c, 5.0, .45)); me.use_fake_user = True; W._P[key] = me
        o = put(me, loc, (0, 0, seed * 1.7), h, name=name); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='sw'); k.data.foreach_set('co', [v for p_ in sw for v in p_]); kk = me.shape_keys.key_blocks['sw']
        for f in range(1, frames + 16, 5): kk.value = .5 + .5 * math.sin(f * .24 + seed * 1.3); kk.keyframe_insert('value', frame=f)
        return o
    return put(W._P[key], loc, (0, 0, seed * 1.7), h, name=name)
def swim(q, name, a, b, f0, f1, wag=3, amp=26, bob=.12, seed=0):
    """Fish q swims from a to b, tail wagging, nose along the path."""
    a, b = Vector(a), Vector(b); d = b - a; rz = math.degrees(math.atan2(d.x, -d.y)); f = f0; i = 0
    while f <= f1 + wag:
        t = (f - f0) / (f1 - f0); A.key_obj(q, f, a.lerp(b, t) + Vector((0, 0, bob * math.sin(i * 1.1 + seed))), (0, 0, rz + 5 * (1 if i % 2 else -1))); e = H[name + '_t']; e.rotation_euler = (0, 0, rad(amp * (1 if i % 2 else -1))); e.keyframe_insert('rotation_euler', frame=f); f += wag; i += 1
def whale(name, s=1.0):
    """Big friendly toy whale, swims toward -Y (24 m at s = 1)."""
    e = B.empty(name); e.scale = (s,) * 3; a, b = two('WhB', '#2f6fd8', '#4f9cf0', .25, .4), M('WhW', '#eaf7ff', .5); T.sphere(name + 'b', 1, (0, 0, 0), a, (4.2, 10, 3.9), seg=40, ring=26).parent = e; T.sphere(name + 'w', 1, (0, -1.2, -.75), b, (3.75, 8.3, 3.45), seg=36, ring=22).parent = e; tl = B.empty(name + '_t', (0, 7.4, .6), e); H[name + '_t'] = tl; T.cyl(name + 'tc', 2.0, .55, 6.5, (0, 2.8, .4), a, seg=20, rot=(rad(-82), 0, 0)).parent = tl
    for x in (-1, 1): T.sphere(f'{name}fl{x}', 1, (x * 2.4, 6.6, .9), a, (2.9, 1.25, .35), seg=20, ring=12).parent = tl; q = T.sphere(f'{name}pf{x}', 1, (x * 5.0, -2.6, -1.7), a, (2.7, 1.25, .32), seg=20, ring=12); q.rotation_euler = (0, rad(x * 26), rad(x * 24)); q.parent = e; T.sphere(f'{name}e{x}', .42, (x * 3.45, -5.6, .5), M('FaceInk', '#111111', .35), seg=12, ring=8).parent = e; T.sphere(f'{name}g{x}', .14, (x * 3.75, -5.85, .68), M('LgWhite', '#fdfdfb', .5), seg=8, ring=6).parent = e
    for k in range(7): x = (k - 3) * .8; T.tube(f'{name}gr{k}', [(x, -8.3 + abs(x) * .7, -2.3 + .08 * x * x), (x * 1.15, -5.5, -3.75 + .12 * x * x), (x * 1.1, -2.2, -4.25 + .13 * x * x)], .07, M('WhG', '#9fc6ea', .6), e)
    return e
def arm(c, side, tgt, bends=range(0, 141, 6)):
    """Arm angles (fwd, out), bend that put the hand centre on tgt = (x, y, z) in U units in the pelvis frame. Pure maths, no scene updates."""
    from mathutils import Euler
    sx = 1 if side == 'L' else -1; S = Vector((sx * 1.5, 0, 1.75)); best = None; tgt = Vector(tgt)
    for b in bends:
        l = Euler((rad(-b), 0, 0)).to_matrix() @ Vector((0, 0, -.88)) + Vector((0, 0, -.75))
        for fw in range(0, 181, 4):
            for o in range(-60, 100, 4):
                m = (S + Euler((rad(-fw), rad(-sx * o), 0)).to_matrix() @ l - tgt).length
                if best is None or m < best[0]: best = (m, fw, o, b)
    return best
