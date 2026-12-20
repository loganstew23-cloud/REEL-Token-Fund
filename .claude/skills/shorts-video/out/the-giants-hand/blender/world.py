"""World for 'The Giant's Hand' (shared by every shot).   import world as W

Layout (metres, Z up). Everything on the hand is parented to W.hand()'s root 'Hand' (pivot at the WRIST top, (0, 0, 0)), so a
shot can sink / tilt / spring the whole hand by keying H['root'] (rotation_euler.x larger = fingertips higher = steeper slope
down to the wrist, so things slide toward the wrist; location.z < 0 sinks it).
  palm        x -80..80, y 0..170, top surface z 0 (in hand space); thickness 34
  wrist       y -60..0 (the poor district: shacks, laundry, Toby's shack at (6, -30)); forearm goes down into the lava from y -60
  fingers     4 fingers from y 170 to ~330 (x = -60, -20, 20, 60), flat tops at z 0: the RICH live on the tips (y 260..330)
              middle finger (x 20) is the tallest/longest: the Mayor's gold balcony + gold TOWER 37 on its tip (y ~ 320)
  thumb       from (80, 60) out to +x
  the hand is tilted up 7 deg (fingertips higher) by default; lava top at z = LAVA_Z (-9 m: just under the wrist)
THE GIANT: colossal stone giant sunk to the chest in lava, head at (0, -760, 160) looking at his hand, drooping tired eyes.
Cast: W.toby(), W.mayor(), W.rich(i), W.folk(i).  Sky: W.lava_sky() (hazy orange, warm low sun, lava glow from below).
Reuses the boat short's builders (house, bld_mat, roof_props, crowds, rich looks) by loading its world.py as BW.
"""
import bpy, bmesh, math, random, os, sys, importlib.util
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
_sp = importlib.util.spec_from_file_location('boatworld', os.path.join(HERE, '..', '..', 'we-never-leave-the-boat', 'blender', 'world.py'))
BW = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(BW)
B.NO_FACE = False
rad = math.radians; M = B.mat
LAVA_Z = -26.0
FINGERS = ((-66, 118), (-22, 150), (22, 166), (66, 128))     # (x centre, length) of each finger, width 30, clear gaps
TILT = 9.0

# ==================================================================================== SKY + LIGHT
def lava_sky(elev=18, azim=-70, energy=3.2):
    """Hazy orange world: B.sunny with a dusk palette (sun glow + cirrus), warm low sun, plus an orange 'lava bounce' sun
    from below so undersides of the hand and the giant glow."""
    sun = B.sunny(elev=elev, azim=azim, energy=energy, top='#553a70', mid='#b4564a', horizon='#ffb46e', amb=0.85)
    sun.data.color = (1.0, 0.78, 0.55)
    for n in bpy.context.scene.world.node_tree.nodes:        # cirrus: warm and faint, not white streaks on purple
        if n.type == 'MIX' and n.data_type == 'RGBA' and tuple(n.inputs[7].default_value)[:3] == (1.0, 1.0, 1.0):
            n.inputs[7].default_value = (*B.lin('#e0a090'), 1)
            fac = n.inputs['Factor'].links[0].from_node
            if fac.type == 'MATH': fac.inputs[1].default_value = 0.18
    T.HAZE[:] = [B.lin('#e8946a'), 900.0, 12000.0, 0.6]
    up = bpy.data.lights.new('LavaBounce', 'SUN'); up.energy = 1.3; up.color = (1.0, 0.42, 0.12); up.angle = rad(20)
    o = bpy.data.objects.new('LavaBounce', up); T.link(o); o.rotation_euler = (rad(180 - 20), 0, rad(20))
    return sun

def no_cirrus():
    """Remove the high cirrus streaks (they swirl into rings when the camera looks steeply up)."""
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'MIX' and n.data_type == 'RGBA' and n.inputs['Factor'].links:
            fac = n.inputs['Factor'].links[0].from_node
            if fac.type == 'MATH' and abs(fac.inputs[1].default_value - 0.18) < 1e-4: fac.inputs[1].default_value = 0.0

def lava_night():
    """Night version (shot 3): deep blue-purple sky, cool moon, the lava's orange glow lights everything from below."""
    moon = B.night(moon_energy=0.4)
    T.HAZE[:] = [B.lin('#3a2340'), 900.0, 12000.0, 0.55]
    up = bpy.data.lights.new('LavaBounce', 'SUN'); up.energy = 2.2; up.color = (1.0, 0.38, 0.1); up.angle = rad(25)
    o = bpy.data.objects.new('LavaBounce', up); T.link(o); o.rotation_euler = (rad(180 - 20), 0, rad(20))
    return moon

def lava_splash(name, origin, f0, n=14, spread=(10, 6), rise=10.0, size=1.6, dur=10, seed=1, parent=None):
    """Glowing lava blobs thrown up from origin at f0, arcing out and falling back over dur frames (12 fps keys)."""
    rr = random.Random(seed); out = []
    for i in range(n):
        b = T.sphere(f'{name}{i}', 1.0, origin, B.glow('LavaBubble', '#ff8a2a', 2.6), seg=10, ring=6)
        if parent: b.parent = parent
        vx, vy = rr.uniform(-spread[0], spread[0]), rr.uniform(-spread[1], spread[1]) + spread[1] * 0.6; h = rise * rr.uniform(0.6, 1.2); sc = size * rr.uniform(0.5, 1.2)
        d0 = f0 + rr.randint(0, 3)
        for k, t in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
            b.location = (origin[0] + vx * t, origin[1] + vy * t, origin[2] + 4 * h * t * (1 - t))
            sz = 0.01 if t in (0.0, 1.0) else sc; b.scale = (sz, sz, sz * 1.2)
            b.keyframe_insert('location', frame=d0 + t * dur); b.keyframe_insert('scale', frame=d0 + t * dur)
        b.scale = (0.01,) * 3; b.keyframe_insert('scale', frame=max(1, d0 - 1))
        out.append(b)
    return out

def smoke_clouds(centre=(0, 0, 0), n=10, r=(500, 2200), z=(180, 420), size=(60, 140), seed=4):
    """Dark grey volcanic smoke clouds (B.cloud shapes, sooty material)."""
    cl = B.clouds(centre=centre, n=n, r=r, z=z, size=size, seed=seed)
    m = smoke_mat()
    for root in cl:
        for c in root.children: c.data.materials.clear(); c.data.materials.append(m)
    return cl

def smoke_mat():
    if 'SmokeCloud' in B._M: return B._M['SmokeCloud']
    m = bpy.data.materials.new('SmokeCloud'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(sp.outputs['Z'], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*B.lin('#8a4a38'), 1); mx.inputs[7].default_value = (*B.lin('#4e464e'), 1)   # lava-lit bottoms, grey tops
    L.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Emission Color'].default_value = (*B.lin('#ff7a3a'), 1); p.inputs['Emission Strength'].default_value = 0.03 * T.gain()
    B._M['SmokeCloud'] = m; return m

# ==================================================================================== LAVA SEA
def lava_mat():
    """Glowing orange-yellow lava with dark cooled crust plates (Voronoi), flowing slowly (object-space texture)."""
    if 'Lava' in B._M: return B._M['Lava']
    m = bpy.data.materials.new('Lava'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.6
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'LavaFlow'; L.new(tc.outputs['Object'], mp.inputs['Vector'])
    warp = N.new('ShaderNodeTexNoise'); warp.inputs['Scale'].default_value = 0.012; warp.inputs['Detail'].default_value = 2; L.new(mp.outputs[0], warp.inputs['Vector'])
    wv = N.new('ShaderNodeVectorMath'); wv.operation = 'MULTIPLY_ADD'; L.new(warp.outputs['Color'], wv.inputs[0]); wv.inputs[1].default_value = (40, 40, 40); L.new(mp.outputs[0], wv.inputs[2])
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 0.04; L.new(wv.outputs[0], vo.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.004; nz.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], nz.inputs['Vector'])
    cr = N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'], cr.inputs['Value'])
    cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.05            # 0 = glowing seam, 1 = crust
    pool = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'], pool.inputs['Value']); pool.inputs['From Min'].default_value = 0.66; pool.inputs['From Max'].default_value = 0.45   # broad hot pools
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY'; L.new(cr.outputs[0], add.inputs[0]); L.new(pool.outputs[0], add.inputs[1])
    sf = N.new('ShaderNodeMath'); sf.operation = 'MULTIPLY'; L.new(pool.outputs[0], sf.inputs[0]); sf.inputs[1].default_value = 0.46
    mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(add.outputs[0], mx.inputs[0]); L.new(sf.outputs[0], mx.inputs[1]); add = mx   # seams orange, pools yellow
    crust = N.new('ShaderNodeMapRange'); L.new(add.outputs[0], crust.inputs['Value']); crust.inputs['From Min'].default_value = 0.25; crust.inputs['From Max'].default_value = 0.6
    ramp = N.new('ShaderNodeValToRGB'); L.new(crust.outputs[0], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].color = (*B.lin('#ffe066'), 1); e[1].position = 1.0; e[1].color = (*B.lin('#2a1410'), 1)
    mid = e.new(0.3); mid.color = (*B.lin('#ff5a14'), 1); m2 = e.new(0.7); m2.color = (*B.lin('#5a1e10'), 1)
    L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    glow = N.new('ShaderNodeMapRange'); L.new(crust.outputs[0], glow.inputs['Value']); glow.inputs['To Min'].default_value = 3.2; glow.inputs['To Max'].default_value = 0.15
    L.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L.new(glow.outputs[0], gm.inputs[0]); gm.inputs[1].default_value = T.gain()
    L.new(gm.outputs[0], p.inputs['Emission Strength'])
    T.add_haze(N, L, p); B._M['Lava'] = m; return m

def lava(t0=1, t1=60, size=5000.0, cuts=180, z=LAVA_Z, flow=(0.0, -0.8), name='Lava'):
    """Faceted rolling lava sea (grid + Displace by a moving noise texture) + flat far plane to the horizon.
    flow = metres per 12fps-frame the crust pattern drifts."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=cuts, y_segments=cuts, size=size / 2)
    o = T.mesh_obj(name, bm, lava_mat()); o.location = (0, -400, z)
    tex = bpy.data.textures.new(name + 'Tex', 'CLOUDS'); tex.noise_scale = 60.0; tex.noise_depth = 1
    drv = bpy.data.objects.new(name + 'Drift', None); T.link(drv)
    d = o.modifiers.new('roll', 'DISPLACE'); d.texture = tex; d.strength = 4.0; d.mid_level = 0.5; d.texture_coords = 'OBJECT'; d.texture_coords_object = drv
    drv.location = (0, 0, 0); drv.keyframe_insert('location', frame=t0)
    drv.location = (flow[0] * (t1 - t0) * 3, flow[1] * (t1 - t0) * 3, 0); drv.keyframe_insert('location', frame=t1)
    mp = lava_mat().node_tree.nodes['LavaFlow']
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=t0)
    mp.inputs['Location'].default_value = (-flow[0] * (t1 - t0), -flow[1] * (t1 - t0), 0); mp.inputs['Location'].keyframe_insert('default_value', frame=t1)
    for a in (drv.animation_data.action, lava_mat().node_tree.animation_data.action):
        for fc in B._fcurves(a):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    f = T.box(name + '_far', (80000, 80000, 1), (0, 0, z - 1.5), lava_mat()); f.visible_shadow = False
    return o

def bubbles(name, centre, n=8, f0=1, f1=60, r=60.0, seed=1):
    """Lava bubbles that swell and pop on the surface (spheres keyed up then shrunk)."""
    rr = random.Random(seed); out = []
    for i in range(n):
        x = centre[0] + rr.uniform(-r, r); y = centre[1] + rr.uniform(-r, r); s = rr.uniform(1.2, 3.5)
        b = T.sphere(f'{name}{i}', 1.0, (x, y, LAVA_Z + 1.0), B.glow('LavaBubble', '#ff8a2a', 2.6), seg=12, ring=8)   # hot: lava_mat reads as dark rock on small blobs
        ph = rr.randint(0, 20); per = rr.randint(14, 24)
        f = f0 - ph
        while f < f1 + per:
            for df, sc in ((0, 0.01), (per * 0.7, s), (per * 0.75, 0.01)):
                b.scale = (sc, sc, sc * 0.8); b.keyframe_insert('scale', frame=f + df)
            f += per
        out.append(b)
    return out

# ==================================================================================== THE GIANT
def stone_mat():
    """Cracked grey-brown stone with glowing orange cracks (lava inside him)."""
    if 'GiantStone' in B._M: return B._M['GiantStone']
    m = bpy.data.materials.new('GiantStone'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.85
    tc = N.new('ShaderNodeTexCoord')
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 0.03; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    crack = N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'], crack.inputs['Value'])
    crack.inputs['From Min'].default_value = 0.006; crack.inputs['From Max'].default_value = 0.016; crack.inputs['To Min'].default_value = 1.0; crack.inputs['To Max'].default_value = 0.0
    mk = N.new('ShaderNodeTexNoise'); mk.inputs['Scale'].default_value = 0.012; mk.inputs['Detail'].default_value = 1.0; L.new(tc.outputs['Object'], mk.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); L.new(mk.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.47; mr.inputs['From Max'].default_value = 0.56
    cm = N.new('ShaderNodeMath'); cm.operation = 'MULTIPLY'; L.new(crack.outputs[0], cm.inputs[0]); L.new(mr.outputs[0], cm.inputs[1]); crack = cm   # cracks only in patches
    col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'; L.new(nz.outputs['Fac'], col.inputs['Factor'])
    col.inputs[6].default_value = (*B.lin('#6f6459'), 1); col.inputs[7].default_value = (*B.lin('#9a8a76'), 1)
    c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; L.new(crack.outputs[0], c2.inputs['Factor'])
    L.new(col.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (*B.lin('#ff6a1a'), 1)
    L.new(c2.outputs[2], p.inputs['Base Color'])
    p.inputs['Emission Color'].default_value = (*B.lin('#ff6a1a'), 1)
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; L.new(crack.outputs[0], em.inputs[0]); em.inputs[1].default_value = 2.5 * T.gain()
    L.new(em.outputs[0], p.inputs['Emission Strength'])
    T.add_haze(N, L, p); B._M['GiantStone'] = m; return m

def _grain(m, c2, scale=0.12, brick=None):
    """Give a flat B.mat ground some texture: noise patches toward c2, optional tile/cobble grid (brick = tile size m)."""
    if m.get('grain'): return m
    nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; c1 = tuple(p.inputs['Base Color'].default_value)
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.7
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = c1; mx.inputs[7].default_value = (*B.lin(c2), 1)
    out = mx.outputs[2]
    if brick:
        bk = N.new('ShaderNodeTexBrick'); L.new(tc.outputs['Object'], bk.inputs['Vector']); bk.inputs['Scale'].default_value = 1.0 / brick
        bk.inputs['Mortar Size'].default_value = 0.03; bk.inputs['Brick Width'].default_value = 1.0; bk.inputs['Row Height'].default_value = 0.5
        mo = N.new('ShaderNodeMix'); mo.data_type = 'RGBA'; mo.blend_type = 'MULTIPLY'; mo.inputs['Factor'].default_value = 0.35
        L.new(out, mo.inputs[6]); mo.inputs[7].default_value = (0.62, 0.56, 0.5, 1); bk.inputs['Mortar'].default_value = (0, 0, 0, 1)
        L.new(bk.outputs['Fac'], mo.inputs['Factor']); out = mo.outputs[2]
    L.new(out, p.inputs['Base Color']); m['grain'] = 1; return m

def _blob(name, size, loc, parent=None, rot=(0, 0, 0), sub=2):
    """Rounded stone lump (subdivided bevelled box, smooth): fingers, palm, head parts."""
    o = T.box(name, size, loc, stone_mat(), rot=rot)
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = min(size) * 0.3; bv.segments = 3
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = sub; sd.render_levels = sub
    for f in o.data.polygons: f.use_smooth = True
    if parent: o.parent = parent
    return o

def giant(head=(0, -760, 250), name='Giant'):
    """Head + shoulders + chest out of the lava, looking toward his raised hand (+Y). Returns dict(root, head, lids)."""
    root = B.empty(name, head)
    hd = _blob(name + '_head', (300, 260, 330), (0, 0, 0), root, sub=3)
    _blob(name + '_brow', (300, 70, 60), (0, 118, 70), root)
    _blob(name + '_nose', (70, 90, 110), (0, 150, -10), root)
    _blob(name + '_jaw', (240, 200, 110), (0, 40, -150), root)
    _blob(name + '_mouth', (130, 20, 14), (0, 140, -95), root, sub=1)                # tired flat mouth line
    for s in (-1, 1): _blob(f'{name}_cheek{s}', (90, 70, 80), (s * 95, 105, -40), root)
    for s in (-1, 1):
        _blob(f'{name}_ear{s}', (50, 90, 120), (s * 160, -10, 0), root)
        _blob(f'{name}_shoulder{s}', (380, 300, 260), (s * 330, -60, -330), root)
    _blob(name + '_chest', (600, 320, 300), (0, -40, -420), root)
    _blob(name + '_neck', (230, 200, 240), (0, -40, -200), root)                     # neck: no floating head
    lids = []
    for s in (-1, 1):
        sock = T.sphere(f'{name}_eye{s}', 34, (s * 72, 122, 28), B.glow('GiantEye', '#ff9a2e', 2.2), seg=20, ring=12); sock.parent = root
        pup = T.sphere(f'{name}_pupil{s}', 15, (s * 70, 148, 24), M('GiantPupil', '#120a08', rough=0.4), seg=16, ring=10); pup.parent = root
        lid = B.empty(f'{name}_lidpiv{s}', (s * 72, 122, 62), root)
        _blob(f'{name}_lid{s}', (96, 40, 56), (0, 6, -10), lid)          # drooping heavy lid: rotate pivot x to lift
        lid.rotation_euler = (rad(-35), 0, 0); lids.append(lid)   # NOTE: +34 = drooping, -35 = open
    return dict(root=root, head=hd, lids=lids)

# ==================================================================================== THE HAND + TOWN
def toby_shack():
    return (6.0, -30.0)

def hand(seed=7, detail=1.0, crowd_n=500, name='Hand'):
    """The giant's raised right hand with the whole town on it. Returns dict(root, palm, fingers, tower37, balcony, wrist_line,
    shack, ...). Pivot = wrist top (0,0,0). Default pose: tilted up TILT deg."""
    r = random.Random(seed); H = {}
    root = B.empty(name, (0, 0, 0)); root.rotation_euler = (rad(TILT), 0, 0)
    palm = _blob('Palm', (178, 190, 34), (0, 85, -17), root, sub=2)
    wrist = _blob('Wrist', (150, 80, 32), (0, -30, -18), root, sub=2)
    arm = _blob('Forearm', (140, 330, 120), (0, -210, -110), root, rot=(rad(28), 0, 0), sub=2)
    H['fingers'] = []
    for i, (x, ln) in enumerate(FINGERS):
        f = _blob(f'Finger{i}', (30, ln, 28), (x, 170 + ln / 2 - 6, -14), root, sub=2); H['fingers'].append(f)
        _blob(f'FingerTip{i}', (30, 26, 34), (x, 170 + ln - 10, -10), root, rot=(rad(-18), 0, 0), sub=2)       # tip curls up a little
        for k, fy in enumerate((170 + ln * 0.33, 170 + ln * 0.62)):                                           # knuckle creases
            T.box(f'Crease{i}_{k}', (31, 1.2, 1.0), (x, fy, 0.25), M('Crease', '#5a4a3e', rough=0.9)).parent = root
    th = _blob('Thumb', (36, 110, 30), (110, 60, -15), root, rot=(0, 0, rad(-55)), sub=2)
    # flat 'ground' skins on top of the walkable surfaces (so feet sit at z 0 and crowds ray-cast them)
    Mg = M('HandGround', '#a8957c', rough=0.9); Mgr = _grain(M('PalmStreet', '#c9b89a', rough=0.85), '#a8957a', 0.1, brick=2.5)
    _grain(M('WristDirt', '#7a6450', rough=0.95), '#b09070', 0.3); _grain(M('FingerPave', '#efe6d2', rough=0.5), '#d8ccb4', 0.08, brick=3.0)
    for nm, sz, loc in (('PalmTop', (156, 176, 0.4), (0, 85, 0.2)), ('WristTop', (136, 62, 0.4), (0, -30, 0.2))):
        T.box(nm, sz, loc, Mgr if nm == 'PalmTop' else M('WristDirt', '#7a6450', rough=0.95)).parent = root
    for k, (x0, y0, x1, y1) in enumerate(((-75, 150, 40, 120), (-75, 115, 30, 70), (10, 150, 30, 10))):     # palm lines (heart, head, life)
        ln_ = math.hypot(x1 - x0, y1 - y0)
        T.box(f'PalmLine{k}', (3.0, ln_, 0.5), ((x0 + x1) / 2, (y0 + y1) / 2, 0.3), M('PalmLine', '#6a5444', rough=0.9),
              rot=(0, 0, math.atan2(-(x1 - x0), y1 - y0))).parent = root
    for i, (x, ln) in enumerate(FINGERS):
        T.box(f'FingerTop{i}', (24, ln - 30, 0.4), (x, 170 + ln / 2 - 14, 0.2), M('FingerPave', '#efe6d2', rough=0.5)).parent = root
    H['palm'] = palm; H['root'] = root
    # ---- wrist: the poor district (shacks, laundry lines, pipes, stairs down to the lava)
    for i in range(int(34 * detail)):
        x = r.uniform(-62, 62); y = r.uniform(-56, -8)
        if abs(x - toby_shack()[0]) < 9 and abs(y - toby_shack()[1]) < 9: continue
        BW.house(f'shack{i}', x, y, 0.4, r.uniform(3.5, 5), r.uniform(3.5, 5), r.uniform(2.6, 3.6), r, root, shack=True)
        if r.random() < 0.5: T.cyl(f'shackpipe{i}', 0.15, 0.15, 3, (x + 1.5, y + 1.2, 4.2), M('RustPipe', '#8a4a2f', metal=0.3), seg=6).parent = root
    sx, sy = toby_shack()
    BW.house('TobyShack', sx, sy, 0.4, 5.5, 5.0, 3.8, r, root, shack=True)
    for i in range(10):     # laundry lines between shacks
        x = r.uniform(-55, 55); y = r.uniform(-50, -12)
        T.cyl(f'line{i}', 0.03, 0.03, 9, (x, y, 4.2), M('Rope', '#d8cfb8'), seg=4, rot=(0, rad(90), 0)).parent = root
        for k in range(4):
            T.box(f'cloth{i}_{k}', (1.0, 0.05, 1.2), (x - 3 + k * 2, y, 3.5), M(f'Cloth{k}', ['#c94f4f', '#4f7fc9', '#e8d06a', '#6fb36f'][k], rough=0.9)).parent = root
    # ---- palm: the middle town (houses, pastel apartments, streets, market stalls, lamps)
    for gx in range(-3, 4):
        for gy in range(0, 7):
            x = gx * 21 + r.uniform(-2, 2); y = 14 + gy * 22 + r.uniform(-2, 2)
            if r.random() < 0.55:
                w, d, h = r.uniform(9, 14), r.uniform(9, 14), r.uniform(8, 22)
                c = r.choice(['#f4c7a1', '#a8d8ea', '#f6e3a1', '#c7e9b0', '#f2b5c4', '#d7c4f0', '#f9f4e8'])
                B.rbox(f'apt{gx}_{gy}', (w, d, h), (x, y, 0.4 + h / 2), BW.bld_mat(c), root, 0.3)
                BW.roof_props(f'aptr{gx}_{gy}', x, y, 0.4 + h, w, d, r, root)
            else:
                for k in range(2):
                    BW.house(f'ph{gx}_{gy}_{k}', x + (k - 0.5) * 9, y, 0.4, 7, 8, 5, r, root, face=0)
    # ---- fingertips: the rich (gold mansions, pools, glass towers); tower 37 on the middle finger
    Mgold = M('Gold', '#e0b23a', rough=0.25, metal=0.9); Mglass = M('TowerGlass', '#8cc8ec', rough=0.08, metal=0.4); Mw = M('MansionW', '#fbf8f0', rough=0.4)
    for i, (x, ln) in enumerate(FINGERS):
        y0 = 170 + ln * 0.45; y1 = 170 + ln - 14
        for k in range(3):
            y = y0 + (y1 - y0) * k / 2.5
            if i == 2 and y > 262: continue                  # middle tip: Mayor's house + tower 37 only
            h = r.uniform(14, 34)
            B.rbox(f'mansion{i}_{k}', (16, 14, h * 0.4), (x, y, 0.4 + h * 0.2), Mw, root, 0.5)
            tw = B.rbox(f'goldtower{i}_{k}', (8, 8, h), (x + r.choice((-4, 4)), y + 2, 0.4 + h * 0.4 + h / 2), Mgold if r.random() < 0.6 else Mglass, root, 0.4)
            for fl in range(int(h / 5)):
                T.box(f'gtfloor{i}_{k}_{fl}', (8.3, 8.3, 0.35), (tw.location.x, y + 2, 0.4 + h * 0.4 + 3 + fl * 5), M('TowerFrame', '#fff6dc', rough=0.4)).parent = root
            T.box(f'pool{i}_{k}', (9, 5, 0.3), (x - 3, y - 8, 0.5), M('PoolWater', '#38d0e6', rough=0.05)).parent = root
        for k in range(4):
            BW.palm(f'tippalm{i}_{k}', (x + r.choice((-9, 9)), y0 + k * 12, 0.4), 6 + r.uniform(0, 2), root)
    # Tower 37 (solid gold, the heaviest) + the Mayor's balcony, on the middle finger's tip
    t37 = B.rbox('Tower37', (12, 12, 52), (22, 312, 0.4 + 26), Mgold, root, 0.6); H['tower37'] = t37
    T.box('Tower37cap', (13, 13, 2), (0, 0, 27), Mgold).parent = t37
    for fl in range(9): T.box(f't37floor{fl}', (12.3, 12.3, 0.4), (0, 0, -22 + fl * 5.5), M('Gold2', '#f3cd55', rough=0.2, metal=0.9)).parent = t37
    H['n37'] = number('37', (0, -6.25, 8), size=8, parent=t37, rot=(rad(90), 0, 0), c='#3a2a10')
    bal = B.rbox('MayorHouse', (20, 14, 16), (22, 290, 8.4), Mw, root, 0.6)
    for cx in (-7, -2.5, 2.5, 7): T.cyl(f'MayorCol{cx}', 0.5, 0.5, 11.5, (22 + cx, 282.6, 6.2), Mw, seg=10).parent = root
    T.box('MayorRoofGold', (21, 15, 1.2), (22, 290, 17.0), Mgold).parent = root
    T.box('Balcony', (16, 5, 0.6), (22, 280.5, 12.0), Mgold).parent = root
    T.box('BalconyRail', (16, 0.3, 1.2), (22, 278.2, 12.9), Mgold).parent = root
    H['balcony'] = Vector((22, 280.5, 12.3))           # Mayor stands here (hand space), facing -Y down the hand
    # wrist gate sign '9,000'
    gate = B.rbox('WristGate', (2, 2, 9), (-14, -58, 4.9), M('GateWood', '#6b4a2f'), root, 0.2)
    B.rbox('WristGate2', (2, 2, 9), (14, -58, 4.9), M('GateWood', '#6b4a2f'), root, 0.2)
    T.box('GateBoard', (30, 0.6, 4), (0, -58.4, 9.0), M('GateBoardM', '#3b2a1c')).parent = root
    H['n9000'] = number('9,000', (0, -58.8, 9.0), size=3.0, parent=root, rot=(rad(90), 0, 0), c='#ffd36e', emit=1.5)
    # ruler on the wrist's side face (inches marks are cartoon-big): 1 2 3 going down toward the lava
    for k in range(1, 4):
        T.box(f'rulermark{k}', (0.3, 3.0, 0.25), (-75.3, -40, -k * 3.0), M('RulerPaint', '#fff3c0')).parent = root
        number(str(k), (-75.5, -36.5, -k * 3.0), size=2.0, parent=root, rot=(rad(90), 0, rad(-90)), c='#fff3c0')
    H['shack'] = Vector((sx, sy, 0.4))
    if crowd_n: hand_crowd(root, crowd_n, seed)
    return H

def number(txt, loc, size=4.0, parent=None, rot=(0, 0, 0), c='#222222', emit=0.0, extrude=0.15):
    """A number on a prop (the only writing allowed)."""
    cu = bpy.data.curves.new('num' + txt, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude * size / 4
    o = bpy.data.objects.new('num' + txt, cu); T.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(M(f'Num{c}{emit}', c, rough=0.4, emit=emit, haze=True))
    if parent: o.parent = parent          # loc / rot are in the parent's space
    return o

def hand_crowd(root, n=500, seed=5):
    """Crowd templates instanced on the hand's walkable tops (palm streets, wrist, fingertips)."""
    if os.environ.get('NOCROWD'): return []
    rr = random.Random(seed); bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    tops = ('PalmTop', 'WristTop') + tuple(f'FingerTop{i}' for i in range(4)); spots = []; tries = 0
    while len(spots) < n and tries < n * 10:
        tries += 1; x = rr.uniform(-78, 78); y = rr.uniform(-58, 330)
        o = root.matrix_world @ Vector((x, y, 80))
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(deps, o, root.matrix_world.to_3x3() @ Vector((0, 0, -1)))
        if ok and ob.name in tops:
            spots.append((x, y, 0.4, rr.uniform(0, 360)))
    es = BW.crowd('hcrowd', spots, seed)
    for e in es: e.parent = root
    return es

# ==================================================================================== CAST
def toby(name='toby'):
    """TOBY: small blocky kid, spiky ORANGE hair, sooty grey hoodie with scorched sleeves, brown cargo shorts, big yellow boots."""
    return B.Blocky(name, 1.45, shirt='#7d8085', sleeves='#4a4a4e', pants='#7a5a3a', skin='#f2d3a8', shoes='#f2c21b', hair='#ff7a1a',
                    hair_style='spiky', soot=0.4)

def mayor(name='mayor'):
    """THE MAYOR: round, white suit, gold sash (tie), tall gold top hat, grey moustache, black sunglasses."""
    c = B.Blocky(name, 1.85, shirt='#fbfaf4', pants='#fbfaf4', skin='#f0c9a0', shoes='#1e1e1e', hat=('top', '#d8a92a', '#1e1e1e'),
                 glasses='plain', tie='#e0b23a', belly=0.8, chain='#e0b23a')
    U = c.U
    for s in (-1, 1):     # curly grey moustache
        T.cyl(f'{name}.stache{s}', 0.13 * U, 0.06 * U, 0.55 * U, (s * 0.25 * U, -c.hr - 0.02 * U, c.hh * 0.38), M('Stache', '#b9b9bd'), seg=10,
              rot=(0, rad(90 + s * 20), 0)).parent = c.neck
    return c

def rich(i, name=None): return BW.rich(i, name)
def folk(i, name=None): return BW.worker(i, name)
