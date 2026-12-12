"""Story builders for quarter 4 (shots 10-11) of "The Glacier That Wears A Blanket". Imports world.py; never edits it.
Shot 10: crevasse cross-section at the seam (melting bare-ice layer, protected ice under the fleece, sun beams, drips,
puddles, warm-air lines). Shot 11: the rival's part-laid fleece, needle + thread, blanket rolls, sweat drops, rebuilt
cave frame, mud patch."""
import math, random
import bpy, bmesh
from mathutils import Vector, noise
import world as W
T = W.T
rad = math.radians

def sstep(a, b, x):
    u = max(0.0, min(1.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)

def add_cut(obj, cutter, solver='EXACT'):
    b = obj.modifiers.new('cut_' + cutter.name, 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cutter; b.solver = solver
    return b

def cut_caves_safe(o):
    """world.cut() for a strip that spans a whole cave tunnel: plain EXACT returns an EMPTY mesh there (world bug, worked
    around here); self-intersection + hole-tolerant mode keeps it."""
    for c in W.CUTTERS:
        b = o.modifiers.new('cave_' + c.name, 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = c; b.solver = 'EXACT'
        b.use_self = True; b.use_hole_tolerant = True
    return o

# ---------------------------------------------------------------- shot 10: the crevasse cross-section
def trench(yw, width=10.0, depth=4.5, x0=-16.0, x1=16.0, objs=()):
    """A crevasse cut across the seam: its far wall (plane y = yw, facing -Y) is the cross-section. Returns (cutter, floor z)."""
    zf = W.ice_z(0.0, yw) - depth; ztop = max(W.ice_z(x, yw) for x in (x0, 0.0, x1)) + 10.0
    c = T.box('trench_cut', (x1 - x0, width, ztop - zf), ((x0 + x1) / 2, yw - width / 2, (ztop + zf) / 2))
    c.hide_render = True; c.display_type = 'WIRE'
    for o in objs: add_cut(o, c)
    # the glacier is an open sheet, so the cut leaves a hole down to the meadow: give the crevasse an ice floor
    fl = T.box('trench_floor', (x1 - x0 + 0.4, width + 0.4, 0.3), ((x0 + x1) / 2, yw - width / 2, zf - 0.15), floor_mat())
    return c, zf

def floor_mat():
    if 'crev_floor' in bpy.data.materials: return bpy.data.materials['crev_floor']
    m = bpy.data.materials.new('crev_floor'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.8; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.3; e[0].color = (0.06, 0.26, 0.5, 1); e[1].position = 0.75; e[1].color = (0.3, 0.55, 0.75, 1)
    L.new(nz.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p)
    return m

def strata_mat():
    """The cut ice wall: glossy blue ice with horizontal yearly layers, darker deeper down, air-bubble speckle."""
    if 'strata' in bpy.data.materials: return bpy.data.materials['strata']
    m = bpy.data.materials.new('strata'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.18; p.inputs['Coat Weight'].default_value = 0.4
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.05, 0.4, 1.5); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wav = N.new('ShaderNodeTexNoise'); wav.inputs['Scale'].default_value = 1.0; wav.inputs['Detail'].default_value = 4; L.new(mp.outputs['Vector'], wav.inputs['Vector'])
    br = N.new('ShaderNodeMapRange'); br.inputs['From Min'].default_value = 0.5; br.inputs['From Max'].default_value = 0.68; L.new(wav.outputs['Fac'], br.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.02, 0.16, 0.42, 1); e[1].position = 1.0; e[1].color = (0.16, 0.42, 0.7, 1)
    hz = N.new('ShaderNodeTexNoise'); hz.inputs['Scale'].default_value = 0.35; hz.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], hz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; mx.inputs['Factor'].default_value = 0.35; L.new(br.outputs[0], mx.inputs[2]); L.new(hz.outputs['Fac'], mx.inputs[3])
    L.new(mx.outputs[0], ramp.inputs['Fac'])
    bf = N.new('ShaderNodeMath'); bf.operation = 'MULTIPLY'; L.new(br.outputs[0], bf.inputs[0]); bf.inputs[1].default_value = 0.5
    band = N.new('ShaderNodeMix'); band.data_type = 'RGBA'; band.blend_type = 'SCREEN'; L.new(bf.outputs[0], band.inputs['Factor'])
    L.new(ramp.outputs['Color'], band.inputs[6]); band.inputs[7].default_value = (0.25, 0.45, 0.62, 1)
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; L.new(br.outputs[0], em.inputs[0]); em.inputs[1].default_value = 0.0
    L.new(band.outputs[2], p.inputs['Base Color']); L.new(band.outputs[2], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 0.18 * T.gain()
    bub = N.new('ShaderNodeTexVoronoi'); bub.inputs['Scale'].default_value = 6.0; L.new(tc.outputs['Object'], bub.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; L.new(bub.outputs['Distance'], bump.inputs['Height']); L.new(bump.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p)
    return m

def section_wall(yw, zf, x0=-16.0, x1=16.0, step=0.25, top_fn=None):
    """Overlay on the crevasse's far wall (1 cm in front of it): strata ice from the floor up to the glacier top."""
    bm = bmesh.new(); cols = []
    n = int(round((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; zt = top_fn(x)
        cols.append((bm.verts.new((x, yw - 0.012, zf - 0.05)), bm.verts.new((x, yw - 0.012, zt - 0.01))))
    for a, b in zip(cols[:-1], cols[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
    return T.mesh_obj('section_wall', bm, strata_mat(), smooth=True)

def melt_slab(yw, base_fn, h0=0.75, x0=None, x1=None, y1=None, step=0.25, name='melt_slab'):
    """The bare-ice layer that melts away right of the seam (shape key 'melt' 0 -> 1 lowers it to the glacier surface).
    Vertical faces at the seam and at the crevasse wall make the cross-section; it tapers to nothing far away.
    Returns (obj, shape key block, prof(x, y) -> thickness at full)."""
    x0 = W.SEAM_X + 0.02 if x0 is None else x0; x1 = W.SEAM_X + 15.0 if x1 is None else x1; y1 = yw + 22.0 if y1 is None else y1
    def prof(x, y): return h0 * (1 - sstep(x1 - 6.0, x1, x)) * (1 - sstep(y1 - 9.0, y1, y))
    xs = [x0 + (x1 - x0) * i / int((x1 - x0) / step) for i in range(int((x1 - x0) / step) + 1)]
    ys = [yw - 0.012] + [yw + 0.03 + (y1 - yw - 0.03) * j / int((y1 - yw) / step) for j in range(int((y1 - yw) / step) + 1)]
    bm = bmesh.new(); grid = []; zb, zm = [], []
    for y in ys:
        row = []
        for x in xs:
            b = base_fn(x, max(y, yw + 0.03)); h = prof(x, max(y, yw + 0.03))
            row.append(bm.verts.new((x, y, b + h + 0.012))); zb.append(b + h + 0.012); zm.append(b + 0.012 + 0.04 * h / h0)
        grid.append(row)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1): bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    # skirts: front (crevasse wall) and left (seam), down just below the glacier top
    front = [bm.verts.new((x, ys[0], base_fn(x, yw + 0.03) - 0.06)) for x in xs]
    for i in range(len(xs) - 1): bm.faces.new((front[i], front[i + 1], grid[0][i + 1], grid[0][i]))
    left = [bm.verts.new((xs[0], y, base_fn(xs[0], max(y, yw + 0.03)) - 0.06)) for y in ys]
    for j in range(len(ys) - 1): bm.faces.new((left[j + 1], left[j], grid[j][0], grid[j + 1][0]))
    nsk = len(front) + len(left); sk_z = [v.co.z for v in front] + [v.co.z for v in left]
    o = T.mesh_obj(name, bm, W.ice_mat(), smooth=True)
    o.shape_key_add(name='Basis'); k = o.shape_key_add(name='melt', from_mix=False)
    for i, z in enumerate(zm): k.data[i].co.z = z
    return o, k, prof

def fill_strip(name, pts_lo, pts_hi, mat):
    """Vertical ribbon between two point lists (same length)."""
    bm = bmesh.new(); lo = [bm.verts.new(p) for p in pts_lo]; hi = [bm.verts.new(p) for p in pts_hi]
    for i in range(len(lo) - 1): bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
    return T.mesh_obj(name, bm, mat, smooth=True)

def puddle_mat():
    if 'puddle' in bpy.data.materials: return bpy.data.materials['puddle']
    m = bpy.data.materials.new('puddle'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (0.06, 0.22, 0.38, 1); p.inputs['Roughness'].default_value = 0.03
    p.inputs['Coat Weight'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 1.4
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.06; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p)
    return m

def drop_mat():
    """Cartoon water drop: light blue, glossy, a little self-light so it reads against the ice; thin ink."""
    if 'drop' in bpy.data.materials: return bpy.data.materials['drop']
    m = bpy.data.materials.new('drop'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.45, 0.78, 1.0, 1); p.inputs['Roughness'].default_value = 0.05
    p.inputs['Emission Color'].default_value = (0.45, 0.78, 1.0, 1); p.inputs['Emission Strength'].default_value = 0.6 * T.gain()
    p.inputs['Coat Weight'].default_value = 1.0
    return m

def drop(name, r=0.05, mat=None, ink=True):
    """Teardrop (point up), origin at its round bottom's centre."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        if z > 0: s = (1 - z) ** 1.3; v.co.x *= s; v.co.y *= s; v.co.z = z * 2.1
    bmesh.ops.scale(bm, vec=(r, r, r), verts=bm.verts)
    o = T.mesh_obj(name, bm, mat or drop_mat(), smooth=True)
    if ink: T.outline(o, r * 0.18)
    return o

def heat_mat():
    """Warm-air line: soft orange glow, semi-transparent, camera only."""
    if 'heatline' in bpy.data.materials: return bpy.data.materials['heatline']
    m = bpy.data.materials.new('heatline'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (1.0, 0.3, 0.06, 1)
    e.inputs['Strength'].default_value = 2.2 * T.gain(); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    mx.inputs['Fac'].default_value = 0.78; L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m

def wavy(name, n=22, r=0.035):
    o = T.tube(name, [(i * 0.1, 0, 0) for i in range(n)], r, heat_mat()); o.data.splines[0].order_u = 4
    T.camera_only(o); return o

def key_wavy(o, f, pts):
    T.set_tube(o, pts)
    for i in range(len(o.data.splines[0].points)): o.data.keyframe_insert(f'splines[0].points[{i}].co', frame=f)

def key_scale(o, f, s):
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s; o.keyframe_insert('scale', frame=f)

def key_amt(mat, f, v, node='AMT'):
    T.key_node(mat, node, 1, v, f)

# ---------------------------------------------------------------- shot 11: the rival's sewing kit
def needle(name='needle', L=0.32):
    """Big steel sewing needle along local -Y (point at -Y end), eye at the origin end."""
    root = bpy.data.objects.new(name, None); T.link(root)
    steel = T.pbr('needle_steel', rgb=(0.85, 0.86, 0.9), rough=0.15, metal=1.0)
    sh = T.cyl(name + '_shaft', 0.015, 0.002, L, (0, -L / 2, 0), steel, seg=12, rot=(rad(90), 0, 0)); sh.parent = root
    bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=16, radius=0.012)
    eye = T.tube(name + '_eye', [(0.012 * math.cos(a), 0.012 + 0.014 * math.sin(a) * 0, 0.012 * math.sin(a)) for a in [i * math.tau / 10 for i in range(11)]],
                 0.003, steel, root); bm.free()
    T.outline(sh, 0.004)
    return root

def roll(name, a, b, r=0.34, mat=None):
    """A rolled-up fleece blanket lying from point a to point b (its axis), spiral lines on both ends."""
    a, b = Vector(a), Vector(b); L = (b - a).length; mat = mat or W.fleece_mat('RivalRolls_mat')
    o = T.cyl(name, r, r, L, (a + b) / 2, mat, seg=40); o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    o.modifiers.new('bev', 'BEVEL').width = 0.04
    lm = T.toon('roll_line', (0.5, 0.5, 0.53))
    for sgn in (1, -1):
        T.tube(f'{name}_spiral{sgn}', [(math.cos(t) * r * 0.93 * t / 13.5, math.sin(t) * r * 0.93 * t / 13.5, sgn * (L / 2 + 0.004)) for t in [i * 0.5 for i in range(28)]],
               0.009, lm, o)
    return o

def mud_mat():
    if 'mud' in bpy.data.materials: return bpy.data.materials['mud']
    m = bpy.data.materials.new('mud'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.3; e[0].color = (0.27, 0.17, 0.09, 1); e[1].position = 0.75; e[1].color = (0.42, 0.29, 0.17, 1); L.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    wet = N.new('ShaderNodeMapRange'); wet.inputs['From Min'].default_value = 0.45; wet.inputs['From Max'].default_value = 0.5
    wet.inputs['To Min'].default_value = 0.08; wet.inputs['To Max'].default_value = 0.75; L.new(nz.outputs['Fac'], wet.inputs['Value']); L.new(wet.outputs[0], p.inputs['Roughness'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p)
    return m

def mud_patch(cx, cy, rx=5.5, ry=3.2, name='mud', names=('Terrain',)):
    """Muddy brown patch on the meadow below a cave mouth, draped on the real ground (ray cast), lumpy edge."""
    bm = bmesh.new(); rings, segs = 8, 40; centre = bm.verts.new((cx, cy, W.surf_z(cx, cy, names=names) + 0.04)); vs = []
    for j in range(1, rings + 1):
        row = []
        for i in range(segs):
            a = math.tau * i / segs; edge = 1.0 + 0.22 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 4.4)))
            rr = j / rings * edge; x = cx + math.cos(a) * rx * rr; y = cy + math.sin(a) * ry * rr
            row.append(bm.verts.new((x, y, W.surf_z(x, y, names=names) + 0.04 - 0.02 * (j / rings))))
        vs.append(row)
    for i in range(segs): bm.faces.new((centre, vs[0][i], vs[0][(i + 1) % segs]))
    for j in range(rings - 1):
        for i in range(segs): bm.faces.new((vs[j][i], vs[j][(i + 1) % segs], vs[j + 1][(i + 1) % segs], vs[j + 1][i]))
    bm.normal_update()
    for fc in bm.faces:                                 # consistent upward normals (the centre fan was flipped: black blot)
        if fc.normal.z < 0: fc.normal_flip()
    return T.mesh_obj(name, bm, mud_mat(), smooth=True)

def new_frame(cx, name='newframe'):
    """The rebuilt timber door frame of his cave: fresh pale pine, just in front of the old one (same placement rules)."""
    pitch = math.atan(W.BED_SLOPE); root = bpy.data.objects.new(name, None); T.link(root)
    y0 = W.SNOUT_Y - 1.5; root.location = (cx, y0, W.bed(cx, y0) + 1.0); root.rotation_euler = (pitch, 0, 0)
    pine = T.pbr('newpine', 'wood_planks_grey', scale=1.0, rough=0.7, tint=(1.15, 0.92, 0.62))
    for sx in (-1, 1):
        T.box(name + f'_jamb{sx}', (0.46, 0.44, 3.72), (sx * 1.5, 0.08, -0.2), pine).parent = root
        T.box(name + f'_brace{sx}', (0.16, 0.16, 1.4), (sx * 1.05, 0.0, 1.15), pine, rot=(0, rad(sx * 45), 0)).parent = root
    T.box(name + '_lintel', (3.95, 0.48, 0.5), (0, 0.08, 1.7), pine).parent = root
    return root

def sweat_drops(name, n=4):
    return [drop(f'{name}{k}', r=0.035) for k in range(n)]


def step_jumps(objs, jump=0.25):
    """At 24 real fps render_anim inserts in-betweens between every key. Where an object respawns (a drop jumping back to
    its lip, a stitch or tourist popping in/out, a parked line jumping in), make that key CONSTANT so the in-between holds
    instead of sliding through the jump. Works on object and object-data (curve point) actions."""
    def fcs(idb):
        ad = getattr(idb, 'animation_data', None)
        if not ad or not ad.action: return []
        out = []
        for layer in getattr(ad.action, 'layers', []):
            for st in layer.strips:
                for cb in getattr(st, 'channelbags', []): out += list(cb.fcurves)
        return out
    for o in objs:
        for fc in fcs(o) + (fcs(o.data) if o.data is not None else []):
            kp = fc.keyframe_points
            for a, b in zip(kp[:-1], kp[1:]):
                d = b.co[1] - a.co[1]
                if fc.data_path == 'scale' and abs(d) > 0.3: a.interpolation = 'CONSTANT'
                elif fc.data_path == 'location' and abs(d) > jump and (fc.array_index != 2 or d > 0): a.interpolation = 'CONSTANT'
                elif 'points' in fc.data_path and abs(d) > 2.0: a.interpolation = 'CONSTANT'
