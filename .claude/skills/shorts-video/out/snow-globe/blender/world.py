"""World for 'In This Town, The Sky Is Made of Glass' (Roblox-style snow globe).   import world as W

Built new for this video on blender/blocky.py (rig, faces), blocky_town.py (houses, windows, lamps, fences) and blocky_act.py.
Metres, Z up. Keys in 12 fps units.

THE GLOBE (town scale, people 1.6-1.8 m):
  H['globe'] = empty at the SPHERE CENTRE, world (0, 0, CZ=-14). Rotate / shake THIS to tilt, roll or flip the whole globe.
  H['town']  = child empty, base plane: world (0, 0, 0) at rest. Every town object is (grand)child of it, so town-local == world
               while the globe is at rest. Ground top z = 0 (flat for r < 38, snow drifts rise to ~2.4 m against the glass).
  GLASS: sphere radius RG=48 around the centre -> glass top at z 34; meets the ground at r = RG0 (45.9). Camera-visible only.
  FOG:   shell just outside the glass (radius 49.6): white-grey 'end of the world' with huge faint dark shapes.
         W.fog_reveal(f, v): v 0 = fog, 1 = fully clear (shows the giant bedroom outside). Camera-visible only.
  BASE:  dark wood + gold band under the ground (seen from outside only), bottom at world z = DESK_Z = -22.5 (sits on the desk).
  PLAZA (r < 10, cobbles) with the CLOCK TOWER at (0, 0): 4.6 m square, clock faces at z 24-28 (numbers 12/3/6/9), open belfry,
        roof platform top z = PLAT_Z (31.9) with a low rail; the glass is 2.1 m above it (a 1.62 m kid reaching up touches it).
  RING ROAD r 14.5..18 (packed snow). 4 spoke paths N/E/S/W.
  HOUSES: inner ring 10 houses at r 26 (fronts face the tower), outer ring 9 at r 37.5. Each is tied down with 4 ROPES from the
        eave corners to ground stakes (ropes stretch live: houses can hop). H['houses'] = [(root, info)], info = dict(a, r, w, d).
        MY HOUSE = H['my_house'] = inner ring at angle -90 (south, fronts north to the tower) with the porch post H['porch_post'].
        THE DOG W.dog() sits on its porch in a red harness belted to the post (shot 2).
  PINES with snow, LAMPS (warm), FENCES, MAILBOXES; GRANDPA'S BENCH H['bench'] at (0, 40.0) facing +Y (north, toward the glass).
  SNOW: W.snow(...) = geometry-node flakes inside the globe; drive with W.snow_fall(f0, f1, speed, swirl) (follows the globe's
        rotation: when the globe is upside down the snow falls toward the glass sky = 'the snow fell up').
  KITCHEN (interior, breakfast) at (300, 0, 0): W.kitchen() -> table top z 0.78, cereal bowl H['bowl'], window north.

OUTSIDE (giant scale, S = 600: one real metre = 600 m):
  W.bedroom(): dark night bedroom. The globe stands on a DESK (top z = DESK_Z = -22.5, the base bottom). Floor z = FLOOR_Z (-472.5).
  W.outside(room=True, kid=False): call after globe()/town() in a shot that also shows the room (switches the haze first).
        Desk lamp (warm), moonlit window (cool), bed, shelves, toy blocks with numbers, the round RUG under the desk.
  W.giant_kid(): Roblox kid, h = 1300 m (head ~ 330 m wide: the eye is bigger than the whole town).
  W.dog(name, s): blocky dog; s = 1 -> 0.45 m at the shoulder (the town dog); s = 600 -> the giant dog (shots 14-15).
  W.carpet(centre, r): giant carpet tufts (pile ~ 7 m tall) where the town lands (shots 12-15).
Cast (town): W.me() narrator, W.grandpa(), W.mom(), W.dad(), W.townie(i), W.extras(specs, f0, f1).
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler
SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender')
sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
B.NO_FACE = False

rad = math.radians
M = B.mat
H = {}
CZ, RG = -14.0, 48.0
RG0 = math.sqrt(RG * RG - CZ * CZ)        # 45.9: where the glass meets the ground
PLAT_Z = 31.9                              # clock tower roof platform top
S_ROOM = 600.0
DESK_Z = -22.5
FLOOR_Z = DESK_Z - 0.75 * S_ROOM          # -472.5

def glass_z(x, y):
    """Height of the glass sky above town point (x, y) (town-local)."""
    return CZ + math.sqrt(max(RG * RG - x * x - y * y, 0.0))

def ground_z(x, y):
    """Snow ground height (town-local). Flat inside r 38, drifts up to ~2.4 m against the glass."""
    r = math.hypot(x, y)
    if r < 38.0: return 0.0
    t = min(1.0, (r - 38.0) / (RG0 - 38.0)); a = math.atan2(y, x)
    return (t * t) * (1.9 + 0.5 * math.sin(a * 5.0) + 0.25 * math.sin(a * 13.0 + 1.0))

# ==================================================================================== LIGHT / SKY
def setup(mode='globe', spp=16, pct=100, blur=True):
    """mode 'globe' (inside the town: dusk, lamp light from outside, fog haze) or 'room' (giant bedroom at night)."""
    s = B.reset(spp=spp, pct=pct, blur=blur)
    H.clear()
    w = bpy.data.worlds.new('W'); s.world = w; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); L.new(bg.outputs[0], o.inputs[0])
    if mode == 'globe':
        bg.inputs['Color'].default_value = (*B.lin('#6f78ae'), 1); bg.inputs['Strength'].default_value = 0.32
        T.HAZE[:] = [B.lin('#8f96ae'), 60.0, 400.0, 0.5]
        H['sun'] = T.sun(elev=19, azim=115, energy=4.2, color=(1.0, 0.66, 0.40), angle=3.0)       # the desk lamp, low + warm
        fill = T.sun(elev=40, azim=130, energy=0.45, color=(0.62, 0.70, 1.0), angle=10.0); fill.name = 'MoonFill'
    else:
        bg.inputs['Color'].default_value = (*B.lin('#0b1024'), 1); bg.inputs['Strength'].default_value = 0.35
        T.HAZE[:] = [B.lin('#121a36'), 2500.0, 30000.0, 0.6]
        H['sun'] = T.sun(elev=28, azim=150, energy=0.9, color=(0.6, 0.7, 1.0), angle=2.0)          # moonlight through the window
    return s

def face_light(target, frm, energy=60, size=1.5, color=(1.0, 0.85, 0.7), name='FaceKey'):
    """Soft area light from `frm` aimed at `target` (a hero's face): use per shot when the lamp-sun backlights the face."""
    o = BT.area(name, frm, energy, size, color); T.aim(o, target); o.visible_camera = False if hasattr(o, 'visible_camera') else None; return o

def light(name, loc, energy, color=(1.0, 0.8, 0.55), r=0.3, parent=None):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy * T.gain(); ld.color = color; ld.shadow_soft_size = r
    o = bpy.data.objects.new(name, ld); T.link(o); o.location = loc
    if parent: o.parent = parent
    return o

# ==================================================================================== MATERIALS
def snow_mat():
    if 'SnowGround' in B._M: return B._M['SnowGround']
    m = bpy.data.materials.new('SnowGround'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(nz.outputs['Factor'], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*B.lin('#dfe6f2'), 1); mx.inputs[7].default_value = (*B.lin('#fbfcff'), 1); L.new(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.55
    try: p.inputs['Specular IOR Level'].default_value = 0.45
    except Exception: pass
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 2.5
    L.new(tc.outputs['Object'], n2.inputs['Vector']); L.new(n2.outputs['Factor'], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p); m.diffuse_color = (0.95, 0.96, 1, 1); B._M['SnowGround'] = m; return m

def snow_white(): return M('SnowCap', '#f7f9ff', rough=0.5)
def cobble(): return BT.tex_mat('CobbleSnow', '#b8b4ad', '#aca79f', '#eef2f8', scale=1.4, bw=1.0, rh=0.55, msize=0.05, offset=0.5, rough=0.8)
def packed(): return M('PackedSnow', '#c9d1df', rough=0.8)
def win_warm(): return M('WinWarm', '#ffcf7a', rough=0.3, emit=1.6, haze=False)

def glass_mat():
    """Thin glass sky: see-through, a fresnel sheen + faint smudges. 'Crack' value (0..1) is free for shots to key."""
    if 'GlassSky' in B._M: return B._M['GlassSky']
    m = bpy.data.materials.new('GlassSky'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (0.97, 0.99, 1.0, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04; gl.inputs['Color'].default_value = (0.9, 0.95, 1.0, 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.1
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    sm = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Factor'], sm.inputs['Value']); sm.inputs['From Min'].default_value = 0.5; sm.inputs['From Max'].default_value = 0.8
    sm.inputs['To Min'].default_value = 0.02; sm.inputs['To Max'].default_value = 0.07
    fw = N.new('ShaderNodeMath'); fw.operation = 'MULTIPLY'; L.new(lw.outputs['Fresnel'], fw.inputs[0]); fw.inputs[1].default_value = 0.22
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = True; L.new(fw.outputs[0], ad.inputs[0]); L.new(sm.outputs[0], ad.inputs[1])
    mx = N.new('ShaderNodeMixShader'); L.new(ad.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    # classic snow-globe glare: two soft vertical bands (a window reflection) where the normal faces GLARE_DIR
    vt = N.new('ShaderNodeVectorMath'); vt.operation = 'NORMALIZE'; L.new(tc.outputs['Object'], vt.inputs[0])   # object position (never flipped)
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(vt.outputs[0], sp.inputs[0])
    at = N.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; L.new(sp.outputs['Y'], at.inputs[0]); L.new(sp.outputs['X'], at.inputs[1])
    def band(c, w, k):
        d = N.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; L.new(at.outputs[0], d.inputs[0]); d.inputs[1].default_value = c
        ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(d.outputs[0], ab.inputs[0])
        mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(ab.outputs[0], mr.inputs['Value'])
        mr.inputs['From Min'].default_value = w; mr.inputs['From Max'].default_value = 0.0; mr.inputs['To Max'].default_value = k
        return mr.outputs[0]
    up = N.new('ShaderNodeMapRange'); up.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['Z'], up.inputs['Value'])
    up.inputs['From Min'].default_value = 0.35; up.inputs['From Max'].default_value = 0.75
    b1 = band(1.30, 0.09, 0.55); b2 = band(1.56, 0.04, 0.35)
    bs = N.new('ShaderNodeMath'); bs.operation = 'ADD'; L.new(b1, bs.inputs[0]); L.new(b2, bs.inputs[1])
    bm_ = N.new('ShaderNodeMath'); bm_.operation = 'MULTIPLY'; L.new(bs.outputs[0], bm_.inputs[0]); L.new(up.outputs[0], bm_.inputs[1])
    ge = N.new('ShaderNodeEmission'); ge.inputs['Color'].default_value = (1.0, 0.96, 0.9, 1); L.new(bm_.outputs[0], ge.inputs['Strength'])
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L.new(bm_.outputs[0], gm.inputs[0]); gm.inputs[1].default_value = T.gain()
    L.new(gm.outputs[0], ge.inputs['Strength'])
    adds = N.new('ShaderNodeAddShader'); L.new(mx.outputs[0], adds.inputs[0]); L.new(ge.outputs[0], adds.inputs[1])
    L.new(adds.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (0.8, 0.9, 1.0, 0.2); B._M['GlassSky'] = m; return m

def fog_mat():
    """Inside-facing glow: pale grey-blue, brighter overhead, with huge soft dark blobs (the room's shapes, unreadable).
    Node 'Reveal' (Value) mixes it to fully transparent: key it with W.fog_reveal()."""
    if 'FogShell' in B._M: return B._M['FogShell']
    m = bpy.data.materials.new('FogShell'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent')
    tc = N.new('ShaderNodeTexCoord'); nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(tc.outputs['Object'], nrm.inputs[0])
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(nrm.outputs[0], sp.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; L.new(sp.outputs['Z'], ramp.inputs['Fac'])
    cr.elements[0].position = 0.15; cr.elements[0].color = (*B.lin('#5f6682'), 1)
    cr.elements[1].position = 0.95; cr.elements[1].color = (*B.lin('#c9cedc'), 1)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.3; nz.inputs['Detail'].default_value = 1.5; nz.inputs['Roughness'].default_value = 0.4
    L.new(nrm.outputs[0], nz.inputs['Vector'])
    bl = N.new('ShaderNodeMapRange'); bl.interpolation_type = 'SMOOTHSTEP'; L.new(nz.outputs['Factor'], bl.inputs['Value'])
    bl.inputs['From Min'].default_value = 0.52; bl.inputs['From Max'].default_value = 0.7; bl.inputs['To Max'].default_value = 0.42
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; L.new(bl.outputs[0], dk.inputs['Factor']); L.new(ramp.outputs['Color'], dk.inputs[6])
    dk.inputs[7].default_value = (*B.lin('#2c3044'), 1)
    L.new(dk.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = 0.8 * T.gain()
    rv = N.new('ShaderNodeValue'); rv.name = rv.label = 'Reveal'; rv.outputs[0].default_value = 0.0
    mx = N.new('ShaderNodeMixShader'); L.new(rv.outputs[0], mx.inputs['Fac']); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (0.85, 0.87, 0.92, 1); B._M['FogShell'] = m; return m

def fog_reveal(f, v):
    n = fog_mat().node_tree.nodes['Reveal']; n.outputs[0].default_value = v; n.outputs[0].keyframe_insert('default_value', frame=f)

def cam_only(o, glossy=True):
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_volume_scatter = False; o.visible_glossy = glossy
    return o

# ==================================================================================== GLOBE
def globe(fog=True, glass=True, base=True):
    g = B.empty('Globe', (0, 0, CZ)); t = B.empty('Town', (0, 0, -CZ), g); H['globe'], H['town'] = g, t
    # ground: polar grid disc with drifts against the glass
    bm = bmesh.new(); NR, NS = 46, 128; rings = []
    c0 = bm.verts.new((0, 0, 0))
    for i in range(1, NR + 1):
        r = RG0 * (i / NR) ** 0.85; ring = []
        for j in range(NS):
            a = 2 * math.pi * j / NS; x, y = r * math.cos(a), r * math.sin(a)
            ring.append(bm.verts.new((x, y, ground_z(x, y) if i < NR else ground_z(x, y) * 0.92)))
        rings.append(ring)
    for j in range(NS): bm.faces.new((c0, rings[0][j], rings[0][(j + 1) % NS]))
    for i in range(NR - 1):
        for j in range(NS):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % NS], rings[i][(j + 1) % NS]))
    # skirt down into the base so no gap shows under the glass edge
    sk = [bm.verts.new((v.co.x * 1.02, v.co.y * 1.02, -3.0)) for v in rings[-1]]
    for j in range(NS): bm.faces.new((rings[-1][j], sk[j], sk[(j + 1) % NS], rings[-1][(j + 1) % NS]))
    gr = T.mesh_obj('Ground', bm, snow_mat(), smooth=True); gr.parent = t; H['ground'] = gr
    if glass:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=RG)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -CZ - 1.5], context='VERTS')
        gl = T.mesh_obj('GlassSky', bm, glass_mat(), smooth=True); gl.parent = g; cam_only(gl); gl.visible_transmission = True; H['glass'] = gl
    if fog:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=RG + 1.6)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -CZ - 6], context='VERTS')
        fo = T.mesh_obj('FogShell', bm, fog_mat(), smooth=True); fo.parent = g; cam_only(fo); H['fog'] = fo
    if base:
        Mw = M('BaseWood', '#3a2218', rough=0.35); Mg = M('BaseGold', '#c9a04a', rough=0.25, metal=0.9)
        T.cyl('Base', RG0 + 2.5, RG0 + 6.0, 20.0, (0, 0, -CZ - 2.5 - 10.0), Mw, seg=96).parent = g
        T.cyl('BaseBand', RG0 + 3.6, RG0 + 3.6, 3.0, (0, 0, -CZ - 6.0), Mg, seg=96).parent = g
        T.cyl('BaseFoot', RG0 + 7.0, RG0 + 7.0, 2.5, (0, 0, -CZ - 21.25), Mg, seg=96).parent = g
        T.cyl('BaseLip', RG0 + 1.2, RG0 + 2.6, 2.2, (0, 0, -CZ - 1.6), Mw, seg=96).parent = g
    return g

# ==================================================================================== TOWN
def pine(name, loc, h=6.0, seed=0, parent=None):
    r = random.Random(seed); root = B.empty(name, loc, parent); Mg = M('Pine', '#1f5a43', rough=0.85); Ms = snow_white()
    T.cyl(name + '_t', 0.22 * h / 6, 0.18 * h / 6, h * 0.25, (0, 0, h * 0.12), M('Bark', '#5a3a26', rough=0.9), seg=7).parent = root
    for k in range(3):
        z = h * (0.22 + 0.24 * k); rr = h * (0.34 - 0.08 * k)
        T.cyl(f'{name}_c{k}', rr, rr * 0.18, h * 0.36, (0, 0, z + h * 0.15), Mg, seg=9).parent = root
        T.cyl(f'{name}_s{k}', rr * 0.55, rr * 0.12, h * 0.16, (0, 0, z + h * 0.28), Ms, seg=9).parent = root
    root.rotation_euler = (0, 0, r.uniform(0, 6.28)); return root

def rope_between(name, a_obj, b_obj, r=0.05, parent=None):
    """Rope from empty a_obj to empty b_obj that stretches live (Stretch To on a unit cylinder along +Y)."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r, depth=1.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rad(-90), 3, 'X'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0.5, 0))
    o = T.mesh_obj(name, bm, M('Rope', '#b8915a', rough=0.9)); o.parent = a_obj; o.location = (0, 0, 0)
    c = o.constraints.new('STRETCH_TO'); c.target = b_obj; c.rest_length = 1.0; c.volume = 'NO_VOLUME'; c.keep_axis = 'PLANE_X'
    return o

def snow_house(name, loc, rot_z, wall_c, roof_c, w=10.0, d=8.0, h=3.0, seed=0, parent=None, ropes=True):
    """BT.house + snow on the roof + warm windows + 4 tie-down ropes (eave corner -> ground stake 2.4 m out)."""
    root = BT.house(name, loc, rot_z, wall_c, roof_c, w=w, d=d, h=h, seed=seed)
    cap = BT.gable(name + '_snow', -w / 2 + 0.05, w / 2 - 0.05, 0.05, d - 0.05, h + 0.16, 2.0, snow_white(), over=0.5); cap.parent = root
    cap.scale = (1.0, 1.0, 1.0)
    for o in root.children_recursive:
        if o.data and hasattr(o.data, 'materials') and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'WinGlass':
            o.data.materials[0] = win_warm()
    house_lights(name, root, w, d, h)
    wreath(name + '_wreath', (-1.5, -0.13, 1.55), root)
    if ropes:
        st = M('Stake', '#4a3426', rough=0.9)
        for k, (sx, sy) in enumerate([(-1, 0), (1, 0), (-1, 1), (1, 1)]):
            top = B.empty(f'{name}_rt{k}', (sx * (w / 2 + 0.2), sy * d + (-0.2 if sy == 0 else 0.2), h + 0.05), root)
            gx, gy = sx * (w / 2 + 2.4), sy * d + (-2.2 if sy == 0 else 2.2)
            stake = B.empty(f'{name}_rs{k}', (gx, gy, 0.25), root)
            T.cyl(f'{name}_stake{k}', 0.09, 0.06, 0.6, (0, 0, -0.05), st, seg=6).parent = stake
            rope_between(f'{name}_rope{k}', stake, top)
    # bush from BT.house is placed in world space: move it under root
    b = bpy.data.objects.get(name + '_b1')
    if b and b.parent is None:
        b.parent = root; b.location = (3.5, -1.2, 0)
    if parent: root.parent = parent
    return root


# ==================================================================================== CHRISTMAS (user 2026-12-21: "a little Christmassy")
XC = ['#ff3b3b', '#2fd16a', '#ffd23f', '#3fa0ff']
def bulb_mat(c): return M(f'Bulb{c}', c, rough=0.3, emit=4.0, haze=False)

def bulbs(name, pts, r=0.07, parent=None, wire=True):
    """String of Christmas lights through pts (local to parent): one mesh per colour, colours cycling."""
    groups = {c: bmesh.new() for c in XC}
    for k, p in enumerate(pts):
        bm = groups[XC[k % len(XC)]]
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(Vector(p)))
    out = []
    for c, bm in groups.items():
        o = T.mesh_obj(f'{name}_{c[1:]}', bm, bulb_mat(c), smooth=True); o.parent = parent; out.append(o)
    if wire and len(pts) > 1:
        w = T.tube(name + '_wire', [Vector(p) + Vector((0, 0, r * 0.9)) for p in pts], 0.012, M('Wire', '#1d2b1d', rough=0.6), parent)
        w.data.splines[0].type = 'POLY'
    return out

def line_pts(a, b, n, sag=0.0):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / (n - 1)) - Vector((0, 0, sag * math.sin(math.pi * ((i / (n - 1) * 4) % 1)))) for i in range(n)]

def torus(name, R, r, loc, m, rot=(0, 0, 0), seg=20, ring=8, parent=None):
    bm = bmesh.new(); vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; row = []
        for j in range(ring):
            b = 2 * math.pi * j / ring; rr = R + r * math.cos(b)
            row.append(bm.verts.new((rr * math.cos(a), r * math.sin(b), rr * math.sin(a))))
        vs.append(row)
    for i in range(seg):
        for j in range(ring):
            bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % ring], vs[i][(j + 1) % ring]))
    o = T.mesh_obj(name, bm, m, smooth=True); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def wreath(name, loc, parent=None, R=0.26, rot_z=0.0):
    """Door wreath facing -Y (local): green ring, red bow, a few berries."""
    root = B.empty(name, loc, parent, rot=(0, 0, rad(rot_z)))
    torus(name + '_ring', R, 0.09, (0, 0, 0), M('WreathG', '#1f6b3a', rough=0.8), parent=root)
    Mr = M('BowRed', '#d01c2a', rough=0.45)
    for sx in (-1, 1): B.rbox(f'{name}_bow{sx}', (0.16, 0.05, 0.11), (sx * 0.09, -0.08, -R), Mr, root, 0.03)
    B.rbox(name + '_knot', (0.07, 0.06, 0.07), (0, -0.09, -R), Mr, root, 0.02)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.4
        T.sphere(f'{name}_b{k}', 0.035, (R * math.cos(a), -0.08, R * math.sin(a)), M('Berry', '#e3172b', rough=0.3, emit=0.3), seg=8, ring=6).parent = root
    return root

def xmas_tree(name, loc, h=9.0, parent=None, seed=1):
    """Big plaza Christmas tree: snowy tiers, ornaments, spiral lights, glowing gold star, presents underneath."""
    r = random.Random(seed); root = B.empty(name, loc, parent); Mg = M('XTree', '#1c5a3c', rough=0.8)
    T.cyl(name + '_trunk', 0.35, 0.3, 1.2, (0, 0, 0.6), M('Bark', '#5a3a26', rough=0.9), seg=8).parent = root
    for k in range(4):
        z = 1.0 + k * h * 0.2; rr = h * (0.3 - 0.06 * k)
        T.cyl(f'{name}_tier{k}', rr, rr * 0.15, h * 0.32, (0, 0, z + h * 0.16), Mg, seg=12).parent = root
        T.cyl(f'{name}_snow{k}', rr * 0.5, rr * 0.1, h * 0.12, (0, 0, z + h * 0.27), snow_white(), seg=12).parent = root
    orn = ['#d01c2a', '#f1c40f', '#3fa0ff', '#e8e8f0', '#c0392b']
    for k in range(34):
        t = r.uniform(0.05, 0.92); z = 1.2 + t * h * 0.82; rr = h * 0.3 * (1 - t) * 0.92 + 0.15; a = r.uniform(0, 6.28)
        T.sphere(f'{name}_o{k}', 0.17 * (1.2 - t * 0.5), (rr * math.cos(a), rr * math.sin(a), z), M(f'Orn{orn[k % 5]}', orn[k % 5], rough=0.15, metal=0.6), seg=10, ring=8).parent = root
    pts = []
    for i in range(90):
        t = i / 90; z = 1.3 + t * h * 0.8; rr = h * 0.3 * (1 - t) * 0.98 + 0.12; a = t * 6.28 * 5.5
        pts.append((rr * math.cos(a), rr * math.sin(a), z))
    bulbs(name + '_lights', pts, 0.08, root, wire=False)
    # star (two flat 5-point stars, gold glow)
    bm = bmesh.new(); vv = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = 0.75 if i % 2 == 0 else 0.32
        vv.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    bm.faces.new(vv); st = T.mesh_obj(name + '_star', bm, M('StarGold', '#ffd23f', rough=0.3, emit=5.0, haze=False))
    st.modifiers.new('s', 'SOLIDIFY').thickness = 0.18; st.parent = root; st.location = (0, 0, h + 1.35)
    light(name + '_starL', (0, -0.4, h + 1.35), 120, (1.0, 0.85, 0.45), 0.4, root)
    light(name + '_glow', (0, -2.5, h * 0.45), 160, (1.0, 0.75, 0.5), 1.0, root)
    for k in range(7):
        a = rad(k * 51 + 10); d = r.uniform(2.6, 3.4); s = r.uniform(0.5, 0.9); c = ['#d01c2a', '#2fd16a', '#3fa0ff', '#f1c40f', '#8e44ad'][k % 5]
        b = B.rbox(f'{name}_gift{k}', (s, s * r.uniform(0.8, 1.2), s * 0.8), (d * math.cos(a), d * math.sin(a), s * 0.4), M(f'Gift{c}', c, rough=0.5), root, 0.04)
        b.rotation_euler = (0, 0, r.uniform(0, 1.5))
        B.rbox(f'{name}_rib{k}', (s * 1.02, 0.1, s * 0.82), (0, 0, 0), M('Ribbon', '#ffffff' if k % 2 else '#ffd23f', rough=0.4), b, 0.02)
    H['xtree'] = root; return root

def house_lights(name, root, w, d, h):
    """Christmas lights on a BT.house: along the front eave and up both front roof edges (local coords, front at y = 0)."""
    o = 0.45; zz = h - 0.05
    pts = line_pts((-w / 2 - o, -o, zz), (w / 2 + o, -o, zz), int(w * 2.4), sag=0.12)
    bulbs(name + '_xl', pts, 0.07, root)
    yc = d / 2
    for sx in (-1, 1):
        pp = line_pts((sx * (w / 2 + o + 0.02), -o, h + 0.05), (sx * (w / 2 + o + 0.02), yc, h + 2.05), 10)
        bulbs(f'{name}_xg{sx}', pp, 0.065, root, wire=False)

def clock_tower(parent):
    root = B.empty('ClockTower', (0, 0, 0), parent); Mb = BT.tex_mat('TowerBrick', '#8a4b3c', '#7e4436', '#d9cfc4', scale=2.6, bw=1.0, rh=0.4, msize=0.03, offset=0.5)
    Mt = M('TowerTrim', '#e9e2d4', rough=0.6); Mr = M('TowerRoof', '#2f3a4f', rough=0.5)
    B.rbox('Tw_base', (6.0, 6.0, 3.0), (0, 0, 1.5), Mt, root, 0.08)
    B.rbox('Tw_shaft', (4.6, 4.6, 21.0), (0, 0, 13.5), Mb, root, 0.06)
    B.rbox('Tw_clockbox', (5.4, 5.4, 4.6), (0, 0, 26.2), Mt, root, 0.1)
    Mf = M('ClockFace', '#fff4d6', rough=0.4, emit=0.9, haze=False); Mk = M('ClockInk', '#1b1714', rough=0.4, haze=False)
    for k in range(4):
        a = k * 90; fr = B.empty(f'Tw_face{k}', (0, 0, 26.2), root, rot=(0, 0, rad(a)))
        T.cyl(f'Tw_disc{k}', 1.85, 1.85, 0.12, (0, -2.72, 0), Mf, seg=40, rot=(rad(90), 0, 0)).parent = fr
        T.cyl(f'Tw_rim{k}', 2.0, 2.0, 0.08, (0, -2.68, 0), Mk, seg=40, rot=(rad(90), 0, 0)).parent = fr
        for n, (dx, dz) in zip(('12', '3', '6', '9'), ((0, 1.35), (1.35, 0), (0, -1.35), (-1.35, 0))):
            BT.text(f'Tw_n{k}{n}', n, (dx, -2.8, dz - 0.28), (rad(90), 0, 0), 0.62, Mk, parent=fr)
        h1 = B.rbox(f'Tw_hh{k}', (0.16, 0.05, 1.0), (0, -2.84, 0.4), Mk, fr, 0.02)
        h2 = B.rbox(f'Tw_mh{k}', (0.1, 0.05, 1.4), (0.45, -2.85, 0.35), Mk, fr, 0.02); h2.rotation_euler = (0, rad(-55), 0)
    # open belfry: 4 corner posts + bell
    for sx in (-1, 1):
        for sy in (-1, 1): B.rbox(f'Tw_post{sx}{sy}', (0.7, 0.7, 2.8), (sx * 2.0, sy * 2.0, 29.9), Mt, root, 0.05)
    T.cyl('Tw_bell', 0.6, 1.1, 1.4, (0, 0, 29.6), M('Bell', '#c9a04a', rough=0.3, metal=0.9), seg=20).parent = root
    B.rbox('Tw_roof', (5.6, 5.6, 0.6), (0, 0, PLAT_Z - 0.3), Mr, root, 0.06)
    for k, (sx, sy, lx, ly) in enumerate([(0, -2.65, 5.4, 0.15), (0, 2.65, 5.4, 0.15), (-2.65, 0, 0.15, 5.4), (2.65, 0, 0.15, 5.4)]):
        B.rbox(f'Tw_rail{k}', (lx, ly, 0.12), (sx, sy, PLAT_Z + 0.8), Mt, root, 0.03)
        for j in range(5):
            u = -2.4 + j * 1.2; px, py = (u, sy) if lx > 1 else (sx, u)
            B.rbox(f'Tw_bal{k}{j}', (0.12, 0.12, 0.8), (px, py, PLAT_Z + 0.4), Mt, root, 0.02)
    T.box('Tw_snowroof', (5.2, 5.2, 0.08), (0, 0, PLAT_Z + 0.04), snow_white()).parent = root
    for z in (8, 14, 20):
        for k in range(4):
            a = rad(k * 90); x, y = -2.33 * math.sin(a), -2.33 * math.cos(a)
            BT.window(f'Tw_w{z}{k}', (x, y, z), k * 90, 0.9, 1.4, frame='#e9e2d4', parent=root)
    for o in root.children_recursive:
        if o.data and hasattr(o.data, 'materials') and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'WinGlass':
            o.data.materials[0] = win_warm()
    light('Tw_glow', (0, 0, 29.7), 300, (1.0, 0.75, 0.45), 0.6, root)
    H['tower'] = root; return root

def street_lamp(name, loc, rot_z, parent):
    l = BT.lamp(name, loc); l.rotation_euler = (0, 0, rad(rot_z)); l.parent = parent
    light(name + '_L', (0, -1.0, 4.55), 90, (1.0, 0.78, 0.5), 0.25, l)
    T.box(name + '_snow', (0.42, 0.62, 0.06), (0, -1.0, 4.97), snow_white()).parent = l
    wreath(name + '_wr', (0, -0.12, 3.3), l, R=0.22)
    return l

def town(houses=True, extras_on=False, inner_only=False):
    """Build the town inside the globe. Call globe() first."""
    t = H['town']; before = set(bpy.data.objects)
    rr = random.Random(5)
    # plaza + ring road + spokes (thin decals on the flat ground)
    T.cyl('Plaza', 10.0, 10.0, 0.06, (0, 0, 0.03), cobble(), seg=64)
    bm = bmesh.new(); n = 96
    for j in range(n):
        a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        vs = [bm.verts.new((r * math.cos(a), r * math.sin(a), 0.035)) for r, a in ((14.5, a0), (18.0, a0), (18.0, a1), (14.5, a1))]
        bm.faces.new(vs)
    T.mesh_obj('RingRoad', bm, packed())
    for k in range(4):
        a = rad(k * 90 + 45)
        T.box(f'Spoke{k}', (3.2, 28.0, 0.05), (math.cos(a) * 24.0, math.sin(a) * 24.0, 0.03), packed(), rot=(0, 0, a - rad(90)))
    clock_tower(t)
    xmas_tree('XTree', (0, -7.2, 0.06), h=8.5)
    H['houses'] = []
    if houses:
        cols = [('#e8b86a', '#7a2e2e'), ('#9cc3d5', '#2c3e50'), ('#e9a7a0', '#4e342e'), ('#b9d39b', '#24323f'), ('#efe6d6', '#5b3a7a'),
                ('#f2c49b', '#1f4e79'), ('#c9b7e0', '#3b2f4f'), ('#a6d6c5', '#5a2f2a')]
        ring = [(26.0, -90 + k * 36, 10, 8) for k in range(10)]
        if not inner_only: ring += [(37.5, -70 + k * 40, 9, 7) for k in range(9)]
        for i, (r, ad, w, d) in enumerate(ring):
            a = rad(ad); x, y = r * math.cos(a), r * math.sin(a)
            # front at (x, y) faces the tower: rot_z = a - 90; the house body extends AWAY from the centre (+d along -front)
            wc, rc = cols[i % len(cols)]
            ho = snow_house(f'house{i}', (x, y, 0), ad - 90, wc, rc, w=w, d=d, seed=i)   # front (-Y) faces the tower, body extends outward
            H['houses'].append((ho, dict(a=ad, r=r, w=w, d=d)))
        H['my_house'] = H['houses'][0][0]
        mh = H['my_house']
        H['porch_post'] = B.rbox('PorchPost', (0.22, 0.22, 2.4), (-2.9, -1.3, 1.2), M('PorchWood', '#efe6d6', rough=0.6), mh, 0.03)
        B.rbox('PorchRoof', (3.6, 1.8, 0.16), (-1.5, -0.9, 2.45), M('Roof7a2e2e', '#7a2e2e', rough=0.6), mh, 0.03)
        B.rbox('PorchRoofSnow', (3.5, 1.7, 0.1), (-1.5, -0.9, 2.58), snow_white(), mh, 0.03)
        B.rbox('PorchDeck', (4.2, 2.0, 0.22), (-1.5, -1.0, 0.11), M('PorchWood', '#efe6d6'), mh, 0.03)
    # pines, lamps, fences, mailboxes
    for k in range(18):
        a = rad(k * 20 + 10 + rr.uniform(-4, 4)); r = rr.uniform(31.0, 33.0) if k % 2 else rr.uniform(20.5, 21.5)
        pine(f'pine{k}', (r * math.cos(a), r * math.sin(a), 0), rr.uniform(5.0, 7.5), k)
    for k in range(12):
        a = rad(k * 30 + 15); r = 13.6
        street_lamp(f'lamp{k}', (r * math.cos(a), r * math.sin(a), 0), math.degrees(a) - 90, t)
    for k in range(6):
        a = rad(k * 60 + 30); r = 41.0
        pine(f'pineo{k}', (r * math.cos(a), r * math.sin(a), ground_z(r * math.cos(a), r * math.sin(a)) - 0.3), rr.uniform(4.5, 6.0), 40 + k)
    # Grandpa's bench, north, facing the glass (+Y)
    bench = B.empty('Bench', (0, 40.0, ground_z(0, 40.0)), None, rot=(0, 0, rad(180)))
    Mwd = M('BenchWood', '#8a5a36', rough=0.7); Mi = M('BenchIron', '#2b2f36', rough=0.4, metal=0.6)
    for k in range(3): B.rbox(f'Bench_s{k}', (2.2, 0.16, 0.06), (0, -0.2 + k * 0.2, 0.5), Mwd, bench, 0.02)
    for k in range(2): B.rbox(f'Bench_b{k}', (2.2, 0.06, 0.14), (0, 0.32, 0.72 + k * 0.2), Mwd, bench, 0.02)
    for sx in (-1, 1):
        B.rbox(f'Bench_l{sx}', (0.08, 0.6, 0.5), (sx * 0.95, 0.05, 0.25), Mi, bench, 0.02)
        B.rbox(f'Bench_lb{sx}', (0.08, 0.06, 0.9), (sx * 0.95, 0.34, 0.6), Mi, bench, 0.02)
    T.box('Bench_snow', (2.1, 0.5, 0.05), (0, 0.0, 0.555), snow_white()).parent = bench
    H['bench'] = bench          # seat top z = ground + 0.53, seat centre local (0, 0, 0.53); faces local -Y -> world +Y
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o != t: o.parent = t
    return t

# ==================================================================================== SNOW (geometry nodes)
def snow_flake_mat(): return M('Flake', '#ffffff', rough=0.6, emit=0.35, haze=False)

def snow(name='Snow', n=90000, size=(0.045, 0.1), half=48.0, clip_r=RG - 0.6, floor=-CZ + 0.08, seed=3, parent=None, centre=(0, 0, 0)):
    """Flakes as GN instances, positions in the parent's space (default: H['globe'], origin = sphere centre).
    Inputs keyed by snow_fall: Offset (vector), Swirl (float), Time (float). Flakes outside the sphere or under the ground are culled."""
    parent = parent or H['globe']; r = random.Random(seed)
    me = bpy.data.meshes.new(name); me.from_pydata([(centre[0] + r.uniform(-half, half), centre[1] + r.uniform(-half, half), centre[2] + r.uniform(-half, half)) for _ in range(n)], [], [])
    o = bpy.data.objects.new(name, me); T.link(o); o.parent = parent
    ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree'); I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    # keyable controls (Blender 5.3: modifier inputs aren't ID props any more, so key these nodes' values instead)
    v_off = N.new('FunctionNodeInputVector'); v_off.name = 'Offset'
    v_sw = N.new('ShaderNodeValue'); v_sw.name = 'Swirl'; v_sw.outputs[0].default_value = 2.0
    v_t = N.new('ShaderNodeValue'); v_t.name = 'Time'
    pos = N.new('GeometryNodeInputPosition')
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 0.035; nz.inputs['Detail'].default_value = 1.0
    L.new(pos.outputs[0], nz.inputs['Vector']); L.new(v_t.outputs[0], nz.inputs['W'])
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; L.new(nz.outputs['Color'], sub.inputs[0]); sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(sub.outputs[0], sc.inputs[0]); L.new(v_sw.outputs[0], sc.inputs['Scale'])
    a1 = N.new('ShaderNodeVectorMath'); a1.operation = 'ADD'; L.new(pos.outputs[0], a1.inputs[0]); L.new(v_off.outputs[0], a1.inputs[1])
    a2 = N.new('ShaderNodeVectorMath'); a2.operation = 'ADD'; L.new(a1.outputs[0], a2.inputs[0]); L.new(sc.outputs[0], a2.inputs[1])
    # wrap into the box around centre
    s1 = N.new('ShaderNodeVectorMath'); s1.operation = 'SUBTRACT'; L.new(a2.outputs[0], s1.inputs[0]); s1.inputs[1].default_value = centre
    wr = N.new('ShaderNodeVectorMath'); wr.operation = 'WRAP'; L.new(s1.outputs[0], wr.inputs[0])
    wr.inputs[1].default_value = (half, half, half); wr.inputs[2].default_value = (-half, -half, -half)
    a3 = N.new('ShaderNodeVectorMath'); a3.operation = 'ADD'; L.new(wr.outputs[0], a3.inputs[0]); a3.inputs[1].default_value = centre
    sp = N.new('GeometryNodeSetPosition'); L.new(gi.outputs['Geometry'], sp.inputs['Geometry']); L.new(a3.outputs[0], sp.inputs['Position'])
    # cull: outside the glass sphere or under the town ground (parent space; sphere centre = origin of H['globe'])
    pos2 = N.new('GeometryNodeInputPosition'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(pos2.outputs[0], ln.inputs[0])
    c1 = N.new('ShaderNodeMath'); c1.operation = 'GREATER_THAN'; L.new(ln.outputs['Value'], c1.inputs[0]); c1.inputs[1].default_value = clip_r
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(pos2.outputs[0], sx.inputs[0])
    c2 = N.new('ShaderNodeMath'); c2.operation = 'LESS_THAN'; L.new(sx.outputs['Z'], c2.inputs[0]); c2.inputs[1].default_value = floor
    orr = N.new('ShaderNodeMath'); orr.operation = 'MAXIMUM'; L.new(c1.outputs[0], orr.inputs[0]); L.new(c2.outputs[0], orr.inputs[1])
    dl = N.new('GeometryNodeDeleteGeometry'); L.new(sp.outputs[0], dl.inputs['Geometry']); L.new(orr.outputs[0], dl.inputs['Selection'])
    mp = N.new('GeometryNodeMeshToPoints'); L.new(dl.outputs[0], mp.inputs['Mesh'])
    ico = N.new('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = 1.0; ico.inputs['Subdivisions'].default_value = 2
    ss = N.new('GeometryNodeSetShadeSmooth'); L.new(ico.outputs['Mesh'], ss.inputs['Geometry'])
    sm = N.new('GeometryNodeSetMaterial'); L.new(ss.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = snow_flake_mat()
    rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT'; rv.inputs['Min'].default_value = size[0]; rv.inputs['Max'].default_value = size[1]
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(mp.outputs[0], ip.inputs['Points']); L.new(sm.outputs[0], ip.inputs['Instance'])
    L.new(rv.outputs['Value'], ip.inputs['Scale'])
    L.new(ip.outputs[0], go.inputs['Geometry'])
    md = o.modifiers.new('GN', 'NODES'); md.node_group = ng
    o.visible_shadow = False
    H.setdefault('snows', []).append(o)
    return o

def snow_set(o, f, off=None, swirl=None, t=None):
    N = o.modifiers['GN'].node_group.nodes
    if off is not None: N['Offset'].vector = off; N['Offset'].keyframe_insert('vector', frame=f)
    for k, v in (('Swirl', swirl), ('Time', t)):
        if v is None: continue
        N[k].outputs[0].default_value = v; N[k].outputs[0].keyframe_insert('default_value', frame=f)

def snow_fall(f0, f1, speed=1.2, swirl=2.0, snows=None, step=1, start_off=(0, 0, 0), gust=None, fps=12.0):
    """Key the snow per frame: flakes fall 'down' in WORLD space at `speed` m/s (so with the globe flipped they fall toward the
    glass sky), plus a slow 3D swirl. speed / swirl can be numbers or functions of the frame. gust(f) -> extra world velocity.
    Call AFTER the globe's keys are in. Returns the end offset (chain shots with start_off)."""
    sc = bpy.context.scene; off = Vector(start_off); snows = snows or H.get('snows', [])
    val = lambda v, f: v(f) if callable(v) else v
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f); g = H['globe']; inv = g.matrix_world.to_3x3().inverted()
        v = Vector((0, 0, -val(speed, f)))
        if gust: v = v + Vector(gust(f))
        if f > f0: off = off + (inv @ v) * (step / fps)
        for o in snows: snow_set(o, f, tuple(off), val(swirl, f), f / fps * 0.25)
    for o in snows:
        ng = o.modifiers['GN'].node_group
        for fc in B._fcurves(ng.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    return tuple(off)

# ==================================================================================== CAST
SKIN = '#f2d3a8'
def me(name='me'):
    """THE NARRATOR (teen, 1.62 m): BLUE PUFFER JACKET (white zip line), red beanie, brown hair, dark jeans, white sneakers."""
    c = B.Blocky(name, 1.62, shirt='#2f6fd6', sleeves='#2f6fd6', pants='#2c3e5a', skin=SKIN, shoes='#f7f7f7', hair='#6b3e26',
                 hair_style='messy', hat=('beanie', '#d6303a'))
    U = c.U; Mq = M('PufferQuilt', '#2a62c0', rough=0.5)
    for k in range(3): B.rbox(f'{name}.quilt{k}', (2.06 * U, 1.06 * U, 0.1 * U), (0, 0, 0.5 * U + k * 0.55 * U), Mq, c.pelvis, 0.04 * U)
    B.rbox(f'{name}.zip', (0.08 * U, 0.06 * U, 1.9 * U), (0, -0.54 * U, 1.0 * U), M('Zip', '#f2f2f2'), c.pelvis, 0.02 * U)
    B.rbox(f'{name}.collar', (1.6 * U, 1.1 * U, 0.3 * U), (0, 0, 2.0 * U), M('PufferCollar', '#2a62c0', rough=0.5), c.pelvis, 0.12 * U)
    return c

def grandpa(name='grandpa'):
    """GRANDPA: 1.7 m, white beard + white hair sides, brown cardigan over a cream shirt, grey slacks, green scarf."""
    c = B.Blocky(name, 1.7, shirt='#8a5a3a', sleeves='#8a5a3a', pants='#7f8c8d', skin='#e8b98c', shoes='#3b2a20', hair='#eeeeee', hair_style='short')
    U = c.U; zc = c.hh / 2 + 0.04 * U
    B.rbox(f'{name}.beard', (1.0 * U, 0.3 * U, 0.55 * U), (0, -c.hr + 0.06 * U, zc - 0.4 * U), M('Beard', '#f4f4f4', rough=0.9), c.neck, 0.15 * U)
    B.rbox(f'{name}.scarf', (2.1 * U, 1.1 * U, 0.35 * U), (0, 0, 1.92 * U), M('ScarfG', '#2e8b57', rough=0.8), c.pelvis, 0.1 * U)
    B.rbox(f'{name}.shirtv', (0.5 * U, 0.06 * U, 1.2 * U), (0, -0.52 * U, 1.3 * U), M('Cream', '#efe3c8'), c.pelvis, 0.03 * U)
    return c

def mom(name='mom'):
    """MOM: 1.68 m, red-orange long hair, green sweater, dark jeans, red boots."""
    return B.Blocky(name, 1.68, shirt='#2e9e5b', sleeves='#2e9e5b', pants='#34495e', skin='#e8b98c', shoes='#c0392b', hair='#c94f2a', hair_style='long')

def dad(name='dad'):
    """DAD: 1.82 m, belly, brown moustache, plaid-red flannel, grey slacks."""
    c = B.Blocky(name, 1.82, shirt='#b03a2e', sleeves='#b03a2e', pants='#7f8c8d', skin='#e8b98c', shoes='#5d4037', hair='#5a3a22', hair_style='short', belly=0.4)
    U = c.U; zc = c.hh / 2 + 0.04 * U
    B.rbox(f'{name}.stache', (0.72 * U, 0.12 * U, 0.17 * U), (0, -c.hr - 0.03 * U, zc - 0.08 * U), M('StacheB', '#5a3a22', rough=0.8), c.neck, 0.06 * U)
    return c

TOWN_LOOKS = [dict(shirt='#c0392b', pants='#2c3e50', hair='#2b1d14', hair_style='short', hat=('beanie', '#2e86de')),
              dict(shirt='#16a085', pants='#34495e', hair='#e0b050', hair_style='long'),
              dict(shirt='#8e44ad', pants='#2c3e50', hair='#3b2a20', hair_style='bun'),
              dict(shirt='#d35400', pants='#4a4a4a', hair='#1b1714', hair_style='spiky'),
              dict(shirt='#2c3e50', pants='#7f8c8d', hair='#7a4a2a', hair_style='short', hat=('beanie', '#f1c40f')),
              dict(shirt='#27ae60', pants='#2c3e50', hair='#c94f2a', hair_style='long', hat=('beanie', '#ffffff')),
              dict(shirt='#e84393', pants='#34495e', hair='#2b1d14', hair_style='quiff'),
              dict(shirt='#f39c12', pants='#2c3e50', hair='#5a3a22', hair_style='messy'),
              dict(shirt='#7f8c8d', pants='#2c3e50', hair='#eeeeee', hair_style='short', hat=('beanie', '#c0392b')),
              dict(shirt='#2980b9', pants='#4a4a4a', hair='#3b2a20', hair_style='long')]

def townie(i, name=None):
    d = dict(TOWN_LOOKS[i % len(TOWN_LOOKS)]); sk = B.SKINS[(i * 3 + 1) % 5]
    c = B.Blocky(name or f'townie{i}', 1.6 + (i * 0.083) % 0.28, skin=sk, shoes='#3b3b3b', sleeves=d['shirt'], **d)
    B.rbox(f'{c.name}.scarf', (2.1 * c.U, 1.1 * c.U, 0.33 * c.U), (0, 0, 1.92 * c.U), M(f'Scarf{i % 4}', ['#f1c40f', '#ecf0f1', '#e74c3c', '#3498db'][i % 4], rough=0.8), c.pelvis, 0.1 * c.U)
    return c

def extras(specs, f0, f1, seed=2, parent=None):
    """Background people: specs = [(i, loc, rot_z, pose, expr)]; pose 'a|b' alternates; small head motion. parent = H['town'] by default."""
    rr = random.Random(seed); out = []
    for k, (i, loc, rz, pose, expr) in enumerate(specs):
        c = townie(i, f'xtra{k}_{i}'); c.root.parent = parent or H.get('town')
        ph = rr.uniform(0, 6.28); per = rr.choice((6, 8, 10))
        for j, f in enumerate(range(f0, f1 + per, per)):
            f = min(f, f1); hd = (rr.uniform(-10, 8), 22 * math.sin(ph + j * 1.3), rr.uniform(-6, 6))
            ps = pose.split('|'); c.at(f, loc, rz, ps[j % len(ps)], None, head=hd)
        c.face(f0, expr); out.append(c)
    return out

# ==================================================================================== DOG
def dog(name='dog', s=1.0, coat='#c98d4e', patch='#f3e3c8', harness=True):
    """Blocky dog (floppy ears, white muzzle + chest, wet black nose, red collar). s = 1 -> 0.45 m at the shoulder; faces -Y.
    Handles: root, body, head (nod/turn), jaw (open: rotate X +), tail, legs dict. harness=True adds the red harness + belt anchor
    point H[name + '_belt'] (on its back)."""
    u = 0.45 * s; root = B.empty(name); Mc = M(f'Dog{coat}', coat, rough=0.75); Mw = M('DogWhite', patch, rough=0.75)
    Mn = M('DogNose', '#151515', rough=0.12, metal=0.0); Mi = M('FaceInk', B.INK, rough=0.35, haze=False)
    body = B.empty(name + '.body', (0, 0, 1.0 * u), root)
    B.rbox(name + '_torso', (0.62 * u, 1.35 * u, 0.62 * u), (0, 0, 0), Mc, body, 0.16 * u)
    B.rbox(name + '_chest', (0.5 * u, 0.2 * u, 0.5 * u), (0, -0.62 * u, -0.06 * u), Mw, body, 0.08 * u)
    head = B.empty(name + '.head', (0, -0.7 * u, 0.32 * u), body)
    B.rbox(name + '_head', (0.6 * u, 0.58 * u, 0.56 * u), (0, -0.18 * u, 0.18 * u), Mc, head, 0.16 * u)
    B.rbox(name + '_snout', (0.36 * u, 0.36 * u, 0.24 * u), (0, -0.56 * u, 0.06 * u), Mw, head, 0.09 * u)
    jaw = B.empty(name + '.jaw', (0, -0.38 * u, -0.06 * u), head)
    B.rbox(name + '_jawb', (0.32 * u, 0.36 * u, 0.1 * u), (0, -0.17 * u, -0.03 * u), Mw, jaw, 0.04 * u)
    B.rbox(name + '_mouth', (0.3 * u, 0.32 * u, 0.04 * u), (0, -0.17 * u, 0.03 * u), M('DogMouth', '#7a1f22', rough=0.5, haze=False), jaw, 0.02 * u)
    B.rbox(name + '_tongue', (0.16 * u, 0.2 * u, 0.03 * u), (0, -0.2 * u, 0.06 * u), M('DogTongue', '#e8798a', rough=0.35, haze=False), jaw, 0.015 * u)
    T.sphere(name + '_nose', 1.0, (0, -0.75 * u, 0.16 * u), Mn, (0.1 * u, 0.06 * u, 0.07 * u), seg=16, ring=10).parent = head
    for sx in (-1, 1):
        T.sphere(f'{name}_eye{sx}', 1.0, (sx * 0.15 * u, -0.48 * u, 0.32 * u), Mi, (0.055 * u, 0.02 * u, 0.075 * u), seg=12, ring=8).parent = head
        T.sphere(f'{name}_glint{sx}', 1.0, (sx * 0.15 * u + 0.02 * u, -0.5 * u, 0.35 * u), M('FaceWhite', '#ffffff', rough=0.4, haze=False), (0.018 * u, 0.008 * u, 0.02 * u), seg=8, ring=6).parent = head
        ear = B.empty(f'{name}.ear{sx}', (sx * 0.3 * u, -0.1 * u, 0.42 * u), head)
        B.rbox(f'{name}_ear{sx}', (0.12 * u, 0.26 * u, 0.42 * u), (sx * 0.04 * u, 0, -0.2 * u), M(f'DogEar{coat}', '#8a5a2e', rough=0.75), ear, 0.05 * u)
        ear.rotation_euler = (0, sx * rad(14), 0)
    B.rbox(name + '_collar', (0.64 * u, 0.62 * u, 0.1 * u), (0, -0.62 * u, 0.2 * u), M('Collar', '#c0392b', rough=0.5), body, 0.04 * u)
    T.sphere(name + '_tag', 0.05 * u, (0, -0.95 * u, 0.1 * u), M('Tag', '#f1c40f', rough=0.3, metal=0.8), seg=10, ring=6).parent = body
    legs = {}
    for k, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        hp = B.empty(f'{name}.leg{k}', (sx * 0.2 * u, sy * 0.5 * u, -0.2 * u), body)
        B.rbox(f'{name}_leg{k}', (0.18 * u, 0.2 * u, 0.72 * u), (0, 0, -0.36 * u), Mc, hp, 0.05 * u)
        B.rbox(f'{name}_paw{k}', (0.2 * u, 0.26 * u, 0.1 * u), (0, -0.03 * u, -0.75 * u), Mw, hp, 0.04 * u)
        legs[k] = hp
    tail = B.empty(name + '.tail', (0, 0.66 * u, 0.22 * u), body); tail.rotation_euler = (rad(-40), 0, 0)
    B.rbox(name + '_tail', (0.1 * u, 0.1 * u, 0.45 * u), (0, 0, 0.2 * u), Mc, tail, 0.04 * u)
    if harness:
        Mh = M('Harness', '#d6303a', rough=0.5)
        for y in (-0.35, 0.1): B.rbox(f'{name}_hb{y}', (0.66 * u, 0.12 * u, 0.66 * u), (0, y * u, 0), Mh, body, 0.06 * u)
        B.rbox(name + '_hstrap', (0.14 * u, 0.6 * u, 0.06 * u), (0, -0.12 * u, 0.33 * u), Mh, body, 0.03 * u)
        H[name + '_belt'] = B.empty(name + '_beltpt', (0, -0.12 * u, 0.38 * u), body)
        B.rbox(name + '_buckle', (0.16 * u, 0.12 * u, 0.06 * u), (0, -0.12 * u, 0.37 * u), M('Buckle', '#bdc3c7', rough=0.25, metal=0.9), body, 0.02 * u)
    d = dict(root=root, body=body, head=head, jaw=jaw, tail=tail, legs=legs, u=u)
    H[name] = d; return d

def seatbelt(name, a_obj, b_obj):
    """Grey seatbelt webbing between two empties (live stretch)."""
    o = rope_between(name, a_obj, b_obj, 0.03)
    o.data.materials[0] = M('Webbing', '#3c4148', rough=0.6); o.scale = (1.6, 1.0, 0.5); return o

# ==================================================================================== KITCHEN (breakfast, shot 5)
def kitchen(o=(300.0, 0.0, 0.0)):
    ox, oy, oz = o
    BT.room('Kit', o, 6.0, 5.0, 2.8, BT.tex_mat('KitWall', '#f3e1b8', '#efdcb0', '#e2cfa2', scale=0.5, msize=0.0), BT.wood_floor(),
            holes={'N': [(2.2, 1.6, 1.0, 2.2)]}, light=140, light_color=(1.0, 0.86, 0.66))
    # window view = the snowy town at dusk (a few houses + glow), not real geometry of the globe
    Mt = M('KitTable', '#a8744a', rough=0.5)
    B.rbox('Kit_table', (1.8, 1.1, 0.08), (ox, oy + 0.3, oz + 0.74), Mt, None, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1): B.rbox(f'Kit_tl{sx}{sy}', (0.08, 0.08, 0.74), (ox + sx * 0.8, oy + 0.3 + sy * 0.45, oz + 0.37), Mt, None, 0.02)
    bowl = T.cyl('Kit_bowl', 0.13, 0.085, 0.09, (ox - 0.2, oy + 0.15, oz + 0.825), M('Bowl', '#e74c3c', rough=0.35), seg=24)
    T.cyl('Kit_milk', 0.12, 0.12, 0.01, (0, 0, 0.03), M('Milk', '#fbfbf6', rough=0.2), seg=24).parent = bowl
    for k in range(14):
        r = random.Random(k); T.box(f'Kit_cereal{k}', (0.025, 0.025, 0.012), (r.uniform(-0.08, 0.08), r.uniform(-0.08, 0.08), 0.04), M('Cereal', '#e9b04f', rough=0.7)).parent = bowl
    H['bowl'] = bowl
    sp = T.box('Kit_spoon', (0.025, 0.18, 0.01), (0.05, 0, 0.07), M('Steel', '#c9ced6', rough=0.2, metal=0.9), rot=(rad(25), 0, 0)); sp.parent = bowl
    B.rbox('Kit_box', (0.22, 0.08, 0.3), (ox + 0.35, oy + 0.55, oz + 0.93), M('CerealBox', '#f1c40f'), None, 0.01)
    B.rbox('Kit_counter', (6.0, 0.7, 0.9), (ox, oy - 2.15, oz + 0.45), M('Counter', '#ecf0f1', rough=0.4), None, 0.03)
    B.rbox('Kit_fridge', (0.9, 0.8, 2.0), (ox + 2.4, oy + 2.05, oz + 1.0), M('Fridge', '#dfe6e9', rough=0.3), None, 0.05)
    for k in range(4):
        x = ox - 0.6 + k * 0.4; B.rbox(f'Kit_mug{k}', (0.09, 0.09, 0.11), (x, oy - 2.05, oz + 0.96), M(f'Mug{k}', ['#e74c3c', '#3498db', '#f1c40f', '#2ecc71'][k]), None, 0.02)
    # outside the window: snowy dusk + 2 houses + a lamp glow
    T.box('Kit_out', (30, 0.2, 14), (ox, oy + 16.0, oz + 2), M('KitOut', '#8f98c4', emit=0.6, haze=False))
    T.box('Kit_outsnow', (30, 14, 0.2), (ox, oy + 9.0, oz - 0.3), snow_mat())
    for k in range(2): BT.house(f'Kit_h{k}', (ox - 5 + k * 10, oy + 9.0, oz - 0.2), 0, ['#e8b86a', '#9cc3d5'][k], '#2c3e50', w=8, d=5)
    H['kitchen'] = (ox, oy, oz); return o

# ==================================================================================== GIANT BEDROOM (outside the globe)
def bedroom():
    """Night bedroom at S=600 around the globe. Globe on the desk (desk top z = DESK_Z). Returns dict of handles in H['room']."""
    S = S_ROOM; fz = FLOOR_Z; R = {}
    Mw = M('RoomWall', '#33405e', rough=0.85); Mfl = BT.tex_mat('RoomFloor', '#6b4a33', '#634430', '#4e3524', scale=1.0 / S * 1.5, bw=2.4, rh=0.35, msize=0.004, offset=0.5)
    T.box('R_floor', (8 * S, 8 * S, 10), (0, 0, fz - 5), Mfl)
    for k, (x, y, sx, sy) in enumerate([(0, 2.2 * S, 8 * S, 20), (-3.0 * S, 0, 20, 8 * S), (3.0 * S, 0, 20, 8 * S)]):
        T.box(f'R_wall{k}', (sx, sy, 3.0 * S), (x, y, fz + 1.5 * S), Mw)
    # desk (globe stands on it)
    Md = M('Desk', '#8a5a36', rough=0.5)
    B.rbox('R_desk', (1.5 * S, 0.75 * S, 0.04 * S), (0, 0.15 * S, DESK_Z - 0.02 * S), Md, None, 0.006 * S)
    for sx in (-1, 1):
        for sy in (-1, 1): B.rbox(f'R_dl{sx}{sy}', (0.05 * S, 0.05 * S, 0.71 * S), (sx * 0.7 * S, 0.15 * S + sy * 0.32 * S, fz + 0.355 * S), Md, None, 0.004 * S)
    # desk lamp (warm key from the left-front, low)
    Ml = M('LampBody', '#e8e2d0', rough=0.4)
    lamp = B.empty('R_lamp', (-0.55 * S, 0.3 * S, DESK_Z))
    T.cyl('R_lampbase', 0.08 * S, 0.09 * S, 0.02 * S, (0, 0, 0.01 * S), Ml, seg=24).parent = lamp
    T.cyl('R_lamparm', 0.008 * S, 0.008 * S, 0.36 * S, (0.06 * S, -0.04 * S, 0.18 * S), Ml, seg=10, rot=(rad(12), rad(-20), 0)).parent = lamp
    sh = T.cyl('R_lampshade', 0.05 * S, 0.12 * S, 0.12 * S, (0.16 * S, -0.1 * S, 0.34 * S), Ml, seg=24, rot=(rad(-35), rad(50), 0)); sh.parent = lamp
    T.sphere('R_bulb', 0.035 * S, (0.2 * S, -0.13 * S, 0.3 * S), M('BulbGlow', '#fff2cc', emit=6, haze=False), seg=16, ring=10).parent = lamp
    light('R_lampL', (-0.55 * S + 0.2 * S, 0.3 * S - 0.13 * S, DESK_Z + 0.29 * S), 7e7, (1.0, 0.78, 0.5), 0.05 * S)
    R['lamp'] = lamp
    # window (moonlit) on the back wall, bed on the right, shelf on the left
    T.box('R_window', (1.2 * S, 0.02 * S, 1.0 * S), (0.9 * S, 2.19 * S, fz + 1.6 * S), M('NightSky', '#1d2f6b', emit=0.7, haze=False))
    T.sphere('R_moon', 0.09 * S, (1.15 * S, 2.17 * S, fz + 1.85 * S), M('Moon', '#f3f0d8', emit=3.0, haze=False), seg=24, ring=12)
    for k in range(3): T.box(f'R_winbar{k}', (0.03 * S if k < 2 else 1.25 * S, 0.03 * S, 1.05 * S if k < 2 else 0.03 * S),
                             ((0.9 + (k - 0.5) * 1.2) * S if k < 2 else 0.9 * S, 2.17 * S, fz + 1.6 * S), M('WinFrame', '#e8e2d0'))
    Mb = M('Bed', '#3a5f8f', rough=0.8)
    B.rbox('R_bed', (1.0 * S, 2.0 * S, 0.5 * S), (2.2 * S, 0.6 * S, fz + 0.25 * S), Mb, None, 0.05 * S)
    B.rbox('R_pillow', (0.7 * S, 0.35 * S, 0.15 * S), (2.2 * S, 1.4 * S, fz + 0.55 * S), M('Pillow', '#e8e8f0', rough=0.9), None, 0.06 * S)
    B.rbox('R_shelf', (0.9 * S, 0.3 * S, 1.6 * S), (-2.4 * S, 1.8 * S, fz + 0.8 * S), Md, None, 0.02 * S)
    # toy blocks with numbers on the floor
    Mi = M('BlockInk', '#ffffff', rough=0.4)
    for k, (x, y, c, n) in enumerate([(-1.3, -0.9, '#e74c3c', '7'), (-1.15, -1.25, '#3498db', '3'), (1.2, -1.1, '#f1c40f', '9')]):
        b = B.rbox(f'R_block{k}', (0.06 * S, 0.06 * S, 0.06 * S), (x * S, y * S, fz + 0.03 * S), M(f'Block{c}', c, rough=0.4), None, 0.006 * S)
        b.rotation_euler = (0, 0, rad(k * 25)); BT.text(f'R_bnum{k}', n, (0, -0.031 * S, -0.015 * S), (rad(90), 0, 0), 0.035 * S, Mi, parent=b)
    # rug
    T.cyl('R_rug', 1.3 * S, 1.3 * S, 0.01 * S, (0, -0.6 * S, fz + 0.005 * S), M('Rug', '#5b6fa8', rough=0.95), seg=64)
    H['room'] = R; return R

def outside(room=True, kid=False):
    """Call AFTER the globe/town in a 'globe' shot that also shows the giant room: switches haze to the room's (so materials
    built from here on don't wash out at 1000 m), builds the bedroom (+ the giant kid if asked). Returns H['room']."""
    T.HAZE[:] = [B.lin('#121a36'), 2500.0, 30000.0, 0.6]
    r = bedroom() if room else None
    if kid: giant_kid()
    return r

def carpet(centre=(0.0, -360.0), r=60.0, density=1.4, pile=7.0, name='Carpet', seed=4):
    """Giant carpet tufts (GN instances) on the rug top around centre (x, y), radius r. pile = tuft height (m)."""
    z0 = FLOOR_Z + 0.01 * S_ROOM
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=r)
    o = T.mesh_obj(name, bm); o.location = (centre[0], centre[1], z0)
    ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree'); I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    dp = N.new('GeometryNodeDistributePointsOnFaces'); dp.inputs['Density'].default_value = density; dp.inputs['Seed'].default_value = seed
    L.new(gi.outputs[0], dp.inputs['Mesh'])
    cn = N.new('GeometryNodeMeshCone'); cn.inputs['Vertices'].default_value = 7; cn.inputs['Radius Top'].default_value = 0.35
    cn.inputs['Radius Bottom'].default_value = 0.6; cn.inputs['Depth'].default_value = pile
    tr = N.new('GeometryNodeTransform'); L.new(cn.outputs['Mesh'], tr.inputs['Geometry']); tr.inputs['Translation'].default_value = (0, 0, pile / 2)
    sm = N.new('GeometryNodeSetMaterial'); L.new(tr.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = M('RugTuft', '#5b6fa8', rough=0.95)
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'; rr.inputs['Min'].default_value = (-0.25, -0.25, 0); rr.inputs['Max'].default_value = (0.25, 0.25, 6.28)
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'; rs.inputs['Min'].default_value = 0.7; rs.inputs['Max'].default_value = 1.25
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(dp.outputs['Points'], ip.inputs['Points']); L.new(sm.outputs[0], ip.inputs['Instance'])
    L.new(rr.outputs['Value'], ip.inputs['Rotation']); L.new(rs.outputs['Value'], ip.inputs['Scale'])
    jn = N.new('GeometryNodeJoinGeometry'); L.new(ip.outputs[0], jn.inputs[0]); L.new(gi.outputs[0], jn.inputs[0])
    L.new(jn.outputs[0], go.inputs[0])
    o.data.materials.append(M('RugBase', '#46578a', rough=0.95))
    o.modifiers.new('GN', 'NODES').node_group = ng; H['carpet'] = o; return o

def giant_kid(name='giant', h=1300.0):
    """The giant kid: Roblox kid in dinosaur-green pyjamas, messy black hair. h = 1300 m. Pose like any Blocky."""
    c = B.Blocky(name, h, shirt='#3f8f5a', sleeves='#3f8f5a', pants='#2f6b45', skin='#f2d3a8', shoes='#e8e8e8', hair='#1f1a17', hair_style='messy')
    H['giant'] = c; return c
