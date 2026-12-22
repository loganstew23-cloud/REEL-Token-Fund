"""Agent q3 kit (shots 9-12) for 'If the Ocean Drained Overnight'.   import kit_q3 as K
  K.prints()   call BEFORE D.ground(): foot-shaped prints (heel, arch, ball, big toe + 4 toes, left/right feet alternate) at the same D.PRINTS spots
  K.trench()   replaces D.trench(): 800 m wide, 1700 m deep, melts into glowing dark blue (depth fog) with ledge corals + dots
  K.spur()     thin rock tongue over the trench (x = SP_X), K.spz(x, y) its top height | K.everest() bigger mountain that fits this trench
  K.rain() / K.splashes() / K.puddle()   rain that never wraps or jumps | K.quiet() haze is not a light (faster) + thread cap
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, noise
import world as W, deep as D
from world import T, B, BT, M, H, sm, n2, two, put, join, rad, _wall, _terr
A = D.A; TR_Y = D.TR_Y; TD, TW = 1700.0, 800.0; SP_X, SP_L = 40.0, 40.0
FOG = [-160, -1150, .93]          # depth fog of the trench rock (z start, z full, amount): set before trench()/spur()

def quiet(s):
    """Haze emission is not a lamp: skip light sampling on every non-glow material. Threads from RTHREADS (default 2)."""
    for m in bpy.data.materials:
        if m.node_tree and any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes): m.cycles.emission_sampling = 'NONE'
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '2')); s.cycles.use_light_tree = False

# ------------------------------------------------------------------------------------ PRINTS
def _smin(a, b, k): h = max(0., min(1., .5 + .5 * (b - a) / k)); return b + (a - b) * h - k * h * (1 - h)
def foot(x, y, sd):
    """Signed distance to a real footprint, 122 m long, toes +Y. sd = +1 big toe on +X (left foot)."""
    x = x * sd / 1.12; d = 1e9
    for a, b, r in ((10, 13, 21), (-13, 7, 18.5), (-9, -14, 15.5), (-2, -39, 20.5)): d = _smin(d, math.hypot(x - a, y - b) - r, 15)
    for a, b, r in ((17.5, 51, 9.2), (-1.5, 53, 6.9), (-15.5, 48, 6.3), (-27.5, 39.5, 5.7), (-36.5, 28, 5.0)): d = min(d, math.hypot(x - a, (y - b) * .78) - r)
    return d
def _near(x, y):
    for i, (px, py, a) in enumerate(D.PRINTS):
        if abs(x - px) < 85 and abs(y - py) < 95:
            c, s = math.cos(rad(-a)), math.sin(rad(-a)); dx, dy = x - px, y - py; yield foot(dx * c - dy * s, dx * s + dy * c, 1 if i % 2 == 0 else -1)
def gz(x, y):
    w = sm(56, 120, math.hypot(x, y)); z = w * (2.4 * n2(x, y, 46.0, 1.0) + .8 * n2(x, y, 13.0, 2.0))
    for d in _near(x, y): t = sm(1.2, -3.4, d); z = z * (1 - t) - 17.0 * t + 4.8 * sm(-.6, 2.6, d) * (1 - sm(3.6, 15.0, d)) * sm(40, 50, math.hypot(x, y))
    return z + sm(0, 90, abs(x) - 210) * 26
def pt(x, y):
    ds = list(_near(x, y)); d = min(ds) if ds else 99.          # nearest print wins (first-in-list left a hard colour seam between two close rims)
    return sm(.8, -2.4, d) - sm(-.4, 2.2, d) * (1 - sm(4.5, 14.0, d)) if d < 17 else 0.0
def prints(): D.gz, D.pt = gz, pt

# ------------------------------------------------------------------------------------ TRENCH
def _fog(m, z0=-160, z1=-1150, mx=.93, col='#141a6e', k=.55):
    """Depth fog: the deeper, the more it melts into glowing dark blue."""
    nt = m.node_tree; N, L = nt.nodes, nt.links; out = N['Material Output']; src = out.inputs['Surface'].links[0].from_socket
    g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); d = N.new('ShaderNodeMapRange'); d.interpolation_type = 'SMOOTHERSTEP'; L.new(s.outputs['Z'], d.inputs['Value']); d.inputs['From Min'].default_value = z0; d.inputs['From Max'].default_value = z1; d.inputs['To Max'].default_value = mx
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*B.lin(col), 1); e.inputs['Strength'].default_value = T.gain() * k; x = N.new('ShaderNodeMixShader'); L.new(d.outputs[0], x.inputs[0]); L.new(src, x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs['Surface']); return m

def rock():
    if 'TrenchRock' in B._M: return B._M['TrenchRock']
    return _fog(D.rock_mat('TrenchRock', -TD * .62, 60), *FOG)

def _out(h, sd): return .045 * h + _terr(h + 6 * n2(sd, h, 50., 1.), 135, 13)
def north(u, h): e = D.edge(u); return (u, e - (_out(h, 7) + sm(0, 40, h) * (30 * abs(n2(u, h * .25, 60., 4.)) + 9 * n2(u, h, 22., 6.) + 3 * n2(u, h, 8., 3.))), gz(u, e) - h)
def south(u, h):
    if h == 0: return (u, TR_Y - TW - 90, 5.9)              # lip strip that joins the far floor (no floating slab)
    h -= .9; return (u, TR_Y - TW + (_out(h, 9) + sm(0, 40, h) * (34 * abs(n2(u, h * .25, 70., 14.)) + 9 * n2(u, h, 22., 16.))) - 24 * n2(u, 0, 90., 9.), 6 - h)
def trench(dots=300, corals=110, near=None):
    """near = x: extra fine wall mesh around that x (when the camera looks at the wall close up)."""
    m = rock(); us = [-330 + 5 * k for k in range(133)] if near is None else W._lines(-330, 330, near - 48, near + 48, 1.3, 1.1, 7); hs = ([0, 1, 2.5, 5] + [9 + 5.5 * k for k in range(110)] if near is None else [0, .6, 1.4, 2.4] + [3.6 + 1.6 * k for k in range(95)] + [156 + 7 * k for k in range(66)]) + [620 + 18 * k for k in range(61)]
    _wall('TrN', north, us, hs, m); _wall('TrS', south, us[::-1], hs, m)
    for s in (-1, 1):
        def e(u, h, s=s): return (s * (D.WX + 34 - .35 * _out(h, 3 + s) - 24 * abs(n2(u, h * .25, 60., s + 20)) - 6 * n2(u, h, 20., s)), u, 12 - h)
        vs_ = [TR_Y - TW - 60 + 9 * k for k in range(int((TW + 130) / 9))]; _wall(f'TrE{s}', e, vs_[::-1] if s > 0 else vs_, hs, m)
    T.box('TrFloor', (1400, 1500, 2), (0, TR_Y - 400, -TD), m); T.box('FarFloor', (900, 900, 2), (0, TR_Y - TW - 505, 4.8), D.mud_mat()); r = random.Random(3)
    for k in range(dots):
        c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]; h = 70 + 1350 * r.random() ** .8; q = (north if k % 3 == 0 else south)(r.uniform(-280, 280), h)
        if k % 5 == 0: s = r.choice((-1, 1)); q = (s * (D.WX - 10 - .35 * _out(h, 3 + s)), TR_Y - TW * r.random(), 12 - h)
        T.sphere(f'tg{k}', r.uniform(1.0, 2.8) * (1 + h / 900), (q[0], q[1] + (-1 if k % 3 == 0 else 1), q[2]), B.glow(f'Bio{c}', c, 2.4), seg=8, ring=6)
    k = 0                                                                     # corals + rocks on the terrace steps of both long walls
    while k < corals:
        st = r.choice((1, 1, 2, 2, 3, 4)); u = r.uniform(-250, 250); h = 135 * st + r.uniform(-1, 2); f = north if k % 3 == 0 else south; q = f(u, h); sg = 1 if f is south else -1; k += 1
        put(W.coral_mesh(r.choice(['branch', 'brain', 'tubes', 'table', 'fan']), r.randrange(8)) if k % 4 else W.rock_mesh(r.randrange(6)), (q[0], q[1] - sg * 5, q[2]), (0, 0, r.uniform(0, 6)), r.uniform(5, 13))

# ------------------------------------------------------------------------------------ SPUR
def sp_w(t): return (5.5 * (1 - t) ** 1.5 + 2.15) * (1 - .5 * sm(.94, 1.0, t))           # half width along the tongue (t 0 root .. 1 tip)
def spine(t):
    y0 = D.edge(SP_X) + 9; return Vector((SP_X + 2.4 * math.sin(t * 3.4) + 1.2 * math.sin(t * 8), y0 - (SP_L + 9) * t, D.edge and gz(SP_X, y0) * (1 - sm(0, .3, t)) + .4 + 11.0 * sm(.05, .95, t)))
def spt(y): return max(0., min(1., (D.edge(SP_X) + 9 - y) / (SP_L + 9)))
def spz(x, y): t = spt(y); return spine(t).z + .22 * n2(x, y, 3.1, 4.) * sm(0, .1, t)
def spur_top():
    """Pale lilac-peach sandstone: blotches, fine grain, cracks, shell flecks."""
    if 'SpurTop' in B._M: return B._M['SpurTop']
    m = two('SpurTop', '#a77fe0', '#f0a9a4', .16, .8); nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket; g = N.new('ShaderNodeNewGeometry')
    def mx(f, a, col, mode='MIX'):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; L.new(a, x.inputs[6]); x.inputs[7].default_value = (*B.lin(col), 1); L.new(f, x.inputs[0]); return x.outputs[2]
    def mr(v, a, b, hi=1.):
        r = N.new('ShaderNodeMapRange'); L.new(v, r.inputs['Value']); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; r.inputs['To Max'].default_value = hi; return r.outputs[0]
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 6; L.new(g.outputs['Position'], n.inputs['Vector']); c = mx(mr(n.outputs['Fac'], .45, .7, .55), src, '#ffe0c0')
    v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .42; ad = N.new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; L.new(n.outputs['Color'], ad.inputs[0]); ad.inputs[1].default_value = (.5, .5, .5); L.new(g.outputs['Position'], ad.inputs[2]); L.new(ad.outputs[0], v.inputs['Vector']); c = mx(mr(v.outputs['Distance'], .035, .008, .75), c, '#5a3a8c')
    w = N.new('ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value = 3.2; L.new(g.outputs['Position'], w.inputs['Vector']); c = mx(mr(w.outputs['Distance'], .15, .11), c, '#fff0d8'); L.new(c, p.inputs['Base Color']); return m

def spur():
    """Broken rock slab leaning out over the hole. Flat-ish sandy top, layered rock sides, corals; returns nothing (use spz for feet)."""
    na, nl = 18, 64; vs, fs, mi = [], [], []
    for j in range(nl + 1):
        t = j / nl; c = spine(t); w = sp_w(t) * (1 + .16 * n2(t * 60, 1, 5., 2.)); th = 3.0 + 26 * (1 - t) ** 1.6
        for i in range(na): x = c.x + (2 * i / (na - 1) - 1) * w; vs.append((x, c.y, spz(x, c.y) - .35 * abs(2 * i / (na - 1) - 1) ** 6))
        for i in range(na):
            a = math.pi * i / (na - 1); q = Vector((math.cos(a) * w * (1.0 - .12 * abs(math.sin(a)) ** 3), 0, -math.sin(a) ** .75 * th)); f = 1 + .22 * noise.noise(Vector((q.x * .35, c.y * .22, q.z * .5))) * (0 if i in (0, na - 1) else 1); vs.append((c.x + q.x * f, c.y, c.z - .35 + q.z * f))
    R = na * 2
    for j in range(nl):
        for i in range(na - 1): fs.append((j * R + i, (j + 1) * R + i, (j + 1) * R + i + 1, j * R + i + 1)); mi.append(0)
        for i in range(na - 1): fs.append((j * R + na + i, (j + 1) * R + na + i, (j + 1) * R + na + i + 1, j * R + na + i + 1)); mi.append(1)
        fs += [(j * R + na - 1, (j + 1) * R + na - 1, (j + 1) * R + na, j * R + na), (j * R, j * R + 2 * na - 1, (j + 1) * R + 2 * na - 1, (j + 1) * R)]; mi += [1, 1]
    fs.append([nl * R + i for i in range(na)] + [nl * R + na + i for i in range(na)]); mi.append(1)
    me = bpy.data.meshes.new('Spur'); me.from_pydata(vs, [], fs); me.materials.append(spur_top()); me.materials.append(rock()); me.polygons.foreach_set('material_index', mi); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); T.link(bpy.data.objects.new('Spur', me))

def bulb(c, loc, s, rz=0):
    """One glowing plant (same look as D.flora)."""
    key = f'P_bulb{c}'
    if key not in W._P:
        o = []
        for j in range(5): an = j * 1.26; h = .7 + .28 * j; p0 = Vector((math.cos(an) * .22, math.sin(an) * .22, 0)); p1 = Vector((math.cos(an) * .42, math.sin(an) * .42, h)); e = T.cyl('s', .045, .03, (p1 - p0).length, (p0 + p1) / 2, two('BulbStem', '#3f7fb0', '#6a5fc0'), seg=6); e.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler(); o += [e, T.sphere('b', .15, p1, B.glow(f'Bulb{c}', c, 1.5), seg=10, ring=8)]
        W._P[key] = join(o, key)
    return put(W._P[key], loc, (0, 0, rz), s)
def town():
    """D.town() with the sand pad cut back where the print presses into its edge (the shared flat pad would float over the little toe)."""
    D.town(); o = bpy.data.objects['TownPad']; m = o.data.materials[0]; bpy.data.objects.remove(o); bm = bmesh.new(); c = bm.verts.new((0, 0, .05)); ri = []
    for k in range(180):
        a = k * math.tau / 180; r = 54.0
        while r > 40 and gz(math.cos(a) * r, math.sin(a) * r) < -.05: r -= .5
        ri.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, .05)))
    for k in range(180): bm.faces.new((c, ri[k], ri[(k + 1) % 180]))
    T.mesh_obj('TownPad', bm, m)

def puddle(name, x, y, z, r, seed=0):
    """Shiny irregular puddle (mirrors lamps and sky)."""
    m = B.mat('PuddleQ3', '#9fb8ee', .04, metal=1.0); bm = bmesh.new(); n = 40; vs = [bm.verts.new((math.cos(a) * r * (1 + .5 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, seed * 3.7)))), math.sin(a) * r * .8 * (1 + .5 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, seed * 3.7 + 9)))), 0)) for a in [k * math.tau / n for k in range(n)]]
    bm.faces.new(vs); o = T.mesh_obj(name, bm, m); o.location = (x, y, z); return o

def lamp(name, loc, col, e, r=.4):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = e; d.color = B.lin(col); d.shadow_soft_size = r; o = bpy.data.objects.new(name, d); T.link(o); o.location = loc; o.visible_glossy = False; return o      # hidden from mirrors: puddles would show a white disc

def pace(F, up, slow, end, floor=.1):
    """Camera progress table u(f), 0 -> 1: speeds up over `up` frames, slows from `slow` to `end`, never fully stops (floor)."""
    v = [sm(0, up, f + .5) * (1 - (1 - floor) * sm(slow, end, f)) for f in range(F * 4 + 4)] if 0 else [sm(0, up, k / 4 + .5) * (1 - (1 - floor) * sm(slow, end, k / 4)) for k in range(F * 4)]
    c = [0.]
    for q in v: c.append(c[-1] + q)
    return lambda f: c[max(0, min(len(c) - 1, int(round((f - 1) * 4))))] / c[int((F - 1) * 4)]

BIO = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b']

def garden(n, fpos, fz, seed=1, s=(.3, .8), glow=.35, clear=()):
    """Scatter small corals / bulbs / rocks / stars: fpos(r) -> (x, y), fz(x, y) -> z."""
    r = random.Random(seed); k = t = 0
    while k < n and t < n * 20:
        t += 1; x, y = fpos(r)
        if any((x - a) ** 2 + (y - b) ** 2 < c * c for a, b, c in clear): continue
        q = r.random(); sc = r.uniform(*s); z = fz(x, y); k += 1
        if q < glow: bulb(BIO[r.randrange(4)], (x, y, z), sc, r.uniform(0, 6))
        elif q < glow + .15: put(W.rock_mesh(r.randrange(6)), (x, y, z), (0, 0, r.uniform(0, 6)), sc)
        else: put(W.coral_mesh(r.choice(W.KINDS), r.randrange(8)), (x, y, z), (0, 0, r.uniform(0, 6)), sc)

def everest(h=1350.0, R=335.0, flag=True):
    """Everest: ridged flat-shaded mountain, white snow with blue-violet rock faces and a red flag on the summit. Origin = base centre."""
    na, nr = 150, 84; vs, fs = [(0, 0, h)], []
    def hh(a, t):
        c, s = math.cos(a), math.sin(a); px, py = c * t * 3.0, s * t * 3.0; rg = 1 - abs(math.sin(a * 1.5 + .7 + .9 * n2(px, py, 1.4, 3.))); sp = 1 - abs(n2(px, py, .55, 7.)) * 2.1; s3 = 1 - abs(n2(px, py, .22, 2.)) * 2
        z = 1 - t ** 1.12 + sm(0, .25, t) * (1 - t) ** .6 * (.24 * (rg - .55) + .08 * (sp - .55) + .03 * (s3 - .5)) + .014 * sm(0, .06, t) * (s3 - .5); return z * h
    for i in range(1, nr + 1):
        t = (i / nr) ** 1.15
        for k in range(na): a = k * math.tau / na; q = R * t * (1 + .10 * n2(math.cos(a) * 2, math.sin(a) * 2, .7, 1.)); vs.append((math.cos(a) * q, math.sin(a) * q, max(-60, hh(a, t)) if i < nr else -60))
    fs += [(0, 1 + k, 1 + (k + 1) % na) for k in range(na)]
    for i in range(nr - 1):
        for k in range(na): p = 1 + i * na; k2 = (k + 1) % na; fs.append((p + k, p + na + k, p + na + k2, p + k2))
    me = bpy.data.meshes.new('Everest'); me.from_pydata(vs, [], fs); m = two('EvSnow', '#ffffff', '#e6f2ff', .03, .7); nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.016, .016, .0062); L.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], n.inputs['Vector'])      # rock ribs show through the snow (shader, so edges stay fine close up)
    f = N.new('ShaderNodeMapRange'); L.new(n.outputs['Fac'], f.inputs['Value']); f.inputs['From Min'].default_value = .545; f.inputs['From Max'].default_value = .565; k = N.new('ShaderNodeMix'); k.data_type = 'RGBA'; L.new(f.outputs[0], k.inputs[0]); L.new(src, k.inputs[6]); rk = N.new('ShaderNodeValToRGB'); rk.color_ramp.elements[0].color = (*B.lin('#3f5cc4'), 1); rk.color_ramp.elements[1].color = (*B.lin('#9a72d0'), 1); rk.color_ramp.elements[0].position = .56; rk.color_ramp.elements[1].position = .68; L.new(n.outputs['Fac'], rk.inputs[0]); L.new(rk.outputs[0], k.inputs[7]); L.new(k.outputs[2], p.inputs['Base Color'])
    L.new(k.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .15 * T.gain(); me.materials.append(_fog(m, -760, -1560, .84, '#2436a8', .6)); o = bpy.data.objects.new('Everest', me); T.link(o)
    if flag:
        T.cyl('evp', 2.4, 1.8, 50, (0, 0, h + 20), M('PoleW', '#ffffff'), seg=8).parent = o; bm = bmesh.new(); g = [[bm.verts.new((2 + 5 * i, 2. * math.sin(i * 1.1), h + 44 - 11 * j)) for j in (0, 1, 2)] for i in range(8)]
        for i in range(7):
            for j in range(2): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        T.mesh_obj('evf', bm, M('EvFlag', '#ff3b3b', .6, emit=.25)).parent = o
    return o

def snow_burst(ev, f_land, h=1350.0, base=-TD, n=150, seed=5):
    """Loose snow lagging behind the falling mountain, then a white cloud ring rolling out at its foot."""
    r = random.Random(seed); m = _fog(M('SnowPuff', '#f4f9ff', .8, emit=.12), -900, -1750, .42, '#3f5ad0', .7); x0, y0 = ev.location.x, ev.location.y
    for k in range(n):
        a = r.uniform(0, 6.28); d = r.uniform(20, 260); o = T.sphere(f'sn{k}', r.uniform(1.8, 7) * r.uniform(.6, 1), (0, 0, 0), m, (1, r.uniform(.7, 1), r.uniform(.8, 2.4)), seg=8, ring=6); z = r.uniform(.15, 1.15) * h; lag = r.uniform(1.5, 6)
        for f, zz in ((1, 2700), (f_land - 11 + lag, 700 + z), (f_land + lag, base + z), (f_land + 9 + lag, base + z * .4)): A.key_obj(o, f, (x0 + math.cos(a) * d * (1.1 if f > f_land else 1), y0 + math.sin(a) * d * (1.1 if f > f_land else 1), zz))
        A.linear([o])
    for k in range(130):
        a = k * 2.399; s = r.uniform(16, 46); up = r.uniform(0, 1) ** 1.5; o = T.sphere(f'sb{k}', 1, (0, 0, 0), m, seg=12, ring=8)
        for f, q, dd, z in ((1, .001, 200, 0), (f_land, .001, 230, 0), (f_land + 2, .8, 315, 60 + 160 * up), (f_land + 5, 1.1, 335 - 50 * up, 120 + 430 * up), (f_land + 11, 1.25, 350 - 60 * up, 150 + 560 * up)): A.key_obj(o, f, (x0 + math.cos(a) * dd, y0 + math.sin(a) * dd, base + z), None, s * q)

def lantern(name, c, side='R', e=60, col='#ffd98a'):
    """Hand lantern with a real warm light, held by Blocky c."""
    g = B.empty(name); K_ = M('LhDark', '#2b3a5a', .5); T.cyl(name + 'b', .13, .13, .05, (0, 0, -.34), K_, seg=12).parent = g; T.cyl(name + 'g', .10, .10, .24, (0, 0, -.2), B.glow('LanternG', col, 2.6), seg=12).parent = g; T.cyl(name + 't', .14, .04, .09, (0, 0, -.04), K_, seg=12).parent = g
    d = bpy.data.lights.new(name + 'L', 'POINT'); d.energy = e; d.color = (1, .74, .42); d.shadow_soft_size = .2; o = bpy.data.objects.new(name + 'L', d); T.link(o); o.parent = g; o.location = (0, 0, -.2); o.visible_glossy = False
    for q in g.children: q.visible_shadow = False
    BT.hold(c, g, side, (0, 0, -1.02)); return g

# ------------------------------------------------------------------------------------ RAIN (D.rain stops after 1 of its 6 groups, and its wrap keys ease / jump)
def rain(cam, look, n=3200, f_start=7, F=40, spread=34, dmin=3.4, dmax=46, v=.78, seed=3):
    """Every drop falls once, straight and steady (no wrap, no jump): v = metres per key frame (12 fps unit). Streaks get thicker with
    distance so far rain still shows; none closer than 1.3 m to the lens path. cam, look = xy points at the shot start. Returns the moving empties."""
    r = random.Random(seed); az0 = math.atan2(look[1] - cam[1], look[0] - cam[0]); m = B.mat('RainQ3', '#a9d2ff', .25, emit=.20); out = []; G = 6
    for lay in range(G):                                       # 6 groups switch on one after the other: drizzle -> downpour
        vv = v * (.9 + .05 * lay); lean = .02 + .006 * lay; vs, fs = [], []
        for _ in range(n // G):
            d = dmin + (dmax - dmin) * r.random() ** 1.3; a = az0 + rad(r.uniform(-spread, spread)); x, y = cam[0] + math.cos(a) * d, cam[1] + math.sin(a) * d; R = (.0026 + .00095 * d) * r.uniform(.8, 1.2); L = r.uniform(.30, .62) * (1 + d / 60)
            z = r.uniform(0, vv * F + .8 * d + 6); k = len(vs)
            for q in (0, 1): vs += [(x + math.cos(b) * R + lean * L * q, y + math.sin(b) * R, z + L * q) for b in (0, 2.09, 4.19)]
            fs += [(k + i, k + (i + 1) % 3, k + 3 + (i + 1) % 3, k + 3 + i) for i in range(3)]
        me = bpy.data.meshes.new(f'Rain{lay}'); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new(f'Rain{lay}', me); T.link(o); o.visible_shadow = False
        for f in (0, F + 2): A.key_obj(o, f, (0, 0, -vv * f))
        for f, h in ((0, True), (f_start + 1.5 * lay, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
        out.append(o)
    return out
def rain_fix(objs):
    """After B.finish(): straight steady fall, hard on/off switch."""
    for o in objs:
        for fc in B._fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if fc.data_path == 'hide_render' else 'LINEAR'

def splashes(spots, f0=12, F=40, seed=2, every=5):
    """Little crowns that pop where drops land: spots = [(x, y, z, size)]. Each one repeats with its own offset."""
    m = B.mat('RainQ3', '#a9d2ff', .25, emit=.20); r = random.Random(seed); key = 'P_splash'
    if key not in W._P:
        o = [T.tube('sr', [(math.cos(a) * .5, math.sin(a) * .5, .02) for a in [k * math.tau / 14 for k in range(15)]], .035, m)]
        for k in range(6): a = k * math.tau / 6; e = T.cyl('sc', .03, .012, .42, (math.cos(a) * .42, math.sin(a) * .42, .20), m, seg=5); e.rotation_euler = Vector((math.cos(a) * .6, math.sin(a) * .6, 1)).to_track_quat('Z', 'Y').to_euler(); o += [e, T.sphere('sd', .05, (math.cos(a) * .58, math.sin(a) * .58, .5), m, seg=6, ring=4)]
        W._P[key] = join(o, key)
    out = []
    for k, (x, y, z, s) in enumerate(spots):
        o = put(W._P[key], (x, y, z), (0, 0, r.uniform(0, 6)), .001); o.visible_shadow = False; f = f0 + r.uniform(0, every); A.key_obj(o, 1, None, None, .001)
        while f < F + 2:
            for q, a, b in ((0, .001, .001), (.8, .7, 1.0), (1.8, 1.15, .75), (2.8, 1.5, .02), (2.85, .001, .001)): A.key_obj(o, f + q, None, None, (max(.001, s * a), max(.001, s * a), max(.001, s * b)))
            f += every + r.uniform(0, 2.5)
        out.append(o)
    return out

def dress_ends(ks):
    """Lit windows, frames, flower boxes and ribs on the bare short sides of inner container homes hm<k> (they face the camera in shot 12)."""
    Y, Wh = M('WinWarm', '#ffd98a', .5, emit=1.1), M('LgWhite', '#fdfdfb', .5); r = random.Random(7)
    for k in ks:
        g = 0
        while bpy.data.objects.get(f'hm{k}g{g}'):
            p = bpy.data.objects[f'hm{k}g{g}']; c = bpy.data.objects[f'hm{k}b{g}'].data.materials[0]; nm = f'hm{k}{g}'
            for s in (-1, 1):
                for y in (-1.45, -1.1, 1.1, 1.45): T.box(nm + 'er', (.10, .14, 2.4), (s * 3.72, y, 1.35), bpy.data.materials.get('ContD' + c.name[4:], c)).parent = p
                T.box(nm + 'ef', (.12, 1.62, 1.5), (s * 3.72, 0, 1.55), Wh).parent = p; T.box(nm + 'ew', (.12, 1.36, 1.24), (s * 3.76, 0, 1.55), Y).parent = p
                T.box(nm + 'em', (.14, .08, 1.24), (s * 3.78, 0, 1.55), Wh).parent = p; T.box(nm + 'en', (.14, 1.36, .08), (s * 3.78, 0, 1.55), Wh).parent = p; B.rbox(nm + 'eb', (.42, 1.6, .3), (s * 3.95, 0, .66), M('BenchW', '#e08a3c', .6), p, .04)
                for q in range(4): T.sphere(nm + 'eq', .19, (s * 3.97, -.6 + q * .4, .88), M(f'Flw{q % 3}', ['#ff5d8f', '#ffd23f', '#5fe08a'][q % 3], .6), seg=10, ring=8).parent = p
            g += 1
