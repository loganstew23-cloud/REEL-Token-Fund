"""Quarter-1 props + helpers (shots 02-05) for 'We Never Leave the Boat'.   import kit_q1 as K
Gulls, hamster-wheel treadmills, open paddle wheel, splash puffs, held props, fire flicker, linear re-timing after B.finish."""
import bpy, bmesh, math, random
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat
LINEAR = []          # objects whose keys must stay LINEAR after B.finish() (ocean, wheels, smoke, gulls' paths)

def keep_linear(*objs):
    for o in objs:
        if isinstance(o, (list, tuple)): keep_linear(*o)
        elif o is not None: LINEAR.append(o)

def relinear():
    """B.finish() eases EVERY key (kit behaviour): put constant-speed things (ocean time/flow, spins, smoke) back to LINEAR."""
    for o in LINEAR:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in B._fcurves(ad.action):
            if fc.data_path == 'hide_render': continue     # visibility keys stay CONSTANT
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            fc.update()

def ocean_linear(oc):
    keep_linear(oc)

def smoke_all(H, f0, f1, n=6, **kw):
    out = []
    for i, p in enumerate(H['stacks']): out += W.smoke(f'sm{i}', p, f0, f1, n=n, seed=i, **kw)
    keep_linear(out); return out

def spin_var(o, keys, axis=0):
    """Rotation about axis from (frame, angle_deg) pairs; linear between them (use for slowing / speeding wheels)."""
    for f, a in keys:
        r = list(o.rotation_euler); r[axis] = rad(a); o.rotation_euler = r; o.keyframe_insert('rotation_euler', index=axis, frame=f)
    keep_linear(o)

# ------------------------------------------------------------------ gulls
def gull(name, loc, s=1.0):
    """Low-poly white seagull (body + 2 hinged wings + grey wingtips); faces +Y. Returns (root, wingL, wingR)."""
    Mw = M('GullWhite', '#f7f7f4', rough=0.6); Mg = M('GullGrey', '#8a929c', rough=0.6); Mb = M('GullBeak', '#f2b33a', rough=0.5)
    root = B.empty(name, loc); root.scale = (s, s, s)
    b = T.sphere(name + '_b', 1.0, (0, 0, 0), Mw, (0.22, 0.75, 0.22), seg=8, ring=6); b.parent = root
    T.sphere(name + '_h', 0.17, (0, 0.62, 0.08), Mw, seg=8, ring=6).parent = root
    T.cyl(name + '_bk', 0.05, 0.0, 0.22, (0, 0.85, 0.06), Mb, seg=5, rot=(rad(-90), 0, 0)).parent = root
    T.tri_obj(name + '_tail', [(-0.15, -0.6, 0), (0.15, -0.6, 0), (0, -0.95, 0.03)], [(0, 1, 2)], Mw, root, solid=0.03)
    wings = []
    for sx in (1, -1):
        h = B.empty(f'{name}_wh{sx}', (sx * 0.15, 0.05, 0.05), root)
        T.tri_obj(f'{name}_w{sx}', [(0, 0.3, 0), (0, -0.3, 0), (sx * 1.1, -0.05, 0.02)], [(0, 1, 2)], Mw, h, solid=0.03)
        T.tri_obj(f'{name}_wt{sx}', [(sx * 1.05, 0.05, 0.02), (sx * 1.05, -0.2, 0.02), (sx * 1.6, -0.35, 0.0)], [(0, 1, 2)], Mg, h, solid=0.03)
        wings.append(h)
    return root, wings[0], wings[1]

def flap(g, f0, f1, period=4, amp=35):
    root, wl, wr = g; f = f0; i = 0
    while f <= f1:
        a = amp if i % 2 == 0 else -amp * 0.6
        wl.rotation_euler = (0, rad(-a), 0); wr.rotation_euler = (0, rad(a), 0)
        wl.keyframe_insert('rotation_euler', frame=f); wr.keyframe_insert('rotation_euler', frame=f)
        f += period / 2; i += 1

def fly(g, keys):
    """keys: (frame, loc, (pitch, roll, yaw) degrees)."""
    root = g[0]
    for f, loc, (p, r, y) in keys:
        root.location = loc; root.rotation_euler = (rad(p), rad(r), rad(y))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ open paddle wheel (close-ups)
def open_wheel(H, idx=2, name='OpenWheel'):
    """Swap the solid white housing disc of one paddle wheel for a half cover (top arc only) so its paddles show.
    idx follows H['wheels'] order: 0 (-x,-95), 1 (-x,-25), 2 (+x,-95), 3 (+x,-25). Returns the wheel empty."""
    e = H['wheels'][idx]; side = 1 if idx >= 2 else -1; y = -95 if idx % 2 == 0 else -25
    hb = bpy.data.objects.get(f'wheelbox{side}_{idx % 2}')
    if hb: hb.hide_render = True; hb.hide_viewport = True
    rimd = bpy.data.objects.get(f'wheelrim{side}_{idx % 2}')      # the solid red rim disc hides the paddles: swap for two rings
    if rimd: rimd.hide_render = True; rimd.hide_viewport = True
    for xo in (-2.4, 2.4):
        bpy.ops.mesh.primitive_torus_add(major_radius=20.5, minor_radius=0.7, major_segments=36, minor_segments=6, location=(0, 0, 0), rotation=(0, rad(90), 0))
        t = bpy.context.active_object; t.name = f'{name}_ring{xo}'; t.data.materials.append(M('HullRed', '#b83a33')); t.parent = e; t.location = (xo, 0, 0)
    Mwhite = M('HullWhite', '#f1efe8', rough=0.5); Mred = M('HullRed', '#b83a33', rough=0.5)
    bm = bmesh.new(); R0, R1, n = 23.0, 25.5, 20
    outer, inner = [], []
    for i in range(n + 1):
        a = math.pi * i / n
        for lst, R in ((outer, R1), (inner, R0)):
            lst.append((math.cos(a) * R, math.sin(a) * R))
    for xo in (-4.0, 4.0):
        pass
    vs = {}
    for xi, xo in enumerate((-4.0, 4.0)):
        vs[xi] = ([bm.verts.new((xo, yy, zz)) for yy, zz in outer], [bm.verts.new((xo, yy, zz)) for yy, zz in inner])
    for i in range(n):
        for xi in (0, 1):
            o, inn = vs[xi]; bm.faces.new([o[i], o[i + 1], inn[i + 1], inn[i]])            # side plates (ring)
        bm.faces.new([vs[0][0][i], vs[1][0][i], vs[1][0][i + 1], vs[0][0][i + 1]])        # outer top skin
    cov = T.mesh_obj(name + '_cover', bm, Mwhite); cov.location = (side * 63, y, 22)
    cov.parent = H['root']
    # red trim arc on the outer side plate
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        T.box(f'{name}_trim{i}', (0.6, 4.2, 1.0), (side * (63 + 4.2), y + math.cos(a) * 24.2, 22 + math.sin(a) * 24.2), Mred,
              rot=(a + math.pi / 2, 0, 0)).parent = H['root']
    # heavy hub + spokes so the turning reads
    Mdark = M('DarkSteel', '#3a3d44', rough=0.5, metal=0.3)
    T.cyl(name + '_hub', 3.0, 3.0, 7.0, (0, 0, 0), Mdark, seg=16, rot=(0, rad(90), 0)).parent = e
    for k in range(6):
        a = k * math.pi / 3
        T.box(f'{name}_spoke{k}', (1.2, 1.0, 38), (side * 2.6, 0, 0), M('HullRed', '#b83a33'), rot=(a, 0, 0)).parent = e
    return e

def splash(name, centre, f0, f1, n=10, spread=(10, 8), rise=9.0, size=2.2, seed=2):
    """Foam puffs thrown up by paddles (looping, linear)."""
    r = random.Random(seed); Mf = M('SplashFoam', '#f6fbff', rough=0.8); out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        o = T.mesh_obj(f'{name}{i}', bm, Mf); o.visible_shadow = False
        ox, oy = r.uniform(-1, 1) * spread[0] / 2, r.uniform(-1, 1) * spread[1] / 2; ph = i / n; span = f1 - f0
        if f0 > 1:      # hidden until the splash starts
            o.scale = (0.001,) * 3; o.location = centre; o.keyframe_insert('scale', frame=1); o.keyframe_insert('location', frame=1)
            o.keyframe_insert('scale', frame=f0 - 1)
        for f in (f0, f1):
            t = (ph + (f - f0) / span * 3) % 1.0
            o.location = (centre[0] + ox, centre[1] + oy - t * 6, centre[2] + rise * 4 * t * (1 - t))
            s = size * (0.4 + 0.8 * t) * (1 - t * 0.6); o.scale = (s, s, s)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        out.append(o)
    keep_linear(out); return out

# ------------------------------------------------------------------ hamster-wheel treadmill
def hamster_wheel(name, loc, r=3.0, w=2.4, col='#e8b13a', parent=None, open_side=-1):
    """Giant wooden treadmill wheel, axis along X, on two A-frame stands. Returns the rotating empty (rotate about X).
    Running surface (inside bottom) top z = loc.z - r + 0.03 (put the runner's feet there). Spokes only on the closed face."""
    Mrim = M(f'HWRim{col}', col, rough=0.45); Mslat = M('HWSlat', '#b98a58', rough=0.75); Mst = M('HWStand', '#5b6470', rough=0.5, metal=0.3)
    loc = Vector(loc); root = B.empty(name, loc, parent)
    rot = B.empty(name + '_rot', (0, 0, 0), root)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.12, minor_radius=0.16, major_segments=40, minor_segments=8,
                                         location=(0, 0, 0), rotation=(0, rad(90), 0))
        t = bpy.context.active_object; t.name = f'{name}_rim{sx}'; t.data.materials.append(Mrim); t.parent = rot; t.location = (sx * w / 2, 0, 0)
        if sx == open_side: continue     # open face: you see the runner inside
        for k in range(8):   # spokes on the closed face
            a = k * math.pi / 4
            T.box(f'{name}_sp{sx}{k}', (0.12, 0.14, r * 2), (sx * w / 2, 0, 0), Mrim, rot=(a, 0, 0)).parent = rot
    ns = 30
    for k in range(ns):
        a = 2 * math.pi * k / ns
        T.box(f'{name}_sl{k}', (w, 0.42, 0.1), (0, math.sin(a) * (r + 0.02), -math.cos(a) * (r + 0.02)), Mslat, rot=(a, 0, 0)).parent = rot
    T.cyl(name + '_hub', 0.32, 0.32, 0.9, (-open_side * (w / 2 + 0.2), 0, 0), Mst, seg=12, rot=(0, rad(90), 0)).parent = rot   # axle stub on the closed face only (runner's head stays clear)
    for sx in (-1, 1):   # A-frame stand outside the CLOSED rim (the open face stays clear), feet on the floor
        if sx == open_side: continue
        x = sx * (w / 2 + 0.45)
        for sy in (-1, 1):
            p0 = Vector((x, sy * r * 0.55, -r - 0.38)); p1 = Vector((x, 0, 0)); d = p1 - p0
            leg = T.box(f'{name}_leg{sx}{sy}', (0.22, 0.22, d.length), (p0 + p1) / 2, Mst, rot=(math.atan2(-d.y, d.z), 0, 0)); leg.parent = root
        T.box(f'{name}_foot{sx}', (0.5, r * 1.3, 0.12), (x, 0, -r - 0.32), Mst).parent = root
    return rot

def gear(name, loc, r=1.2, teeth=14, depth=0.4, col='#c9a032', parent=None):
    """Spur gear, axis along X (rotate about X). Returns the gear object."""
    Mg = M(f'Gear{col}', col, rough=0.35, metal=0.7)
    g = T.cyl(name, r, r, depth, (0, 0, 0), Mg, seg=24, rot=(0, rad(90), 0))
    root = B.empty(name + '_rot', loc, parent); g.parent = root; g.location = (0, 0, 0)
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        T.box(f'{name}_t{k}', (depth, 0.3 * r, 0.25 * r), (0, math.sin(a) * r * 1.08, math.cos(a) * r * 1.08), Mg, rot=(-a, 0, 0)).parent = root
    return root

# ------------------------------------------------------------------ props in hands
def hold(c, prop, side='R', local=(0, 0, 0), rot=(0, 0, 0)):
    """Parent a prop to a Blocky's hand (elbow empty). local = offset from the hand centre in forearm space (-Z = down the arm)."""
    prop.parent = c.el[side]; prop.matrix_parent_inverse.identity()
    prop.location = Vector((0, 0, -0.86 * c.U)) + Vector(local); prop.rotation_euler = rot
    return prop

def fire_flicker(H, f0, f1, base=2600, amp=0.25, seed=3, step=2):
    """Furnace light + flames flicker (random per key)."""
    r = random.Random(seed); fo = H['fire']; f = f0
    while f <= f1:
        fo.data.energy = base * (1 + r.uniform(-amp, amp)); fo.data.keyframe_insert('energy', frame=f)
        for i, fl in enumerate(H['flames']):
            fl.scale = (1 + r.uniform(-0.1, 0.1), 1 + r.uniform(-0.1, 0.1), 1 + r.uniform(-0.3, 0.35)); fl.keyframe_insert('scale', frame=f)
        f += step

def sparks(name, mouth, f0, f1, n=10, seed=5):
    """Glowing embers drifting up out of the furnace mouth."""
    r = random.Random(seed); Mh = B.glow('SparkGlow', '#ffb23a', 14.0); out = []
    for i in range(n):
        o = T.sphere(f'{name}{i}', 0.05, mouth, Mh, seg=6, ring=4); o.visible_shadow = False
        ph = i / n; span = f1 - f0
        for f in (f0, f1):
            t = (ph + (f - f0) / span * 2.5) % 1.0
            o.location = (mouth[0] + r.uniform(-0.8, 0.8) + t * r.uniform(-1, 1), mouth[1] - 0.3 - t * 2.2, mouth[2] + t * 3.2)
            s = (1 - t) * 1.2 + 0.05; o.scale = (s, s, s)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        out.append(o)
    keep_linear(out); return out

def coal_lump(name, loc, s=0.22):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)
    o = T.mesh_obj(name, bm, M('CoalLump', '#1c1b1d', rough=0.85)); o.location = loc; return o

def whitecaps(oc, scale=0.045, lo=0.66, hi=0.70, name='SeaCaps'):
    """Copy of the ocean's sea material with stylised white wave caps streaming with the water (object space),
    so fast low camera moves read as speed. Wake foam is kept."""
    m0 = oc.data.materials[0]; m = m0.copy(); m.name = name; nt = m.node_tree; N, L = nt.nodes, nt.links
    col = [n for n in N if n.bl_idname == 'ShaderNodeMix' and n.inputs[7].is_linked is False and n.inputs['Factor'].is_linked
           and n.inputs['Factor'].links[0].from_node.bl_idname == 'ShaderNodeMapRange'][0]
    foam = col.inputs['Factor'].links[0].from_node
    tco = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 3; L.new(tco.outputs['Object'], nz.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale * 9; L.new(tco.outputs['Object'], vo.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(nz.outputs['Fac'], ad.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(vo.outputs['Distance'], mu.inputs[0]); mu.inputs[1].default_value = 0.12
    L.new(mu.outputs[0], ad.inputs[1])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(ad.outputs[0], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
    mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(foam.outputs[0], mx.inputs[0]); L.new(mr.outputs[0], mx.inputs[1])
    for lk in list(foam.outputs[0].links):
        if lk.to_node != mx: L.new(mx.outputs[0], lk.to_socket)
    oc.data.materials[0] = m
    return m
