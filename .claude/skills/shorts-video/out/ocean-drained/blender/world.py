"""World for 'If the Ocean Drained Overnight' (Roblox-style, dry ocean).   import world as W
Built new for this video on blender/blocky.py (rig, faces), blocky_town.py and blocky_act.py. Metres, Z up, keys in 12 fps units.

AXES: the shoreline runs along X at y = 0. LAND is y > 0 (north), the EMPTY SEA is y < 0 (south). People looking out to sea
face -Y (= Blocky default, rot_z 0). The sun is behind a camera that looks north, so sea-side views are front lit.
GROUND: W.gz(x, y) = height of beach / seabed anywhere (feet, props and corals sit on it).
  y 26+ promenade z 4 | 26..0 beach slopes 3.2 -> 0.4 | 0..-52 to z -9 | -40..-135 down to z -26 | shelf | y ~ -168 (W.edge_y(x)) SHELF EDGE.
THE DROP (user: 'needs to look unrealistically deep'): W.cliff() terraced rainbow wall from the edge down 1300 m to FLOOR_Z, fading into dark blue
  with glowing dots; W.spires() rock towers with coral tops standing in the abyss. gz() is only valid on the shelf (y > edge_y).
SETS: W.beach() everything of the shore (town, promenade, pier, wheel, umbrellas) | W.reef(...) coral scatter | W.boats() stranded boats.
CAST: W.me() narrator (orange hoodie, blue shorts, snorkel mask on the head), W.beach_folk(i), W.crowd(spots).
LOOK (user): color, sharpness, detail in every frame: near + middle + far detail, no empty sand, no grey.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler, noise
SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender')
sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
rad = math.radians
M = B.mat
H = {}
_P = {}
EDGE_Y = -168.0; DEEP = 1300.0; FLOOR_Z = -1330.0

# ==================================================================================== SETUP
def setup(mode='day', spp=16, pct=100, blur=True):
    """'day' = bright morning at the coast."""
    s = B.reset(spp=spp, pct=pct, blur=blur); H.clear(); _P.clear(); _COLS.clear()
    s.render.use_motion_blur = False                         # user 2026-12-21: blur made the moving video 'grainy'; crisp frames only
    if mode == 'day':
        H['sun'] = B.sunny(elev=40, azim=-38, energy=3.9, top='#2f7fd6', mid='#6fb4ee', horizon='#cfe9fb', amb=0.75, sun_color=(1.0, 0.92, 0.78), amb_color='#8fbdf0')
        T.HAZE[:] = [B.lin('#bfe0f7'), 260.0, 5200.0, 0.62]
    return s

def sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def n2(x, y, s, k=0.0): return noise.noise(Vector((x / s, y / s, k)))

def edge_y(x): return EDGE_Y + 22 * n2(x, 0, 75.0, 4.0) + 7 * n2(x, 0, 17.0, 9.0) + 2 * n2(x, 0, 5.0, 2.0)

def gz(x, y):
    """Ground height of beach + dry seabed."""
    if y >= 26: return 4.0
    if y >= 0:
        t = y / 26.0; return 0.4 + 2.8 * t + 0.10 * n2(x, y, 5.0, 2.0) * (1 - t) + 0.8 * sm(0.86, 1.0, t)
    d = -y
    z = 0.4 - 9.0 * sm(-6, 52, d) - 17.0 * sm(40, 135, d) - 9.0 * sm(130, 400, d)
    w = sm(4, 40, d)
    z += w * (1.5 * n2(x, y, 26.0, 1.0) + 0.55 * n2(x, y, 9.0, 5.0) + 3.4 * n2(x, y, 90.0, 8.0) * sm(30, 120, d))
    ch = abs(x + 0.10 * y + 30 * n2(0, y, 80.0, 3.0) + 70)                # a dry tidal channel that wanders out to sea
    z -= w * 4.0 * (1 - sm(0, 16, ch))
    z -= 7.0 * sm(16, 0, y - edge_y(x))
    return z

# ==================================================================================== MATERIALS
def seabed_mat():
    """Painted sand: golden beach -> peach / turquoise-stained seabed, ripples, darker damp patches, coral-dust speckles."""
    if 'Seabed' in B._M: return B._M['Seabed']
    m = bpy.data.materials.new('Seabed'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sp.inputs[0])
    def ramp(v, stops, interp='EASE'):
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = interp; e = r.color_ramp.elements
        while len(e) < len(stops): e.new(0.5)
        for q, (pos, c) in zip(e, stops): q.position = pos; q.color = (*B.lin(c), 1)
        L.new(v, r.inputs['Fac']); return r.outputs['Color']
    def mrange(v, a, b, lo=0.0, hi=1.0):
        r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L.new(v, r.inputs['Value'])
        for k, x in (('From Min', a), ('From Max', b), ('To Min', lo), ('To Max', hi)): r.inputs[k].default_value = x
        return r.outputs[0]
    def nz(scale, det=3.0, dist=0.0):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dist
        L.new(g.outputs['Position'], n.inputs['Vector']); return n.outputs['Fac']
    def mix(f, a, b, mode='MIX'):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
        if isinstance(f, (int, float)): x.inputs['Factor'].default_value = f
        else: L.new(f, x.inputs['Factor'])
        for i, c in ((6, a), (7, b)):
            if isinstance(c, str): x.inputs[i].default_value = (*B.lin(c), 1)
            else: L.new(c, x.inputs[i])
        return x.outputs[2]
    base = ramp(mrange(sp.outputs['Y'], -175, 26), [(0.0, '#c9768a'), (0.25, '#d9936e'), (0.62, '#dfae72'), (0.83, '#e9bd7c'), (0.90, '#f6d99c'), (1.0, '#fbe6b4')])
    c = mix(mrange(nz(0.045, 4, 0.6), 0.50, 0.62), base, '#93a94a')                          # olive algae stains (never blue-green: it reads as water)
    sea = mrange(sp.outputs['Y'], -3, -22)
    c = mix(sea, base, c)
    c = mix(mrange(nz(0.11, 3, 0.4), 0.56, 0.64, 0, 0.55), c, mix(sea, c, '#d2737c'))        # coral-dust pink patches
    wob = N.new('ShaderNodeMath'); wob.operation = 'MULTIPLY_ADD'; L.new(nz(0.22, 3), wob.inputs[0]); wob.inputs[1].default_value = 5.0; L.new(sp.outputs['Y'], wob.inputs[2])
    c = mix(mrange(wob.outputs[0], 1.2, 0.6, 0, 0.42), c, mix(0.6, c, '#b9743f'))              # damp below the old waterline
    sl = N.new('ShaderNodeMath'); sl.operation = 'SUBTRACT'; L.new(wob.outputs[0], sl.inputs[0]); sl.inputs[1].default_value = 0.95; ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sl.outputs[0], ab.inputs[0])
    c = mix(mrange(ab.outputs[0], 0.30, 0.12, 0, 0.8), c, '#fffaf0')                            # dried salt line
    fine = nz(1.6, 4); c = mix(mrange(fine, 0.35, 0.7, 0.0, 0.28), c, '#ffffff', 'SOFT_LIGHT')
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 1.9; L.new(g.outputs['Position'], vor.inputs['Vector'])
    dots = mrange(vor.outputs['Distance'], 0.10, 0.07)                                        # shells / pebbles
    dcol = mix(0.55, vor.outputs['Color'], '#ffe9d6'); c = mix(dots, c, dcol)
    steep = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['True Normal'], steep.inputs[0])
    lay = N.new('ShaderNodeTexWave'); lay.bands_direction = 'Z'; lay.inputs['Scale'].default_value = 0.035; lay.inputs['Distortion'].default_value = 5.0
    lay.inputs['Detail'].default_value = 3.0; lay.inputs['Detail Scale'].default_value = 0.6; L.new(g.outputs['Position'], lay.inputs['Vector'])
    cliff = ramp(lay.outputs['Fac'], [(0.0, '#4b4f8c'), (0.3, '#b0607a'), (0.55, '#e39a68'), (0.8, '#7b5aa6'), (1.0, '#f0c188')])
    c = mix(mrange(steep.outputs['Z'], 0.80, 0.55), c, cliff)
    L.new(c, p.inputs['Base Color'])
    L.new(mrange(nz(0.045, 4, 0.6), 0.50, 0.62, 0.85, 0.42), p.inputs['Roughness'])
    wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 0.95; wv.inputs['Distortion'].default_value = 7.0
    wv.inputs['Detail'].default_value = 2.0; wv.inputs['Detail Scale'].default_value = 0.35; L.new(g.outputs['Position'], wv.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(wv.outputs['Fac'], ad.inputs[0]); L.new(fine, ad.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; bp.inputs['Distance'].default_value = 0.09; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p); B._M['Seabed'] = m; return m

def cliff_mat():
    """Banded canyon rock: coral, gold, teal-violet layers that sink into deep blue darkness."""
    if 'Cliff' in B._M: return B._M['Cliff']
    m = bpy.data.materials.new('Cliff'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = .85
    g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sp.inputs[0])
    def nz(vec, scale, det=4.0):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; L.new(vec, n.inputs['Vector']); return n.outputs['Fac']
    def mth(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L.new(x, n.inputs[k])
        return n.outputs[0]
    def ramp(v, stops, interp):
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = interp; e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (pos, c) in zip(e, stops): q.position = pos; q.color = (*B.lin(c), 1)
        L.new(v, r.inputs['Fac']); return r.outputs['Color']
    h = mth('ADD', sp.outputs['Z'], mth('MULTIPLY', nz(g.outputs['Position'], .018), 34.0))
    fr = mth('FRACT', mth('DIVIDE', h, 96.0), 0.0)
    bands = ramp(fr, [(0, '#cf6a5e'), (.13, '#eda765'), (.24, '#f8d492'), (.30, '#d97a55'), (.46, '#b9566a'), (.58, '#e79a7c'), (.70, '#a8587f'), (.78, '#f0b574'), (.92, '#7f5f9e')], 'CONSTANT')
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SOFT_LIGHT'; mx.inputs['Factor'].default_value = .6; L.new(bands, mx.inputs[6]); 
    gr = ramp(nz(g.outputs['Position'], .35, 5), [(.35, '#3a3a3a'), (.65, '#e0e0e0')], 'LINEAR'); L.new(gr, mx.inputs[7])
    d = N.new('ShaderNodeMapRange'); d.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['Z'], d.inputs['Value']); d.inputs['From Min'].default_value = -95; d.inputs['From Max'].default_value = -430; d.inputs['To Max'].default_value = .95
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; L.new(d.outputs[0], dk.inputs['Factor']); L.new(mx.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (*B.lin('#101f63'), 1)
    L.new(dk.outputs[2], p.inputs['Base Color'])
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .7; b.inputs['Distance'].default_value = 1.6; L.new(nz(g.outputs['Position'], .22, 6), b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    # depth fog: far below everything melts into glowing dark blue (not sky haze)
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*B.lin('#12307f'), 1); em.inputs['Strength'].default_value = T.gain() * .6
    ms = N.new('ShaderNodeMixShader'); d2 = N.new('ShaderNodeMapRange'); d2.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['Z'], d2.inputs['Value']); d2.inputs['From Min'].default_value = -130; d2.inputs['From Max'].default_value = -900; d2.inputs['To Max'].default_value = .8
    L.new(d2.outputs[0], ms.inputs[0]); L.new(p.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], N['Material Output'].inputs['Surface'])
    m.cycles.emission_sampling = 'NONE'; B._M['Cliff'] = m; return m

def two(name, c1, c2, scale=3.0, rough=0.6):
    """Colour with noise mottling (never a flat plastic patch)."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4.0
    L.new(tc.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.38; r.color_ramp.elements[1].position = 0.62
    r.color_ramp.elements[0].color = (*B.lin(c1), 1); r.color_ramp.elements[1].color = (*B.lin(c2), 1)
    L.new(n.outputs['Fac'], r.inputs['Fac']); L.new(r.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.3; b.inputs['Distance'].default_value = 0.05; L.new(n.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p); B._M[name] = m; return m

# ==================================================================================== MESH HELPERS
def join(objs, name):
    """Merge objects into one mesh datablock (prototype for cheap copies). Pure bmesh: no operators, no depsgraph (100x faster)."""
    bm = bmesh.new(); mats = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o) if o.type == 'CURVE' else o.data; n0 = len(bm.faces); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        ms = [m for m in (o.data.materials if len(o.data.materials) else [])]; mx = Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); vs = set()
        for k in range(n0, len(bm.faces)):
            f = bm.faces[k]; m = ms[min(f.material_index, len(ms) - 1)] if ms else None
            if m not in mats: mats.append(m)
            f.material_index = mats.index(m); vs.update(f.verts)
        bmesh.ops.transform(bm, matrix=mx, verts=list(vs))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in objs: bpy.data.objects.remove(o)
    me.use_fake_user = True; return me

def put(me, loc, rot=(0, 0, 0), s=1.0, parent=None, name=None):
    o = bpy.data.objects.new(name or me.name, me); T.link(o); o.location = loc; o.rotation_euler = rot
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    if parent: o.parent = parent
    return o

def hull(name, L=10.0, Wd=3.2, Hh=1.8, low='#b5352c', top='#ffffff', stripe='#1f4e9c', sheer=0.25, blunt=0.0, n=18, deck='#c98f58'):
    """Boat hull, bow at -Y, keel z 0. Rings: keel, bilge, side, stripe, gunwale + deck. Returns object."""
    bm = bmesh.new(); rows = []
    for i in range(n + 1):
        t = i / n; y = -L / 2 + L * t
        w = (1 - (1 - min(1.0, t / (0.42 - 0.2 * blunt))) ** (2.0 + 2 * blunt)) * (1 - 0.18 * sm(0.75, 1.0, t)); w = max(w, 0.02) * Wd / 2
        zz = Hh * (1 + sheer * (1 - t) ** 3 * 1.6 + 0.08 * sm(0.7, 1, t)); kz = Hh * 0.35 * (1 - sm(0, 0.16, t))
        pr = [(0.0, kz), (0.62 * w, kz + 0.10 * Hh), (0.93 * w, 0.48 * Hh), (0.97 * w, 0.62 * Hh), (1.0 * w, 0.70 * Hh), (1.05 * w, zz), (0.94 * w, zz), (0.90 * w, zz - 0.16 * Hh)]
        yy = lambda z: y - (0.10 * L) * (z / Hh) * (1 - sm(0, 0.3, t))
        rows.append([[bm.verts.new((sx * a, yy(z), z)) for a, z in pr] for sx in (1, -1)])
    mi = [0, 0, 0, 2, 1, 1, 1]
    for i in range(n):
        for s in (0, 1):
            for k in range(7):
                q = [rows[i][s][k], rows[i + 1][s][k], rows[i + 1][s][k + 1], rows[i][s][k + 1]]
                f = bm.faces.new(q if s == 0 else q[::-1]); f.material_index = mi[k]
        f = bm.faces.new([rows[i][0][7], rows[i + 1][0][7], rows[i + 1][1][7], rows[i][1][7]]); f.material_index = 3
    for s in (0, 1):
        for k in range(1, 7):
            pass
    st = rows[n]; f = bm.faces.new([v for v in st[0][:6]] + [v for v in st[1][:6]][::-1]); f.material_index = 1
    f = bm.faces.new([st[0][5], st[0][7], st[1][7], st[1][5]]); f.material_index = 1
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001 * L); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = T.mesh_obj(name, bm, None)
    for m in (two(f'HullLow{low}', low, '#7d3a2a', 0.5), M(f'HullTop{top}', top, 0.4), M(f'HullStr{stripe}', stripe, 0.4), two(f'Deck{deck}', deck, '#a97442', 1.0)): o.data.materials.append(m)
    return o

# ==================================================================================== CORAL / SEA LIFE PROTOTYPES
CORAL = ['#ff5d8f', '#ff8a3d', '#b45cf0', '#ffd23f', '#19c8c0', '#ff4b4b', '#7ee05a', '#4f86ff']
def _coral(kind, c, seed):
    r = random.Random(seed); m = two(f'Coral{c}', c, tuple(min(1, x * 1.25 + 0.08) for x in [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]), 4.0, 0.55); o = []
    if kind == 'branch':
        def br(p, d, L, R, k):
            q = p + d * L; e = T.cyl('b', R, R * 0.72, L * 1.04, (p + q) / 2, m, seg=7); e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.append(e)
            if k == 0: o.append(T.sphere('t', R * 0.95, q, m, seg=8, ring=6)); return
            for j in range(3 if k > 1 else 2):
                a = j * 2.1 + r.uniform(0, 1.5); nd = (d + Vector((math.cos(a), math.sin(a), 0.25)) * r.uniform(0.5, 0.8)).normalized(); br(q, nd, L * r.uniform(0.62, 0.8), R * 0.7, k - 1)
        for a in (0.3, 2.5, 4.4): br(Vector((0, 0, -0.1)), Vector((math.cos(a) * .35, math.sin(a) * .35, 1)).normalized(), 0.62, 0.12, 2)
    elif kind == 'brain':
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.8)
        for v in bm.verts:
            f = math.sin(9 * noise.noise(v.co * 1.7 + Vector((seed, 0, 0))) * 3.0); v.co *= 1 + 0.055 * f; v.co.z = max(v.co.z * 0.8, -0.25)
        o.append(T.mesh_obj('br', bm, m, smooth=True))
    elif kind == 'tubes':
        for k in range(8):
            a = k * 2.4; d = 0.12 * math.sqrt(k) * 1.6; h = r.uniform(0.6, 1.5); R = r.uniform(0.11, 0.18)
            e = T.cyl('t', R * 0.8, R, h, (math.cos(a) * d, math.sin(a) * d, h / 2 - 0.05), m, seg=10); e.rotation_euler = (r.uniform(-.2, .2), r.uniform(-.2, .2), 0); o.append(e)
            i = T.cyl('i', R * 0.72, R * 0.72, 0.04, (math.cos(a) * d, math.sin(a) * d, h - 0.03), M('CoralHole', '#4a1f3d', 0.9), seg=10); i.rotation_euler = e.rotation_euler; o.append(i)
    elif kind == 'table':
        o.append(T.cyl('s', 0.22, 0.14, 0.7, (0, 0, 0.3), m, seg=8))
        for k, (R, z) in enumerate(((1.1, 0.68), (0.75, 0.98), (0.45, 1.22))):
            e = T.cyl('d', R * 0.8, R, 0.13, (r.uniform(-.2, .2) * k, r.uniform(-.2, .2) * k, z), m, seg=14); o.append(e); o.append(T.cyl('s2', .1, .1, .3, (e.location.x, e.location.y, z - .15), m, seg=6))
    elif kind == 'fan':
        for k in range(9):
            a = rad(-64 + 16 * k); L = 1.35 - 0.012 * abs(-64 + 16 * k); e = T.cyl('f', 0.05, 0.03, L, (math.sin(a) * L / 2, 0, math.cos(a) * L / 2), m, seg=5); e.rotation_euler = (0, a, 0); o.append(e)
        for R in (0.4, 0.65, 0.9, 1.12):
            o.append(T.tube('r', [(math.sin(rad(x)) * R, 0, math.cos(rad(x)) * R) for x in range(-62, 63, 12)], 0.028, m))
    elif kind == 'anemone':
        o.append(T.cyl('b', 0.4, 0.34, 0.4, (0, 0, 0.15), m, seg=12)); m2 = M('AnemTip', '#fff0c9', 0.5)
        for k in range(16):
            a = k * 2.4; d = 0.08 * math.sqrt(k); dr = Vector((math.cos(a) * d * 2.2, math.sin(a) * d * 2.2, 1)).normalized(); p0 = Vector((math.cos(a) * d, math.sin(a) * d, 0.32))
            e = T.cyl('a', 0.055, 0.035, 0.5, p0 + dr * 0.25, m, seg=6); e.rotation_euler = dr.to_track_quat('Z', 'Y').to_euler(); o.append(e); o.append(T.sphere('t', 0.05, p0 + dr * 0.5, m2, seg=6, ring=5))
    elif kind == 'star':
        bm = bmesh.new(); vs = [bm.verts.new((math.cos(rad(36 * k + 90)) * (0.5 if k % 2 == 0 else 0.2), math.sin(rad(36 * k + 90)) * (0.5 if k % 2 == 0 else 0.2), 0.03)) for k in range(10)]; t = bm.verts.new((0, 0, 0.16)); 
        for k in range(10): bm.faces.new((vs[k], vs[(k + 1) % 10], t))
        o.append(T.mesh_obj('st', bm, m))
    elif kind == 'clam':
        for s in (1, -1):
            bm = bmesh.new(); c0 = bm.verts.new((0, 0, 0.1)); ring = [bm.verts.new((math.cos(rad(a)) * (0.8 + 0.07 * (k % 2)), s * 0.1 + 0.15 * s * math.sin(rad(a)), 0.1 + math.sin(rad(a)) * 0.75)) for k, a in enumerate(range(0, 181, 12))]
            for a, b in zip(ring, ring[1:]): bm.faces.new((c0, a, b))
            e = T.mesh_obj('c', bm, m); md = e.modifiers.new('s', 'SOLIDIFY'); o.append(e)
        o.append(T.sphere('pearl', 0.14, (0, 0, 0.42), M('Pearl', '#fff8ef', 0.15), seg=14, ring=10))
    return join(o, f'P_{kind}_{c}')

def rock_mesh(k):
    key = f'P_rock{k}'
    if key in _P: return _P[key]
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        v.co *= 1 + 0.45 * noise.noise(v.co * 1.1 + Vector((k * 7.0, 0, 0))) + 0.12 * noise.noise(v.co * 3.2 + Vector((k * 3.0, 0, 0))); v.co.z *= 0.72
    c = [('#8a6fae', '#5d6fb0'), ('#c4826a', '#8d5f86'), ('#5f93a8', '#7f77b5')][k % 3]
    o = T.mesh_obj(key, bm, two(f'Rock{k % 3}', *c, 1.6, 0.8)); _P[key] = join([o], key); return _P[key]

def kelp_mesh(k):
    """Kelp that has flopped over: long ribbons lying in S curves with a small standing stub."""
    key = f'P_kelp{k}'
    if key in _P: return _P[key]
    r = random.Random(k); bm = bmesh.new()
    for s in range(6):
        a = r.uniform(0, 6.28); L = r.uniform(2.0, 4.2); prev = None
        for i in range(12):
            t = i / 11; aa = a + 0.9 * math.sin(t * 5 + s); px = math.cos(a) * L * t + 0.25 * math.cos(aa); py = math.sin(a) * L * t + 0.25 * math.sin(aa); z = 0.55 * math.sin(math.pi * min(1, t * 2.2)) * (1 - t) + 0.05
            nx, ny = -math.sin(aa) * 0.13 * (1.1 - t), math.cos(aa) * 0.13 * (1.1 - t); row = (bm.verts.new((px + nx, py + ny, z)), bm.verts.new((px - nx, py - ny, z + 0.05)))
            if prev: bm.faces.new((prev[0], row[0], row[1], prev[1]))
            prev = row
    c = [('#2f9e54', '#7cc242'), ('#1f8f7a', '#4fc48c'), ('#8aa82e', '#c9d24a')][k % 3]
    o = T.mesh_obj(key, bm, two(f'Kelp{k % 3}', *c, 2.0, 0.45), smooth=True); _P[key] = join([o], key); return _P[key]

KINDS = ['branch', 'brain', 'tubes', 'table', 'fan', 'anemone', 'star', 'star', 'clam', 'branch', 'brain']
def coral_mesh(kind, ci):
    c = CORAL[ci % len(CORAL)]; key = f'{kind}{c}'
    if key not in _P: _P[key] = _coral(kind, c, ci * 7 + len(kind))
    return _P[key]

def reef(n=420, x=(-90, 90), y=(-150, -10), seed=1, clear=(), s=(0.6, 1.5), clump=0.45, big=0.06):
    """Scatter coral, rocks, kelp and stars in clumps. clear = [(x, y, r)] kept free."""
    r = random.Random(seed); k = t = 0
    while k < n and t < n * 12:
        t += 1; px, py = r.uniform(*x), r.uniform(*y)
        if py < edge_y(px) + 2: continue
        if noise.noise(Vector((px / 17, py / 17, seed * 3.1))) < 0.02 and r.random() > 1 - clump: continue
        if any((px - a) ** 2 + (py - b) ** 2 < c * c for a, b, c in clear): continue
        q = r.random(); sc = r.uniform(*s) * (r.uniform(2.2, 4.0) if r.random() < big else 1.0); z = gz(px, py)
        if q < 0.20: put(rock_mesh(r.randrange(6)), (px, py, z + 0.1 * sc), (0, 0, r.uniform(0, 6)), sc * 1.1)
        elif q < 0.33: put(kelp_mesh(r.randrange(6)), (px, py, z), (0, 0, r.uniform(0, 6)), sc)
        else:
            kd = r.choice(KINDS); put(coral_mesh(kd, r.randrange(8)), (px, py, z), (r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(0, 6)), sc * (0.75 if kd == 'star' else 1.0))
        k += 1
    return k

# ==================================================================================== TERRAIN
def _lines(lo, hi, a, b, fine, grow=1.09, cap=9.0):
    out = []; v = a
    while v < b: out.append(v); v += fine
    out.append(b); st = fine; v = b
    while v < hi: st = min(st * grow, cap); v += st; out.append(v)
    st = fine; v = a
    while v > lo: st = min(st * grow, cap); v -= st; out.insert(0, v)
    return out

def _wall(name, f, us, hs, m):
    vs = [f(u, h) for h in hs for u in us]; w = len(us)
    fs = [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(len(hs) - 1) for i in range(w - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new(name, me); T.link(o); return o

def _terr(h, step=118.0, w=15.0):
    k = math.floor(h / step); return w * (k + sm(.86, 1.0, h / step - k))

def cliff(ledge_coral=300, glow=260, x=(-420, 420)):
    """The drop: terraced wall from the shelf edge down 1300 m + abyss floor + coral on the ledges + glowing dots far below."""
    def f(u, h):
        e = edge_y(u); z0 = gz(u, e); b = sm(0, 40, h)
        out = .10 * h + _terr(h + 6 * n2(u, 0, 50.0, 3.0)) + b * (26 * abs(n2(u, h * .25, 62.0, 1.0)) + 9 * n2(u, h, 24.0, 2.0) + 3.5 * n2(u, h, 9.0, 7.0))
        return (u, e - out, z0 - h)
    us = _lines(*x, -110, 110, 2.6, 1.05, 12.0); hs = [0, 1.5, 4, 7] + [10 + 4.2 * k for k in range(110)] + [475 + 14 * k for k in range(60)]
    o = _wall('Cliff', f, us, hs, cliff_mat()); H['cliff'] = o
    T.box('AbyssFloor', (9000, 9000, 1), (0, -4300, FLOOR_Z), cliff_mat())
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); r = random.Random(12); k = t = 0
    while k < ledge_coral and t < ledge_coral * 30:
        t += 1; u = r.uniform(-190, 190); loc, nn, _, _ = bvh.ray_cast(Vector((u, edge_y(u) - r.uniform(6, 150), 40)), Vector((0, 0, -1)))
        if loc is None or abs(nn.z) < .55 or loc.z < -720 or loc.z > -40: continue
        q = r.random(); sc = r.uniform(3.5, 9)
        if q < .25: put(rock_mesh(r.randrange(6)), loc, (0, 0, r.uniform(0, 6)), sc)
        else: put(coral_mesh(r.choice(['branch', 'brain', 'tubes', 'table', 'fan', 'branch']), r.randrange(8)), loc, (0, 0, r.uniform(-.8, .8)), sc)
        k += 1
    for k in range(170):
        u = r.uniform(-230, 230); h = r.uniform(270, 900); q = f(u, h); c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]
        T.sphere(f'wglow{k}', r.uniform(.5, 1.9), (q[0], q[1] - .4, q[2]), B.glow(f'Bio{c}', c, 2.4), seg=8, ring=6)
    for k in range(glow):
        c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]; T.sphere(f'glow{k}', r.uniform(1.6, 5), (r.uniform(-700, 700), -330 - 900 * r.random() ** 1.5, FLOOR_Z + r.uniform(5, 330)), B.glow(f'Bio{c}', c, 2.4), seg=8, ring=6)
    return o

def spire(name, x, y, top, R=22, seed=0):
    """Rock tower rising out of the abyss, flat coral garden on top at z = top."""
    def f(u, h):
        rr = R * (.8 + .22 * math.sin(h / 57 + seed)) + .075 * h + .5 * _terr(h + seed * 31, 96, 9); d = Vector((math.cos(u), math.sin(u), 0)); q = d * 1.4
        rr *= 1 + .30 * noise.noise(Vector((q.x + seed * 9, q.y, h / 70))) + .10 * noise.noise(Vector((q.x * 3 + seed, q.y * 3, h / 18)))
        return (x + d.x * rr, y + d.y * rr, top - h)
    us = [k * math.tau / 60 for k in range(61)]; hs = [0, 1, 3, 6] + [10 + 7 * k for k in range(70)] + [505 + 26 * k for k in range(int(max(0, (top - FLOOR_Z - 505) // 26)))]
    o = _wall(name, f, us[::-1], hs, cliff_mat()); r = random.Random(seed + 40)
    bm = bmesh.new(); vs = [bm.verts.new(f(u, 0)) for u in us[:-1]]; bm.faces.new(vs); T.mesh_obj(name + 'top', bm, two('SpireTop', '#f0c98a', '#d98f6a', .2, .9))
    for k in range(16):
        a, d = r.uniform(0, 6.28), R * .62 * math.sqrt(r.random()); put(coral_mesh(r.choice(['branch', 'brain', 'tubes', 'table', 'fan']), r.randrange(8)), (x + math.cos(a) * d, y + math.sin(a) * d, top), (0, 0, r.uniform(0, 6)), R * r.uniform(.12, .3))
    return o

SPIRES = [(-92, -262, -78, 20), (86, -276, -118, 24), (150, -232, -60, 17), (-168, -330, -40, 26), (34, -420, -240, 30), (-60, -520, -190, 34), (190, -470, -110, 36), (-260, -560, -90, 44), (110, -720, -160, 48), (-120, -860, -120, 56), (330, -780, -70, 60), (0, -1100, -200, 70)]
def spires(which=range(12)):
    for k in which: spire(f'Spire{k}', *SPIRES[k][:3], SPIRES[k][3], k)

def terrain(x=(-700, 700), y=(-200, 60), fx=(-45, 45), fy=(-120, 27), fine=0.75):
    xs, ys = _lines(*x, *fx, fine), _lines(*y, *fy, fine)
    vs = [(a, max(b, edge_y(a)), gz(a, max(b, edge_y(a)))) for b in ys for a in xs]; w = len(xs)
    fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]
    me = bpy.data.meshes.new('Seabed'); me.from_pydata(vs, [], fs); me.shade_smooth(); me.materials.append(seabed_mat())
    o = bpy.data.objects.new('Seabed', me); T.link(o); H['ground'] = o; return o

# ==================================================================================== SHORE
def palm(name, loc, h=8.0, seed=0, lean=8):
    """Nicer palm: curved ringed trunk, 11 drooping two-sided fronds, coconuts."""
    key = f'P_palm{seed % 3}'
    if key not in _P:
        r = random.Random(seed % 3); o = []; Mt = two('PalmTrunk2', '#a8744a', '#7d5232', 3.0, 0.9); top = Vector((0, 0, 0))
        for k in range(12):
            t = k / 12; p = Vector((1.1 * t * t, 0, 8 * t)); q = Vector((1.1 * (t + 1 / 12) ** 2, 0, 8 * (t + 1 / 12))); d = (q - p)
            e = T.cyl('k', 0.30 - 0.12 * t, 0.36 - 0.12 * t, d.length * 1.02, (p + q) / 2, Mt, seg=9); e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.append(e); top = q
        for k in range(11):
            a = k * math.tau / 11 + r.uniform(-.15, .15); bm = bmesh.new(); prev = None; L = r.uniform(3.0, 3.8); dr = r.uniform(1.6, 2.6)
            for i in range(9):
                t = i / 8; R = L * t; z = 0.9 * t - dr * t * t; w = 0.55 * math.sin(math.pi * min(1, 0.12 + t * 0.9)); c, s_ = math.cos(a), math.sin(a)
                mid = Vector((c * R, s_ * R, z)); side = Vector((-s_, c, 0)) * w
                row = [bm.verts.new(top + mid + side - Vector((0, 0, w * .45))), bm.verts.new(top + mid), bm.verts.new(top + mid - side - Vector((0, 0, w * .45)))]
                if prev:
                    bm.faces.new((prev[0], row[0], row[1], prev[1])); bm.faces.new((prev[1], row[1], row[2], prev[2]))
                prev = row
            o.append(T.mesh_obj('lf', bm, two(f'PalmLf{k % 2}', ['#2fa84a', '#49c257'][k % 2], ['#5fd05a', '#8fdc4e'][k % 2], 1.2, 0.5)))
        for k in range(4): o.append(T.sphere('co', 0.2, top + Vector((math.cos(k * 1.6) * .28, math.sin(k * 1.6) * .28, -.25)), M('Coco', '#6b4226', 0.8), seg=10, ring=8))
        _P[key] = join(o, key)
    return put(_P[key], loc, (0, rad(lean - 8), random.Random(seed).uniform(0, 6.28)), h / 8)

def umbrella(name, loc, c1, c2='#ffffff', tilt=(0, 0), s=1.0):
    root = B.empty(name, loc, rot=(rad(tilt[0]), rad(tilt[1]), 0)); root.scale = (s,) * 3
    T.cyl(name + '_p', 0.045, 0.045, 2.5, (0, 0, 1.25), M('PoleW', '#ffffff'), seg=8).parent = root
    n = 12; bm = bmesh.new(); t = bm.verts.new((0, 0, 2.75)); mid = [bm.verts.new((math.cos(k * math.tau / n) * .95, math.sin(k * math.tau / n) * .95, 2.52)) for k in range(n)]
    rim = [bm.verts.new((math.cos(k * math.tau / n) * 1.6, math.sin(k * math.tau / n) * 1.6, 2.12)) for k in range(n)]; val = [bm.verts.new((v.co.x * 1.0, v.co.y * 1.0, 1.94)) for v in rim]
    for k in range(n):
        j = (k + 1) % n
        for q in ((t, mid[k], mid[j]), (mid[k], rim[k], rim[j], mid[j]), (rim[k], val[k], val[j], rim[j])): bm.faces.new(q).material_index = k % 2
    o = T.mesh_obj(name + '_c', bm, M(f'Umb{c1}', c1, 0.6)); o.data.materials.append(M(f'Umb{c2}', c2, 0.6)); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.02; o.parent = root
    T.sphere(name + '_k', 0.07, (0, 0, 2.8), M(f'Umb{c1}', c1, 0.6), seg=8, ring=6).parent = root; return root

def towel(name, loc, rz, c1, c2='#ffffff', w=0.95, l=1.9):
    root = B.empty(name, loc, rot=(0, 0, rad(rz)))
    for k in range(7): T.box(f'{name}_{k}', (w, l / 7, 0.03), (0, -l / 2 + l / 7 * (k + .5), 0.03), M(f'Twl{c1 if k % 2 else c2}', c1 if k % 2 else c2, 0.9)).parent = root
    return root

def slope(x, y): return (math.atan2(gz(x, y + .5) - gz(x, y - .5), 1.0), 0, 0)

def ball(name, loc, r=0.28):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    for f in bm.faces: f.material_index = int((math.atan2(f.calc_center_median().y, f.calc_center_median().x) + math.pi) / math.tau * 6) % 6
    o = T.mesh_obj(name, bm, None, smooth=True)
    for c in ('#ff4b4b', '#ffffff', '#ffd23f', '#ffffff', '#2f7fe0', '#ffffff'): o.data.materials.append(M(f'Ball{c}', c, 0.25))
    o.location = loc; return o

def floatie(name, loc, c='#ff6fa5', rot=(0, 0, 0), R=0.5, r=0.17, parent=None):
    bm = bmesh.new(); n, k = 28, 10; vs = [[bm.verts.new(((R + r * math.cos(b * math.tau / k)) * math.cos(a * math.tau / n), (R + r * math.cos(b * math.tau / k)) * math.sin(a * math.tau / n), r * math.sin(b * math.tau / k))) for b in range(k)] for a in range(n)]
    for a in range(n):
        for b in range(k): bm.faces.new((vs[a][b], vs[(a + 1) % n][b], vs[(a + 1) % n][(b + 1) % k], vs[a][(b + 1) % k])).material_index = (a // 4) % 2
    o = T.mesh_obj(name, bm, M(f'Flt{c}', c, 0.25), smooth=True); o.data.materials.append(M('FltW', '#ffffff', 0.25)); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def surfboard(name, loc, rot, c='#19c8c0', L=2.1):
    bm = bmesh.new(); n = 24; ring = []
    for k in range(n):
        a = k * math.tau / n; x = 0.29 * math.cos(a) * (1 - 0.25 * math.sin(a)); ring.append((x, 0, L / 2 * math.sin(a)))
    v1 = [bm.verts.new((x, -.035, z)) for x, _, z in ring]; v2 = [bm.verts.new((x, .035, z)) for x, _, z in ring]; bm.faces.new(v1); bm.faces.new(v2[::-1])
    for k in range(n): bm.faces.new((v1[k], v1[(k + 1) % n], v2[(k + 1) % n], v2[k]))
    root = B.empty(name, loc, rot=rot); o = T.mesh_obj(name + '_b', bm, M(f'Srf{c}', c, 0.25)); o.parent = root
    T.box(name + '_s', (0.07, 0.085, L * .93), (0, 0, 0), M('SrfW', '#ffffff', .3)).parent = root; T.box(name + '_s2', (0.44, 0.08, 0.10), (0, 0, .35), M('SrfY', '#ffd23f', .3)).parent = root
    return root

def castle(name, loc, s=1.0):
    m = two('SandCastle', '#efc985', '#dcae62', 6, .95); root = B.empty(name, loc); root.scale = (s,) * 3
    T.cyl(name + 'b', 1.0, .8, .35, (0, 0, .14), m, seg=16).parent = root
    for x, y, h in ((-.45, -.4, .7), (.45, -.4, .7), (-.45, .4, .6), (.45, .4, .6), (0, 0, 1.1)):
        T.cyl(f'{name}{x}{y}', .19, .16, h, (x, y, .25 + h / 2), m, seg=12).parent = root; T.cyl(f'{name}c{x}{y}', .23, .0, .28, (x, y, .38 + h), m, seg=12).parent = root
    T.box(name + 'fp', (.015, .015, .4), (0, 0, 1.75), M('PoleW', '#ffffff')).parent = root; T.box(name + 'f', (.25, .01, .15), (.13, 0, 1.87), M('FlagR', '#ff3d3d', .7)).parent = root
    return root

def lifeguard(name, loc, rz=0):
    root = B.empty(name, loc, rot=(0, 0, rad(rz))); R, Wm = M('LgRed', '#ef3b35', .5), M('LgWhite', '#fdfdfb', .5)
    for x in (-1.1, 1.1):
        for y in (-1, 1): B.rbox(f'{name}l{x}{y}', (.16, .16, 2.8), (x, y, 1.2), Wm, root, .03)
    B.rbox(name + 'fl', (3.0, 3.2, .16), (0, 0, 2.6), Wm, root, .03); B.rbox(name + 'cab', (2.2, 1.8, 1.7), (0, .5, 3.5), R, root, .05); T.box(name + 'wn', (1.5, .06, .8), (0, -.42, 3.7), BT.glass_win()).parent = root
    for k in range(5): T.box(f'{name}rf{k}', (.56, 2.6, .12), (-1.12 + k * .56, .3, 4.45), R if k % 2 else Wm, rot=(rad(-8), 0, 0)).parent = root
    for x in (-1.45, 1.45): B.rbox(f'{name}r{x}', (.08, 3.1, .08), (x, 0, 3.3), Wm, root, .02)
    for k in range(7): B.rbox(f'{name}st{k}', (.9, .3, .07), (0, -1.75 - k * .3, 2.4 - k * .37), Wm, root, .02)
    floatie(name + 'rg', (.0, -.46, 3.0), '#ff7a1a', (rad(90), 0, 0), .26, .08, root); return root

def building(name, x, y, w, d, floors, c, trim='#ffffff', awn='#ff5d5d', roof='flat', z0=4.0):
    """Seaside hotel / shop, front faces -Y: balconies, striped awnings, window rows, roof sign blocks (no words)."""
    h = floors * 3.1; root = B.empty(name, (x, y, z0)); Mw = M(f'Bld{c}', c, .65); Mt = M(f'Trim{trim}', trim, .5); G = BT.glass_win()
    B.rbox(name + 'b', (w, d, h), (0, d / 2, h / 2), Mw, root, .08); nw = max(2, int(w // 2.6))
    for f in range(floors):
        T.box(f'{name}t{f}', (w + .3, .25, .16), (0, -.05, f * 3.1 + 3.05), Mt).parent = root
        for k in range(nw):
            wx = -w / 2 + w / nw * (k + .5); z = f * 3.1 + 1.6
            T.box(f'{name}wf{f}{k}', (1.5, .1, 1.75), (wx, -.03, z), Mt).parent = root; T.box(f'{name}w{f}{k}', (1.25, .1, 1.5), (wx, -.07, z), G).parent = root
            if f and k % 2 == f % 2:
                B.rbox(f'{name}bf{f}{k}', (2.0, .9, .12), (wx, -.5, z - 1.05), Mt, root, .02); B.rbox(f'{name}bb{f}{k}', (2.0, .07, .7), (wx, -.92, z - .65), M(f'Awn{awn}', awn, .6), root, .02)
    n = int(w // .7)
    for k in range(n): T.box(f'{name}a{k}', (w / n, 1.5, .07), (-w / 2 + w / n * (k + .5), -.72, 2.9), M(f'Awn{awn}', awn, .6) if k % 2 else M('AwnW', '#ffffff', .6), rot=(rad(20), 0, 0)).parent = root
    if roof == 'gable': g = BT.gable(name + 'g', -w / 2, w / 2, 0, d, h, 2.4, M(f'Rf{awn}', awn, .6)); g.parent = root
    else:
        B.rbox(name + 'par', (w + .3, d + .3, .5), (0, d / 2, h + .2), Mt, root, .05); B.rbox(name + 'ac', (1.6, 1.4, 1), (w * .2, d * .5, h + .9), M('AC', '#c8d2da', .5), root, .05)
        T.cyl(name + 'tk', .8, .8, 1.6, (-w * .25, d * .6, h + 1.2), M('Tank', '#4fa3d8', .5), seg=14).parent = root
    return root

def wheel(name, loc, R=13.0, n=14):
    root = B.empty(name, loc); hub = B.empty(name + '_hub', (0, 0, R + 3.2), root); Wm = M('WheelW', '#ffffff', .4); H['wheel'] = hub
    for sy in (-1.1, 1.1):
        for r in (R, R * .62):
            pts = [(math.cos(k * math.tau / 48) * r, sy, math.sin(k * math.tau / 48) * r) for k in range(49)]; T.tube(f'{name}r{sy}{r}', pts, .16, Wm, hub)
        for k in range(n):
            a = k * math.tau / n; e = T.cyl(f'{name}s{sy}{k}', .09, .09, R, (math.cos(a) * R / 2, sy, math.sin(a) * R / 2), M('WheelP', '#ff5d8f', .4), seg=6); e.rotation_euler = (0, math.pi / 2 - a, 0); e.parent = hub
        for sx in (-1, 1):
            d = Vector((-sx * R * .5, 0, R + 3.2)); e = T.cyl(f'{name}l{sy}{sx}', .3, .22, d.length, (sx * R * .25, sy * 1.7, (R + 3.2) / 2), M('WheelL', '#2f7fe0', .4), seg=8); e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); e.parent = root
    H['cabins'] = []
    for k in range(n):
        a = k * math.tau / n; c = CORAL[k % 8]; p = B.empty(f'{name}c{k}', (math.cos(a) * R, 0, math.sin(a) * R), hub); H['cabins'].append(p)
        B.rbox(f'{name}cb{k}', (1.7, 1.7, 1.0), (0, 0, -1.4), M(f'Cab{c}', c, .4), p, .2); B.rbox(f'{name}cr{k}', (1.8, 1.8, .25), (0, 0, -.15), M(f'Cab{c}', c, .4), p, .1)
        for x in (-.75, .75): T.box(f'{name}cp{k}{x}', (.08, .08, 1.1), (x, 0, -.6), Wm).parent = p
    return root

def pier(x=30.0, y0=22.0, y1=-92.0, w=9.0, z=4.6):
    """Pier high over dry seabed: long bare legs with a green / barnacle band that shows where the water used to be."""
    Wd, Wl = two('PierDeck', '#c98f58', '#a66f3e', 1.5, .8), two('PierLeg', '#8f623c', '#6d4a2e', 1.0, .9); Al = two('PierAlgae', '#3f9b57', '#7fbf4a', 2.0, .6); Bn = two('PierBarn', '#e8dcc4', '#b7b09a', 9.0, .9)
    n = int((y0 - y1) / 1.0)
    for k in range(n): T.box(f'pier_p{k}', (w, .92, .18), (x, y0 - k - .5, z + (k % 3) * .012), Wd)
    y = y0 - 8
    while y > y1:
        for sx in (-1, 0, 1):
            px = x + sx * (w / 2 - .5); g = gz(px, y); L = z - g; T.cyl(f'pier_l{y:.0f}{sx}', .3, .27, L + 1, (px, y, z - (L + 1) / 2), Wl, seg=10)
            wl = min(.7, z - .4); hb = wl - g
            if hb > .4: T.cyl(f'pier_a{y:.0f}{sx}', .37, .33, hb, (px, y, g + hb / 2), Al, seg=10); T.cyl(f'pier_b{y:.0f}{sx}', .42, .40, min(.7, hb), (px, y, wl - .2), Bn, seg=10)
        T.box(f'pier_x{y:.0f}', (w, .3, .4), (x, y, z - .35), Wl)
        if y < -8:
            for s in (1, -1):
                g = gz(x, y); d = Vector((w - 1, 0, (z - g) * .6)); e = T.box(f'pier_d{y:.0f}{s}', (.14, .14, d.length), (x, y + .1 * s, g + (z - g) * .5), Wl); e.rotation_euler = Vector((d.x * s, 0, d.z)).to_track_quat('Z', 'Y').to_euler()
        y -= 9
    for sx in (-1, 1):
        xx = x + sx * (w / 2 - .1)
        for zz in (.55, 1.05): T.box(f'pier_r{sx}{zz}', (.1, y0 - y1, .1), (xx, (y0 + y1) / 2, z + zz), M('LgWhite', '#fdfdfb', .5))
        for k in range(int((y0 - y1) / 3)): T.box(f'pier_rp{sx}{k}', (.12, .12, 1.15), (xx, y0 - k * 3, z + .6), M('LgWhite', '#fdfdfb', .5))
        for k in range(8):
            yy = y0 - 6 - k * 13.5; T.cyl(f'pier_lp{sx}{k}', .07, .06, 3.6, (xx, yy, z + 1.8), M('LampPost', '#3b4a5a', .4), seg=8); T.sphere(f'pier_lb{sx}{k}', .28, (xx, yy, z + 3.7), M('LampBall', '#fff6d8', .3, emit=.5), seg=12, ring=8)
    # end pavilion + bait shop
    ye = y1 + 6; B.rbox('pav_b', (6.4, 6.4, 3), (x, ye, z + 1.6), M('PavB', '#38c6c2', .5), None, .08); T.cyl('pav_r', 5.4, .3, 2.6, (x, ye, z + 4.4), M('PavR', '#ff6b4a', .55), seg=8); T.sphere('pav_k', .4, (x, ye, z + 5.9), M('Gold', '#ffcf3a', .3), seg=12, ring=8)
    for sx in (-1, 1):
        for sy in (-1, 0, 1): T.box(f'pav_w{sx}{sy}', (.1, 1.3, 1.3), (x + sx * 3.22, ye + sy * 2, z + 1.8), BT.glass_win())
    for sy in (-2, 0, 2): T.box(f'pav_f{sy}', (1.3, .1, 1.3), (x + sy, ye - 3.22, z + 1.8), BT.glass_win())
    for k, yy in enumerate((6, -14, -34)):
        c = CORAL[k * 2]; B.rbox(f'stall{k}', (2.6, 3.2, 1.2), (x + 2.6, yy, z + .7), M(f'Stall{c}', c, .5), None, .06)
        for j in range(5): T.box(f'stallr{k}{j}', (3.0, .7, .1), (x + 2.5, yy - 1.4 + j * .7, z + 2.9), M(f'Stall{c}', c, .5) if j % 2 else M('AwnW', '#ffffff', .6), rot=(0, rad(-12), 0))
        for sx in (1.4, 3.7):
            for sy in (-1.5, 1.5): T.box(f'stallp{k}{sx}{sy}', (.08, .08, 2.9), (x + sx, yy + sy, z + 1.45), M('PoleW', '#ffffff'))

def promenade():
    B.rbox('Prom', (900, 14, 3.2), (0, 33, 2.45), BT.tex_mat('PromT', '#f2dcc0', '#e6c8a4', '#c9a27c', scale=.35, msize=.02, offset=0, rough=.8), None, .1)
    T.box('PromWall', (900, .6, 1.2), (0, 26, 4.0), M('LgWhite', '#fdfdfb', .5)); T.box('PromCap', (900, .9, .16), (0, 26, 4.65), M('PromCap', '#38a9d8', .5))
    T.box('Road', (900, 9, .1), (0, 44.6, 4.03), BT.road_mat())
    for k in range(-40, 41): T.box(f'dash{k}', (2.2, .22, .03), (k * 5, 44.6, 4.10), M('Dash', '#ffffff', .7))
    T.box('Back', (900, 60, .2), (0, 79, 3.95), BT.grass_mat())

def hills():
    """Green hills with tiny houses behind the town."""
    bm = bmesh.new(); xs = range(-900, 901, 20); ys = range(95, 700, 20); rows = [[bm.verts.new((x, y, 3 + sm(95, 330, y) * (62 + 75 * abs(noise.noise(Vector((x / 210, y / 210, 2)))) + 60 * noise.noise(Vector((x / 320, 1, 7)))))) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = T.mesh_obj('Hills', bm, two('HillG', '#4fb04a', '#8fd05a', .012, .9), smooth=True)
    r = random.Random(4); tm = None
    for k in range(150):
        x, y = r.uniform(-380, 380), r.uniform(105, 330); s = r.uniform(3, 6)
        z = 3 + sm(95, 330, y) * (62 + 75 * abs(noise.noise(Vector((x / 210, y / 210, 2)))) + 60 * noise.noise(Vector((x / 320, 1, 7))))
        if k % 3 == 0:
            c = ['#ffffff', '#ffd8a8', '#ffb3a7', '#a8e0ea', '#ffe58a'][k % 5]; key = f'P_hh{c}'
            if key not in _P: a = T.box('a', (9, 7, 6), (0, 0, 2), M(f'HH{c}', c, .7)); b = T.cyl('b', 7, .1, 4, (0, 0, 7), M('HHr', '#e2603f', .7), seg=4, rot=(0, 0, rad(45)), smooth=False); w = [T.box('w', (1.4, .2, 1.6), (dx, -3.55, 3), BT.glass_win()) for dx in (-2.6, 0, 2.6)]; _P[key] = join([a, b] + w, key)
            put(_P[key], (x, y, z), (0, 0, r.uniform(-.4, .4)))
        else:
            key = f'P_ht{k % 2}'
            if key not in _P: g = two(f'HT{k % 2}', ['#2f8f46', '#3fa84a'][k % 2], '#6fc452', .8, .9); _P[key] = join([T.cyl('t', .25, .2, 1, (0, 0, .4), M('Bark', '#8a5a36', .9), seg=6)] + [T.sphere('l', s_, p, g, seg=10, ring=8) for s_, p in ((.8, (0, 0, 1.4)), (.6, (.5, .1, 1.1)), (.6, (-.45, -.2, 1.2)))], key)
            put(_P[key], (x, y, z), (0, 0, r.uniform(0, 6)), s)

def beach(town=True, umbrellas=26, seed=3, far=True):
    """The whole shore. Main people zone x -9..9, y 0..7 is kept free of umbrellas."""
    promenade(); pier(); r = random.Random(seed)
    if town:
        P = [('#ffd166', '#ef476f'), ('#7bdff2', '#ff8a3d'), ('#ff9eb5', '#2f7fe0'), ('#fff1c9', '#19b8a6'), ('#b8f2a0', '#e2603f'), ('#c9b6ff', '#ff5d8f'), ('#ffb27a', '#3a6fd8'), ('#9be8d8', '#f2545b')]
        x = -150; k = 0
        while x < 150:
            w = r.choice((10, 12, 14, 16)); f = r.choice((2, 3, 3, 4, 5, 6)); c, a = P[k % 8]; building(f'bl{k}', x + w / 2, 51 + r.uniform(0, 1.5), w, 11, f, c, awn=a, roof='gable' if f < 3 else 'flat'); x += w + r.uniform(.6, 2.2); k += 1
        wheel('Wheel', (58, 33, 4), 13)
        if far: hills()
        for k in range(26): palm(f'palm{k}', (-150 + k * 12 + r.uniform(-2, 2), 29.5 + r.uniform(0, 1), 4), r.uniform(8, 11), k)
        for k in range(9): BT.car(f'pc{k}', (-70 + k * 16 + r.uniform(-3, 3), 42.4 if k % 2 else 46.8, 4.08), 90 if k % 2 else -90, CORAL[k % 8])
        for k in range(14): p = -90 + k * 14; T.box(f'bench{k}', (1.8, .5, .1), (p, 28.5, 4.55), M('BenchW', '#e08a3c', .6)); T.box(f'bencb{k}', (1.8, .1, .5), (p, 28.8, 4.95), M('BenchW', '#e08a3c', .6)); [T.box(f'benl{k}{s}', (.1, .4, .5), (p + s, 28.5, 4.25), M('LampPost', '#3b4a5a', .4)) for s in (-.7, .7)]
    lifeguard('LG', (-15, 9, gz(-15, 9) - .2), 6)
    spots = []; tries = 0
    while len(spots) < umbrellas and tries < 2000:
        tries += 1; x, y = r.uniform(-62, 62), r.uniform(4.5, 22)
        if abs(x) < 10 and y < 9.5 or abs(x - 30) < 6.5 or abs(x + 15) < 4 and y < 14: continue
        if any((x - a) ** 2 + (y - b) ** 2 < 23 for a, b in spots): continue
        spots.append((x, y))
    for k, (x, y) in enumerate(spots):
        c = CORAL[k % 8]; umbrella(f'um{k}', (x, y, gz(x, y) - .05), c, '#ffffff' if k % 3 else '#ffe58a', (r.uniform(-9, 9), r.uniform(-9, 9))); towel(f'tw{k}', (x + 1.0, y - .7, gz(x + 1, y - .7)), r.uniform(-15, 15), CORAL[(k + 3) % 8]).rotation_euler.x = slope(x, y)[0]
        q = k % 5; px, py = x - 1.0, y - .8
        if q == 0: ball(f'bb{k}', (px, py, gz(px, py) + .26))
        elif q == 1: B.rbox(f'cool{k}', (.6, .4, .4), (px, py, gz(px, py) + .2), M('CoolB', '#2f7fe0', .4), None, .05); B.rbox(f'coolt{k}', (.64, .44, .1), (px, py, gz(px, py) + .44), M('CoolW', '#ffffff', .4), None, .04)
        elif q == 2: floatie(f'fl{k}', (px, py, gz(px, py) + .17), CORAL[(k + 1) % 8])
        elif q == 3: surfboard(f'sb{k}', (px, py, gz(px, py) + .95), (rad(8), 0, r.uniform(-.6, .6)), CORAL[(k + 5) % 8])
        else: castle(f'cs{k}', (px, py, gz(px, py)), .7)
    H['umb'] = spots

# ==================================================================================== STRANDED BOATS (seabed)
def lean(o, x, y, rz, tilt, dz=0.0, pitch=0):
    o.location = (x, y, gz(x, y) + dz); o.rotation_euler = Euler((rad(pitch), rad(tilt), rad(rz)), 'YXZ' if 0 else 'XYZ'); return o

def fishing_boat(name, top='#19a7ce', cab='#ffffff', roof='#ff6b4a', s=1.0):
    root = B.empty(name); h = hull(name + '_h', 13, 4.4, 2.6, top=top, stripe='#ffffff'); h.parent = root
    B.rbox(name + 'c', (2.6, 3.2, 2.2), (0, 1.2, 3.2), M(f'Cb{cab}', cab, .45), root, .1); B.rbox(name + 'cr', (3.1, 3.8, .22), (0, 1.2, 4.4), M(f'CbR{roof}', roof, .5), root, .05)
    for x in (-.7, .7): T.box(f'{name}w{x}', (.95, .06, .85), (x, -.42, 3.6), BT.glass_win()).parent = root
    for y in (.4, 1.9):
        for x in (-1.32, 1.32): T.box(f'{name}sw{x}{y}', (.06, .9, .8), (x, y, 3.6), BT.glass_win()).parent = root
    T.cyl(name + 'm', .09, .06, 5.2, (0, 3.2, 4.8), M('MastO', '#ffb02e', .5), seg=8).parent = root; b = T.cyl(name + 'bm', .07, .05, 4.6, (0, 4.6, 5.4), M('MastO', '#ffb02e', .5), seg=8, rot=(rad(-55), 0, 0)); b.parent = root
    for k in range(5):
        for sx in (-1, 1): e = T.cyl(f'{name}ty{k}{sx}', .34, .34, .2, (sx * 2.28, -2 + k * 1.7, 1.75), M('Tyre', '#26262b', .8), seg=14, rot=(0, rad(90), 0)); e.parent = root
    for k in range(4): B.rbox(f'{name}cr{k}', (.8, .7, .5), (-.8 + (k % 2) * 1.0, -2.0 - (k // 2) * .9, 2.5), M(f'Crate{k % 3}', ['#ffd23f', '#ff5d5d', '#3f8fe0'][k % 3], .6), root, .04)
    root.scale = (s,) * 3; return root

def sailboat(name, c='#ff5d8f', s=1.0):
    root = B.empty(name); h = hull(name + '_h', 8.5, 2.6, 1.5, top='#ffffff', stripe=c, low='#2a4f9c'); h.parent = root
    B.rbox(name + 'c', (1.4, 2.6, .6), (0, .2, 1.65), M('CbW', '#ffffff', .4), root, .15); T.cyl(name + 'm', .08, .05, 10, (0, -.6, 6), M('MastW', '#e8edf2', .3, .3), seg=8).parent = root; T.cyl(name + 'b', .06, .06, 4, (0, 1.4, 2.5), M('MastW', '#e8edf2', .3, .3), seg=8, rot=(rad(90), 0, 0)).parent = root
    for k, (pts, mm) in enumerate((([(0, -.5, 2.6), (0, 3.3, 2.6), (0, -.5, 10.6)], M(f'Sail{c}', c, .7)), ([(0, -.9, 2.2), (0, -4.3, 2.1), (0, -.7, 9.6)], M('SailW', '#fff6e4', .7)))):
        bm = bmesh.new(); n = 10; a, b_, t = map(Vector, pts); rows = []
        for i in range(n + 1):
            u = i / n; p, q = a.lerp(t, u), b_.lerp(t, u); rows.append([bm.verts.new(p.lerp(q, j / 6) + Vector((.55 * math.sin(math.pi * j / 6) * math.sin(math.pi * min(1, u + .15)), 0, 0))) for j in range(7)])
        for i in range(n):
            for j in range(6): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])).material_index = 1 if i in (3, 4) and k == 0 else 0
        o = T.mesh_obj(f'{name}s{k}', bm, mm, smooth=True); o.data.materials.append(M('SailY', '#ffe08a', .7)); o.modifiers.new('s', 'SOLIDIFY').thickness = .02; o.parent = root
    k = T.box(name + 'k', (.2, 1.8, 1.0), (0, .3, -.35), M('Keel', '#2a4f9c', .5)); k.parent = root; root.scale = (s,) * 3; return root

def rowboat(name, c='#ff8a3d'):
    root = B.empty(name); h = hull(name + '_h', 3.6, 1.4, .7, top=c, stripe='#ffffff', low='#2f7fe0', n=12); h.parent = root
    for y in (-.5, .6): T.box(f'{name}s{y}', (1.15, .28, .07), (0, y, .58), M('BenchW', '#e08a3c', .6)).parent = root
    for sx in (-1, 1): e = T.cyl(f'{name}o{sx}', .03, .03, 2.4, (sx * .85, .2, .72), M('Oar', '#f3d8a5', .7), seg=6, rot=(rad(82), 0, rad(sx * 18))); e.parent = root
    return root

def cargo(name, L=150.0):
    """Big container ship lying on the seabed: scale piece."""
    root = B.empty(name); Wd, Hh = L * .15, L * .10; h = hull(name + '_h', L, Wd, Hh, top='#1f5fae', stripe='#ffffff', low='#c8372d', blunt=.5, sheer=.12, n=26, deck='#7d4a3a'); h.parent = root
    r = random.Random(5); cols = ['#ff5a4a', '#ffc53d', '#2fb5a8', '#3f7fe0', '#ff8a3d', '#e8eef2', '#8f5fd0', '#46b85a']; cl, cw, ch = L * .083, L * .0165, L * .0175
    for bay in range(8):
        for col in range(7):
            for lv in range(r.choice((2, 3, 4, 4))):
                c = r.choice(cols); y = -L * .30 + bay * cl * 1.06; x = (col - 3) * cw * 1.06; key = f'P_cont{c}'
                if key not in _P: _P[key] = join([T.box('q', (cw, cl, ch), (0, 0, 0), M(f'Cont{c}', c, .55))] + [T.box('q', (cw * 1.02, cl * .012, ch * .96), (0, -cl / 2 + cl * (j + .5) / 9, 0), M(f'ContD{c}', tuple(v * .72 for v in [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]), .6)) for j in range(9)], key)
                put(_P[key], (x, y, Hh * .88 + ch * (lv + .5)), parent=root)
    W0 = M('CbW', '#ffffff', .4); B.rbox(name + 'br', (Wd * .8, L * .08, L * .13), (0, L * .40, Hh * .85 + L * .065), W0, root, .3); B.rbox(name + 'br2', (Wd * 1.05, L * .05, L * .022), (0, L * .385, Hh * .85 + L * .125), W0, root, .2)
    for f in range(6):
        for k in range(7): T.box(f'{name}bw{f}{k}', (Wd * .06, .2, L * .009), ((k - 3) * Wd * .108, L * .36 - .1, Hh * .85 + L * (.02 + f * .018)), BT.glass_win()).parent = root
    T.cyl(name + 'fn', L * .022, L * .018, L * .05, (0, L * .43, Hh * .85 + L * .15), M('Funnel', '#ff6b4a', .5), seg=16).parent = root
    p = T.cyl(name + 'pr', L * .012, L * .012, L * .02, (0, L * .51, Hh * .22), M('Brass', '#d9a441', .3, .8), seg=12, rot=(rad(90), 0, 0)); p.parent = root
    for k in range(4): b = T.box(f'{name}pb{k}', (L * .012, L * .004, L * .04), (math.sin(k * math.pi / 2) * L * .022, L * .515, Hh * .22 + math.cos(k * math.pi / 2) * L * .022), M('Brass', '#d9a441', .3, .8), rot=(0, k * math.pi / 2, .4)); b.parent = root
    return root

def buoy(name, c='#ff4b4b'):
    root = B.empty(name); T.cyl(name + 'b', .9, .7, 1.0, (0, 0, .5), M(f'By{c}', c, .5), seg=16).parent = root; T.cyl(name + 'w', .92, .88, .28, (0, 0, .62), M('ByW', '#ffffff', .5), seg=16).parent = root
    for k in range(4): e = T.cyl(f'{name}l{k}', .05, .04, 1.8, (math.cos(k * 1.57) * .32, math.sin(k * 1.57) * .32, 1.8), M(f'By{c}', c, .5), seg=6); e.rotation_euler = (-math.sin(k * 1.57) * -.17, -math.cos(k * 1.57) * .17, 0); e.parent = root
    T.sphere(name + 'k', .2, (0, 0, 2.75), M('Gold', '#ffcf3a', .3), seg=10, ring=8).parent = root; return root

def chain(name, a, b, n=26):
    """Slack chain on the ground from a to b (xy)."""
    pts = [];
    for i in range(n + 1):
        t = i / n; x = a[0] + (b[0] - a[0]) * t + .5 * math.sin(t * 9); y = a[1] + (b[1] - a[1]) * t; pts.append((x, y, gz(x, y) + .08))
    return T.tube(name, pts, .07, M('Chain', '#8b6a52', .6, .4))

def whale_bones(name, loc, rz=0, s=1.0):
    root = B.empty(name, loc, rot=(0, 0, rad(rz))); root.scale = (s,) * 3; m = two('Bone', '#fff3dc', '#e6cfa6', 2, .7)
    T.tube(name + 'sp', [(0, y, 1.2 + .5 * math.sin((y + 6) / 12 * 3.1)) for y in range(-6, 10)], .22, m, root)
    for k in range(9):
        y = -4 + k * 1.05; R = 1.9 * math.sin(math.pi * (k + 1.6) / 11.5)
        for sx in (-1, 1): T.tube(f'{name}r{k}{sx}', [(sx * R * math.sin(a), y + .1 * a, 1.55 + R * .95 * (math.cos(a) - .55)) for a in [i * .3 for i in range(9)]], .10, m, root)
    e = T.sphere(name + 'sk', 1.0, (0, -8.0, 1.0), m, (1.15, 2.2, .8), seg=16, ring=10); e.parent = root
    for sx in (-1, 1): T.sphere(f'{name}e{sx}', .28, (sx * .85, -7.2, 1.25), M('CoralHole', '#4a1f3d', .9), seg=10, ring=8).parent = root
    return root

def boats():
    """Stranded fleet off the beach (shots 1-3, 5). Placed clear of x -7..7 near shore so the hook pull-back reads."""
    lean(fishing_boat('fb1', '#19a7ce', roof='#ff6b4a', s=1.25), 11, -30, 28, 24, .2); lean(sailboat('sb1', '#ff5d8f', 1.2), -13, -22, 32, 34, .4); lean(rowboat('rb1'), -4.6, -9.5, 60, 14, .05); lean(rowboat('rb2', '#ffd23f'), 5.2, -13, -25, -16, .05)
    lean(sailboat('sb2', '#ffb02e', 1.15), -66, -40, 65, 38, .5); lean(fishing_boat('fb2', '#ff5a4a', '#fff1c9', '#2f7fe0', 1.25), 52, -72, -50, -22, .2); lean(sailboat('sb3', '#7a5cf0', .9), -30, -12, 100, -30, .3); lean(sailboat('sb4', '#19c8c0'), 47, -22, 20, 33, .4)
    c = cargo('cargo', 150); c.location = (-52, -100, gz(-52, -100) - 2.5); c.rotation_euler = (0, rad(11), rad(-20)); H['cargo'] = c
    lean(buoy('by1'), 2.0, -44, 20, 72, .5); chain('ch1', (2, -43), (-6, -56)); lean(buoy('by2', '#ffb02e'), 1, -84, 80, 66, .5); chain('ch2', (1, -83), (12, -92)); lean(buoy('by3', '#35c46a'), 21, -78, 20, 70, .5)
    whale_bones('wb', (10, -66, gz(10, -66)), 62, 1.7)

# ==================================================================================== CAST
def shorts(c, skin):
    """Bare lower legs (shorts look)."""
    m = M(f'skin{skin}', skin)
    for sd in 'LR':
        for o in c.kn[sd].children:
            if '.lleg' in o.name: o.data.materials.clear(); o.data.materials.append(m)
    return c

def mask(c, up=True):
    """Snorkel mask + tube on the head (up = pushed onto the forehead)."""
    U = c.U; g = B.empty(f'{c.name}.mask', (0, 0, (1.02 if up else .74) * U), c.head, (rad(-24 if up else 0), 0, 0)); F = M('MaskF', '#ffd23f', .35)
    for sx in (-1, 1): B.rbox(f'{c.name}mk{sx}', (.52 * U, .2 * U, .42 * U), (sx * .28 * U, -.72 * U, 0), F, g, .09 * U); B.rbox(f'{c.name}ml{sx}', (.40 * U, .05 * U, .30 * U), (sx * .28 * U, -.83 * U, 0), M('MaskL', '#7fe3ff', .05, .1), g, .05 * U)
    T.tube(f'{c.name}mst', [(math.sin(a) * .73 * U, -math.cos(a) * .73 * U, 0) for a in [rad(x) for x in range(40, 321, 20)]], .05 * U, M('MaskS', '#2b2f3a', .6), g)
    T.tube(f'{c.name}msn', [(.82 * U, -.3 * U, -.35 * U), (.86 * U, -.15 * U, .1 * U), (.86 * U, -.05 * U, .75 * U), (.86 * U, -.02 * U, 1.0 * U)], .07 * U, M('MaskT', '#ff4b4b', .4), g); T.cyl(f'{c.name}mtp', .085 * U, .085 * U, .16 * U, (.86 * U, -.02 * U, 1.0 * U), M('PoleW', '#ffffff'), seg=10).parent = g
    c.mask = g; return g

def me(name='me'):
    """NARRATOR, teen 1.62 m: orange hoodie (white strings, front pocket, hood), blue shorts, curly dark hair, yellow snorkel mask on the forehead."""
    sk = '#e8b98a'; c = B.Blocky(name, 1.62, shirt='#ff7a1a', pants='#2563c9', skin=sk, shoes='#ffffff', sleeves='#ff7a1a', hair='#2f1c12', hair_style='messy'); shorts(c, sk); U = c.U; O = M('HoodD', '#e06408', .7)
    B.rbox(name + 'pk', (1.2 * U, .1 * U, .55 * U), (0, -.53 * U, .45 * U), O, c.pelvis, .05 * U); B.rbox(name + 'hd', (1.5 * U, .5 * U, .5 * U), (0, .62 * U, 1.85 * U), O, c.pelvis, .18 * U)
    for sx in (-1, 1): T.tube(f'{name}st{sx}', [(sx * .2 * U, -.53 * U, 1.9 * U), (sx * .23 * U, -.57 * U, 1.45 * U)], .03 * U, M('PoleW', '#ffffff'), c.pelvis); B.rbox(f'{name}sp{sx}', (.12 * U, 1.02 * U, .98 * U), (sx * .46 * U, 0, -.48 * U), M('ShStr', '#ffffff', .6), c.hip['L' if sx > 0 else 'R'], .03 * U)
    mask(c); return c

FOLK = [dict(shirt='#f2c9a0', pants='#ff4b6e', skin='#f2c9a0', shoes='#f2c9a0', hair='#e8b84a', hair_style='quiff'), dict(shirt='#7a5cf0', pants='#7a5cf0', skin='#8d5a3a', shoes='#8d5a3a', hair='#1e1410', hair_style='long'),
        dict(shirt='#ffd23f', pants='#19b8a6', skin='#f5d3b0', shoes='#f5d3b0', hair='#c4512a', hair_style='short'), dict(shirt='#19c8c0', pants='#ff8a3d', skin='#c98d5e', shoes='#c98d5e', hair='#2b1a10', hair_style='bun'),
        dict(shirt='#ff5d8f', pants='#ffffff', skin='#f2c9a0', shoes='#ff5d8f', hair='#6b3b1d', hair_style='long'), dict(shirt='#b9794c', pants='#3f7fe0', skin='#b9794c', shoes='#b9794c', hair='#1b1512', hair_style='short'),
        dict(shirt='#ffffff', pants='#ff4b4b', skin='#f5d3b0', shoes='#ffffff', hair='#d9d9d9', hair_style='short', glasses='round'), dict(shirt='#46c45a', pants='#2b3a67', skin='#8d5a3a', shoes='#ffffff', hair='#241812', hair_style='messy')]
def beach_folk(i, name=None, h=None):
    d = dict(FOLK[i % 8]); g = d.pop('glasses', None); hh = h or [1.82, 1.70, 1.15, 1.72, 1.66, 1.86, 1.68, 1.25][i % 8]; n = name or f'folk{i}'; c = B.Blocky(n, hh, **d); return shorts(c, d['skin'])

_COLS = []
def crowd(spots, seed=1, name='cr'):
    """Cheap instanced beach people: spots = [(x, y, z, rot_z)]."""
    r = random.Random(seed)
    if not _COLS:
        for i in range(10):
            c = beach_folk(i, f'crT{i}'); c.P(['stand', 'point', 'wave_a', 'shrug', 'idle', 'scream', 'stand', 'cheer', 'point', 'shrug'][i]); c.set_face(*c.EXPR[['open', 'shock', 'smile', 'worried', 'open', 'scream', 'shock', 'open', 'flat', 'open'][i]], key=False)
            col = bpy.data.collections.new(f'crC{i}')
            for o in [c.root] + list(c.root.children_recursive):
                for u in list(o.users_collection): u.objects.unlink(o)
                col.objects.link(o)
            _COLS.append(col)
    for k, (x, y, z, rz) in enumerate(spots):
        e = bpy.data.objects.new(f'{name}{k}', None); e.instance_type = 'COLLECTION'; e.instance_collection = r.choice(_COLS); e.location = (x, y, z); e.rotation_euler = (0, 0, rad(rz)); T.link(e)
