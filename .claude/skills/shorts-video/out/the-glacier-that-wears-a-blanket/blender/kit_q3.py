"""Story builders for quarter 3 (shots 7-9) of "The Glacier That Wears A Blanket".
Only story props, fx and acting helpers; the world and the cast come from world.py (never copied or edited here)."""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import world as W
T = W.T
rad = math.radians
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


# ---------------------------------------------------------------- small helpers
def L2W(root, p):
    """Cave-local point -> world (cave roots are pitched with the bed)."""
    return root.matrix_world @ Vector(p)


def key_obj(o, f, loc=True, rot=True, scale=False):
    if loc: o.keyframe_insert('location', frame=f)
    if rot: o.keyframe_insert('rotation_euler', frame=f)
    if scale: o.keyframe_insert('scale', frame=f)


def hide_key(o, f, hidden):
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = hidden; ob.keyframe_insert('hide_render', frame=f)
        ob.hide_viewport = hidden; ob.keyframe_insert('hide_viewport', frame=f)


def const_keys(o):
    """Constant interpolation on an object's hide keys (so smooth_keys never fades a pop)."""
    ad = o.animation_data
    if not ad or not ad.action: return
    for layer in getattr(ad.action, 'layers', []):
        for st in layer.strips:
            for cb in getattr(st, 'channelbags', []):
                for fc in cb.fcurves:
                    if fc.data_path.startswith('hide'):
                        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def fix_tourist_hat(t):
    """The toolkit's hat= look sits over the eyes; lift it into a knit beanie above the brows (parts must fit)."""
    hat = bpy.data.objects.get(t.name + '_hat'); bob = bpy.data.objects.get(t.name + '_bob')
    if hat is None: return t
    hat.location = (0, 0.02 * t.r, t.head_z + 0.6 * t.r); hat.scale = (1.0, 1.0, 0.56)
    if bob is not None: bob.location = (0, 0.02 * t.r, t.head_z + 1.17 * t.r)
    return t


def text_obj(name, text, size, mat, parent=None):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = size; cu.extrude = 0.004
    try: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new(name, cu); T.link(o); o.data.materials.append(mat)
    if parent: o.parent = parent
    return o


# ---------------------------------------------------------------- shot 7: her perfect cave
def lantern(name='lantern'):
    """Hand lantern: black frame, warm glowing glass, wire handle. Origin = top of the handle (hang it from a hand)."""
    root = bpy.data.objects.new(name, None); T.link(root)
    blk = T.toon('limb', T.BLACK)
    glass = T.glow(name + '_glass', (1.0, 0.72, 0.34), 3.2)
    g = T.cyl(name + '_g', 0.055, 0.055, 0.13, (0, 0, -0.16), glass, seg=16); g.parent = root
    for k, z in enumerate((-0.085, -0.235)):
        c = T.cyl(f'{name}_cap{k}', 0.07, 0.065, 0.03, (0, 0, z), blk, seg=16); c.parent = root
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        T.cyl(f'{name}_bar{k}', 0.007, 0.007, 0.15, (0.056 * math.cos(a), 0.056 * math.sin(a), -0.16), blk, seg=6).parent = root
    T.tube(name + '_handle', [(-0.05, 0, -0.075), (0, 0, 0.03), (0.05, 0, -0.075)], 0.006, blk, root)
    d = bpy.data.lights.new(name + '_light', 'POINT'); d.energy = 22; d.color = (1.0, 0.72, 0.42); d.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(name + '_light', d); T.link(lo); lo.parent = root; lo.location = (0, 0, -0.16)
    return root


def fin_mat():
    """Crisp ice for the sharp wall ridges: same glowing blue as the cave walls, a touch lighter and glossier on the crests."""
    if 'cave_fin' in bpy.data.materials: return bpy.data.materials['cave_fin']
    m = W.cave_ice_mat().copy(); m.name = 'cave_fin'
    N = m.node_tree.nodes
    ramp = next(n for n in N if n.type == 'VALTORGB'); e = ramp.color_ramp.elements
    e[0].color = (0.55, 0.86, 1.0, 1); e[1].color = (0.02, 0.24, 0.7, 1)
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = 0.05
    p.inputs['Emission Strength'].default_value = 0.5 * T.gain()
    return m


def ice_fins(cave_root, name, y0, y1, side=1, n=9, tip_x=1.62, seed=3):
    """Sharp vertical ice ridges ('scallop fins') along one cave wall, knife-edge crests pointing into the tunnel.
    Built in cave-local space (x across, y along, z up from the tunnel axis; plank floor top at z = -0.92)."""
    rnd = random.Random(seed); mat = fin_mat(); out = []
    zf = -0.92
    for k in range(n):
        y = y0 + (y1 - y0) * (k + 0.5) / n + rnd.uniform(-0.05, 0.05)
        bm = bmesh.new()
        zs = [zf + 0.12, zf + 0.9, zf + 1.7, zf + 2.5, zf + 3.0]
        rows = []
        for j, z in enumerate(zs):
            wall = math.sqrt(max(W.CAVE_R ** 2 - z * z, 0.2)) + 0.25
            xt = min(wall - 0.25, tip_x + rnd.uniform(-0.05, 0.08) + 0.12 * (j / 4) ** 2 + (0.5 * (j / 4) ** 3))
            hw = 0.2 + 0.05 * math.sin(k + j)
            wob = 0.05 * math.sin(j * 1.7 + k)
            rows.append([bm.verts.new((side * wall, y - hw, z)), bm.verts.new((side * xt, y + wob, z)), bm.verts.new((side * wall, y + hw, z))])
        for a, b in zip(rows[:-1], rows[1:]):
            bm.faces.new((a[0], a[1], b[1], b[0])); bm.faces.new((a[1], a[2], b[2], b[1]))
        bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = T.mesh_obj(f'{name}{k}', bm, mat, smooth=False); o.parent = cave_root; out.append(o)
    return out


def finger(t, side='R', length=0.065):
    """A pointing index finger on a character's (ball) hand; child of the hand so it follows every key."""
    hand = t.limb['hand' + side]
    f = T.tube(f'{t.name}_finger{side}', [(0, 0, 0), (0, 0, length * 0.5), (0, 0, length)], 0.011 * t.h * 0.75, T.toon('limb', T.BLACK), hand)
    return f


def sparkle(name, loc, cam, size=0.06, rgb=(0.85, 0.95, 1.0)):
    """Tiny star glint (camera-facing). Key its visibility with spark_key."""
    o = T.flare(name, size, loc, rgb=rgb, strength=9.0, star=1.0, cam=cam, core_pow=6.0)
    return o


def spark_key(o, f, amount):
    n = o.data.materials[0].node_tree.nodes['AMT']; n.inputs[1].default_value = amount; n.inputs[1].keyframe_insert('default_value', frame=f)


# ---------------------------------------------------------------- shot 8: heatwave at his hotel door
def heatwave(H, energy=5.6):
    """Hotter, whiter summer light (continuity: shots 8-9)."""
    sun = H['sun']; sun.data.energy = energy; sun.data.color = (1.0, 0.9, 0.74)
    return sun


def door_rig(hotel_root):
    """Turn the hotel's flat door into a real one: a recessed dark doorway cut into the wall and the door on a hinge pivot.
    Returns (pivot, inner point) - rotate pivot.rotation_euler.z to swing the door outwards."""
    nm = hotel_root.name; door = bpy.data.objects[nm + '_door']; walls = bpy.data.objects[nm + '_walls']
    dl = door.location.copy()                                  # hotel-local (door is 1.1 x 0.15 x 2.1)
    cut = T.box(nm + '_doorcut', (1.12, 1.6, 2.12), (dl.x, dl.y + 0.8, dl.z), None); cut.parent = hotel_root
    cut.hide_render = True; cut.display_type = 'WIRE'
    b = walls.modifiers.new('doorway', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cut; b.solver = 'EXACT'
    dark = T.box(nm + '_doorback', (1.1, 0.05, 2.1), (dl.x, dl.y + 1.4, dl.z), T.pbr('hall_dark', rgb=(0.16, 0.1, 0.07), rough=0.9)); dark.parent = hotel_root
    lamp = bpy.data.lights.new(nm + '_hall', 'POINT'); lamp.energy = 25; lamp.color = (1.0, 0.75, 0.5)
    lo = bpy.data.objects.new(nm + '_hall', lamp); T.link(lo); lo.parent = hotel_root; lo.location = (dl.x, dl.y + 0.9, dl.z + 0.8)
    piv = bpy.data.objects.new(nm + '_hinge', None); T.link(piv); piv.parent = hotel_root
    piv.location = (dl.x - 0.55, dl.y - 0.075, dl.z)
    door.parent = piv; door.location = (0.55, 0.075, 0.0)
    # knob (detail), on the door's front face
    T.sphere(nm + '_knob', 0.045, (0.95, -0.03, 0.0), T.pbr('brass', rgb=(0.85, 0.65, 0.25), rough=0.3, metal=1.0)).parent = piv
    return piv, dl


def calendar(name, loc, rot_z=0.0, pages=5, number='9'):
    """Tear-off wall calendar: red header with 2 black rings, a cream page with ONE big number (the only writing),
    and `pages` loose blank pages on top that flip up over the binding. Returns (root, [page pivots] top first)."""
    root = bpy.data.objects.new(name, None); T.link(root); root.location = loc; root.rotation_euler = (0, 0, rot_z)
    W_, H_ = 0.62, 0.74
    back = T.box(name + '_back', (W_ + 0.04, 0.03, H_ + 0.05), (0, 0.02, -H_ / 2 + 0.02), T.toon(name + '_backm', (0.35, 0.22, 0.12))); back.parent = root
    hdr = T.box(name + '_hdr', (W_, 0.05, 0.16), (0, -0.015, 0.0), T.toon(name + '_hdrm', (0.82, 0.07, 0.06))); hdr.parent = root; T.outline(hdr, 0.008)
    for sx in (-1, 1):
        T.tube(f'{name}_ring{sx}', [(sx * 0.16, 0.03, -0.04), (sx * 0.16, -0.06, 0.03), (sx * 0.16, 0.0, 0.1)], 0.012, T.toon('limb', T.BLACK), root)
    pm = T.toon(name + '_page', (0.97, 0.95, 0.88))
    base = T.box(name + '_p9', (W_ - 0.04, 0.012, H_ - 0.18), (0, -0.01, -0.08 - (H_ - 0.18) / 2), pm); base.parent = root; T.outline(base, 0.006)
    num = text_obj(name + '_num', number, 0.46, T.toon(name + '_ink', (0.05, 0.05, 0.06)), root)
    num.location = (0, -0.022, -0.08 - (H_ - 0.18) / 2 - 0.01); num.rotation_euler = (rad(90), 0, 0)
    pivs = []
    for k in range(pages):
        piv = bpy.data.objects.new(f'{name}_flip{k}', None); T.link(piv); piv.parent = root; piv.location = (0, -0.025 - 0.004 * k, -0.08)
        pg = T.box(f'{name}_pg{k}', (W_ - 0.04, 0.008, H_ - 0.18), (0, 0, -(H_ - 0.18) / 2), pm); pg.parent = piv; T.outline(pg, 0.005)
        # a faint grid of day boxes (lines only, no writing)
        for r_ in range(3):
            T.box(f'{name}_pgl{k}{r_}', (W_ - 0.12, 0.002, 0.008), (0, -0.006, -0.16 - r_ * 0.13), T.toon(name + '_grid', (0.7, 0.66, 0.6))).parent = pg
        pivs.append(piv)
    return root, pivs[::-1]


def thermometer(name, loc, rot_z=0.0, h=0.95):
    """Big cartoon wall thermometer: white board, glass tube, red bulb and a red column (scale its z 0..1 to rise)."""
    root = bpy.data.objects.new(name, None); T.link(root); root.location = loc; root.rotation_euler = (0, 0, rot_z)
    board = T.box(name + '_board', (0.2, 0.03, h), (0, 0.01, h / 2), T.toon(name + '_bm', (0.95, 0.95, 0.93)), bevel=0.02); board.parent = root; T.outline(board, 0.008)
    tube_m = T.toon(name + '_tube', (0.88, 0.92, 0.96))
    tb = T.cyl(name + '_tube', 0.03, 0.03, h - 0.2, (0, -0.03, h / 2 + 0.05), tube_m, seg=16); tb.parent = root; T.outline(tb, 0.006)
    red = T.toon(name + '_red', (0.9, 0.06, 0.05))
    bulb = T.sphere(name + '_bulb', 0.065, (0, -0.04, 0.1), red, seg=20, ring=12); bulb.parent = root; T.outline(bulb, 0.008)
    colp = bpy.data.objects.new(name + '_colp', None); T.link(colp); colp.parent = root; colp.location = (0, -0.045, 0.12)
    col = T.cyl(name + '_col', 0.018, 0.018, 1.0, (0, 0, 0.5), red, seg=12); col.parent = colp
    for k in range(7):
        T.box(f'{name}_tick{k}', (0.05 if k % 2 else 0.08, 0.004, 0.008), (0.065, -0.006, 0.24 + k * (h - 0.4) / 6), T.toon('limb', T.BLACK)).parent = root
    return root, colp, bulb, (h - 0.2 - 0.04)


def sweat_mat():
    return T.toon('sweat', (0.55, 0.82, 1.0), emit=0.7)


def sweat_drop(name, r=0.035):
    o = T.sphere(name, r, (0, 0, 0), sweat_mat(), scale=(0.8, 0.8, 1.35), seg=16, ring=10); T.outline(o, 0.006)
    return o


def key_arc(o, f0, f1, p0, v0, g=9.8, fps=12, hide_before=True, hide_after=True, step=1):
    """Ballistic flight from p0 with velocity v0 between f0 and f1 (visible only then)."""
    p0, v0 = Vector(p0), Vector(v0)
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / fps; o.location = p0 + v0 * t + Vector((0, 0, -0.5 * g * t * t)); o.keyframe_insert('location', frame=f)
    if hide_before: hide_key(o, 1, True); hide_key(o, f0, False)
    if hide_after: hide_key(o, f1 + 1, True)


# ---------------------------------------------------------------- shot 9: his cave collapses
def wet_cave_mat():
    """His cave in the heat: the same glowing ice but darker, streaked with grey-brown melt and wet-glossy."""
    if 'cave_ice_wet' in bpy.data.materials: return bpy.data.materials['cave_ice_wet']
    m = W.cave_ice_mat().copy(); m.name = 'cave_ice_wet'; N, L = m.node_tree.nodes, m.node_tree.links
    ramp = next(n for n in N if n.type == 'VALTORGB'); e = ramp.color_ramp.elements
    e[0].color = (0.36, 0.62, 0.78, 1); e[1].color = (0.03, 0.2, 0.42, 1)
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = 0.03
    p.inputs['Emission Strength'].default_value = 0.6 * T.gain()
    tc = N.new('ShaderNodeTexCoord')
    st = N.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (1.6, 1.6, 0.22); L.new(tc.outputs['Object'], st.inputs['Vector'])  # long vertical melt streaks
    wv = N.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 1.4; wv.inputs['Detail'].default_value = 4; L.new(st.outputs['Vector'], wv.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.52; mr.inputs['From Max'].default_value = 0.72; mr.inputs['To Max'].default_value = 0.5
    L.new(wv.outputs['Fac'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs['Factor'])
    L.new(ramp.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (0.3, 0.24, 0.17, 1)
    L.new(mx.outputs[2], p.inputs['Base Color']); L.new(mx.outputs[2], p.inputs['Emission Color'])
    return m


def sag_shell(shell, yc=6.0, wy=5.5, depth=1.5):
    """Shape key 'sag' on a cave shell: the roof bulges down around tunnel depth yc. Returns the key block (key .value)."""
    me = shell.data
    if not me.shape_keys: shell.shape_key_add(name='Basis')
    k = shell.shape_key_add(name='sag')
    for i, v in enumerate(me.vertices):
        x, y, z = v.co
        if z > 0:
            s = (z / W.CAVE_R) ** 1.5 * math.exp(-((y - yc) / wy) ** 2)
            wob = 1 + 0.25 * noise.noise(Vector((x * 0.8, y * 0.5, 1.3)))
            k.data[i].co = Vector((x * (1 - 0.06 * s), y, z - depth * s * wob))
    return k


def sag_at(y, yc=6.0, wy=5.5, depth=1.5):
    return depth * math.exp(-((y - yc) / wy) ** 2)


def drop_mat():
    return T.toon('melt_drop', (0.3, 0.62, 0.98), emit=0.7)


def drip(name, r=0.05):
    o = T.sphere(name, r, (0, 0, 0), drop_mat(), scale=(0.75, 0.75, 1.5), seg=16, ring=10); T.outline(o, 0.007); return o


def splat(name, r=0.09):
    o = T.sphere(name, r, (0, 0, 0), drop_mat(), scale=(1.0, 1.0, 0.25), seg=16, ring=8); T.outline(o, 0.006); return o


def chunk(name, r, seed, mat):
    """Irregular block of fallen ice (a lumpy, faceted rock of ice)."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    rnd = random.Random(seed); sx, sy, sz = rnd.uniform(0.8, 1.3), rnd.uniform(0.7, 1.2), rnd.uniform(0.55, 0.9)
    for v in bm.verts:
        n = noise.noise(v.co * (2.2 / r) + Vector((seed, 0.3 * seed, 1.1)))
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) * (1 + 0.28 * n)
    o = T.mesh_obj(name, bm, mat, smooth=False)
    return o


def mud_mat():
    """Muddy brown meltwater: glossy, streaky lighter silt and foam, flow ripples (offset keyable on node 'FLOW')."""
    if 'mud_water' in bpy.data.materials: return bpy.data.materials['mud_water']
    m = bpy.data.materials.new('mud_water'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.08; p.inputs['Coat Weight'].default_value = 0.6
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'FLOW'; L.new(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.2; nz.inputs['Detail'].default_value = 8; nz.inputs['Distortion'].default_value = 1.5
    L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], ramp.inputs['Fac']); e = ramp.color_ramp.elements
    e[0].position = 0.3; e[0].color = (0.1, 0.055, 0.02, 1); e[1].position = 0.7; e[1].color = (0.3, 0.18, 0.08, 1)
    foam = e.new(0.88); foam.color = (0.6, 0.48, 0.32, 1)
    L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 1.6; wv.inputs['Distortion'].default_value = 7; L.new(mp.outputs['Vector'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    T.add_haze(N, L, p)
    return m


def mud_river(name, path, widths, zfn, step=0.8, nx=13):
    """Flood of muddy water along a polyline path (xy) with width per path point; surface height zfn(x, y, d) where d is the
    signed distance across (0 = centre). Thick enough (solidify) to hide what it covers."""
    P = [Vector((p[0], p[1])) for p in path]
    seg = [(b - a).length for a, b in zip(P[:-1], P[1:])]; tot = sum(seg)
    n = max(2, int(tot / step)); bm = bmesh.new(); rows = []
    for j in range(n + 1):
        u = tot * j / n; i = 0
        while i < len(seg) - 1 and u > seg[i]: u -= seg[i]; i += 1
        a, b = P[i], P[i + 1]; c = a.lerp(b, u / seg[i]); d = (b - a).normalized(); side = Vector((-d.y, d.x))
        w = widths[i] + (widths[i + 1] - widths[i]) * (u / seg[i])
        row = []
        for k in range(nx):
            s = (k / (nx - 1) - 0.5) * 2; q = c + side * s * w / 2
            wav = 0.05 * math.sin(j * 0.9 + k * 1.3)
            row.append(bm.verts.new((q.x + wav, q.y, zfn(q.x, q.y, s * w / 2))))
        rows.append(row)
    for a, b in zip(rows[:-1], rows[1:]):
        for k in range(nx - 1): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    o = T.mesh_obj(name, bm, mud_mat(), smooth=True)
    sol = o.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.25; sol.offset = -1
    return o


def jaw_drop_mouth(t):
    """A big open 'O' mouth (jaw dropped) on the face surface, hidden until keyed. Named '<name>_mouthO' so neck_rig carries it."""
    r = t.r; m = T.toon(t.name + '_mouthin', (0.18, 0.03, 0.04))
    o = T.sphere(t.name + '_mouthO', r * 0.16, t.surf(0, -0.44, -r * 0.03), m, scale=(0.9, 0.35, 1.5), seg=24, ring=14); o.parent = t.root
    T.outline(o, 0.012 * t.h)
    return o


def brows_up(t, lift=0.12):
    """Shocked brows: both high and arched (call after expr)."""
    for side, u in (('L', 0.3), ('R', -0.3)):
        s = 1 if side == 'L' else -1
        T.set_tube(t.face['brow' + side], [t.surf(u - s * 0.12, 0.36 + lift, 0.004), t.surf(u + s * 0.12, 0.4 + lift, 0.004)])


def cave_trough(cave_root, name, mat_name='cave_floor_ice', emit=0.3, base=None):
    """world.py bug workaround: the tunnel rises at the full bed slope while the bed starts flatter, so the meadow terrain
    shows as grass inside the tunnel on both sides of the plank floor. This fills the tunnel bottom with an ice bench,
    just under the plank top, wall to wall (its outer edges hide behind the shell)."""
    if mat_name in bpy.data.materials: m = bpy.data.materials[mat_name]
    else:
        m = (base or W.cave_ice_mat()).copy(); m.name = mat_name
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Emission Strength'].default_value = emit * T.gain()
        p.inputs['Roughness'].default_value = 0.3
    L = W.CAVE_LEN / math.cos(math.atan(W.BED_SLOPE))
    o = T.box(name, (6.9, L, 2.4), (0, L / 2 + 0.05, -0.95 - 1.2), m); o.parent = cave_root
    return o


def entrance_shell(cave_root, name, y0=-2.6, y1=0.4, mat=None):
    """world.py gap workaround: the glowing shell starts at the timber frame, so the first ~2.5 m of the bored hole shows the
    glacier's plain grey boolean wall from inside. This short inward-facing tube carries the glowing blue walls to the ice face."""
    mat = mat or W.cave_ice_mat(); bm = bmesh.new(); segs, rings = 36, 4; vs = []
    for j in range(rings + 1):
        yy = y0 + (y1 - y0) * j / rings; row = []
        for i in range(segs):
            a = math.tau * i / segs; wob = noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, yy / 2.5))) * 0.22
            r = W.CAVE_R * 0.99 + wob; row.append(bm.verts.new((math.cos(a) * r, yy, math.sin(a) * r)))
        vs.append(row)
    for j in range(rings):
        for i in range(segs): bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][(i + 1) % segs], vs[j][(i + 1) % segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.normal_flip()
    o = T.mesh_obj(name, bm, mat, smooth=True); o.parent = cave_root
    return o
