"""World for 'We Never Leave the Boat' (shared by every shot).   import world as W

Layout (metres, Z up). The CITY SHIP sails towards +Y; bow at +Y, stern at -Y. Waterline z = 0.
  hull        x -55..55, y -240..240 (bow tapers from y 150), keel z -18, main deck z 36
  stern       y -240..-120  BOILER DISTRICT (poor): 5 black smokestacks (red bands), sheds, pipes, coal heaps
  middle      y -120..+60   WORK CITY: dense pastel apartment blocks, streets, cranes, 4 side PADDLE WHEELS (x = +-62)
  bow top     y  +60..+200  SUN DECK (rich) on a raised terrace at z 82: glass towers, gold dome, pools, palms
  sharks      follow 120-400 m behind the stern (y < -360), 90 m long, dorsal fins out of the water
Interior sets are built at their own origin (separate shots, never inside the ship model):
  W.boiler_room()  room x -15..15, y -8..8, floor z 0, furnace on the back wall (+Y), coal chute from the ceiling into it
  W.sun_deck()     pool deck x -20..20, y -14..14, floor z 0, glass rail at y = -14 looking out to sea (-Y), towers at +Y
Cast (one fixed look each): W.louis(), W.worker(i), W.rich(i), W.captain().
Time: keys in 12 fps units. Day = B.sunny(); night = B.night() (shots 11-16, 18).
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Euler
SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender')
sys.path.insert(0, SK)
import toolkit as T
import blocky as B
B.NO_FACE = False         # user 2026-12-14 (later): Roblox-style faces back on (was "no faces")

rad = math.radians
M = B.mat

# ==================================================================================== SEA
def ocean(t0=1, t1=80, speed=1.0, spatial=120.0, res=9, rep=14, scale=1.6, chop=1.2, flow=0.0, z=0.0, name='Ocean', far=True, wake_foam=True):
    """Low-poly faceted ocean (Ocean modifier, flat shaded) + a flat far plane to the horizon.
    flow = metres per 12fps-frame the water slides towards -Y (the ship sails +Y while it stays put)."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); T.link(o)
    m = o.modifiers.new('oc', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.spatial_size = int(spatial); m.resolution = res
    m.repeat_x = rep; m.repeat_y = rep; m.wave_scale = scale; m.choppiness = chop; m.wind_velocity = 18; m.wave_alignment = 0.4
    m.wave_direction = rad(90); m.use_normals = False; m.random_seed = 3
    half = spatial * rep / 2; o.location = (-half + spatial / 2, -half + spatial / 2, z)
    me.materials.append(sea_mat() if wake_foam else B.water_mat())
    m.time = 0.0; m.keyframe_insert('time', frame=t0); m.time = (t1 - t0) / 12.0 * speed; m.keyframe_insert('time', frame=t1)
    if flow:
        o.keyframe_insert('location', frame=t0); o.location.y -= flow * (t1 - t0); o.keyframe_insert('location', frame=t1)
    for fc in B._fcurves(o.animation_data.action) if o.animation_data else []:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    try:
        for fc in o.modifiers['oc'].id_data.animation_data.action.fcurves: pass
    except Exception: pass
    if far:
        f = T.box(name + '_far', (60000, 60000, 1), (0, 0, z - 1.3), B.water_mat()); f.visible_shadow = False
    return o

def sea_mat(stern_y=-240.0, length=1500.0, w0=34.0, w1=120.0):
    """Ocean water with the ship's churned wake painted in: the wake SHAPE is fixed in world space behind the stern
    (the ship stays at the origin), the foam PATTERN uses object space so it streams away with the flowing water."""
    if 'Sea' in B._M: return B._M['Sea']
    m = bpy.data.materials.new('Sea'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.08
    try: p.inputs['Specular IOR Level'].default_value = 0.4
    except Exception: pass
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    water = N.new('ShaderNodeMix'); water.data_type = 'RGBA'; water.inputs[6].default_value = (*B.lin('#1f6fa8'), 1); water.inputs[7].default_value = (*B.lin('#3fb7d6'), 1)
    L.new(lw.outputs['Facing'], water.inputs['Factor'])
    def math(op, a, b=None, v=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    t = math('DIVIDE', math('SUBTRACT', stern_y, sep.outputs['Y']), length)          # 0 at the stern -> 1 far behind
    tc = math('MAXIMUM', t, 0.0)
    hw = math('ADD', w0, math('MULTIPLY', w1 - w0, math('POWER', tc, 0.7)))
    ax = math('ABSOLUTE', sep.outputs['X'])
    edge = N.new('ShaderNodeMapRange'); edge.interpolation_type = 'SMOOTHSTEP'; L.new(math('DIVIDE', ax, hw), edge.inputs['Value'])
    edge.inputs['From Min'].default_value = 1.0; edge.inputs['From Max'].default_value = 0.45
    behind = math('GREATER_THAN', t, 0.0)
    fade = math('SUBTRACT', 1.0, math('MINIMUM', tc, 1.0))
    shape = math('MULTIPLY', math('MULTIPLY', edge.outputs[0], behind), math('POWER', fade, 0.8))
    tco = N.new('ShaderNodeTexCoord'); vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 0.09
    L.new(tco.outputs['Object'], vor.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.03; nz.inputs['Detail'].default_value = 4; L.new(tco.outputs['Object'], nz.inputs['Vector'])
    pat = math('ADD', math('MULTIPLY', vor.outputs['Distance'], 1.0), math('MULTIPLY', nz.outputs['Fac'], 0.5))
    thr = math('SUBTRACT', math('MULTIPLY', shape, 1.15), pat)
    foam = N.new('ShaderNodeMapRange'); L.new(thr, foam.inputs['Value']); foam.inputs['From Min'].default_value = -0.05; foam.inputs['From Max'].default_value = 0.05
    col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'; L.new(foam.outputs[0], col.inputs['Factor'])
    L.new(water.outputs[2], col.inputs[6]); col.inputs[7].default_value = (*B.lin('#f4fbff'), 1)
    L.new(col.outputs[2], p.inputs['Base Color'])
    rgh = N.new('ShaderNodeMapRange'); L.new(foam.outputs[0], rgh.inputs['Value']); rgh.inputs['To Min'].default_value = 0.08; rgh.inputs['To Max'].default_value = 0.7
    L.new(rgh.outputs[0], p.inputs['Roughness'])
    T.add_haze(N, L, p); B._M['Sea'] = m; return m

def foam_mat():
    if 'Foam' in B._M: return B._M['Foam']
    m = bpy.data.materials.new('Foam'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (0.95, 0.97, 1.0, 1); p.inputs['Roughness'].default_value = 0.6
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexVoronoi'); nz.inputs['Scale'].default_value = 0.08
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = 0.15; ramp.inputs['From Max'].default_value = 0.35
    L.new(nz.outputs['Distance'], ramp.inputs['Value'])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(ramp.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(p.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    B._M['Foam'] = m; return m

def wake(y0=-240, length=1400, w0=70, w1=260, z=0.6, name='Wake'):
    """White churned trail behind the stern (static relative to the ship), V-shaped edges."""
    bm = bmesh.new(); n = 24; rows = []
    for i in range(n + 1):
        t = i / n; y = y0 - t * length; w = w0 + (w1 - w0) * t ** 0.7
        rows.append([bm.verts.new((x * w / 2, y, z + 0.15 * math.sin(i))) for x in (-1, -0.5, 0, 0.5, 1)])
    for i in range(n):
        for j in range(4): bm.faces.new([rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]])
    o = T.mesh_obj(name, bm, foam_mat()); o.visible_shadow = False
    return o

# ==================================================================================== SHIP
def _windows(parent, w, d, h, loc, rows, cols, M_win, face='-y'):
    """Rows of small window blocks on one face of a building."""
    x0, y0, z0 = loc
    for r in range(rows):
        for c in range(cols):
            x = x0 - w / 2 + (c + 0.5) * w / cols; z = z0 + (r + 0.6) * h / (rows + 0.4)
            if face == '-y': p = (x, y0 - d / 2 - 0.05, z); s = (w / cols * 0.55, 0.2, h / rows * 0.45)
            else: p = (x0 + w / 2 + 0.05, y0 - d / 2 + (c + 0.5) * d / cols, z); s = (0.2, d / cols * 0.55, h / rows * 0.45)
            o = T.box(f'{parent.name}_w{r}_{c}', s, p, M_win); o.parent = parent

_BLD = {}
def bld_mat(c, night=False):
    """Pastel wall with a procedural window grid (3.2 m floors, 2.6 m bays) in METRES: the grid reads the object's own
    coordinates times a 'WinScale' value that embiggen() sets to the ship scale, so floors stay human-sized however big
    the ship grows. Roof faces get no windows. At night random windows glow warm."""
    key = (c, night)
    if key in _BLD: return _BLD[key]
    m = bpy.data.materials.new(f'Bld{c}{"N" if night else ""}'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.7
    try: p.inputs['Specular IOR Level'].default_value = 0.35
    except Exception: pass
    def mth(op, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L.new(x, n.inputs[k])
        return n.outputs[0]
    tc = N.new('ShaderNodeTexCoord'); ws = N.new('ShaderNodeValue'); ws.name = ws.label = 'WinScale'; ws.outputs[0].default_value = 1.0
    sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(tc.outputs['Object'], sc.inputs[0]); L.new(ws.outputs[0], sc.inputs['Scale'])
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(sc.outputs[0], sp.inputs[0])
    u = mth('DIVIDE', mth('ADD', sp.outputs['X'], sp.outputs['Y']), 2.6); v = mth('DIVIDE', mth('ADD', sp.outputs['Z'], 200.0), 3.2)
    fu = mth('FRACT', u); fv = mth('FRACT', v)
    win = mth('MULTIPLY', mth('MULTIPLY', mth('GREATER_THAN', fu, 0.22), mth('LESS_THAN', fu, 0.74)),
              mth('MULTIPLY', mth('GREATER_THAN', fv, 0.3), mth('LESS_THAN', fv, 0.8)))
    geo = N.new('ShaderNodeNewGeometry'); sn = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sn.inputs[0])
    wall = mth('LESS_THAN', mth('ABSOLUTE', sn.outputs['Z']), 0.5)
    low = mth('GREATER_THAN', sp.outputs['Z'], -1e9)
    mask = mth('MULTIPLY', win, wall)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mask, mx.inputs['Factor'])
    mx.inputs[6].default_value = (*B.lin(c), 1); mx.inputs[7].default_value = (*B.lin('#2c4a66' if night else '#8cc4e6'), 1)
    L.new(mx.outputs[2], p.inputs['Base Color'])
    rgh = mth('SUBTRACT', 0.7, mth('MULTIPLY', mask, 0.6)); L.new(rgh, p.inputs['Roughness'])
    if night:
        cell = N.new('ShaderNodeCombineXYZ'); L.new(mth('FLOOR', u), cell.inputs['X']); L.new(mth('FLOOR', v), cell.inputs['Y'])
        wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(cell.outputs[0], wn.inputs['Vector'])
        lit = mth('MULTIPLY', mask, mth('GREATER_THAN', wn.outputs['Value'], 0.45))
        p.inputs['Emission Color'].default_value = (*B.lin('#ffc46b'), 1)
        L.new(mth('MULTIPLY', lit, 4.0 * T.gain()), p.inputs['Emission Strength'])
    T.add_haze(N, L, p); m.diffuse_color = (*B.lin(c), 1); _BLD[key] = m; return m

def roof_props(n, x, y, z, w, d, r, parent, night=False):
    """Rooftop clutter that sells the scale: water tanks, AC units, antennas, little gardens."""
    Mg = M('RoofGrey', '#9a9fa6', rough=0.6, metal=0.2); Mt = M('Tank', '#8f6b4c', rough=0.7)
    k = r.random()
    if k < 0.35:
        tx, ty = x + r.uniform(-w, w) * 0.25, y + r.uniform(-d, d) * 0.25
        T.cyl(f'{n}_tank', 1.3, 1.3, 2.4, (tx, ty, z + 2.4), Mt, seg=10).parent = parent
        T.cyl(f'{n}_tankr', 1.4, 0.1, 0.9, (tx, ty, z + 4.05), Mt, seg=10).parent = parent
        for a in range(4):
            T.box(f'{n}_tl{a}', (0.18, 0.18, 1.3), (tx + math.cos(a * 1.57 + 0.78) * 0.9, ty + math.sin(a * 1.57 + 0.78) * 0.9, z + 0.6), Mg).parent = parent
    elif k < 0.6:
        T.box(f'{n}_garden', (w * 0.8, d * 0.8, 0.4), (x, y, z + 0.2), M('Grass', '#6cc26a', rough=0.9)).parent = parent
        for t in range(2):
            T.sphere(f'{n}_tree{t}', 0.9, (x + r.uniform(-w, w) * 0.3, y + r.uniform(-d, d) * 0.3, z + 1.3), M('Leaf', '#3f9a4a', rough=0.8), seg=8, ring=6).parent = parent
    for a in range(r.randint(1, 3)):
        T.box(f'{n}_ac{a}', (1.2, 1.0, 0.8), (x + r.uniform(-w, w) * 0.35, y + r.uniform(-d, d) * 0.35, z + 0.4), Mg).parent = parent
    if r.random() < 0.25:
        T.cyl(f'{n}_ant', 0.08, 0.04, 6.0, (x + w * 0.3, y, z + 3.0), M('Antenna', '#c8ccd2', metal=0.5), seg=5).parent = parent
        if night: T.sphere(f'{n}_antl', 0.18, (x + w * 0.3, y, z + 6.1), B.glow('AntRed', '#ff3030', 6.0), seg=8, ring=6).parent = parent

def house(n, x, y, z, w, d, h, r, parent, night=False, face=0, shack=False):
    """Little home: walls, pitched roof (ridge along y), door, two windows, chimney. shack=True: rust walls, tin roof."""
    wall = r.choice(['#7b6a5a', '#6e6e70', '#8a5a44', '#5f6b5a']) if shack else r.choice(['#f4e3c8', '#e8d0b0', '#cfe3ef', '#f2c6a0', '#e3eed2', '#f6d6d6'])
    roofc = r.choice(['#8a4a2f', '#7a7f86']) if shack else r.choice(['#b5523b', '#4f6d8f', '#7a4a3a', '#3f6b4a', '#c46a3a'])
    B.rbox(f'{n}', (w, d, h), (x, y, z + h / 2), M(f'HW{wall}', wall, rough=0.8), parent, 0.12)
    rh = w * 0.42; bm = bmesh.new()
    e = 0.35
    vs = [bm.verts.new(v) for v in ((-w / 2 - e, -d / 2 - e, 0), (w / 2 + e, -d / 2 - e, 0), (0, -d / 2 - e, rh), (-w / 2 - e, d / 2 + e, 0), (w / 2 + e, d / 2 + e, 0), (0, d / 2 + e, rh))]
    for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)): bm.faces.new([vs[i] for i in f])
    ro = T.mesh_obj(f'{n}_roof', bm, M(f'HR{roofc}', roofc, rough=0.7)); ro.location = (x, y, z + h); ro.parent = parent
    fx = -1 if face >= 0 else 1          # doors face the street (inboard)
    fx = -face if face else 0
    if face:
        px = x + fx * (w / 2 + 0.03)
        T.box(f'{n}_door', (0.08, 1.0, 2.0), (px, y, z + 1.0), M('Door', '#5a3a24', rough=0.7)).parent = parent
        for k in (-1, 1):
            T.box(f'{n}_win{k}', (0.08, 0.9, 0.9), (px, y + k * d * 0.3, z + h * 0.6), Mwin_house(night)).parent = parent
    else:
        T.box(f'{n}_door', (1.0, 0.08, 2.0), (x, y - d / 2 - 0.03, z + 1.0), M('Door', '#5a3a24', rough=0.7)).parent = parent
    if r.random() < 0.7:
        T.box(f'{n}_chim', (0.6, 0.6, 1.6), (x + w * 0.22, y + d * 0.2, z + h + rh * 0.5 + 0.4), M('Brick', '#9a4a3a', rough=0.8)).parent = parent

def Mwin_house(night):
    return B.glow('HouseWinGlow', '#ffcf7a', 3.0) if night else M('HouseWin', '#8cc4e6', rough=0.15)

def ship_city(seed=4, detail=1.0, paddles=True, night=False, name='Ship'):
    """The city-sized ship. Returns dict of handles: root, wheels (list of rotating empties), stacks (top points), deck_z."""
    r = random.Random(seed); root = B.empty(name, (0, 0, 0)); H = {}
    Mhull = M('Hull', '#2e3d58', rough=0.45); Mred = M('HullRed', '#b83a33', rough=0.5); Mwhite = M('HullWhite', '#f1efe8', rough=0.5)
    Mdeck = M('Deck', '#b9a58a', rough=0.8); Mgrey = M('Steel', '#7b8290', rough=0.5, metal=0.3); Mdark = M('DarkSteel', '#3a3d44', rough=0.5, metal=0.3)
    Mwin = B.glow('WinGlow', '#ffd27a', 3.0) if night else M('Window', '#9fd3f0', rough=0.15)
    Mport = B.glow('PortGlow', '#ff9a3a', 4.0)
    # hull: lofted rings along y (flat sides, rounded bilge, pointed bow, round stern)
    bm = bmesh.new(); rings = []
    ys = [-240, -236, -228, -200, -150, -60, 40, 120, 160, 190, 212, 228, 238, 244]
    for y in ys:
        if y > 150: k = max(0.04, 1 - ((y - 150) / 96) ** 1.6)
        elif y < -228: k = 0.86 + 0.14 * (y + 240) / 12
        else: k = 1.0
        hw = 55 * k
        prof = [(-hw, 36), (-hw, 6), (-hw * 0.9, -8), (-hw * 0.55, -16), (0, -18), (hw * 0.55, -16), (hw * 0.9, -8), (hw, 6), (hw, 36)]
        zs = 0 if y < 150 else (y - 150) * 0.12        # bow sheer rises
        rings.append([bm.verts.new((x, y, z + (zs if z > 30 else 0))) for x, z in prof])
    for i in range(len(rings) - 1):
        for j in range(len(rings[0]) - 1):
            bm.faces.new([rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    hull = T.mesh_obj('Hull', bm, Mhull); hull.parent = root
    # red anti-fouling band + white top stripe as thin skins
    for nm, z0, z1, Mt in (('band_red', -3, 4, Mred), ('band_white', 30, 36.4, Mwhite)):
        sk = T.box(f'{nm}', (111.2, 392, z1 - z0), (0, -40, (z0 + z1) / 2), Mt); sk.parent = root
    # portholes: glowing rows on the stern third (boiler level) and white rows forward
    for side in (-1, 1):
        for i in range(36):
            y = -228 + i * 10.5
            Mp = Mport if y < -120 else (Mwin if night else M('Porthole', '#dfe8ee', rough=0.2))
            for zz in (12, 20):
                p = T.cyl(f'port{side}_{i}_{zz}', 1.3, 1.3, 0.6, (side * 55.4, y, zz), Mp, seg=10, rot=(0, rad(90), 0)); p.parent = root
    deck = T.box('MainDeck', (108, 390, 1.0), (0, -45, 36.2), Mdeck); deck.parent = root
    bowdeck = T.box('BowDeck', (70, 60, 1.0), (0, 172, 40), Mdeck); bowdeck.parent = root
    H['deck_z'] = 36.7
    # ---- stern: boiler district
    H['stacks'] = []
    for i, (x, y) in enumerate([(-30, -200), (0, -210), (30, -200), (-18, -160), (18, -160)]):
        h = 62 + r.uniform(-6, 6)
        st = T.cyl(f'stack{i}', 7.5, 6.5, h, (x, y, 36 + h / 2), Mdark, seg=16); st.parent = root
        bd = T.cyl(f'stackband{i}', 7.0, 6.9, 5, (x, y, 36 + h - 5), Mred, seg=16); bd.parent = root
        H['stacks'].append(Vector((x, y, 36 + h + 1)))
    for i in range(14):
        x = r.uniform(-48, 48); y = r.uniform(-235, -125); w = r.uniform(8, 18); d = r.uniform(8, 18); h = r.uniform(5, 14)
        if any((Vector((x, y)) - s.xy).length < 12 for s in H['stacks']): continue
        sh = B.rbox(f'shed{i}', (w, d, h), (x, y, 36.5 + h / 2), r.choice([Mgrey, Mdark, M('Rust', '#8a4a2f', rough=0.8)]), root, 0.4)
    for i in range(10):   # long pipes
        x = r.uniform(-45, 45)
        p = T.cyl(f'pipe{i}', 1.0, 1.0, 110, (x, -180, 38 + r.uniform(0, 8)), M('Pipe', '#6d5a4a', rough=0.6, metal=0.4), seg=10, rot=(rad(90), 0, 0)); p.parent = root
    for i in range(6):
        c = T.cyl(f'coalheap{i}', r.uniform(6, 10), 0.5, r.uniform(3, 6), (r.uniform(-45, 45), r.uniform(-235, -130), 38.5), M('Coal', '#1d1c1e', rough=0.9), seg=7); c.parent = root
    # ---- middle: work city (user 2026-12-14: bigger city, more detailed buildings and houses)
    # dense core: 7 x 9 blocks, each split in two buildings; window grids come from the building material (world-sized floors)
    cols = ['#f2c6a0', '#a9d6e5', '#f6e3a1', '#c9e4b4', '#f4b6b6', '#d8c8f0', '#f7f1e3', '#ffd59e', '#e8b4a0', '#b8d8c8']
    H['roofs'] = []
    for gx in range(-3, 4):
        for gy in range(0, 9):
            for half in (0, 1):
                if r.random() < 0.05: continue
                x = gx * 11.5 + r.uniform(-0.6, 0.6); y = -118 + gy * 20 + (half - 0.5) * 9.4 + r.uniform(-0.5, 0.5)
                w = r.uniform(7.0, 9.4); d = r.uniform(6.6, 8.4)
                core = max(0.0, 1 - abs(gx) / 3.6) * max(0.0, 1 - abs(gy - 4) / 6)
                h = r.uniform(9, 24) + 34 * core * r.random() + (r.uniform(24, 40) if r.random() < 0.07 else 0)
                c = r.choice(cols)
                b = B.rbox(f'bld{gx}_{gy}_{half}', (w, d, h), (x, y, 36.5 + h / 2), bld_mat(c, night), root, 0.3)
                top = 36.5 + h
                if h > 30 and r.random() < 0.6:       # stepped crown
                    h2 = r.uniform(4, 9); b2 = B.rbox(f'bldc{gx}_{gy}_{half}', (w * 0.7, d * 0.7, h2), (x, y, top + h2 / 2), bld_mat(c, night), root, 0.25); top += h2
                roof_props(f'rf{gx}_{gy}_{half}', x, y, top, w * (0.7 if top > 36.5 + h else 1), d * (0.7 if top > 36.5 + h else 1), r, root, night)
                H['roofs'].append((x, y, top))
                if r.random() < 0.5:                 # shop awning at street level
                    T.box(f'awn{gx}_{gy}_{half}', (w * 0.8, 1.4, 0.15), (x, y - d / 2 - 0.7, 36.5 + 3.2), M(f'Awn{r.randint(0, 4)}', ['#e85d5d', '#3fa7d6', '#f2c14e', '#5bbf6a', '#9a6bd6'][r.randint(0, 4)], rough=0.6)).parent = root
    # rows of little pitched-roof homes along both rails (the workers' neighbourhoods)
    for side in (-1, 1):
        for colx in (43.6, 50.2):
            yy = -114.0
            while yy < 52:
                w = r.uniform(4.6, 5.8); d = r.uniform(4.8, 6.0); h = r.uniform(3.6, 6.5)
                house(f'house{side}_{colx:.0f}_{yy:.0f}', side * colx, yy + d / 2, 36.5, w, d, h, r, root, night, face=side)
                yy += d + r.uniform(0.4, 1.4)
    # shacks squeezed into the stern district (poorest homes, rusty roofs)
    for i in range(18):
        x = r.uniform(-48, 48); y = r.uniform(-235, -125)
        if any((Vector((x, y)) - s_.xy).length < 13 for s_ in H['stacks']): continue
        house(f'shack{i}', x, y, 36.5, r.uniform(3.6, 5.0), r.uniform(3.6, 5.0), r.uniform(2.8, 4.0), r, root, night, shack=True)
    # street lamps on the avenues
    for gx in range(-3, 3):
        for gy in range(0, 9, 2):
            lx = gx * 11.5 + 5.75; ly = -118 + gy * 20 + 10
            T.cyl(f'lamp{gx}_{gy}', 0.15, 0.15, 5.0, (lx, ly, 39.0), Mdark, seg=6).parent = root
            T.sphere(f'lampb{gx}_{gy}', 0.4, (lx, ly, 41.6), B.glow('StreetLamp', '#ffe2a0', 5.0) if night else M('LampGlass', '#fff6dc', rough=0.2), seg=10, ring=6).parent = root
    for i in range(3):   # cranes
        x = [-35, 5, 38][i]; y = [-30, 20, -80][i]
        mast = T.box(f'crane{i}', (2, 2, 50), (x, y, 61), M('Crane', '#f0b52a', rough=0.5)); mast.parent = root
        jib = T.box(f'cranej{i}', (30, 2, 2), (x + 10, y, 85), M('Crane', '#f0b52a')); jib.parent = root
    # ---- bow top: sun deck terrace for the rich
    terr = B.rbox('Terrace', (90, 140, 44), (0, 130, 58), M('TerraceWall', '#f4efe4', rough=0.6), root, 1.0)
    for i in range(4):      # stepped white balconies with blue glass window bands on the front and both sides
        z = 44 + i * 9
        g = T.box(f'terglass{i}', (88, 1, 3.4), (0, 60 - 0.4, z), M('Glass', '#7cc4e8', rough=0.05)); g.parent = root
        b = T.box(f'terbalc{i}', (91, 3, 0.5), (0, 59, z - 2.2), M('Balcony', '#ffffff', rough=0.4)); b.parent = root
        for sx in (-1, 1):
            g2 = T.box(f'terglassS{i}{sx}', (1, 136, 3.4), (sx * 45.4, 130, z), M('Glass', '#7cc4e8')); g2.parent = root
    top = T.box('SunDeckFloor', (88, 138, 0.6), (0, 130, 80.3), M('Tile', '#f6f3ea', rough=0.4)); top.parent = root
    H['sun_z'] = 80.6
    for i, (x, y, w, d) in enumerate([(-22, 100, 26, 12), (18, 120, 18, 26), (-15, 150, 20, 10)]):
        pool = T.box(f'pool{i}', (w, d, 0.4), (x, y, 80.5), M('PoolWater', '#38d0e6', rough=0.05)); pool.parent = root
        rim = T.box(f'poolrim{i}', (w + 1.2, d + 1.2, 0.3), (x, y, 80.4), M('PoolRim', '#ffffff')); rim.parent = root
    for i in range(6):      # glass towers
        x = [-30, 30, -36, 34, 0, -8][i]; y = [180, 175, 140, 150, 190, 175][i]; h = [60, 75, 45, 50, 90, 40][i]
        tw = B.rbox(f'tower{i}', (12, 12, h), (x, y, 80.6 + h / 2), M('TowerGlass', '#8cc8ec', rough=0.08, metal=0.4), root, 0.6)
        for k in range(int(h / 6)):
            T.box(f'tower{i}_f{k}', (12.3, 12.3, 0.5), (x, y, 82 + k * 6), M('TowerFrame', '#f2f2f2', rough=0.4)).parent = root
    dome = T.sphere('GoldDome', 14, (12, 165, 80.6), M('Gold', '#e0b23a', rough=0.25, metal=0.9), (1, 1, 0.8)); dome.parent = root
    for i in range(14):     # palms
        x = r.uniform(-40, 40); y = r.uniform(70, 125)
        if any(abs(x - px) < 14 and abs(y - py) < 8 for px, py in ((-22, 100), (18, 120))): continue
        palm(f'shippalm{i}', (x, y, 80.6), 6 + r.uniform(0, 3), root)
    # ---- paddle wheels (the city's muscle): 2 per side
    H['wheels'] = []
    if paddles:
        for side in (-1, 1):
            for j, y in enumerate((-95, -25)):
                e = B.empty(f'wheel{side}_{j}', (side * 63, y, 14), root)
                housing = T.cyl(f'wheelbox{side}_{j}', 25, 25, 7, (side * 63, y, 18), Mwhite, seg=24, rot=(0, rad(90), 0)); housing.parent = root
                housing.scale = (1, 1, 1)
                rim = T.cyl(f'wheelrim{side}_{j}', 21, 21, 5, (0, 0, 0), Mred, seg=24, rot=(0, rad(90), 0)); rim.parent = e
                for k in range(12):
                    a = k * math.pi / 6
                    pd = T.box(f'paddle{side}_{j}_{k}', (6, 1.2, 9), (0, math.cos(a) * 19, math.sin(a) * 19), Mdark, rot=(a, 0, 0)); pd.parent = e
                H['wheels'].append(e)
                housing.location.z = 22; housing.scale = (1, 1, 1)
    # ---- hull detail (user 2026-12-14 'some more detail on the ship'): waterline stripe, plate seams, railings,
    # lifeboats on davits (only along the rich half: y > 0), bow anchors in hawse pipes, mast with radar + flags
    T.box('band_wl', (111.6, 392, 0.8), (0, -40, 4.6), Mwhite).parent = root
    Mseam = M('HullSeam', '#24314a', rough=0.5)
    for side in (-1, 1):
        for i in range(27):
            y = -224 + i * 14
            T.box(f'seam{side}_{i}', (0.25, 0.35, 22), (side * 55.15, y, 18 + (6 if 10 <= i % 14 <= 11 else 0) * 0), Mseam).parent = root
        for zr in (38.0, 39.6):
            T.cyl(f'rail{side}_{zr}', 0.18, 0.18, 376, (side * 54.4, -40, zr), Mwhite, seg=6, rot=(rad(90), 0, 0)).parent = root
        for i in range(48):
            T.cyl(f'post{side}_{i}', 0.15, 0.15, 3.0, (side * 54.4, -226 + i * 8, 38.2), Mwhite, seg=6).parent = root
        for i in range(11):
            y = 12 + i * 12.5
            if y > 146: break
            boat = B.rbox(f'lifeboat{side}_{i}', (3.4, 9.5, 2.6), (side * 57.6, y, 31.5), Mwhite, root, 1.0)
            T.box(f'lbcover{side}_{i}', (3.2, 8.6, 1.4), (side * 57.6, y, 33.4), M('LifeboatOrange', '#f26a1b', rough=0.6)).parent = root
            for dy in (-3.8, 3.8):
                T.box(f'davit{side}_{i}_{dy}', (4.2, 0.5, 0.5), (side * 56.2, y + dy, 35.6), Mgrey).parent = root
                T.cyl(f'davitc{side}_{i}_{dy}', 0.07, 0.07, 2.0, (side * 57.6, y + dy, 34.6), Mdark, seg=4).parent = root
        a = B.empty(f'anchor{side}', (side * 36.8, 196, 25), root); a.rotation_euler = (0, 0, rad(-side * 28))
        T.cyl(f'hawse{side}', 2.6, 2.6, 1.2, (side * 36.2, 196, 29.5), Mdark, seg=14, rot=(0, rad(90), rad(-side * 28))).parent = root
        Ma = M('Anchor', '#2b2d33', rough=0.4, metal=0.6)
        T.box(f'ashank{side}', (0.9, 1.2, 8), (0, 0, 0), Ma).parent = a
        for k in (-1, 1):
            T.box(f'aarm{side}{k}', (0.9, 5.0, 1.2), (0, k * 1.6, -4.0), Ma, rot=(rad(k * 25), 0, 0)).parent = a
        T.box(f'astock{side}', (0.8, 4.0, 0.8), (0, 0, 3.6), Ma).parent = a
    mast = T.cyl('BowMast', 0.6, 0.5, 30, (0, 205, 58), Mwhite, seg=8); mast.parent = root
    T.box('BowMastYard', (12, 0.6, 0.6), (0, 205, 68), Mwhite).parent = root
    radar = T.box('BowRadar', (6, 1.0, 0.6), (0, 205, 73.4), Mgrey); radar.parent = root
    for k, c in enumerate(('#e74c3c', '#f1c40f', '#2ecc71', '#3498db', '#e74c3c', '#f1c40f')):   # signal flags up the stay
        T.box(f'sflag{k}', (0.2, 2.2, 1.6), (0, 203 - k * 3.2, 70 - k * 3.6), M(f'Flag{k % 4}', c, rough=0.7)).parent = root
    # mast + flag on the bow
    H['root'] = root
    return H

def spin(objs, f0, f1, turns=0.5, axis=0):
    for o in objs:
        o.rotation_euler[axis] = 0; o.keyframe_insert('rotation_euler', index=axis, frame=f0)
        o.rotation_euler[axis] = turns * 2 * math.pi; o.keyframe_insert('rotation_euler', index=axis, frame=f1)
        for fc in B._fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def palm(name, loc, h=7.0, parent=None):
    Mt = M('PalmTrunk', '#9a6b42', rough=0.9); Ml = M('PalmLeaf', '#3fae4a', rough=0.7)
    root = B.empty(name, loc, parent)
    tr = T.cyl(name + '_t', 0.45 * h / 7, 0.3 * h / 7, h, (0, 0, h / 2), Mt, seg=7); tr.parent = root; tr.rotation_euler = (rad(6), 0, 0)
    for k in range(7):
        a = k * 2 * math.pi / 7
        lf = T.box(f'{name}_l{k}', (0.9 * h / 7, 3.6 * h / 7, 0.12), (math.sin(a) * 1.6 * h / 7, math.cos(a) * 1.6 * h / 7, h - 0.2), Ml,
                   rot=(rad(-25), 0, -a)); lf.parent = root
    return root

def smoke(name, base, f0=1, f1=80, n=10, rise=40.0, size=8.0, rgb='#b4b4ba', drift=(0, -1.2, 0), seed=1):
    """Low-poly smoke puffs rising from a stack (loop over f0..f1, 12fps units)."""
    r = random.Random(seed); Ms = M(f'Smoke{rgb}', rgb, rough=1.0, emit=0.45, haze=True); out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)   # soft lumpy puffs (user 2026-12-14)
        for v in bm.verts: v.co += v.co * (0.09 * math.sin(v.co.x * 4 + i) * math.cos(v.co.z * 3 + seed))
        o = T.mesh_obj(f'{name}_{i}', bm, Ms, smooth=True); o.visible_shadow = False; o.rotation_euler = (0, 0, r.uniform(0, 6.3))
        ph = i / n; span = f1 - f0
        for f in (f0, f1):
            t = (ph + (f - f0) / span) % 1.0
            o.location = (base[0] + drift[0] * t * rise + r.uniform(-2, 2), base[1] + drift[1] * t * rise, base[2] + t * rise)
            s = size * (0.5 + 1.6 * t); o.scale = (s, s, s * 0.8)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        for fc in B._fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        out.append(o)
    return out

# ==================================================================================== SHARKS
def shark(name, length=90.0, loc=(0, 0, 0), rot_z=0.0, mouth=0.0, seed=1):
    """Megalodon-scale low-poly shark facing -Y in its own space (nose at -Y): returns dict with root, segs (4 empties
    for swimming sway), jaw (empty, open with rotation x), eye positions. Belly white, back slate blue."""
    L_ = length; root = B.empty(name, loc); root.rotation_euler = (0, 0, rad(rot_z))
    Mb = M('SharkBack', '#566b80', rough=0.55); Mw = M('SharkBelly', '#eef0f0', rough=0.6); K = M('SharkEye', '#0d0d0f', rough=0.2)
    Mm = M('SharkMouth', '#5a1f25', rough=0.7); Mt = M('Tooth', '#fbfaf2', rough=0.3)
    # body profile (y from nose 0 to tail 1): half-width, half-height
    prof = [(0.00, 0.02, 0.02), (0.04, 0.07, 0.06), (0.10, 0.11, 0.09), (0.20, 0.13, 0.11), (0.32, 0.135, 0.115), (0.45, 0.12, 0.10),
            (0.58, 0.095, 0.08), (0.70, 0.065, 0.055), (0.82, 0.04, 0.035), (0.92, 0.025, 0.025)]
    seg_bounds = [0.0, 0.28, 0.52, 0.74, 1.0]
    segs = []; parent = root
    for si in range(4):
        y0 = seg_bounds[si] * L_
        e = B.empty(f'{name}.seg{si}', (0, y0 - (seg_bounds[si - 1] * L_ if si else 0), 0), parent); segs.append(e); parent = e
    # build each segment's mesh between its bounds (local to its empty)
    for si in range(4):
        a, b = seg_bounds[si], seg_bounds[si + 1]
        # smooth body (user 2026-12-14): dense Catmull-Rom profile, 28 sides, smooth shading
        n_ = 9; tb = min(b + 0.002, 0.92) if b < 1.0 else 0.92
        pts = [_smooth(prof, a + (tb - a) * i / n_) for i in range(n_ + 1)]
        if si == 0: pts = [(0.0, 0.0, 0.0), (0.006, 0.035, 0.03)] + [q for q in pts if q[0] > 0.012]   # rounded snout
        bm = bmesh.new(); rings = []; nseg = 28
        for (t, hw, hh) in pts:
            ring = []
            for k in range(nseg):
                ang = 2 * math.pi * k / nseg
                x = math.cos(ang) * hw * L_; z = math.sin(ang) * hh * L_
                if z < 0: z *= 0.85
                ring.append(bm.verts.new((x, t * L_ - a * L_, z)))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for k in range(nseg):
                f = bm.faces.new([rings[i][k], rings[i][(k + 1) % nseg], rings[i + 1][(k + 1) % nseg], rings[i + 1][k]])
        if si == 0: bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1]) if si == 3 else None
        o = T.mesh_obj(f'{name}.body{si}', bm, Mb); o.parent = segs[si]
        for pg in o.data.polygons: pg.use_smooth = True
        o.data.materials.append(Mw)
        for p in o.data.polygons:
            if p.center.z < -0.02 * L_: p.material_index = 1
    # dorsal fin (seg1), pectorals (seg0/1), tail (seg3)
    T.tri_obj(f'{name}.dorsal', [(0, 0.02 * L_, 0.1 * L_), (0, 0.16 * L_, 0.1 * L_), (0, 0.13 * L_, 0.27 * L_)], [(0, 1, 2)], Mb, segs[1], solid=0.015 * L_)
    for s in (1, -1):
        T.tri_obj(f'{name}.pec{s}', [(s * 0.1 * L_, 0.22 * L_, -0.05 * L_), (s * 0.1 * L_, 0.31 * L_, -0.06 * L_), (s * 0.3 * L_, 0.34 * L_, -0.14 * L_)], [(0, 1, 2)], Mb, segs[0], solid=0.01 * L_)
    T.tri_obj(f'{name}.tailU', [(0, 0.12 * L_, 0.0), (0, 0.27 * L_, 0.02 * L_), (0, 0.33 * L_, 0.22 * L_)], [(0, 1, 2)], Mb, segs[3], solid=0.012 * L_)
    T.tri_obj(f'{name}.tailD', [(0, 0.14 * L_, 0.0), (0, 0.24 * L_, -0.01 * L_), (0, 0.29 * L_, -0.14 * L_)], [(0, 1, 2)], Mb, segs[3], solid=0.012 * L_)
    T.tri_obj(f'{name}.dors2', [(0, 0.05 * L_, 0.06 * L_), (0, 0.1 * L_, 0.05 * L_), (0, 0.1 * L_, 0.1 * L_)], [(0, 1, 2)], Mb, segs[2], solid=0.008 * L_)
    for fn in ('dorsal', 'pec1', 'pec-1', 'tailU', 'tailD', 'dors2'):        # soften the fin edges
        fo = bpy.data.objects.get(f'{name}.{fn}')
        if fo:
            bv = fo.modifiers.new('round', 'BEVEL'); bv.width = 0.006 * L_; bv.segments = 3; bv.limit_method = 'ANGLE'
            for pg in fo.data.polygons: pg.use_smooth = True
    # eyes + gills
    for s in (1, -1):
        T.sphere(f'{name}.eye{s}', 0.014 * L_, (s * 0.085 * L_, 0.085 * L_, 0.045 * L_), K).parent = segs[0]
        for g in range(4):
            T.box(f'{name}.gill{s}{g}', (0.004 * L_, 0.004 * L_, 0.12 * L_), (s * 0.128 * L_, (0.19 + g * 0.022) * L_, 0.0), M('Gill', '#3f4f60')).parent = segs[0]
    # jaw: lower jaw hinged under the head; teeth rows on both jaws; dark mouth inside
    hinge = B.empty(f'{name}.jaw', (0, 0.17 * L_, -0.035 * L_), segs[0])
    jw = T.box(f'{name}.jawmesh', (0.16 * L_, 0.17 * L_, 0.03 * L_), (0, -0.085 * L_, -0.025 * L_), Mw); jw.parent = hinge
    bv = jw.modifiers.new('b', 'BEVEL'); bv.width = 0.01 * L_; bv.segments = 2
    inner = T.box(f'{name}.mouth', (0.15 * L_, 0.15 * L_, 0.01 * L_), (0, -0.08 * L_, -0.009 * L_), Mm); inner.parent = hinge
    roof = T.box(f'{name}.roof', (0.15 * L_, 0.13 * L_, 0.012 * L_), (0, 0.10 * L_, -0.045 * L_), Mm); roof.parent = segs[0]
    for i in range(9):
        a = (i - 4) / 4.0; x = a * 0.07 * L_; y = 0.03 * L_ + abs(a) ** 2 * 0.05 * L_
        T.tri_obj(f'{name}.tu{i}', [(x - 0.008 * L_, y, -0.05 * L_), (x + 0.008 * L_, y, -0.05 * L_), (x, y, -0.072 * L_)], [(0, 1, 2)], Mt, segs[0], solid=0.004 * L_)
        T.tri_obj(f'{name}.tl{i}', [(x - 0.008 * L_, y - 0.17 * L_ + 0.085 * L_ * 0 , 0.0), (x + 0.008 * L_, y - 0.17 * L_, 0.0), (x, y - 0.17 * L_, 0.022 * L_)], [(0, 1, 2)], Mt, hinge, solid=0.004 * L_)
    # more detail (user 2026-12-14 'a little more on the sharks'): eye glints, nostrils, pelvic + anal fins,
    # caudal keels, a fifth gill slit, pale battle scars on the back
    for s in (1, -1):
        T.sphere(f'{name}.glint{s}', 0.004 * L_, (s * 0.097 * L_, 0.079 * L_, 0.052 * L_), M('EyeGlint', '#ffffff', rough=0.1, emit=0.6)).parent = segs[0]
        T.sphere(f'{name}.nos{s}', 0.006 * L_, (s * 0.03 * L_, 0.025 * L_, 0.012 * L_), K, (1.6, 0.7, 0.5)).parent = segs[0]
        T.box(f'{name}.gill{s}4', (0.004 * L_, 0.004 * L_, 0.11 * L_), (s * 0.126 * L_, 0.278 * L_, 0.0), M('Gill', '#3f4f60')).parent = segs[0]
        T.tri_obj(f'{name}.pelv{s}', [(s * 0.04 * L_, 0.12 * L_, -0.07 * L_), (s * 0.04 * L_, 0.17 * L_, -0.06 * L_), (s * 0.1 * L_, 0.18 * L_, -0.1 * L_)], [(0, 1, 2)], Mb, segs[2], solid=0.006 * L_)
        T.box(f'{name}.keel{s}', (0.01 * L_, 0.08 * L_, 0.012 * L_), (s * 0.026 * L_, 0.1 * L_, 0.0), Mb).parent = segs[3]
    T.tri_obj(f'{name}.anal', [(0, 0.02 * L_, -0.045 * L_), (0, 0.07 * L_, -0.04 * L_), (0, 0.07 * L_, -0.085 * L_)], [(0, 1, 2)], Mb, segs[3], solid=0.006 * L_)
    Ms = M('SharkScar', '#a9b6c2', rough=0.7); rs = random.Random(seed)
    for k in range(4):
        T.box(f'{name}.scar{k}', (0.004 * L_, 0.05 * L_, 0.003 * L_), (rs.uniform(-0.05, 0.05) * L_, rs.uniform(0.08, 0.2) * L_, 0.108 * L_), Ms,
              rot=(0, 0, rad(rs.uniform(-40, 40)))).parent = segs[1]
    hinge.rotation_euler = (rad(mouth), 0, 0)   # +x opens the jaw
    return dict(root=root, segs=segs, jaw=hinge, L=L_)

def _smooth(prof, t):
    """Catmull-Rom through the profile points (smooth, no kinks)."""
    ts = [p[0] for p in prof]; t = min(max(t, ts[0]), ts[-1])
    i = max(0, min(len(prof) - 2, max(k for k in range(len(ts)) if ts[k] <= t) if t < ts[-1] else len(ts) - 2))
    p0, p1, p2, p3 = prof[max(i - 1, 0)], prof[i], prof[i + 1], prof[min(i + 2, len(prof) - 1)]
    u = (t - p1[0]) / (p2[0] - p1[0])
    def cr(a, b, c, d): return 0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
    return (t, max(0.004, cr(p0[1], p1[1], p2[1], p3[1])), max(0.004, cr(p0[2], p1[2], p2[2], p3[2])))

def _interp(prof, t):
    for p, q in zip(prof, prof[1:]):
        if p[0] <= t <= q[0]:
            k = (t - p[0]) / (q[0] - p[0]); return (t, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k)
    return prof[-1]

def swim(sh, f0, f1, period=24, amp=7.0, phase=0.0):
    """Side-to-side tail sway (segments rotate about Z with a travelling phase), keyed every quarter period."""
    q = max(1, period // 4); f = f0
    while f <= f1 + q:
        t = (f - f0) / period * 2 * math.pi + phase
        for i, e in enumerate(sh['segs'][1:], 1):
            e.rotation_euler = (0, 0, rad(amp * (0.5 + 0.5 * i) * math.sin(t - i * 0.9)))
            e.keyframe_insert('rotation_euler', frame=f)
        f += q

def snap_jaw(sh, f_open, f_shut, wide=38):
    j = sh['jaw']
    j.rotation_euler = (0, 0, 0); j.keyframe_insert('rotation_euler', frame=f_open - 6)
    j.rotation_euler = (rad(wide), 0, 0); j.keyframe_insert('rotation_euler', frame=f_open)
    j.rotation_euler = (rad(wide + 4), 0, 0); j.keyframe_insert('rotation_euler', frame=f_shut - 1)
    j.rotation_euler = (rad(-2), 0, 0); j.keyframe_insert('rotation_euler', frame=f_shut)
    j.rotation_euler = (0, 0, 0); j.keyframe_insert('rotation_euler', frame=f_shut + 2)

# ==================================================================================== INTERIOR: BOILER ROOM
def boiler_room(lit=True, chute_open=False, name='Boiler'):
    """Hot, cramped, dark-orange engine room. Returns handles: furnace_mouth (pt), fire (light), fire_glow (mesh), chute,
    hatch, gauge_needle, bunks (list of bed top points), drip_pipe (pt), cup spot, coal (pile centre)."""
    H = {}; root = B.empty(name, (0, 0, 0)); r = random.Random(7)
    Mwall = M('BoilerWall', '#6b3b2a', rough=0.85); Mriv = M('Rivet', '#4a2a1f', rough=0.6, metal=0.4)
    Mfloor = M('Grate', '#3a3634', rough=0.7, metal=0.5); Miron = M('Iron', '#2b2a2c', rough=0.5, metal=0.6)
    Mpipe = M('CopperPipe', '#9a5b38', rough=0.45, metal=0.7); Mcoal = M('CoalLump', '#1c1b1d', rough=0.85)
    T.box('BFloor', (34, 20, 0.4), (0, 0, -0.2), Mfloor).parent = root
    for i in range(-16, 17, 2):   # floor grate seams
        T.box(f'BSeam{i}', (0.08, 20, 0.05), (i, 0, 0.01), Miron).parent = root
    T.box('BBack', (34, 0.6, 9), (0, 8.3, 4.5), Mwall).parent = root
    T.box('BLeft', (0.6, 20, 9), (-15.3, 0, 4.5), Mwall).parent = root
    T.box('BRight', (0.6, 20, 9), (15.3, 0, 4.5), Mwall).parent = root
    T.box('BCeil', (34, 20, 0.5), (0, 0, 8.6), M('BoilerCeil', '#3d2a22', rough=0.9)).parent = root
    for x in range(-14, 15, 4):   # riveted ribs (none at x=+-6: the gauge/'120°' sign and the '14 HRS' board hang there)
        if abs(x) == 6: continue
        T.box(f'BRib{x}', (0.5, 0.4, 9), (x, 7.9, 4.5), Mriv).parent = root
        for z in range(1, 9, 2): T.sphere(f'BRv{x}_{z}', 0.09, (x + 0.35, 7.68, z), Mriv).parent = root
    # furnace: big iron block with arched glowing mouth
    T.box('Furnace', (8, 4.2, 3.9), (0, 6.0, 1.95), Miron).parent = root
    mouth_c = Vector((0, 3.85, 1.8)); H['furnace_mouth'] = mouth_c
    Mfire = B.glow('Fire', '#ff8a24', 9.0 if lit else 0.0); Mhot = B.glow('FireHot', '#ffd34a', 12.0 if lit else 0.0)
    # round firebox mouth: dark recess with glowing back, flames, riveted ring, hinged iron door swung open (left)
    fire = T.cyl('FireGlow', 1.42, 1.42, 0.06, (0, 3.87, 1.9), Mfire, seg=24, rot=(rad(90), 0, 0)); fire.parent = root; H['fire_glow'] = fire
    bpy.ops.mesh.primitive_torus_add(major_radius=1.52, minor_radius=0.16, major_segments=32, minor_segments=8, location=(0, 3.82, 1.9), rotation=(rad(90), 0, 0))
    ring = bpy.context.active_object; ring.name = 'MouthRing'; ring.data.materials.append(Mriv); ring.parent = root
    H['flames'] = []
    for i, (x, h) in enumerate([(-0.7, 0.9), (-0.25, 1.4), (0.2, 1.1), (0.65, 0.8), (0.0, 0.7)]):
        fl_ = T.cyl(f'Flame{i}', 0.32, 0.0, h, (x, 3.8 - 0.02 * i, 0.75 + h / 2), Mhot if i % 2 else Mfire, seg=6); fl_.parent = root; H['flames'].append(fl_)
    for i in range(10):
        T.sphere(f'Ember{i}', 0.16, (-0.9 + i * 0.2, 3.82, 0.66), Mhot).parent = root
    door = B.empty('FurnaceDoor', (-1.65, 3.7, 1.9), root, (0, 0, rad(-110))); H['door'] = door
    T.cyl('DoorPlate', 1.55, 1.55, 0.18, (1.55, 0, 0), Miron, seg=24, rot=(rad(90), 0, 0)).parent = door
    T.box('DoorHandle', (0.5, 0.12, 0.12), (2.6, -0.15, 0), Mriv).parent = door
    T.cyl('Boiler', 2.6, 2.6, 4.4, (0, 6.0, 5.8), M('BoilerDrum', '#5a3426', rough=0.45, metal=0.5), seg=28, rot=(rad(90), 0, 0)).parent = root
    for yy in (4.2, 6.0, 7.8): T.cyl(f'DrumBand{yy}', 2.65, 2.65, 0.25, (0, yy, 5.8), Mriv, seg=28, rot=(rad(90), 0, 0)).parent = root
    fl = bpy.data.lights.new('FireLight', 'POINT'); fl.energy = 2600 if lit else 0; fl.color = (1.0, 0.55, 0.2); fl.shadow_soft_size = 1.2
    fo = bpy.data.objects.new('FireLight', fl); T.link(fo); fo.location = (0, 2.6, 1.8); fo.parent = root; H['fire'] = fo
    # coal chute: a big square steel duct sloping down from the ceiling (-Y end) into the furnace's right side (+Y end),
    # with a square hatch on its room-facing (-X) side, low enough to crawl into. Axis A -> Bc; hatch at 75% along.
    ch = B.empty('Chute', (0, 0, 0), root); H['chute'] = ch
    A, Bc = Vector((6.0, -4.0, 8.6)), Vector((6.0, 4.6, 1.7)); ax = Bc - A; Lc = ax.length; ang = math.atan2(ax.z, ax.y)
    Mch = M('ChuteSteel', '#59514a', rough=0.5, metal=0.5)
    T.box('ChuteSlope', (1.9, Lc, 1.9), (A + Bc) / 2, Mch, rot=(ang, 0, 0)).parent = ch
    for k in range(1, 6):
        T.box(f'ChuteBand{k}', (2.0, 0.18, 2.0), A + ax * (k / 6), Mriv, rot=(ang, 0, 0)).parent = ch
    T.box('ChuteElbow', (2.2, 1.9, 1.9), (5.0, 4.6, 1.7), Mch).parent = ch
    hp = A + ax * 0.74; H['chute_axis'] = (A, Bc)
    T.box('HatchFrame', (0.1, 1.55, 1.55), (hp.x - 0.98, hp.y, hp.z), Mriv, rot=(ang, 0, 0)).parent = ch
    T.box('HatchHole', (0.12, 1.3, 1.3), (hp.x - 0.99, hp.y, hp.z), M('Soot2', '#120c0a'), rot=(ang, 0, 0)).parent = ch
    hinge = B.empty('ChuteHatch', (hp.x - 1.02, hp.y - 0.65, hp.z), ch, (0, 0, 0)); H['hatch'] = hinge   # key rotation z to swing open
    T.box('HatchDoor', (0.1, 1.3, 1.3), (0, 0.65, 0), M('Hatch', '#7a6a5a', rough=0.5, metal=0.4), rot=(ang, 0, 0)).parent = hinge
    H['chute_mouth'] = Vector((hp.x - 1.0, hp.y, hp.z))
    for k, z in enumerate((0.4, 1.2, 2.0)):           # rungs up to the hatch
        T.box(f'Rung{k}', (0.12, 1.0, 0.08), (hp.x - 1.1, hp.y - 0.0, z), Mriv).parent = ch
    # coal pile in front of the furnace
    cp = Vector((-5.0, 1.0, 0)); H['coal'] = cp
    for i in range(70):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0, 2.4) ** 1.0; hgt = max(0.1, 1.4 - d * 0.55)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(0.22, 0.4))
        o = T.mesh_obj(f'coal{i}', bm, Mcoal); o.location = (cp.x + math.cos(a) * d, cp.y + math.sin(a) * d * 0.8, r.uniform(0.1, hgt)); o.parent = root
        o.rotation_euler = (r.random() * 3, r.random() * 3, r.random() * 3)
    # pipes along the ceiling with valves; one leaky pipe low on the left wall
    for i, y in enumerate((-5, -2, 2.5)):
        T.cyl(f'CPipe{i}', 0.28, 0.28, 32, (0, y, 7.6 - i * 0.3), Mpipe, seg=12, rot=(0, rad(90), 0)).parent = root
    T.cyl('LeakPipe', 0.25, 0.25, 8, (-14.6, -2.0, 3.2), Mpipe, seg=12, rot=(rad(90), 0, 0)).parent = root
    T.cyl('LeakJoint', 0.36, 0.36, 0.35, (-14.6, -2.4, 3.2), M('Rusty', '#8a4a2f', rough=0.8), seg=12, rot=(rad(90), 0, 0)).parent = root
    H['drip_from'] = Vector((-14.6, -2.4, 2.92))
    for i in range(6):
        T.cyl(f'VPipe{i}', 0.22, 0.22, 8.6, (-13 + i * 5.2, 7.7, 4.3), Mpipe, seg=10).parent = root
    # gauge (needle keyable) + temperature number, shift board
    gz = Vector((-6.5, 7.95, 5.0))
    T.cyl('Gauge', 0.9, 0.9, 0.2, gz, M('GaugeRim', '#b08d57', rough=0.3, metal=0.8), seg=24, rot=(rad(90), 0, 0)).parent = root
    T.cyl('GaugeFace', 0.78, 0.78, 0.05, gz + Vector((0, -0.12, 0)), M('GaugeFace', '#f2ead8', rough=0.5), seg=24, rot=(rad(90), 0, 0)).parent = root
    nd = B.empty('GaugeNeedle', gz + Vector((0, -0.17, 0)), root); H['gauge_needle'] = nd
    T.box('GaugeNeedleMesh', (0.06, 0.03, 0.7), (0, 0, 0.3), M('NeedleRed', '#d11f1f')).parent = nd
    nd.rotation_euler = (0, rad(-70), 0)
    sign = T.box('TempSign', (2.4, 0.1, 1.0), (-6.5, 7.95, 3.4), M('SignBlack', '#1a1a1a', rough=0.6)); sign.parent = root
    try:
        import lowpoly as LP
        LP.number('TempNum', '120°', 0.75, (-6.5, 7.88, 3.1), B.glow('SignRed', '#ff4a2a', 3.0), root)
        LP.number('ShiftNum', '14 HRS', 0.55, (6.8, 7.88, 4.4), M('Chalk', '#f4f1e8', rough=0.9), root)
    except Exception as e:
        print('number text failed', e)
    T.box('ShiftBoard', (2.8, 0.1, 1.2), (6.8, 7.95, 4.6), M('Board', '#24302a', rough=0.9)).parent = root
    # bunks on the left wall: 3 tiers, tight
    H['bunks'] = []
    Mbed = M('Bunk', '#5a4636', rough=0.8); Msheet = M('Sheet', '#a89d86', rough=0.9)
    for j, y in enumerate((-6.2, -3.4)):
        for k, z in enumerate((0.5, 1.9, 3.3)):
            T.box(f'Bunk{j}{k}', (2.2, 1.6, 0.15), (-13.8, y, z), Mbed).parent = root
            T.box(f'Mat{j}{k}', (2.0, 1.4, 0.18), (-13.8, y, z + 0.16), Msheet).parent = root
            H['bunks'].append(Vector((-13.8, y, z + 0.25)))
        for x in (-15.0, -12.7):
            for yy in (y - 0.8, y + 0.8): T.box(f'BunkPost{j}{x}{yy}', (0.12, 0.12, 4.0), (x, yy, 2.0), Mbed).parent = root
    # hanging bulbs
    for i, x in enumerate((-9, 0, 9)):
        T.cyl(f'Cord{i}', 0.02, 0.02, 1.6, (x, -1, 7.6), Miron, seg=6).parent = root
        T.sphere(f'Bulb{i}', 0.18, (x, -1, 6.7), B.glow('BulbGlow', '#ffcf7a', 6.0)).parent = root
        bl = bpy.data.lights.new(f'BulbL{i}', 'POINT'); bl.energy = 320 if lit else 40; bl.color = (1.0, 0.78, 0.5); bl.shadow_soft_size = 0.4
        bo = bpy.data.objects.new(f'BulbL{i}', bl); T.link(bo); bo.location = (x, -1, 6.55); bo.parent = root
    # soft warm fill from the room's front (camera side) + dim amber world so nothing goes pitch black
    fa = bpy.data.lights.new('BoilerFill', 'AREA'); fa.energy = 2200 if lit else 500; fa.size = 14; fa.color = (1.0, 0.72, 0.48)
    fo2 = bpy.data.objects.new('BoilerFill', fa); T.link(fo2); fo2.location = (0, -9, 7.5); fo2.parent = root
    T.aim(fo2, Vector((0, 2, 1)))
    w = bpy.data.worlds.new('BoilerAmb'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*B.lin('#3a2316'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6 if lit else 0.25
    T.HAZE[:] = [B.lin('#2a1a12'), 30.0, 200.0, 0.0]
    # a few shovels leaning + a tin cup spot under the drip
    for i, x in enumerate((-9.5, -8.8)):
        shovel(f'LeanShovel{i}', (x, 7.5, 0.0), rot=(rad(-12), 0, 0), parent=root)
    H['root'] = root
    return H

def shovel(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """Coal shovel: handle along +Z from the blade. Blade at origin."""
    root = B.empty(name, loc, parent, rot)
    T.cyl(name + '_h', 0.035, 0.035, 1.3, (0, 0, 0.75), M('Wood', '#8b5a2b', rough=0.8), seg=8).parent = root
    T.box(name + '_g', (0.22, 0.05, 0.08), (0, 0, 1.42), M('Wood', '#8b5a2b')).parent = root
    T.box(name + '_b', (0.34, 0.05, 0.4), (0, -0.03, 0.0), M('ShovelBlade', '#6d7178', rough=0.4, metal=0.7)).parent = root
    return root

def tin_cup(name, loc, parent=None):
    o = T.cyl(name, 0.07, 0.06, 0.14, loc, M('Tin', '#9aa0a6', rough=0.35, metal=0.8), seg=12)
    if parent: o.parent = parent
    return o

def drip(name, top, bottom, f0, f1, every=6, r=0.04):
    """Drops falling from top to bottom, one every `every` frames (12fps units)."""
    Mw = M('DripWater', '#a07a4a', rough=0.1)
    out = []
    f = f0; i = 0
    while f < f1:
        d = T.sphere(f'{name}{i}', r, top, Mw, (1, 1, 1.4), seg=10, ring=6)
        d.scale = (0.001,) * 3; d.keyframe_insert('scale', frame=max(1, f - 1))
        d.scale = (1, 1, 1.4); d.location = top; d.keyframe_insert('scale', frame=f); d.keyframe_insert('location', frame=f)
        d.location = bottom; d.keyframe_insert('location', frame=f + 3)
        d.scale = (0.001,) * 3; d.keyframe_insert('scale', frame=f + 4)
        out.append(d); f += every; i += 1
    return out

# ==================================================================================== INTERIOR: SUN DECK
def sun_deck(night=False, gold_chairs=6, name='SunDeck'):
    """Rich pool deck at the top of the ship: x -20..20, y -14..14. Sea view over a glass rail at y=-14 (-Y), towers at +Y.
    Returns handles: pool (centre, size), loungers (list of (loc, rot)), bar (pt), rail_y, gold (list of chair roots)."""
    H = {}; root = B.empty(name, (0, 0, 0)); r = random.Random(5)
    Mtile = M('DeckTile', '#f3efe6', rough=0.35); Mwood = M('Teak', '#b07a4c', rough=0.6)
    pc0, ps0 = Vector((0, 1.0, 0)), (16, 8)
    x0, x1, y0, y1 = pc0.x - ps0[0] / 2, pc0.x + ps0[0] / 2, pc0.y - ps0[1] / 2, pc0.y + ps0[1] / 2
    for k, (xa, xb, ya, yb) in enumerate([(-22, 22, -17, y0), (-22, 22, y1, 17), (-22, x0, y0, y1), (x1, 22, y0, y1)]):
        T.box(f'DFloor{k}', (xb - xa, yb - ya, 0.4), ((xa + xb) / 2, (ya + yb) / 2, -0.2), Mtile).parent = root
    for i in range(-21, 22, 2): T.box(f'DSeam{i}', (0.05, 34, 0.02), (i, 0, 0.005), M('TileSeam', '#d8d2c4')).parent = root
    # pool
    pc, ps = Vector((0, 1.0, 0)), (16, 8); H['pool'] = (pc, ps)
    Mr = M('PoolRimW', '#ffffff', rough=0.3)
    for k, (sz, off) in enumerate([((ps[0] + 1.6, 0.8, 0.25), (0, ps[1] / 2 + 0.4)), ((ps[0] + 1.6, 0.8, 0.25), (0, -ps[1] / 2 - 0.4)),
                                   ((0.8, ps[1], 0.25), (ps[0] / 2 + 0.4, 0)), ((0.8, ps[1], 0.25), (-ps[0] / 2 - 0.4, 0))]):
        T.box(f'PoolRim{k}', sz, (pc.x + off[0], pc.y + off[1], 0.12), Mr).parent = root
    T.box('PoolIn', (ps[0], ps[1], 1.6), (pc.x, pc.y, -0.85), M('PoolTile', '#5ccfe0', rough=0.3)).parent = root
    pw = T.box('PoolWater', (ps[0], ps[1], 0.1), (pc.x, pc.y, 0.12), M('PoolWaterTop', '#3fd6ee', rough=0.04)); pw.parent = root; H['pool_water'] = pw
    H['pool_z'] = 0.17
    # loungers (white) + gold ones for the richest, umbrellas
    H['loungers'] = []; H['gold'] = []
    for i in range(8):
        x = -14 + i * 4.0; y = -8.5 if i % 2 == 0 else -9.5
        gold = i < gold_chairs and i in (1, 3, 5, 6, 2, 4)[:gold_chairs]
        c = lounger(f'Lounger{i}', (x, -8.8, 0), 0, gold=gold, parent=root)
        H['loungers'].append((Vector((x, -8.8, 0)), 0)); (H['gold'].append(c) if gold else None)
    for i, x in enumerate((-12, -4, 4, 12)):
        umbrella(f'Umb{i}', (x, -11.2, 0), ['#ff6b6b', '#4ecdc4', '#ffd166', '#ff8fab'][i], root)
    # bar
    T.box('BarCounter', (8, 1.6, 1.1), (12, 9, 0.55), Mwood).parent = root
    T.box('BarTop', (8.4, 1.9, 0.12), (12, 9, 1.15), M('Marble', '#f8f6f0', rough=0.2)).parent = root
    for i in range(6):
        T.cyl(f'Bottle{i}', 0.08, 0.08, 0.35, (9.5 + i * 0.9, 9.4, 1.4), M(f'Btl{i%3}', ['#2fbf71', '#e0b23a', '#5aa9e6'][i % 3], rough=0.1), seg=8).parent = root
    H['bar'] = Vector((12, 7.6, 0))
    # glass rail with gold posts on the sea side
    H['rail_y'] = -14.0
    T.box('RailGlass', (44, 0.08, 1.2), (0, -14.0, 0.6), M('RailGlassM', '#bfe6f5', rough=0.05)).parent = root
    T.box('RailTop', (44, 0.14, 0.08), (0, -14.0, 1.22), M('Gold', '#e0b23a', rough=0.25, metal=0.9)).parent = root
    for x in range(-20, 21, 4): T.box(f'RailPost{x}', (0.1, 0.1, 1.25), (x, -14.0, 0.62), M('Gold', '#e0b23a')).parent = root
    # palms + towers + gold dome behind
    for i, (x, y) in enumerate([(-18, 10), (-17, -2), (18, -3), (17, 12), (-8, 12)]):
        palm(f'DPalm{i}', (x, y, 0), 5.5 + r.uniform(0, 1.5), root)
    for i, (x, y, h) in enumerate([(-14, 30, 46), (6, 34, 62), (24, 28, 38), (-30, 26, 30)]):
        tw = B.rbox(f'DTower{i}', (12, 12, h), (x, y, h / 2), M('TowerGlass', '#8cc8ec', rough=0.08, metal=0.4), root, 0.5)
        for k in range(int(h / 5)): T.box(f'DTower{i}_f{k}', (12.3, 12.3, 0.4), (x, y, 2 + k * 5), M('TowerFrame', '#f2f2f2')).parent = root
    T.sphere('DDome', 9, (-2, 24, 0), M('Gold', '#e0b23a', rough=0.25, metal=0.9), (1, 1, 0.8)).parent = root
    T.box('DBack', (60, 10, 0.4), (0, 22, -0.2), Mtile).parent = root
    if night:
        for i, x in enumerate((-16, -6, 6, 16)):
            lp = bpy.data.lights.new(f'DeckLamp{i}', 'POINT'); lp.energy = 400; lp.color = (1.0, 0.8, 0.55); lp.shadow_soft_size = 0.5
            lo = bpy.data.objects.new(f'DeckLamp{i}', lp); T.link(lo); lo.location = (x, 4, 3.2); lo.parent = root
            T.cyl(f'LampPost{i}', 0.06, 0.06, 3.2, (x, 4.4, 1.6), M('Gold', '#e0b23a'), seg=8).parent = root
            T.sphere(f'LampBulb{i}', 0.2, (x, 4.4, 3.25), B.glow('LampGlow', '#ffd28a', 6)).parent = root
        pl = bpy.data.lights.new('PoolGlow', 'AREA'); pl.energy = 600; pl.color = (0.3, 0.85, 1.0); pl.size = 12
        po = bpy.data.objects.new('PoolGlow', pl); T.link(po); po.location = (0, 1, -0.3); po.rotation_euler = (math.pi, 0, 0); po.parent = root
    H['root'] = root
    return H

def lounger(name, loc, rot_z=0.0, gold=False, parent=None):
    """Pool lounger, length along Y, back rest at +Y. gold=True -> the gold chairs of the richest."""
    Mf = M('Gold', '#e0b23a', rough=0.25, metal=0.9) if gold else M('LoungerW', '#fbfbf8', rough=0.4)
    Mc = M('GoldCushion', '#fff3c4', rough=0.7) if gold else M('Cushion', '#7cc6e8', rough=0.7)
    root = B.empty(name, loc, parent, (0, 0, rad(rot_z)))
    T.box(name + '_seat', (0.8, 1.4, 0.1), (0, -0.35, 0.4), Mf).parent = root
    T.box(name + '_cush', (0.72, 1.3, 0.1), (0, -0.35, 0.5), Mc).parent = root
    b = T.box(name + '_back', (0.8, 0.9, 0.1), (0, 0.65, 0.68), Mf, rot=(rad(50), 0, 0)); b.parent = root
    for x in (-0.34, 0.34):
        for y in (-0.95, 0.3): T.box(f'{name}_leg{x}{y}', (0.06, 0.06, 0.4), (x, y, 0.2), Mf).parent = root
    return root

def umbrella(name, loc, c, parent=None):
    root = B.empty(name, loc, parent)
    T.cyl(name + '_p', 0.05, 0.05, 2.6, (0, 0, 1.3), M('PoleW', '#ffffff'), seg=8).parent = root
    T.cyl(name + '_c', 1.6, 0.05, 0.6, (0, 0, 2.55), M(f'Umb{c}', c, rough=0.7), seg=8).parent = root
    return root

def drink(name, loc=(0, 0, 0), parent=None, c='#ff9f43'):
    root = B.empty(name, loc, parent)
    T.cyl(name + '_g', 0.06, 0.045, 0.16, (0, 0, 0.08), M('DrinkGlass', '#e8f6fb', rough=0.05), seg=12).parent = root
    T.cyl(name + '_l', 0.055, 0.042, 0.12, (0, 0, 0.065), M(f'Juice{c}', c, rough=0.2), seg=12).parent = root
    T.cyl(name + '_s', 0.008, 0.008, 0.22, (0.02, 0, 0.17), M('Straw', '#ff4d6d'), seg=6, rot=(0, rad(12), 0)).parent = root
    T.sphere(name + '_lemon', 0.03, (0.05, 0, 0.16), M('Lemon', '#ffe066')).parent = root
    return root

def floatie(name, loc, c='#ff6fa5', parent=None):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); T.link(o)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=16, radius1=0.6, radius2=0.6, depth=0.01)
    bm.free()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.2, major_segments=20, minor_segments=8, location=loc)
    t = bpy.context.active_object; t.name = name + '_t'; t.data.materials.append(M(f'Floatie{c}', c, rough=0.3))
    bpy.data.objects.remove(o)
    if parent: t.parent = parent
    return t

# ==================================================================================== CAST (fixed looks)
def louis(name='louis'):
    """LOUIS (hero, narrator): skinny boiler-room kid, messy dark-brown hair, soot-smudged face, dirty white tee under
    grey-blue overalls, RED BANDANA round his neck (his one colour)."""
    return B.Blocky(name, 1.65, shirt='#e6e0d2', pants='#4b5d78', skin='#f0cfa4', shoes='#2a2522', hair='#4a2c1a', hair_style='messy',
                    bandana='#d23a2a', soot=1.0, straps='#5b6f8f')

WORKER_LOOKS = [dict(shirt='#7a6a58', pants='#3c3a38', hat=('hardhat', '#e8b62a')), dict(shirt='#8a5a44', pants='#2f3540', hair='#1e1a18', hair_style='short'),
                dict(shirt='#5f6b5a', pants='#3a3a3a', hat=('beanie', '#6b2a2a')), dict(shirt='#6e7c8c', pants='#2c2c30', hair='#7a5a3a', hair_style='bun'),
                dict(shirt='#9a8a70', pants='#3d3a35', hat=('cap', '#3b4a5a')), dict(shirt='#704c3c', pants='#2e2a28', hair='#2a2a2a', hair_style='spiky')]
def worker(i, name=None):
    """Boiler / engine workers: drab browns and greys, soot, each with its own hat or hair and height."""
    d = dict(WORKER_LOOKS[i % len(WORKER_LOOKS)]); sk = B.SKINS[i % 5]
    return B.Blocky(name or f'worker{i}', 1.55 + (i * 0.07) % 0.3, skin=sk, shoes='#2b2522', soot=0.7, **d)

RICH_LOOKS = [dict(shirt='#f7f2e6', pants='#f2efe6', hat=('top', '#1e1e22', '#d8b23a'), glasses='gold', chain='#e0b23a', belly=0.5),
              dict(shirt='#f08bb0', pants='#ffffff', hair='#f2d26a', hair_style='long', hat=('sun', '#e9d19a', '#f08bb0'), glasses='plain'),
              dict(shirt='#7fd1c7', pants='#f4f0e8', hair='#2a1d14', hair_style='quiff', glasses='gold', chain='#e0b23a'),
              dict(shirt='#c9a7ef', pants='#ffffff', hair='#c94f2a', hair_style='bun', glasses='plain'),
              dict(shirt='#ffd166', pants='#f6f6f6', hat=('crown', '#e0b23a'), glasses='gold', belly=0.8),
              dict(shirt='#ffffff', pants='#8fb8de', hair='#e8e2d0', hair_style='short', glasses='plain', tie='#e0b23a')]
def rich(i, name=None):
    """Sun deck rich: bright pastels and white, gold chains, sunglasses, fancy hats."""
    d = dict(RICH_LOOKS[i % len(RICH_LOOKS)]); sk = B.SKINS[(i * 2) % 5]
    return B.Blocky(name or f'rich{i}', 1.7 + (i * 0.06) % 0.25, skin=sk, shoes='#f2efe6', **d)

def captain(name='captain'):
    """CAPTAIN: navy uniform, gold tie, white captain hat with navy band (his colour: navy + gold)."""
    return B.Blocky(name, 1.85, shirt='#1d2d55', pants='#1d2d55', skin='#e8b98c', hat=('captain', '#1d2d55'), tie='#e0b23a', hair='#d9d9d9', hair_style='short', belly=0.3)

# ==================================================================================== SCALE-UP (user 2026-12-14: "way bigger boat, way bigger sharks")
SIZE_SKIP = ('cloud', 'gull', 'caps', 'crowd', 'moon', 'star')

def embiggen(S=2.6, SS=None, radius=3000.0, skip=SIZE_SKIP, cam_rel=('gull',), loc_xy_only=('cloud',), anchors=()):
    """Call at the END of an exterior shot's build+keys (after B.finish / K.relinear, before render).
    Grows the ship world about the origin by S (positions, sizes, camera paths, focus, lights) while the ocean waves,
    clouds, gulls and people keep their size -> the ship reads S times bigger. Sharks grow by SS (> S) and sit
    proportionally deeper. Anything farther than `radius` from the origin (other sets, e.g. a boiler room at x 5000)
    is left alone, per key, so cameras that jump between sets keep their far keys."""
    if os.environ.get('NOBIG'): return 1.0
    SS = SS or S * 1.8                     # sharks grow more than the ship (user: bigger sharks)
    sc = bpy.context.scene
    def near(v): return Vector((v[0], v[1])).length < radius
    def fcs(o, path):
        ad = o.animation_data
        return [fc for fc in (B._fcurves(ad.action) if ad and ad.action else []) if fc.data_path == path]
    def scale_path(o, path, fac, test_loc=True):
        """Multiply a vector property (static + every key) by fac=(fx,fy,fz), only where the object is near the origin."""
        cur = getattr(o, path)
        lfc = {fc.array_index: fc for fc in fcs(o, 'location')}
        fcl = {fc.array_index: fc for fc in fcs(o, path)}
        if fcl:
            for i, fc in fcl.items():
                for k in fc.keyframe_points:
                    f = k.co.x
                    p = [lfc[j].evaluate(f) if j in lfc else o.location[j] for j in range(3)]
                    if test_loc and not near(p): continue
                    d = fac[i]; k.co.y *= d; k.handle_left.y *= d; k.handle_right.y *= d
                fc.update()
        if not test_loc or near(o.location):
            setattr(o, path, Vector([cur[i] * fac[i] for i in range(3)]))
    anchors = [(Vector(a[0]), a[1], Vector(a[2]) if len(a) > 2 else Vector()) for a in anchors]   # (point, radius[, extra offset])
    def anchor_of(p):   # -> the rigid shift for a point inside a close-up set, else None
        for a, r, off in anchors:
            if (Vector(p) - a).length < r: return a * (S - 1) + off
        return None
    def shift_obj(o, d):   # rigid move of a close-up set piece (keeps its size)
        fl = fcs(o, 'location')
        for fc in fl:
            for k in fc.keyframe_points:
                for v in (k.co, k.handle_left, k.handle_right): v.y += d[fc.array_index]
            fc.update()
        o.location = o.location + d
    def zmap(z):   # low camera passes (wave skims) stay low; high ones scale
        return z * (1 + (S - 1) * min(1.0, max(0.0, (z - 15.0) / 25.0)))
    def cam_scale(o):
        lfc = {fc.array_index: fc for fc in fcs(o, 'location')}
        def P(f): return Vector([lfc[j].evaluate(f) if j in lfc else o.location[j] for j in range(3)])
        keyed = sorted({k.co.x for fc in lfc.values() for k in fc.keyframe_points})
        amap = {f: anchor_of(P(f)) for f in keyed}
        for fc in lfc.values():
            for k in fc.keyframe_points:
                if not near(P(k.co.x)): continue
                a = amap.get(k.co.x)
                for v in (k.co, k.handle_left, k.handle_right):
                    if a is not None: v.y += a[fc.array_index]
                    else: v.y = zmap(v.y) if fc.array_index == 2 else v.y * S
            fc.update()
        if near(o.location):
            a = anchor_of(o.location)
            o.location = (o.location + a) if a is not None else Vector((o.location.x * S, o.location.y * S, zmap(o.location.z)))
    objs = [o for o in sc.objects if o.parent is None]
    far0 = {o.name for o in objs if not near(o.location)}
    cams = [o for o in objs if o.type == 'CAMERA']
    # camera-relative things (gulls flying beside the lens): remember camera paths before scaling
    rel = [o for o in objs if any(k in o.name.lower() for k in cam_rel)]
    c0 = sc.camera
    def cam_pos(f):
        lfc = {fc.array_index: fc for fc in fcs(c0, 'location')}
        return Vector([lfc[j].evaluate(f) if j in lfc else c0.location[j] for j in range(3)])
    relk = {}
    if c0 and rel:
        for o in rel:
            fl = {fc.array_index: fc for fc in fcs(o, 'location')}
            frames = sorted({k.co.x for fc in fl.values() for k in fc.keyframe_points}) or [sc.frame_start]
            relk[o.name] = [(f, Vector([fl[j].evaluate(f) if j in fl else o.location[j] for j in range(3)]) - cam_pos(f)) for f in frames]
    for o in cams: cam_scale(o)
    for o in rel:
        if o.name not in relk: continue
        fl = {fc.array_index: fc for fc in fcs(o, 'location')}
        for f, d in relk[o.name]:
            p = cam_pos(f) + d
            if fl:
                for j, fc in fl.items():
                    for k in fc.keyframe_points:
                        if abs(k.co.x - f) < 1e-3:
                            dy = p[j] - k.co.y; k.co.y += dy; k.handle_left.y += dy; k.handle_right.y += dy
                    fc.update()
            else: o.location = p
    for o in objs:
        n = o.name.lower()
        if o in rel or o.type == 'CAMERA': pass
        elif o.name != 'Ship' and anchor_of(o.location) is not None:
            shift_obj(o, anchor_of(o.location)); continue
        if o in rel: continue
        if any(k in n for k in loc_xy_only):
            scale_path(o, 'location', (S, S, 1)); continue
        if o.type == 'CAMERA':
            o.data.clip_end *= S; continue
        if o.type == 'LIGHT' and o.data.type == 'SUN': continue
        if n.startswith('ocean') and not n.endswith('_far') and any(m.type == 'OCEAN' for m in o.modifiers):
            # keep the wave size (the scale cue): more tiles, same tile; flow (location keys) x S, recentred
            m = next(m for m in o.modifiers if m.type == 'OCEAN'); sp = m.spatial_size
            old_half = sp * m.repeat_x / 2; rep = int(math.ceil(m.repeat_x * S * 0.85))
            m.resolution = min(7, m.resolution - 1)                # render grid = res^2+1 per tile side: 31x31 tiles at res 8 = 7 GB peak
            try: o.cycles.use_deform_motion = False                 # no per-step vertex copies of a huge sea
            except Exception: pass
            m.repeat_x = m.repeat_y = rep
            shift = (sp * rep / 2) - old_half
            for fc in fcs(o, 'location'):
                if fc.array_index > 1: continue
                k0 = fc.keyframe_points[0].co.y
                for k in fc.keyframe_points:
                    for v in (k.co, k.handle_left, k.handle_right): v.y = k0 - shift + (v.y - k0) * S
                fc.update()
            o.location.x -= shift; o.location.y -= shift; continue
        if n.endswith('_far') or n in ('planet', 'atmosphere'): continue
        if not near(o.location) and not fcs(o, 'location'): continue
        shark = any(c.name.endswith('.seg0') for c in o.children)
        person = any(c.name.endswith('.pelvis') for c in o.children)
        if shark:
            scale_path(o, 'location', (S, S, SS)); scale_path(o, 'scale', (SS, SS, SS)); continue
        scale_path(o, 'location', (S, S, S))
        if person or any(k in n for k in skip): continue
        scale_path(o, 'scale', (S, S, S))
    anchored = {o.name for o in objs if o.name != 'Ship' and o.type != 'CAMERA' and anchor_of(o.location) is not None}
    for o in sc.objects:                         # lights: light falls off with distance -> energy x S^2 (keys too)
        if o.type != 'LIGHT' or o.data.type == 'SUN': continue
        top = o
        while top.parent: top = top.parent
        if top.name in anchored or top.name in far0: continue
        o.data.energy *= S * S
        if o.data.type in ('POINT', 'SPOT', 'AREA'): o.data.shadow_soft_size *= S
        ad = o.data.animation_data
        for fc in (B._fcurves(ad.action) if ad and ad.action else []):
            if fc.data_path == 'energy':
                for k in fc.keyframe_points: k.co.y *= S * S; k.handle_left.y *= S * S; k.handle_right.y *= S * S
    sea_scale(S)
    win_scale(S)
    T.HAZE[:] = [T.HAZE[0], T.HAZE[1] * S, T.HAZE[2] * S, T.HAZE[3]]
    return S


def underwater(depth=2500.0, dens=0.0045, top=None, deep='#0c4a72'):
    """The camera can dip under the waves (user 2026-12-14: 'make sure it looks like underwater and not just white').
    The sea seen from below = bright cyan surface with caustic ripples (no white haze); below the troughs a blue murk
    volume (absorption + self-lit, so it needs no sun through the opaque surface). Call AFTER embiggen/sea_scale."""
    def under(m, rule):
        nt = m.node_tree; N, L = nt.nodes, nt.links
        out = next(n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        src = out.inputs['Surface'].links[0].from_socket
        geo = N.new('ShaderNodeNewGeometry'); em = N.new('ShaderNodeEmission')
        tc = N.new('ShaderNodeTexCoord'); vor = N.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'
        vor.inputs['Scale'].default_value = 0.05; L.new(tc.outputs['Object'], vor.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); L.new(vor.outputs['Distance'], mr.inputs['Value'])
        mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.12; mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'; L.new(mr.outputs[0], col.inputs['Factor'])
        col.inputs[6].default_value = (*B.lin('#2f9cc6'), 1); col.inputs[7].default_value = (*B.lin('#c9f3ff'), 1)
        L.new(col.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = T.gain() * 0.9
        if rule == 'back': fac = geo.outputs['Backfacing']
        else:
            sp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Incoming'], sp.inputs[0])
            lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; L.new(sp.outputs['Z'], lt.inputs[0]); lt.inputs[1].default_value = 0.0
            fac = lt.outputs[0]
        mx = N.new('ShaderNodeMixShader'); L.new(fac, mx.inputs['Fac']); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs['Surface'])
    if 'Sea' in bpy.data.materials: under(bpy.data.materials['Sea'], 'back')
    for o in [o for o in bpy.data.objects if o.name.endswith('_far') and o.type == 'MESH']:
        m = o.active_material.copy(); m.name = 'SeaFar'; o.data.materials.clear(); o.data.materials.append(m); under(m, 'below')
    if top is None:   # just under the lowest wave trough of any ocean, so rays from above never enter the murk
        dg = bpy.context.evaluated_depsgraph_get(); zs = []
        for o in bpy.data.objects:
            if o.type == 'MESH' and any(md.type == 'OCEAN' for md in o.modifiers):
                ev = o.evaluated_get(dg); mw = ev.matrix_world
                zs.append(min((mw @ v.co).z for v in ev.data.vertices))
        top = (min(zs) if zs else -2.0) - 0.5
    vm = bpy.data.materials.new('UnderwaterMurk'); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); ab = N.new('ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value = (0, 0, 0, 1)
    ab.inputs['Density'].default_value = dens
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*B.lin(deep), 1); em.inputs['Strength'].default_value = dens * T.gain() * 1.1
    ad = N.new('ShaderNodeAddShader'); L.new(ab.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs['Volume'])
    box = T.box('UnderwaterMurk', (60000, 60000, depth), (0, 0, top - depth / 2), vm)
    box.visible_shadow = False
    return box

def win_scale(S):
    """Building window grids stay in metres on a ship scaled by S."""
    for m in bpy.data.materials:
        if m.node_tree and m.name.startswith('Bld'):
            for nd in m.node_tree.nodes:
                if nd.name == 'WinScale': nd.outputs[0].default_value = S

def sea_scale(S):
    """The Sea material's wake is painted in world space: read positions at 1/S so it fits a ship S times bigger."""
    m = bpy.data.materials.get('Sea')           # wake shape lives in world space: read positions at 1/S
    if m:
        N, L = m.node_tree.nodes, m.node_tree.links
        geo = next((n for n in N if n.type == 'NEW_GEOMETRY'), None)
        if geo:
            for l in list(geo.outputs['Position'].links):
                vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs['Scale'].default_value = 1.0 / S
                to = l.to_socket; L.remove(l); L.new(geo.outputs['Position'], vm.inputs[0]); L.new(vm.outputs[0], to)

# ==================================================================================== CROWDS (user: "more people")
_CROWD = {}
def crowd_templates(n=8, seed=3):
    """A few static blocky people joined into single meshes (cheap to instance by the hundred)."""
    if _CROWD.get('cols'): return _CROWD['cols']
    rr = random.Random(seed); cols = []
    shirts = ['#d33f3f', '#3f7fd3', '#f2c14e', '#5bbf6a', '#f08bb0', '#ffffff', '#9a6bd6', '#ff8c42']
    pants = ['#3e5aa8', '#2b2b2b', '#5a4636', '#f2efe6', '#3c3a38']
    for i in range(n):
        c = B.Blocky(f'crowdT{i}', 1.6 + rr.uniform(0, 0.35), shirt=shirts[i % len(shirts)], pants=rr.choice(pants), skin=B.SKINS[i % 5],
                     hair=rr.choice(['#2a1d14', '#4a2c1a', '#e8c46a', '#1e1a18', None]), hair_style=rr.choice(['short', 'long', 'bun', 'quiff']))
        c.P(rr.choice(['stand', 'idle', 'wave_a', 'cheer', 'point', 'shrug'])); bpy.context.view_layer.update()
        col = bpy.data.collections.new(f'crowdC{i}')
        for o in [c.root] + list(c.root.children_recursive):
            for uc in list(o.users_collection): uc.objects.unlink(o)
            col.objects.link(o)
        cols.append(col)
    _CROWD['cols'] = cols; return cols

def crowd(name, spots, seed=1):
    """Instance template people at spots [(x, y, z, rot_z_deg)]. Static (fine at distance); returns the instance empties."""
    cols = crowd_templates(); rr = random.Random(seed); out = []
    for k, (x, y, z, rz) in enumerate(spots):
        e = bpy.data.objects.new(f'{name}{k}', None); e.instance_type = 'COLLECTION'; e.instance_collection = rr.choice(cols)
        e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(rz)); T.link(e); out.append(e)
    return out

def ship_crowd(H, n_deck=1100, n_sun=420, seed=5, name='crowd', exclude=()):
    """People all over the ship: in the work-city streets on the main deck and around the pools on the sun deck.
    Spots are tested against the ship's buildings (ray down must hit a deck, not a roof)."""
    if os.environ.get('NOCROWD'): return []
    rr = random.Random(seed); deps = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
    sc = bpy.context.scene; spots = []
    def try_spot(x, y, zdeck):
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(deps, Vector((x, y, zdeck + 60)), Vector((0, 0, -1)))
        if any((Vector((x, y)) - Vector((ex, ey))).length < er for ex, ey, er in exclude): return
        if ok and abs(loc.z - zdeck) < 0.8 and ob.name in ('MainDeck', 'SunDeckFloor', 'BowDeck'):
            spots.append((x, y, loc.z, rr.uniform(0, 360)))
    tries = 0
    while len(spots) < n_deck and tries < n_deck * 8:
        tries += 1; try_spot(rr.uniform(-52, 52), rr.uniform(-235, 55), H.get('deck_z', 36.7))
    m = len(spots); tries = 0
    while len(spots) < m + n_sun and tries < n_sun * 8:
        tries += 1; try_spot(rr.uniform(-42, 42), rr.uniform(64, 196), H.get('sun_z', 80.6))
    return crowd(name, spots, seed)

def extras(specs, f0, f1, seed=2):
    """Background people with a little life (head turns, small bounce): specs = [(cast, i, loc, rot_z, how, pose, expr)]
    cast 'rich'|'worker'; how 'stand' (feet at loc z) | 'sit' (seat top at loc z, use pose 'sit'/'lounge') | 'wade' (stand in water)."""
    rr = random.Random(seed); out = []
    for k, (cast, i, loc, rz, how, pose, expr) in enumerate(specs):
        c = (rich if cast == 'rich' else worker)(i, f'xtra{k}_{cast}{i}')
        ph = rr.uniform(0, 6.28); per = rr.choice((6, 8, 10))
        for j, f in enumerate(range(f0, f1 + per, per)):
            f = min(f, f1); hd = (rr.uniform(-12, 8), 25 * math.sin(ph + j * 1.3), rr.uniform(-6, 6))
            ps = pose.split('|'); pz = ps[j % len(ps)]          # 'panic_a|panic_b' alternates each key
            if how == 'sit': c.sit_at(loc, rz, pz, f=f, head=hd)
            else: c.at(f, loc, rz, pz, None, head=hd, lift=0.04 * (j % 2) if pz in ('cheer', 'wave_a', 'clap_a', 'panic_a') else 0.0)
        c.face(f0, expr); out.append(c)
    return out

# background crew for the boiler-room wides (clear of the furnace front, coal pile, Louis's spot and the bunks)
BOILER_CROWD = [('worker', 1, (-9.0, 2.6, 0), 100, 'stand', 'shovel_dig|shovel_throw', 'tired'), ('worker', 4, (-11.2, 5.0, 0), 90, 'stand', 'push', 'determined'),
                ('worker', 6, (-7.6, 6.3, 0), 200, 'stand', 'tired', 'tired'), ('worker', 0, (-12.6, -1.6, 0), 40, 'stand', 'tired', 'flat'),
                ('worker', 2, (4.6, 1.6, 0), -40, 'stand', 'idle', 'tired'), ('worker', 5, (5.4, -2.8, 0), -20, 'stand', 'tired', 'frown'),
                ('worker', 3, (9.0, 1.4, 0), -60, 'stand', 'shrug', 'frown'), ('worker', 7, (11.5, 3.8, 0), 150, 'stand', 'pull_a', 'determined')]
