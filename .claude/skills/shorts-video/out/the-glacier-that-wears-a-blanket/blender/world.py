"""Shared world for "The Glacier That Wears A Blanket" (all 4 render agents import this; never copy it).
Z up, metres. Camera usually stands on the valley floor (-Y) looking north (+Y) up at the glacier snout.

Layout
  Valley floor (summer meadow) y < 0, |x| < 110; rock walls beyond, far snowy peaks all round.
  Glacier tongue flows down towards -Y between the walls; its steep snout face is at y ~ 0 (SNOUT_Y).
  HER cave portal  at x = HER_CAVE_X (-20) in the snout face; her half of the glacier (x < -1.5) wears the white fleece.
  HIS cave portal  at x = HIS_CAVE_X (+20); his half is bare blue-grey ice.
  HER hotel (cream walls, red shutters) at HER_HOTEL; HIS hotel (lilac walls, purple shutters, front balcony) at HIS_HOTEL.
  A gravel road comes up the valley between the hotels; boardwalks run from each hotel to its cave.
  Sun: summer, behind the camera's left shoulder (south-south-east), 50 degrees high.
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'blender')); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import toolkit as T

rad = math.radians
SNOUT_Y = 0.0
HER_CAVE_X, HIS_CAVE_X = -18.0, 18.0
HER_HOTEL, HIS_HOTEL = (-44.0, -40.0), (44.0, -40.0)
SEAM_X = -1.5                    # the fleece covers the glacier for x < SEAM_X (her half)
CAVE_R, CAVE_LEN = 3.2, 34.0     # cave tunnel radius and depth (m)
BED_SLOPE = 0.28                 # rock bed under the glacier rises 0.28 m per m to the north
SUN_ELEV, SUN_AZIM = 50, -18

# ---------------------------------------------------------------- height fields
def bed(x, y):
    """Rock ground (also the valley floor)."""
    ax = abs(x)
    z = noise.fractal(Vector((x / 70, y / 70, 1.3)), 0.5, 2.0, 3) * 1.1
    s_ = max(0.0, y + 6); z += BED_SLOPE * s_ * s_ / (s_ + 10.0)      # soft start, then the full bed slope
    W = 112.0
    if ax > W:
        s = ax - W
        z += 560 * (1 - math.exp(-s / 210)) ** 1.1 + T.ridged(x, y, scale=700) * 650 * min(1.0, s / 380)
        z += noise.fractal(Vector((x / 90, y / 90, 3.3)), 0.55, 2.1, 4) * 38 * min(1.0, s / 60)
    if y < -260:                                  # valley gently drops away behind the camera
        z -= (-260 - y) * 0.05
    return z

def half_w(y):
    return 126.0 + noise.noise(Vector((y / 80.0, 1.7, 0.4))) * 6.0

def ice_th(x, y):
    """Glacier thickness above the bed (0 outside the tongue). Steep snout face at y ~ 0."""
    w = half_w(y); u = abs(x) / w
    off = snout_off(x)
    if u >= 1.0 or y < SNOUT_Y - 3.5 + off: return 0.0
    yy = y - SNOUT_Y + 3.5 - off
    along = 14.0 * (1 - math.exp(-yy / 3.2)) + 0.04 * max(0.0, y) + 1.6 * math.sin(y / 9.0 + x / 30.0) * min(1.0, yy / 12)
    across = max(0.0, 1 - u ** 3) ** 1.2
    wob = noise.fractal(Vector((x / 14, y / 14, 5.5)), 0.5, 2.0, 3) * 0.9
    return max(0.0, along * across + wob * min(1.0, along / 6))

def snout_off(x):
    """Lobed front: the snout face wanders 0-4 m along y, but stays put at the two caves."""
    k = min(1.0, min(abs(x - HER_CAVE_X), abs(x - HIS_CAVE_X)) / 9.0)
    return (noise.noise(Vector((x / 22.0, 0.3, 2.2))) * 4.0 + 1.0) * k

def ice_z(x, y): return bed(x, y) + ice_th(x, y)
def ground_fn(x, y): return bed(x, y)

# ---------------------------------------------------------------- materials
def land_mat():
    """Meadow on the flat floor, rock on slopes, snow high up (by height + slope), with aerial haze."""
    if 'land' in bpy.data.materials: return bpy.data.materials['land']
    m = bpy.data.materials.new('land'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.92
    tc = N.new('ShaderNodeTexCoord')
    def img(tex, scale, nc=False):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale,) * 3; L.new(tc.outputs['Object'], mp.inputs['Vector'])
        n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(T.A, tex + '.jpg'), check_existing=True)
        n.projection = 'BOX'; n.projection_blend = 0.3
        if nc: n.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs['Vector'], n.inputs['Vector']); return n
    grass = img('aerial_grass_rock_diff', 14); rock = img('rock_face_03_diff', 14)
    rtint = N.new('ShaderNodeMix'); rtint.data_type = 'RGBA'; rtint.blend_type = 'MULTIPLY'; rtint.inputs['Factor'].default_value = 1.0
    L.new(rock.outputs['Color'], rtint.inputs[6]); rtint.inputs[7].default_value = (0.82, 0.88, 1.0, 1); snow = img('snow_field_aerial_diff', 30)
    gtint = N.new('ShaderNodeMix'); gtint.data_type = 'RGBA'; gtint.blend_type = 'MULTIPLY'; gtint.inputs['Factor'].default_value = 1.0
    L.new(grass.outputs['Color'], gtint.inputs[6]); gtint.inputs[7].default_value = (0.9, 1.45, 0.5, 1)     # lush summer green
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.02; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    sl = N.new('ShaderNodeMath'); sl.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], sl.inputs[0]); sl.inputs[1].default_value = 0.25; L.new(sep.outputs['Z'], sl.inputs[2])
    r1 = N.new('ShaderNodeMapRange'); r1.inputs['From Min'].default_value = 0.86; r1.inputs['From Max'].default_value = 0.93; L.new(sl.outputs[0], r1.inputs['Value'])
    mix1 = N.new('ShaderNodeMix'); mix1.data_type = 'RGBA'; L.new(r1.outputs[0], mix1.inputs['Factor']); L.new(rtint.outputs[2], mix1.inputs[6]); L.new(gtint.outputs[2], mix1.inputs[7])
    # snow: high and not too steep
    pos = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], pos.inputs[0])
    hz = N.new('ShaderNodeMath'); hz.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], hz.inputs[0]); hz.inputs[1].default_value = 160; L.new(pos.outputs['Z'], hz.inputs[2])
    r2 = N.new('ShaderNodeMapRange'); r2.inputs['From Min'].default_value = 230; r2.inputs['From Max'].default_value = 250; L.new(hz.outputs[0], r2.inputs['Value'])
    r3 = N.new('ShaderNodeMapRange'); r3.inputs['From Min'].default_value = 0.3; r3.inputs['From Max'].default_value = 0.4; L.new(sep.outputs['Z'], r3.inputs['Value'])
    sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; L.new(r2.outputs[0], sm.inputs[0]); L.new(r3.outputs[0], sm.inputs[1])
    mix2 = N.new('ShaderNodeMix'); mix2.data_type = 'RGBA'; L.new(sm.outputs[0], mix2.inputs['Factor']); L.new(mix1.outputs[2], mix2.inputs[6]); L.new(snow.outputs['Color'], mix2.inputs[7])
    L.new(mix2.outputs[2], p.inputs['Base Color'])
    T.add_haze(N, L, p)
    return m

def ice_mat(dirty=0.35, name='ice'):
    """Glacier ice: white-blue with deep-blue cracks, grey dirt bands; glossy, slight bump."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.22; p.inputs['Coat Weight'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord')
    st = N.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (0.05, 0.22, 0.12); L.new(tc.outputs['Object'], st.inputs['Vector'])
    dn = N.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 0.6; L.new(st.outputs['Vector'], dn.inputs['Vector'])
    dm = N.new('ShaderNodeMix'); dm.data_type = 'VECTOR'; dm.inputs['Factor'].default_value = 0.35; L.new(st.outputs['Vector'], dm.inputs[4]); L.new(dn.outputs['Color'], dm.inputs[5])
    vor = N.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 1.0; L.new(dm.outputs[1], vor.inputs['Vector'])
    cr0 = N.new('ShaderNodeMapRange'); cr0.inputs['From Min'].default_value = 0.0; cr0.inputs['From Max'].default_value = 0.022; L.new(vor.outputs['Distance'], cr0.inputs['Value'])
    cm = N.new('ShaderNodeTexNoise'); cm.inputs['Scale'].default_value = 0.025; L.new(tc.outputs['Object'], cm.inputs['Vector'])
    cmr = N.new('ShaderNodeMapRange'); cmr.inputs['From Min'].default_value = 0.4; cmr.inputs['From Max'].default_value = 0.47; L.new(cm.outputs['Fac'], cmr.inputs['Value'])
    cr = N.new('ShaderNodeMath'); cr.operation = 'MAXIMUM'; L.new(cr0.outputs[0], cr.inputs[0]); L.new(cmr.outputs[0], cr.inputs[1])   # crevasse fields, not a net everywhere
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.12; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].position = 0.3; e[0].color = (0.4, 0.62, 0.84, 1); e[1].position = 0.72; e[1].color = (0.66, 0.8, 0.9, 1)
    deep = N.new('ShaderNodeMix'); deep.data_type = 'RGBA'; L.new(cr.outputs[0], deep.inputs['Factor'])
    deep.inputs[6].default_value = (0.1, 0.38, 0.66, 1); L.new(ramp.outputs['Color'], deep.inputs[7])
    # dirt bands (stripes along the flow) + grit
    wave = N.new('ShaderNodeTexWave'); wave.bands_direction = 'X'; wave.inputs['Scale'].default_value = 0.05; wave.inputs['Distortion'].default_value = 6
    L.new(tc.outputs['Object'], wave.inputs['Vector'])
    dr = N.new('ShaderNodeMapRange'); dr.inputs['From Min'].default_value = 0.75; dr.inputs['From Max'].default_value = 1.0; dr.inputs['To Max'].default_value = dirty
    L.new(wave.outputs['Fac'], dr.inputs['Value'])
    dirt = N.new('ShaderNodeMix'); dirt.data_type = 'RGBA'; L.new(dr.outputs[0], dirt.inputs['Factor']); L.new(deep.outputs[2], dirt.inputs[6]); dirt.inputs[7].default_value = (0.38, 0.35, 0.32, 1)
    fine = N.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 1.6; fine.inputs['Detail'].default_value = 10; fine.inputs['Roughness'].default_value = 0.65
    L.new(tc.outputs['Object'], fine.inputs['Vector'])
    fr_ = N.new('ShaderNodeMapRange'); fr_.inputs['To Min'].default_value = 0.78; fr_.inputs['To Max'].default_value = 1.12; L.new(fine.outputs['Fac'], fr_.inputs['Value'])
    fm = N.new('ShaderNodeMix'); fm.data_type = 'RGBA'; fm.blend_type = 'MULTIPLY'; fm.inputs['Factor'].default_value = 1.0
    L.new(dirt.outputs[2], fm.inputs[6]); fcol = N.new('ShaderNodeCombineXYZ'); [L.new(fr_.outputs[0], fcol.inputs[i]) for i in range(3)]; L.new(fcol.outputs[0], fm.inputs[7])
    L.new(fm.outputs[2], p.inputs['Base Color'])
    bsum = N.new('ShaderNodeMath'); bsum.operation = 'MULTIPLY_ADD'; L.new(fine.outputs['Fac'], bsum.inputs[0]); bsum.inputs[1].default_value = 0.4; L.new(nz.outputs['Fac'], bsum.inputs[2])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.45; L.new(bsum.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p)
    return m

def fleece_mat(name='fleece', grime=0.0):
    """White geotextile fleece: soft, very rough, lumpy, with downhill strip seams every 4.5 m (slightly different whites)."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.95
    try: p.inputs['Sheen Weight'].default_value = 0.6
    except KeyError: pass
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; L.new(sep.outputs['X'], dv.inputs[0]); dv.inputs[1].default_value = 4.5
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(dv.outputs[0], fr.inputs[0])
    pp = N.new('ShaderNodeMath'); pp.operation = 'PINGPONG'; L.new(dv.outputs[0], pp.inputs[0]); pp.inputs[1].default_value = 0.5
    seam = N.new('ShaderNodeMapRange'); seam.inputs['From Min'].default_value = 0.0; seam.inputs['From Max'].default_value = 0.012
    L.new(pp.outputs[0], seam.inputs['Value'])
    strip = N.new('ShaderNodeMath'); strip.operation = 'FLOOR'; L.new(dv.outputs[0], strip.inputs[0])
    wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'; L.new(strip.outputs[0], wn.inputs['W'])
    sh = N.new('ShaderNodeMapRange'); sh.inputs['To Min'].default_value = 0.52; sh.inputs['To Max'].default_value = 0.6; L.new(wn.outputs['Value'], sh.inputs['Value'])
    cxyz = N.new('ShaderNodeCombineXYZ'); L.new(sh.outputs[0], cxyz.inputs[0]); L.new(sh.outputs[0], cxyz.inputs[1]); L.new(sh.outputs[0], cxyz.inputs[2])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.4; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    gr = N.new('ShaderNodeMix'); gr.data_type = 'RGBA'; gr.blend_type = 'MULTIPLY'; L.new(cxyz.outputs[0], gr.inputs[6])
    gm = N.new('ShaderNodeMapRange'); gm.inputs['From Min'].default_value = 0.5; gm.inputs['To Max'].default_value = grime; L.new(nz.outputs['Fac'], gm.inputs['Value'])
    L.new(gm.outputs[0], gr.inputs['Factor']); gr.inputs[7].default_value = (0.72, 0.68, 0.62, 1)
    sc = N.new('ShaderNodeMix'); sc.data_type = 'RGBA'; L.new(seam.outputs[0], sc.inputs['Factor']); sc.inputs[6].default_value = (0.36, 0.36, 0.37, 1); L.new(gr.outputs[2], sc.inputs[7])
    L.new(sc.outputs[2], p.inputs['Base Color'])
    fz = N.new('ShaderNodeTexNoise'); fz.inputs['Scale'].default_value = 9.0; fz.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], fz.inputs['Vector'])
    hb = N.new('ShaderNodeMath'); hb.operation = 'MULTIPLY_ADD'; L.new(fz.outputs['Fac'], hb.inputs[0]); hb.inputs[1].default_value = 0.3; L.new(seam.outputs[0], hb.inputs[2])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5; L.new(hb.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p)
    return m

def cave_ice_mat():
    """Inside a cave: glowing deep-blue ice with scalloped walls (emission so it reads as light through the ice)."""
    if 'cave_ice' in bpy.data.materials: return bpy.data.materials['cave_ice']
    m = bpy.data.materials.new('cave_ice'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.12
    tc = N.new('ShaderNodeTexCoord')
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 1.1; L.new(tc.outputs['Object'], vor.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.5, 0.85, 1.0, 1); e[1].position = 0.8; e[1].color = (0.03, 0.3, 0.72, 1)
    L.new(ramp.outputs['Color'], p.inputs['Base Color']); L.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 0.9 * T.gain()
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; L.new(vor.outputs['Distance'], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    return m

# ---------------------------------------------------------------- meshes
def grid_mesh(name, xs, ys, zfn, mat, smooth=True):
    bm = bmesh.new(); vs = [[bm.verts.new((x, y, zfn(x, y))) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return T.mesh_obj(name, bm, mat, smooth=smooth)

def frange(a, b, step):
    n = max(1, int(round((b - a) / step))); return [a + (b - a) * i / n for i in range(n + 1)]

def ice_ys(y1=890):
    return frange(SNOUT_Y - 3.6, 14, 0.7) + frange(15, 60, 1.5)[1:] + frange(62, y1, 8)[1:]

def glacier(y1=890):
    """The glacier tongue on the bed. Its sides drop just below the bed so no gap shows."""
    def z(xu, y):
        w = half_w(y); x = xu * w
        t = ice_th(x, y)
        return bed(x, y) + (t if t > 0 else -0.6)
    us = [i / 60 - 1 for i in range(121)]
    bm = bmesh.new(); ys = ice_ys(y1)
    vs = [[bm.verts.new((u * half_w(y), y, z(u, y))) for u in us] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(us) - 1):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    o = T.mesh_obj('Glacier', bm, ice_mat(), smooth=True)
    return o

def fleece(x0=None, x1=SEAM_X, y0=SNOUT_Y - 3.6, y1=95.0, name='Fleece', grime=0.0, lift=0.42, lump=0.4, cut_caves=True):
    """White blankets draped over the glacier between x0..x1 (x0 None = the glacier's left edge), y0..y1. Lumpy, seams downhill.
    Use a narrower x/y range for a part-laid fleece (e.g. the rival's in shot 11)."""
    us = [i / 280 for i in range(281)]; ys = [y for y in ice_ys(y1 + 10) if y0 <= y <= y1]
    def xr(y):
        a = -half_w(y) * 0.985 if x0 is None else max(x0, -half_w(y) * 0.985); b = min(x1, half_w(y) * 0.985); return a, b
    bm = bmesh.new(); vs = []
    for y in ys:
        a, b = xr(y); row = []
        for u in us:
            x = a + (b - a) * u
            lumps = (noise.fractal(Vector((x / 3.0, y / 3.0, 9.1)), 0.5, 2.0, 3) + 0.4) * lump
            sf = ((x - SEAM_X) / 4.5) % 1.0; lumps += 0.12 * math.exp(-((min(sf, 1 - sf)) * 4.5 / 0.35) ** 2)   # raised overlap ridge at each strip seam
            tz = ice_z(x, y); g = bed(x, y)
            zz = max(tz + lift + lumps, g + 0.08) if ice_th(x, y) > 0.05 else g + 0.08
            row.append(bm.verts.new((x, y, zz)))
        vs.append(row)
    for j in range(len(ys) - 1):
        for i in range(len(us) - 1):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    o = T.mesh_obj(name, bm, fleece_mat(name + '_mat', grime), smooth=True)
    o.modifiers.new('t', 'SOLIDIFY').thickness = 0.06
    if cut_caves: cut(o)
    return o

CUTTERS = []
def cave_cutter(cx, name):
    """Invisible tube that bores the cave into the ice (and the fleece). Tilted with the bed."""
    pitch = math.atan(BED_SLOPE)
    c = T.cyl(name, CAVE_R, CAVE_R, CAVE_LEN + 8, (0, 0, 0), None, seg=40)
    y_mid = SNOUT_Y - 4 + (CAVE_LEN + 8) / 2
    c.rotation_euler = (rad(90) + pitch, 0, 0)
    c.location = (cx, y_mid, bed(cx, y_mid) + 1.0)
    c.hide_render = True; c.display_type = 'WIRE'
    CUTTERS.append(c); return c

def cut(o):
    for c in CUTTERS:
        b = o.modifiers.new('cave_' + c.name, 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = c; b.solver = 'EXACT'
    return o

def cave(cx, name, lights=True):
    """Tunnel interior: glowing blue ice shell (inside faces), wooden plank floor on the bed, lamps along the roof."""
    pitch = math.atan(BED_SLOPE); root = bpy.data.objects.new(name, None); T.link(root)
    y0 = SNOUT_Y - 1.5; root.location = (cx, y0, bed(cx, y0) + 1.0); root.rotation_euler = (pitch, 0, 0)
    L = CAVE_LEN / math.cos(pitch)
    bm = bmesh.new(); segs, rings = 36, 40
    vs = []
    for j in range(rings + 1):
        yy = L * j / rings; row = []
        for i in range(segs):
            a = math.tau * i / segs
            wob = noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, yy / 2.5))) * 0.22
            r = CAVE_R * 0.985 + wob
            row.append(bm.verts.new((math.cos(a) * r, yy, math.sin(a) * r)))
        vs.append(row)
    for j in range(rings):
        for i in range(segs):
            bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][(i + 1) % segs], vs[j][(i + 1) % segs]))
    cap = bm.faces.new(vs[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.normal_flip()
    shell = T.mesh_obj(name + '_shell', bm, cave_ice_mat(), smooth=True); shell.parent = root
    floor = T.box(name + '_floor', (2.6, L, 0.12), (0, L / 2, -0.98), T.pbr('planks', 'wooden_planks', scale=1.2, rough=0.8)); floor.parent = root
    wood = T.pbr('portal_wood', 'wood_planks_grey', scale=1.0, rough=0.85, tint=(0.7, 0.5, 0.32))
    for sx in (-1, 1):
        T.box(name + f'_jamb{sx}', (0.35, 0.35, 3.6), (sx * 1.5, 0.2, -0.2), wood).parent = root
    T.box(name + '_lintel', (3.6, 0.4, 0.4), (0, 0.2, 1.7), wood).parent = root
    if lights:
        for k in range(1, 6):
            yy = L * k / 6
            d = bpy.data.lights.new(f'{name}_lamp{k}', 'POINT'); d.energy = 260; d.color = (0.75, 0.9, 1.0); d.shadow_soft_size = 0.4
            o = bpy.data.objects.new(f'{name}_lamp{k}', d); T.link(o); o.parent = root; o.location = (0, yy, CAVE_R * 0.75)
    return root

# ---------------------------------------------------------------- buildings + props
def plaster(name, tint): return T.pbr(name, 'plastered_wall_04', scale=3, rough=0.85, tint=tint)

def hotel(name, loc, wall_tint, shutter_rgb, balcony=False, rot=0.0):
    """3-storey Alpine hotel: plaster walls, dark tile roof (no snow: summer), coloured shutters beside every window."""
    x, y = loc; z = min(bed(x + dx, y + dy) for dx in (-8, 8) for dy in (-6, 6))
    roof = T.pbr('roof_' + name, 'roof_tiles_14', scale=2.5, rough=0.7, tint=(0.75, 0.62, 0.55))
    root = T.house(name, 15, 11, 10, (x, y, z), rot, plaster('wall_' + name, wall_tint), roof, snowy=False, windows_lit=False)
    sm = T.toon('shutter_' + name, shutter_rgb)
    for ch in list(root.children):
        if '_wf' in ch.name:
            for s in (-1, 1):
                sh = T.box(ch.name + f'_sh{s}', (0.5, 0.08, 1.45), (ch.location.x + s * 0.85, ch.location.y - 0.06, ch.location.z), sm); sh.parent = root
        if '_ws' in ch.name: ch.data.materials[0] = T.pbr('sill', 'wood_planks_grey', scale=1, rough=0.8)
    # wooden base band + flower boxes (Alpine detail)
    wood = T.pbr('wood_' + name, 'wood_planks_grey', scale=1.5, rough=0.8, tint=(0.75, 0.55, 0.35))
    band = T.box(name + '_band', (15.15, 11.15, 0.35), (0, 0, 3.4), wood); band.parent = root
    if balcony:
        deck = T.box(name + '_deck', (9.0, 2.2, 0.25), (0, -6.6, 4.4), wood); deck.parent = root
        for k in range(19):
            T.box(name + f'_bal{k}', (0.09, 0.09, 1.0), (-4.4 + k * 0.49, -7.6, 5.0), wood).parent = root
        T.box(name + '_rail', (9.0, 0.14, 0.12), (0, -7.6, 5.5), wood).parent = root
        for sx in (-4.3, 4.3):
            T.box(name + f'_post{sx}', (0.2, 0.2, 4.4), (sx, -7.55, 2.2), wood).parent = root
        T.box(name + '_baldoor', (1.4, 0.2, 2.3), (0, -5.55, 5.7), T.pbr('door_' + name, 'coated_pine', scale=2, tint=shutter_rgb)).parent = root
    return root

def num_sign(name, text, loc, rot_z=0.0, size=1.0, board=(0.97, 0.96, 0.92), ink=(0.05, 0.05, 0.06), post=True):
    """Wooden post + painted board with ONE number (the only writing allowed). Board faces -Y before rot_z."""
    root = bpy.data.objects.new(name, None); T.link(root)
    wood = T.pbr('signwood', 'wood_planks_grey', scale=1, rough=0.8, tint=(0.7, 0.52, 0.35))
    if post: T.box(name + '_post', (0.12 * size, 0.12 * size, 1.6 * size), (0, 0.05, 0.8 * size), wood).parent = root
    b = T.box(name + '_board', (1.0 * size, 0.06 * size, 0.7 * size), (0, 0, (1.6 if post else 0.35) * size), T.toon('board_' + name, board)); b.parent = root
    T.outline(b, 0.02 * size)
    cu = bpy.data.curves.new(name + '_txt', 'FONT'); cu.body = text; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 0.55 * size; cu.extrude = 0.01
    try:
        cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    except Exception: pass
    t = bpy.data.objects.new(name + '_num', cu); T.link(t); t.parent = root
    t.data.materials.append(T.toon('num_ink', ink)); t.location = (0, -0.04 * size, (1.6 if post else 0.35) * size); t.rotation_euler = (rad(90), 0, 0)
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    return root

def boardwalk(name, a, b, width=1.6):
    """Plank walkway on posts from point a to b (xy), following the ground."""
    wood = T.pbr('walk_wood', 'wood_planks_grey', scale=1.2, rough=0.85, tint=(0.8, 0.62, 0.42))
    A_, B_ = Vector(a), Vector(b); d = (B_ - A_); n = max(1, int(d.length / 1.2)); ang = math.atan2(d.x, d.y)
    root = bpy.data.objects.new(name, None); T.link(root)
    for i in range(n):
        p = A_.lerp(B_, (i + 0.5) / n); z = bed(p.x, p.y) + 0.35
        pl = T.box(f'{name}_p{i}', (width, 1.1, 0.08), (p.x, p.y, z), wood, rot=(0, 0, -ang)); pl.parent = root
        if i % 3 == 0:
            for s in (-1, 1):
                q = p + Vector((math.cos(ang), -math.sin(ang))) * s * width * 0.45
                T.box(f'{name}_l{i}{s}', (0.12, 0.12, 0.7), (q.x, q.y, z - 0.33), wood).parent = root
    return root

def gravel_road(pts, width=5.0, name='road'):
    mat = T.pbr('gravel', rgb=(0.3, 0.28, 0.25), rough=0.95)
    bm = bmesh.new(); dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int((Vector(b) - Vector(a)).length / 2))
        for i in range(n): dense.append(Vector(a).lerp(Vector(b), i / n))
    dense.append(Vector(pts[-1])); rows = []
    for i, p in enumerate(dense):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]; side = Vector((-q.y, q.x)).normalized() * width / 2
        rows.append([bm.verts.new(((p + side * s).x, (p + side * s).y, bed(*(p + side * s)) + 0.07)) for s in (-1, 1)])
    for a, b in zip(rows[:-1], rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    return T.mesh_obj(name, bm, mat)

def summer_pine_mesh():
    """Spruce without snow caps, built along +Y (for hair particles, GLOB_Z)."""
    if 'pine_summer' in bpy.data.meshes: return bpy.data.meshes['pine_summer']
    bm = bmesh.new()
    def cone(r1, r2, d, z, segs, mi):
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=d)
        bmesh.ops.translate(bm, vec=(0, 0, z), verts=g['verts'])
        for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mi
    cone(0.3, 0.2, 2.4, 1.0, 8, 0)
    for r, z in [(2.5, 3.2), (2.0, 5.2), (1.4, 7.0), (0.75, 8.5)]: cone(r, 0.0, 3.4, z, 10, 1)
    me_up = bpy.data.meshes.new('pine_summer_up'); bm2 = bm.copy(); bm2.to_mesh(me_up); bm2.free()
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rad(-90), 3, 'X'))
    me = bpy.data.meshes.new('pine_summer'); bm.to_mesh(me); bm.free()
    for mm in (me, me_up):
        mm.materials.append(T.pbr('bark', rgb=(0.25, 0.16, 0.1))); mm.materials.append(T.pbr('spruce_summer', rgb=(0.08, 0.24, 0.1), rough=0.85))
    return me

def pines(ter, count=5000, keep_out=()):
    """Summer spruces on the lower valley walls and the meadow edges (particles; use near_pines() close to the camera)."""
    me = summer_pine_mesh(); proto = bpy.data.objects.new('pine_proto', me); T.link(proto); proto.location = (0, 0, -3000)
    vg = ter.vertex_groups.new(name='trees')
    for v in ter.data.vertices:
        x, y, z = v.co; ok = 3 < z < 260 and v.normal.z > 0.6 and abs(x) > 80 and all((Vector((x, y)) - Vector(c)).length > r for c, r in keep_out)
        if ok and noise.fractal(Vector((x / 200, y / 200, 4.2)), 0.5, 2, 3) > -0.15: vg.add([v.index], 1.0, 'REPLACE')
    ps = ter.modifiers.new('forest', 'PARTICLE_SYSTEM').particle_system; st = ps.settings
    st.type = 'HAIR'; st.use_advanced_hair = True; st.count = count; st.hair_length = 1.0; st.render_type = 'OBJECT'; st.instance_object = proto
    st.particle_size = 1.3; st.size_random = 0.45; st.use_rotations = True; st.rotation_mode = 'GLOB_Z'; st.emit_from = 'FACE'; st.use_emit_random = True
    ps.vertex_group_density = 'trees'; ps.seed = 4
    return ps

def near_pines(points, seed=1):
    summer_pine_mesh(); me = bpy.data.meshes['pine_summer_up']; rnd = random.Random(seed); out = []
    for k, p in enumerate(points):
        sc = rnd.uniform(0.7, 1.3); o = bpy.data.objects.new(f'npine{k}', me); T.link(o)
        o.location = (p[0], p[1], bed(p[0], p[1]) - 0.3); o.scale = (sc, sc, sc * rnd.uniform(0.9, 1.2)); o.rotation_euler = (0, 0, rnd.uniform(0, 6.3)); out.append(o)
    return out

def sandbags(points, name='sb'):
    """Grey sandbags weighing down the fleece edge (real detail). points: (x, y) on the fleece."""
    mat = T.pbr('sandbag', rgb=(0.55, 0.52, 0.46), rough=0.95); out = []
    for k, (x, y) in enumerate(points):
        z = ice_z(x, y) + 0.32 if ice_th(x, y) > 0.05 else bed(x, y) + 0.2
        o = T.sphere(f'{name}{k}', 0.32, (x, y, z), mat, scale=(1.2, 0.8, 0.45)); o.rotation_euler = (0, 0, random.Random(k).uniform(0, 3)); out.append(o)
    return out

def boulders(n=40, seed=6):
    rk = T.pbr('boulder', 'rock_face_03', scale=2, rough=0.9); rnd = random.Random(seed); out = []
    for k in range(n):
        x = rnd.uniform(-100, 100); y = rnd.uniform(-160, -6)
        if abs(x) < 8 or (abs(abs(x) - 30) < 12 and -54 < y < -28): continue
        r = rnd.uniform(0.3, 1.4); o = T.sphere(f'boulder{k}', r, (x, y, bed(x, y) + r * 0.15), rk, scale=(1.3, 1.0, 0.7), seg=12, ring=8)
        o.rotation_euler = (rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 6)); out.append(o)
    return out

def surf_z(x, y, names=('Fleece', 'Glacier', 'Terrain', 'Laid', 'Strip', 'road', 'her_walk', 'his_walk'), top=600.0):
    """Exact top surface under (x, y) among the named set objects (prefix match), from the EVALUATED meshes
    (booleans, solidify), so feet and props sit on what is really rendered. Characters and loose props are ignored."""
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; o = Vector((x, y, top))
    for _ in range(40):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not ok: return bed(x, y)
        if ob.name.startswith(names) and not ob.hide_render: return loc.z
        o = loc - Vector((0, 0, 0.002))
    return bed(x, y)

# ---------------------------------------------------------------- cast (fixed: never change their look)
def head_cap(t, part, rgb, c=0.6, sz=0.56, R=1.03, back=0.0, tilt=0.0):
    """A cap (beanie / slicked hair) that sits ABOVE the brows, so the eyes and brows always show (the toolkit's hat= and hair=
    looks cover the eyes). Named '<name>_hat*' / '<name>_hair*' so neck_rig() carries it with the head."""
    r = t.r; m = T.toon(t.name + part + '_m', rgb)
    o = T.sphere(t.name + part, r * R, (0, back * r, t.head_z + c * r), m, scale=(1.0, 1.0, sz)); o.rotation_euler = (rad(tilt), 0, 0)
    o.parent = t.root; T.outline(o, 0.016 * t.h); return o

def owner():
    """The hotel owner (hero): slim woman, red knit bobble hat, red puffer coat, mustard-yellow scarf. Identifying colour: red."""
    t = T.character('owner', h=1.62, body=(0.86, 0.1, 0.09), belly=0.95, scarf=(0.95, 0.72, 0.15))
    head_cap(t, '_hat', (0.86, 0.1, 0.09), c=0.6, sz=0.58)
    cuff = T.sphere(t.name + '_hatcuff', t.r * 1.05, (0, 0, t.head_z + 0.52 * t.r), T.toon('owner_cuff', (0.7, 0.06, 0.06)), scale=(1.0, 1.0, 0.2)); cuff.parent = t.root
    bob = T.sphere(t.name + '_bob', t.r * 0.24, (0, 0.02, t.head_z + 1.18 * t.r), T.toon('owner_bobm', (0.97, 0.97, 0.95))); bob.parent = t.root; T.outline(bob, 0.012 * t.h)
    return t

def rival():
    """The rival hotel owner: tall, round belly, slicked-back black hair, big black moustache, purple suit. Identifying colour: purple."""
    t = T.character('rival', h=1.95, body=(0.45, 0.16, 0.66), belly=1.25, moustache=(0.03, 0.03, 0.03))
    head_cap(t, '_hair', (0.03, 0.03, 0.03), c=0.5, sz=0.62, back=0.12, tilt=-10)
    sh = T.tube(t.name + '_hairshine', [t.surf(u, 0.86 + 0.06 * math.sin(math.pi * (u + 0.4) / 0.8), 0.02 * t.r) for u in (-0.4, -0.2, 0.0, 0.2, 0.4)], t.r * 0.03, T.toon('rival_shine', (0.55, 0.58, 0.7)), t.root)
    return t

def tourist(i):
    """Tourists: bright summer jackets, each with one distinct detail and a different height (toolkit townsperson)."""
    return T.townsperson(i, seed=21)

# ---------------------------------------------------------------- the whole world
def build(sun_energy=4.2, forest=True, hotels=True, near_trees=True, caves=True, fleece_on=True, far=True):
    """Everything every shot shares. Returns dict of handles."""
    T.set_ground(ground_fn)
    T.airy(start=900.0, full=6500.0, mix=0.5)
    T.sky(elev=SUN_ELEV, azim=SUN_AZIM, strength=0.5)
    sun = T.sun(elev=SUN_ELEV, azim=SUN_AZIM, energy=sun_energy, color=(1.0, 0.93, 0.82))
    ter = T.terrain(size_x=1200, y0=-420, y1=900, step=4, mat=land_mat())
    if far: T.peaks(step=60, inner=(-590, 590, -410, 890), outer=(-6000, 6000, -4000, 7000), mat=land_mat())
    H = dict(sun=sun, terrain=ter)
    cave_cutter(HER_CAVE_X, 'cut_her'); cave_cutter(HIS_CAVE_X, 'cut_his')
    H['glacier'] = cut(glacier())
    if fleece_on:
        H['fleece'] = fleece()
        sandbags([(SEAM_X - 0.5, y) for y in (2, 9, 16, 24, 33, 44, 56, 70, 86)] + [(x, SNOUT_Y - 3.1) for x in (-45, -38, -31, -11, -5)], 'sb')
    if caves:
        H['her_cave'] = cave(HER_CAVE_X, 'her_cave'); H['his_cave'] = cave(HIS_CAVE_X, 'his_cave')
    if hotels:
        H['her_hotel'] = hotel('her_hotel', HER_HOTEL, (1.0, 0.95, 0.82), (0.82, 0.1, 0.08))
        H['his_hotel'] = hotel('his_hotel', HIS_HOTEL, (0.86, 0.8, 0.95), (0.42, 0.16, 0.62), balcony=True)
        gravel_road([(0, -420), (0, -120), (0, -60), (0, -22)], width=4.2)
        boardwalk('her_walk', (HER_HOTEL[0] + 4, HER_HOTEL[1] + 6), (HER_CAVE_X, SNOUT_Y - 4.5))
        boardwalk('his_walk', (HIS_HOTEL[0] - 4, HIS_HOTEL[1] + 6), (HIS_CAVE_X, SNOUT_Y - 4.5))
    boulders()
    if forest: pines(ter, keep_out=[((0, 0), 120)])
    if near_trees: near_pines([(-62, -70), (-70, -52), (-58, -95), (66, -66), (72, -88), (58, -110), (-84, -30), (86, -36)])
    return H
