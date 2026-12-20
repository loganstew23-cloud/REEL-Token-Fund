"""Quarter-1 kit (shots 2-3): river + stone bridge + road, pram with baby, shadow ridge, walk/act helpers,
church tower door, chalk tally board with 83, breath puffs. Builds on lib.py (never edits it)."""
import bpy, bmesh, math, random
from mathutils import Vector, noise
import lib as L

rad = math.radians

# ---------------------------------------------------------------- ground helpers
def ground_z(ter, x, y):
    """Exact terrain surface height (the mesh, not the analytic field) so feet and props sit on it."""
    ok, loc, n, i = ter.ray_cast(Vector((x, y, 3000)), Vector((0, 0, -1)))
    return loc.z if ok else L.height(x, y)

def carve_river(ter, y_c=56.0, depth=2.2, half=5.0):
    """Lower the terrain rows near y_c (call BEFORE lib.forest) to cut a shallow river bed along X."""
    for v in ter.data.vertices:
        d = abs(v.co.y - y_c)
        if d < half and abs(v.co.x) < 900:
            v.co.z -= depth * (1 - d / (half * 2.0))
    ter.data.update()

def water_mat():
    m, nt = L._nt('RiverWater'); N, Ln = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (0.03, 0.09, 0.12, 1)
    p.inputs['Roughness'].default_value = 0.04; p.inputs['IOR'].default_value = 1.33
    # broken ice sheets: noise mask mixes in white rough ice
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.09; nz.inputs['Detail'].default_value = 6
    Ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.56; mr.inputs['From Max'].default_value = 0.6
    Ln.new(nz.outputs['Fac'], mr.inputs['Value'])
    mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'; Ln.new(mr.outputs[0], mc.inputs['Factor'])
    mc.inputs[6].default_value = (0.03, 0.09, 0.12, 1); mc.inputs[7].default_value = (0.75, 0.82, 0.9, 1)
    Ln.new(mc.outputs[2], p.inputs['Base Color'])
    mrr = N.new('ShaderNodeMapRange'); mrr.inputs['To Min'].default_value = 0.03; mrr.inputs['To Max'].default_value = 0.5
    Ln.new(mr.outputs[0], mrr.inputs['Value']); Ln.new(mrr.outputs[0], p.inputs['Roughness'])
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.6; wv.inputs['Distortion'].default_value = 6
    Ln.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; Ln.new(wv.outputs['Fac'], bp.inputs['Height']); Ln.new(bp.outputs[0], p.inputs['Normal'])
    L.add_haze(N, Ln, p)
    return m

def river(y_c=56.0, width=17.0, z=-1.0, x0=-600, x1=600):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=4, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((x1 - x0, width, 1)), verts=bm.verts)
    o = L.mesh_obj('river', bm, water_mat()); o.location = ((x0 + x1) / 2, y_c, z)
    return o

def bank_rocks(ter, y_c, half_w, x0, x1, n=70, seed=2):
    """Snow-capped boulders along both river banks (hide the water seam, add detail)."""
    rnd = random.Random(seed); rock = L.pbr('ledge_rock', 'rock_face_03', scale=6, rough=0.9, snow=1.1, snow_scale=3); out = []
    for k in range(n):
        side = rnd.choice((-1, 1)); x = rnd.uniform(x0, x1); y = y_c + side * (half_w + rnd.uniform(-1.2, 0.6))
        r = rnd.uniform(0.35, 1.0); z = ground_z(ter, x, y)
        o = L.sphere(f'brock{k}', r, (x, y, max(z, -1.0) - r * 0.3), rock, scale=(1.4, 1.0, 0.7), seg=12, ring=8)
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.3)); o.modifiers.new('s', 'SUBSURF').levels = 1; out.append(o)
    return out

# ---------------------------------------------------------------- bridge + road
class Bridge:
    """Humped stone road bridge along Y over the river: one elliptical arch, stone parapets with snow caps."""
    def __init__(self, x=62.0, y_c=56.0, half_len=18.0, width=4.6, rise=1.5, base=0.14, arch_half=8.6, arch_crown=0.75, arch_spring=-2.4):
        self.x, self.y_c, self.hl, self.w, self.rise, self.base = x, y_c, half_len, width, rise, base
        self.ah, self.ac, self.asp = arch_half, arch_crown, arch_spring
        stone = L.pbr('bridge_stone', 'old_stone_wall', scale=2.2, rough=0.85, tint=(0.92, 0.9, 0.86))
        cobble = L.pbr('bridge_cobble', 'cobblestone_floor_01', scale=1.6, rough=0.8, snow=0.35, snow_scale=0.8)
        snowm = L.pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55)
        n = 48; ys = [y_c - half_len + 2 * half_len * i / n for i in range(n + 1)]
        self.root = bpy.data.objects.new('bridge', None); L.link(self.root)
        body = self._strip('bridge_body', ys, -width / 2 - 0.5, width / 2 + 0.5, lambda y: self.deck(y) - 0.08, self.bottom, stone)
        top = self._strip('bridge_deck', ys, -width / 2, width / 2, lambda y: self.deck(y), lambda y: self.deck(y) - 0.1, cobble)
        for sx in (-1, 1):
            xa, xb = sorted((sx * (width / 2), sx * (width / 2 + 0.42)))
            self._strip(f'parapet{sx}', ys[3:-3], xa, xb, lambda y: self.deck(y) + 0.78, lambda y: self.deck(y) - 0.2, stone)
            self._strip(f'parapet_snow{sx}', ys[3:-3], xa - 0.03, xb + 0.03, lambda y: self.deck(y) + 0.9, lambda y: self.deck(y) + 0.78, snowm, sub=True)
        # end posts
        for sx in (-1, 1):
            for yy in (ys[3], ys[-4]):
                p = L.box(f'post{sx}{yy:.0f}', (0.6, 0.6, 2.2), (x + sx * (width / 2 + 0.21), yy, self.deck(yy) + 0.0), stone, bevel=0.04); p.parent = self.root
                c = L.box(f'postcap{sx}{yy:.0f}', (0.66, 0.66, 0.16), (x + sx * (width / 2 + 0.21), yy, self.deck(yy) + 1.16), snowm, bevel=0.06); c.parent = self.root
        # keystone ring round the arch (dressed voussoirs on both faces)
        for sx in (-1, 1):
            for k in range(15):
                t = -1 + 2 * k / 14; yy = y_c + t * arch_half * 0.985; zz = self.bottom(yy)
                v = L.box(f'vous{sx}{k}', (0.12, 0.7, 0.55), (x + sx * (width / 2 + 0.39), yy, zz + 0.2), L.pbr('vous', 'castle_wall_slates', scale=1.0, rough=0.8), bevel=0.02)
                ang = math.atan2(-(t) * (arch_crown - arch_spring) / max(1e-3, math.sqrt(max(1e-4, 1 - t * t))), arch_half)
                v.rotation_euler = (-ang, 0, 0); v.parent = self.root

    def deck(self, y):
        t = (y - self.y_c) / self.hl
        return self.base + self.rise * max(0.0, 1 - t * t)

    def bottom(self, y):
        t = (y - self.y_c) / self.ah
        if abs(t) < 1: return self.asp + (self.ac - self.asp) * math.sqrt(1 - t * t)
        return -2.8

    def _strip(self, name, ys, xa, xb, top, bot, mat, sub=False):
        bm = bmesh.new(); rows = []
        for y in ys:
            rows.append([bm.verts.new((self.x + xa, y, bot(y))), bm.verts.new((self.x + xb, y, bot(y))),
                         bm.verts.new((self.x + xb, y, top(y))), bm.verts.new((self.x + xa, y, top(y)))])
        for a, b in zip(rows, rows[1:]):
            for i in range(4):
                j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = L.mesh_obj(name, bm, mat); o.parent = self.root
        if sub:
            s = o.modifiers.new('b', 'BEVEL'); s.width = 0.05; s.segments = 2
        return o

def road(ter, pts, width=4.2, name='road', lift=0.06):
    """Snowy cobbled road ribbon draped on the terrain through pts [(x, y), ...]."""
    mat = L.pbr('road_cobble', 'cobblestone_floor_01', scale=1.6, rough=0.85, snow=0.3, snow_scale=0.7, tint=(0.85, 0.8, 0.75))
    bm = bmesh.new(); rows = []
    dense = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / 1.5))
        for k in range(n): dense.append(a + (b - a) * k / n)
    dense.append(Vector(pts[-1]))
    for i, p in enumerate(dense):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]; side = Vector((-q.y, q.x)).normalized()
        row = []
        for s in (-0.5, -0.25, 0, 0.25, 0.5):
            x, y = p + side * width * s
            row.append(bm.verts.new((x, y, ground_z(ter, x, y) + lift)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(4): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = L.mesh_obj(name, bm, mat, smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.12
    return o

def shadow_ridge(y_w, top=12.0, x0=-200, x1=220, seed=7):
    """Invisible shadow-only rock comb: casts the mountain's shadow edge exactly where the shot needs it
    (camera, reflections and bounce never see it). Its top is gently jagged so the edge reads as a ridge."""
    bm = bmesh.new(); n = 140; rnd = random.Random(seed)
    top_v, bot_v = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        h = top + noise.noise(Vector((x / 9.0, 0.3, 1.7))) * 0.9 + noise.noise(Vector((x / 2.5, 1.3, 0.2))) * 0.25
        top_v.append(bm.verts.new((x, y_w, h))); bot_v.append(bm.verts.new((x, y_w, -6)))
    for i in range(n): bm.faces.new((bot_v[i], bot_v[i + 1], top_v[i + 1], top_v[i]))
    o = L.mesh_obj('shadow_ridge', bm)
    for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
        setattr(o, a, False)
    return o

def bank_trees(ter, spots):
    """Single snowy pines (instances of lib's pine prototype) at (x, y, scale); trunk base sunk into the ground."""
    col = bpy.data.collections.get('PineProto') or L.pine_proto(); out = []
    for k, (x, y, sc) in enumerate(spots):
        e = bpy.data.objects.new(f'btree{k}', None); e.instance_type = 'COLLECTION'; e.instance_collection = col; L.link(e)
        e.location = (x, y, ground_z(ter, x, y) - 0.3 * sc); e.scale = (sc, sc, sc * random.Random(k).uniform(0.9, 1.15)); e.rotation_euler = (0, 0, k * 1.7)
        out.append(e)
    return out

def fence(ter, pts, offset=0.0, step=1.6):
    """Old wooden post-and-rail fence following pts, posts dug into the snow."""
    wood = L.pbr('fence_wood', 'coated_pine', scale=0.8, rgb=(0.35, 0.24, 0.15), tint=(0.7, 0.5, 0.35)); out = []
    dense = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); n = max(1, int((b - a).length / step))
        for k in range(n): dense.append(a + (b - a) * k / n)
    dense.append(Vector(pts[-1])); tops = []
    for i, p in enumerate(dense):
        z = ground_z(ter, p.x + offset, p.y)
        o = L.box(f'fpost{len(bpy.data.objects)}', (0.12, 0.12, 1.4), (p.x + offset, p.y, z + 0.45), wood); o.rotation_euler = (0, 0, 0.1 * i); out.append(o)
        tops.append(Vector((p.x + offset, p.y, z)))
    for h in (0.55, 0.95):
        for a, b in zip(tops, tops[1:]):
            m = (a + b) / 2 + Vector((0, 0, h)); v = b - a
            r = L.box(f'frail{len(bpy.data.objects)}', (0.06, v.length + 0.1, 0.09), m, wood); r.rotation_euler = (0, 0, math.atan2(-v.x, v.y)); out.append(r)
    return out

# ---------------------------------------------------------------- props
def pram(name='pram', body_rgb=(0.32, 0.12, 0.12)):
    """Old-fashioned pram: deep body, folding hood, handle bar, 4 spoked wheels. Root on the ground below the body
    centre; the handle is at local (0, +0.62, 0.98) (the pram rolls towards local -Y). Returns (root, wheels, baby_head)."""
    root = bpy.data.objects.new(name, None); L.link(root)
    bodym = L.pbr(name + '_body', 'coated_pine', scale=1.0, rgb=body_rgb, rough=0.45, tint=(body_rgb[0] * 2.2, body_rgb[1] * 2.2, body_rgb[2] * 2.2))
    chrome = L.pbr('chrome', rgb=(0.75, 0.76, 0.8), rough=0.2, metal=1.0)
    tyre = L.pbr('tyre', rgb=(0.03, 0.03, 0.03), rough=0.6)
    hoodm = L.pbr(name + '_hood', rgb=(0.12, 0.09, 0.08), rough=0.7)
    parts = []
    b = L.box(name + '_tub', (0.46, 0.78, 0.36), (0, 0, 0.62), bodym, bevel=0.08); b.modifiers.new('s', 'SUBSURF').levels = 1; parts.append(b)
    blanket = L.box(name + '_blanket', (0.4, 0.5, 0.05), (0, -0.08, 0.8), L.pbr('blanket', rgb=(0.85, 0.8, 0.62), rough=0.9), bevel=0.02); parts.append(blanket)
    # hood: half dome over the back end
    hd = L.sphere(name + '_hoodc', 0.27, (0, 0.2, 0.8), hoodm, scale=(0.9, 1.0, 1.0), seg=24, ring=12)
    bm = hd.data; parts.append(hd)
    cut = hd.modifiers.new('cut', 'BOOLEAN')
    cutter = L.box(name + '_cutter', (1, 1, 1), (0, 0.2, 0.3), None); cutter.hide_render = True; cutter.hide_viewport = True
    cut.object = cutter; cut.operation = 'DIFFERENCE'; parts.append(cutter)
    hd2 = L.box(name + '_hoodcut2', (1, 0.5, 1), (0, -0.25, 0.8), None); hd2.hide_render = True; hd2.hide_viewport = True
    c2 = hd.modifiers.new('cut2', 'BOOLEAN'); c2.object = hd2; c2.operation = 'DIFFERENCE'; parts.append(hd2)
    sol = hd.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.02
    # chassis springs + handle
    for sx in (-1, 1):
        parts.append(L.tube(f'{name}_rail{sx}', [(sx * 0.2, -0.32, 0.26), (sx * 0.2, 0.0, 0.42), (sx * 0.2, 0.32, 0.26)], 0.012, chrome))
        parts.append(L.tube(f'{name}_hbar{sx}', [(sx * 0.18, 0.3, 0.7), (sx * 0.18, 0.5, 0.86), (sx * 0.18, 0.62, 0.98)], 0.014, chrome))
    parts.append(L.cyl(name + '_handle', 0.025, 0.025, 0.44, (0, 0.62, 0.98), L.pbr('grip', rgb=(0.05, 0.04, 0.04), rough=0.5), rot=(0, rad(90), 0)))
    wheels = []
    for k, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        w = bpy.data.objects.new(f'{name}_wheel{k}', None); L.link(w); w.location = (sx * 0.27, sy * 0.3, 0.21); w.rotation_euler = (0, rad(90), 0)
        t = L.cyl(f'{name}_tyre{k}', 0.21, 0.21, 0.04, (0, 0, 0), tyre, seg=28); t.parent = w
        hub = L.cyl(f'{name}_hub{k}', 0.04, 0.04, 0.06, (0, 0, 0), chrome, seg=12); hub.parent = w
        for s in range(8):
            a = s * math.pi / 8
            sp = L.box(f'{name}_spoke{k}{s}', (0.008, 0.36, 0.008), (0, 0, 0), chrome); sp.rotation_euler = (0, 0, a); sp.parent = w
        w.parent = root; wheels.append(w)
    for p in parts: p.parent = root
    # the baby: tiny round white toon head + dot eyes peeking over the blanket
    r = 0.085
    head = L.sphere(name + '_baby', r, (0, 0.02, 0.86), L.toon('baby_skin', L.WHITE)); head.parent = root; L.outline(head, 0.008)
    cap = L.sphere(name + '_babycap', r * 1.05, (0, 0.03, 0.885), L.toon('baby_cap', (0.95, 0.75, 0.8)), scale=(1, 1, 0.6)); cap.parent = root; L.outline(cap, 0.006)
    for u in (-0.032, 0.032):
        e = L.sphere(f'{name}_beye{u}', r * 0.12, (u, 0.02 - r * 0.93, 0.865), L.toon('limb', L.BLACK), scale=(1, 0.45, 1.3)); e.parent = root
    return root, wheels, head

def chalk_board(name='tally'):
    """Small wooden board on the wall: the number 83 in chalk above rows of tally strokes. Root = board centre, facing local -Y.
    Returns (root, new_stroke) where new_stroke is the last chalk line (animate its scale.z 0 -> 1)."""
    root = bpy.data.objects.new(name, None); L.link(root)
    wood = L.pbr('board_wood', 'coated_pine', scale=0.8, rgb=(0.4, 0.26, 0.14), tint=(0.85, 0.6, 0.4))
    slate = L.pbr('board_slate', rgb=(0.06, 0.07, 0.07), rough=0.85)
    chalk = L.toon('chalk', (0.92, 0.92, 0.88), emit=0.6)
    W, H = 0.7, 0.9
    fr = L.box(name + '_frame', (W + 0.08, 0.05, H + 0.08), (0, 0.01, 0), wood, bevel=0.015); fr.parent = root
    sl = L.box(name + '_slate', (W, 0.03, H), (0, -0.015, 0), slate); sl.parent = root
    nail = L.sphere(name + '_nail', 0.015, (0, -0.03, H / 2 + 0.06), L.pbr('bolt_steel', rgb=(0.6, 0.62, 0.66), rough=0.3, metal=1.0)); nail.parent = root
    twine = L.tube(name + '_twine', [(-W / 2 + 0.05, -0.02, H / 2 + 0.03), (0, -0.03, H / 2 + 0.07), (W / 2 - 0.05, -0.02, H / 2 + 0.03)], 0.004, wood); twine.parent = root
    txt = bpy.data.curves.new(name + '_83', 'FONT'); txt.body = '83'; txt.align_x = 'CENTER'; txt.align_y = 'CENTER'; txt.size = 0.34; txt.extrude = 0.002
    t = bpy.data.objects.new(name + '_83', txt); L.link(t); t.data.materials.append(chalk); t.parent = root
    t.location = (0, -0.035, 0.22); t.rotation_euler = (rad(90), 0, 0)
    # tally: groups of four upright strokes crossed by a fifth, three rows
    rnd = random.Random(8); strokes = []
    for row in range(3):
        for g in range(3):
            gx = -0.25 + g * 0.2; gz = -0.06 - row * 0.12
            for k in range(4):
                s = L.box(f'{name}_s{row}{g}{k}', (0.008, 0.004, 0.085), (gx + k * 0.028, -0.034, gz), chalk); s.rotation_euler = (0, rnd.uniform(-0.12, 0.12), 0); s.parent = root
            if not (row == 2 and g == 2):
                c = L.box(f'{name}_c{row}{g}', (0.13, 0.004, 0.008), (gx + 0.042, -0.034, gz), chalk); c.rotation_euler = (0, rad(-28), 0); c.parent = root
    # the stroke the mayor adds today: crosses the last group (scale x grows 0 -> 1 from its left end)
    piv = bpy.data.objects.new(name + '_newpiv', None); L.link(piv); piv.parent = root; piv.location = (0.15 - 0.016, -0.034, -0.3 - 0.03); piv.rotation_euler = (0, rad(-28), 0)
    new = L.box(name + '_new', (0.13, 0.004, 0.009), (0.065, 0, 0), chalk); new.parent = piv
    return root, piv

def chalk_stick():
    return L.cyl('chalk_stick', 0.012, 0.012, 0.08, (0, 0, 0), L.toon('chalk', (0.92, 0.92, 0.88), emit=0.6), seg=8)

def tower_door(church_xy=(14.0, -64.0), z=0.0):
    """Arched oak door with dressed-stone arch, iron straps, a step and a warm wall lamp in the north face of the church tower
    (facing the square). lib.church() puts the tower at (x, y+9.5), 4.6 m square; its north face is at y + 9.5 + 2.3; out = +Y."""
    x, y = church_xy; fy = y + 9.5 + 2.3
    oak = L.pbr('oak_door', 'coated_pine', scale=1.2, rgb=(0.3, 0.17, 0.08), tint=(0.62, 0.38, 0.2))
    stone = L.pbr('door_stone', 'castle_wall_slates', scale=1.0, rough=0.8, tint=(0.95, 0.93, 0.9))
    iron = L.pbr('iron', rgb=(0.06, 0.06, 0.07), rough=0.5, metal=0.8)
    out = [L.box('tdoor', (1.5, 0.1, 2.4), (x, fy + 0.04, z + 1.2), oak)]
    # half-round top of the door leaf (a flat disc whose lower half hides inside the leaf)
    out.append(L.cyl('tdoor_top', 0.75, 0.75, 0.08, (x, fy + 0.03, z + 2.4), oak, rot=(rad(90), 0, 0), seg=40))   # set back 1 cm: no coplanar faces
    for sx in (-1, 1):
        out.append(L.box(f'tjamb{sx}', (0.32, 0.3, 2.5), (x + sx * 0.91, fy + 0.1, z + 1.25), stone, bevel=0.03))
    for k in range(9):                                   # arch voussoirs round the half circle
        a = math.pi * k / 8; r = 0.91
        v = L.box(f'tvous{k}', (0.32, 0.3, 0.3), (x + math.cos(a) * r, fy + 0.1, z + 2.42 + math.sin(a) * r), stone, bevel=0.025)
        v.rotation_euler = (0, -a, 0); out.append(v)
    for k in (0.5, 1.4, 2.25):
        out.append(L.box(f'tstrap{k}', (1.3, 0.03, 0.07), (x - 0.05, fy + 0.105, z + k), iron))
    out.append(L.cyl('tring', 0.08, 0.08, 0.02, (x + 0.45, fy + 0.13, z + 1.15), iron, rot=(rad(90), 0, 0), seg=16))
    out.append(L.box('tstep', (2.4, 0.9, 0.22), (x, fy + 0.45, z + 0.06), stone, bevel=0.03))
    lx = x - 1.45
    out.append(L.sphere('tlamp', 0.13, (lx, fy + 0.4, z + 2.78), L.glow('window_lit', (1.0, 0.62, 0.25), 9.0)))
    out.append(L.box('tlamp_arm', (0.05, 0.42, 0.05), (lx, fy + 0.2, z + 3.0), iron))
    out.append(L.box('tlamp_cap', (0.3, 0.3, 0.06), (lx, fy + 0.4, z + 2.96), iron))
    out.append(L.box('tlamp_plate', (0.14, 0.04, 0.22), (lx, fy + 0.02, z + 3.0), iron))
    pl = bpy.data.lights.new('tlamp_light', 'POINT'); pl.energy = 45; pl.color = (1.0, 0.62, 0.3); pl.shadow_soft_size = 0.15
    pl.use_shadow = False   # grazing wall light: its shadows streaked a dark band across the door
    plo = bpy.data.objects.new('tlamp_light', pl); L.link(plo); plo.location = (lx, fy + 0.55, z + 2.6)
    return fy, out

def breath_mat():
    m, nt = L._nt('Breath'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0.92, 0.95, 1.0, 1); e.inputs['Strength'].default_value = L.gain() * 0.75
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.6
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = 0.75; mr.inputs['To Max'].default_value = 1.0
    Ln.new(lw.outputs['Facing'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMixShader'); Ln.new(mr.outputs[0], mx.inputs['Fac']); Ln.new(e.outputs[0], mx.inputs[1]); Ln.new(tr.outputs[0], mx.inputs[2])
    Ln.new(mx.outputs[0], o.inputs['Surface'])
    return m

def breath_puffs(name, times, size=0.05):
    """White breath clouds (a cluster of soft spheres per puff). Returns [(group_empty, start_frame)]; key them with key_puff."""
    mat = bpy.data.materials.get('Breath') or breath_mat(); out = []
    for k, t in enumerate(times):
        grp = bpy.data.objects.new(f'{name}{k}', None); L.link(grp)
        for j, (dx, dz, r) in enumerate([(0, 0, 1.0), (0.05, 0.03, 0.75), (-0.05, 0.02, 0.7), (0.02, 0.06, 0.6)]):
            sp = L.sphere(f'{name}{k}_{j}', size * r, (dx, 0, dz), mat, seg=16, ring=10); sp.parent = grp; sp.visible_shadow = False
        grp.scale = (0, 0, 0); out.append((grp, t))
    return out

def key_puff(grp, t, mouth, fwd, life=8, last=10 ** 6):
    """Puff leaves the mouth at frame t, drifts forward and up, swells and vanishes after `life` frames."""
    fwd = Vector(fwd).normalized()
    for f, age in ((t - 1, 0.0), (t, 0.0), (t + 1, 0.15), (t + life // 2, 0.55), (t + life - 1, 0.9), (t + life, 1.0)):
        if f < 1 or f > last: continue
        grp.location = Vector(mouth) + fwd * (0.06 + 0.4 * age) + Vector((0, 0, 0.1 * age))
        sc = 0.0 if f < t else (0.0 if age >= 1.0 else 0.45 + 1.4 * age)
        grp.scale = (sc, sc, sc)
        grp.keyframe_insert('location', frame=f); grp.keyframe_insert('scale', frame=f)

# ---------------------------------------------------------------- acting helpers (root space; front is -Y)
def shoulders(t):
    h, tw = t.h, t.tw
    return {'L': Vector((tw * 0.48, 0, t.torso_top - 0.035 * h)), 'R': Vector((-tw * 0.48, 0, t.torso_top - 0.035 * h))}

def hips(t):
    return {'L': Vector((t.tw * 0.2, 0, t.hip_z + 0.03)), 'R': Vector((-t.tw * 0.2, 0, t.hip_z + 0.03))}

def arm_to(t, side, hand, bend=(0, 0.0, -1)):
    """(elbow, hand) for a hand target: elbow sits between shoulder and hand, pushed along `bend` (root space)."""
    sh = shoulders(t)[side]; hand = Vector(hand); mid = (sh + hand) / 2
    L_arm = 0.3 * t.h; d = (hand - sh).length
    sag = math.sqrt(max(0.0, (L_arm / 2) ** 2 - (d / 2) ** 2))
    b = Vector(bend); b = (b - b.project(hand - sh)).normalized() if (hand - sh).length > 1e-4 else b.normalized()
    return (mid + b * sag, hand)

def walk_legs(t, phase, L_half, lift=None):
    """Planted-foot walk: phase 0..1 per full cycle; left leg leads at phase 0. Returns legL, legR (knee, foot)."""
    lift = lift if lift is not None else 0.06 * t.h
    out = {}
    for side, sx, off in (('L', 1, 0.0), ('R', -1, 0.5)):
        p = (phase + off) % 1.0; hp = hips(t)[side]
        if p < 0.5:
            fy = -L_half + 4 * L_half * p; fz = 0.0
        else:
            q = (p - 0.5) / 0.5; fy = L_half - 2 * L_half * (0.5 - 0.5 * math.cos(math.pi * q)); fz = lift * math.sin(math.pi * q)
        foot = Vector((hp.x + sx * 0.02 * t.h, fy, 0.012 * t.h + fz))
        knee = (hp + foot) / 2 + Vector((sx * 0.01 * t.h, -0.05 * t.h - fz * 0.6, 0))
        out[side] = (knee, foot)
    return out['L'], out['R']

def stand_legs(t, spread=0.03, knee_bend=0.0):
    out = {}
    for side, sx in (('L', 1), ('R', -1)):
        hp = hips(t)[side]; foot = Vector((hp.x + sx * spread * t.h, 0, 0.012 * t.h))
        knee = (hp + foot) / 2 + Vector((sx * 0.012 * t.h, -knee_bend * t.h, 0)); out[side] = (knee, foot)
    return out['L'], out['R']

def look(t, du=0.0, dv=0.0):
    """Move the eyes over the head surface (cartoon look direction): du left/right, dv up/down."""
    for side, u in (('L', 0.3), ('R', -0.3)):
        t.face['eye' + side].location = t.surf(u + du, 0.12 + dv, t.r * 0.012)
    # brows ride up with the eyes (call after expr) so a look upwards never pushes the eyes into the brows
    if dv > 0:
        for side in 'LR':
            sp = t.face['brow' + side].data.splines[0]
            for p in sp.points:
                u = p.co.x / t.r; v = (p.co.z - t.head_z) / (0.97 * t.r)
                p.co = (*t.surf(u, v + dv * 0.9, 0.004), 1)

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def lerp(a, b, x):
    return a + (b - a) * x

def key_cam(cam, frame, loc, look_at, focus=None, lens=None):
    cam.location = Vector(loc); prev = cam.rotation_euler.copy()
    d = Vector(look_at) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=frame); cam.keyframe_insert('rotation_euler', frame=frame)
    if focus is not None:
        cam.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=frame)
    if lens is not None:
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=frame)

def cpu_share():
    s = bpy.context.scene; s.render.threads_mode = 'FIXED'; s.render.threads = 1
    # leaner light paths for 4 agents on 4 cores (outdoor snow: 3 diffuse bounces are plenty); transparency kept for the ink hulls
    c = s.cycles; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 2; c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False; c.use_adaptive_sampling = True
