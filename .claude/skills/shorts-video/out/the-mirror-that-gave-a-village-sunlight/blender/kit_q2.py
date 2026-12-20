"""Quarter-2 kit (shots 4-6) for The Mirror That Gave a Village Sunlight. Builds on lib.py (never edits it).

Shared with agent 3 (shot 7 uses the same café terrace):
    import kit_q2 as Q
    cafe = Q.cafe()            # rival's café terrace on the sunny slope, returns a dict (see cafe())
    p = cafe['table'][0]       # world position of a table top centre (0 = the rival's table, 1 = the townspeople's table)
Also here: moon(), townsperson(i), neck_rig(), key_head(), seated_legs(), hand_world(), lamp(), hat(), bare_frame(),
helicopter(), steel_panel(), car(), suitcase(), crib(), rocking_horse(), snow_puffs(), lane(), road(), cam_key(), clear_near().
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
import lib as L

rad = math.radians

# ---------------------------------------------------------------- helpers
def clear_near(centre, r, prefixes=('thouse', 'house')):
    """Delete lib.village()/sunny_town() houses whose root lies within r metres (2D) of centre, so a set can stand there."""
    c = Vector(centre[:2]); gone = 0
    for nm in [o.name for o in bpy.data.objects]:
        o = bpy.data.objects.get(nm)
        if o is None or o.type != 'EMPTY' or o.parent is not None: continue
        if not any(o.name.startswith(p) and o.name[len(p):].isdigit() for p in prefixes): continue
        if (Vector(o.location[:2]) - c).length < r:
            for ch in list(o.children_recursive): bpy.data.objects.remove(ch, do_unlink=True)
            bpy.data.objects.remove(o, do_unlink=True); gone += 1
    return gone

def parent_keep(child, parent, local):
    child.parent = parent; child.matrix_parent_inverse = Matrix.Identity(4); child.location = local
    return child

def stripes(name, c1, c2, width=0.5, axis=0, rough=0.8, emit=0.0):
    """Fabric with straight stripes along an object axis (awnings, umbrellas)."""
    key = ('stripes', name)
    if key in L._M: return L._M[key]
    m, nt = L._nt(name); N, Ln = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); Ln.new(tc.outputs['Object'], sep.inputs[0])
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = width; Ln.new(sep.outputs[axis], dv.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 1.0; Ln.new(dv.outputs[0], fr.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.5; Ln.new(fr.outputs[0], st.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; Ln.new(st.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1)
    Ln.new(mx.outputs[2], p.inputs['Base Color'])
    if emit:
        Ln.new(mx.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit * L.gain()
    L.add_haze(N, Ln, p)
    m.diffuse_color = (*c1, 1); L._M[key] = m; return m

def plain(name, rgb, rough=0.6, metal=0.0, emit=0.0):
    m = L.pbr(name, rgb=rgb, rough=rough, metal=metal)
    if emit:
        p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*rgb, 1)
        p.inputs['Emission Strength'].default_value = emit * L.gain()
    return m

def tri_obj(name, pts, faces, mat, parent=None, solid=0.0):
    bm = bmesh.new(); vv = [bm.verts.new(p) for p in pts]
    for f in faces: bm.faces.new([vv[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = L.mesh_obj(name, bm, mat)
    if solid: o.modifiers.new('t', 'SOLIDIFY').thickness = solid
    if parent: o.parent = parent
    return o

def cam_key(cam, f, loc, look, lens=None, focus=None, fstop=None):
    """Keyframe a moving camera (location, rotation without flips, lens, focus)."""
    cam.location = loc
    q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y')
    prev = cam.rotation_euler.copy()
    cam.rotation_euler = q.to_euler('XYZ', prev)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    c = cam.data
    if lens is not None: c.lens = lens; c.keyframe_insert('lens', frame=f)
    if focus is not None:
        c.dof.use_dof = True
        c.dof.focus_distance = focus if isinstance(focus, (int, float)) else (Vector(focus) - Vector(loc)).length
        c.dof.keyframe_insert('focus_distance', frame=f)
    if fstop is not None: c.dof.aperture_fstop = fstop; c.dof.keyframe_insert('aperture_fstop', frame=f)

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return Vector(a).lerp(Vector(b), t)

# ---------------------------------------------------------------- character helpers (never change the look)
TOWN_COATS = [(0.95, 0.55, 0.2), (0.25, 0.6, 0.85), (0.9, 0.35, 0.45), (0.35, 0.72, 0.45), (0.95, 0.8, 0.25), (0.6, 0.4, 0.8)]
def townsperson(i, seed=0):
    """Townspeople = villagers (same proportions and details) in brighter coats."""
    rnd = random.Random(i * 31 + seed + 7)
    return L.Toon(f'towns{i}', h=rnd.uniform(1.45, 1.8), body=TOWN_COATS[i % len(TOWN_COATS)], **L.LOOKS[(i + 1) % len(L.LOOKS)])

def happy_laugh(t, kind='laugh'):
    """lib's 'laugh' lifts the inner brows (reads worried); this keeps its open mouth but arches the brows happily."""
    t.expr(kind)
    for side, u in (('L', 0.3), ('R', -0.3)):
        sgn = 1 if side == 'L' else -1
        L.set_tube(t.face['brow' + side], [t.surf(u - sgn * 0.12, 0.38, 0.004), t.surf(u, 0.43, 0.004), t.surf(u + sgn * 0.12, 0.4, 0.004)][::2])
    return t

def airy(start=650.0, full=2800.0, mix=0.78):
    """Lighter aerial perspective (call BEFORE building anything): far mountains fade towards the haze blue instead of
    reading dark and heavy. Only changes this scene's materials (lib.HAZE is read when each material is made)."""
    L.HAZE[1], L.HAZE[2], L.HAZE[3] = start, full, mix

def rival_hair(t):
    """Make the rival's slicked-back hair read as hair. lib's hair cap stops below the top of the head, so from the front it
    reads as a black headband with white skull above it (lib bug, worked around here). Adds: a cap over the crown and back
    of the head (hairline just above the brows), comb grooves running back, gel shine strokes and a small widow's peak.
    All parts are named '<name>_hair*' so neck_rig() carries them with the head."""
    hair = bpy.data.objects.get(t.name + '_hair')
    if hair is None: return None
    r, hz = t.r, t.head_z
    black = L.toon(t.name + '_hair', (0.03, 0.03, 0.03))
    groove = L.toon(t.name + '_hair_groove', (0.2, 0.2, 0.24)); shine = L.toon(t.name + '_hair_shine', (0.62, 0.66, 0.78))
    rc = r * 1.0
    cap = L.sphere(t.name + '_haircap', rc, (0, 0.12 * r, hz + 0.1 * r), black, scale=(1.03, 1.0, 0.95))
    cap.parent = t.root; L.outline(cap, 0.02 * t.h * 0.8)
    out = [cap]
    def ell(o, rr):
        M = Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4() @ Matrix.Diagonal((*o.scale, 1.0))
        return M.inverted(), rr
    shells = [ell(hair, r * 1.03), ell(cap, rc)]
    def front(x, z, out=0.006):
        """First point on the hair (seen from the front) at (x, z), if the hair is in front of the face there."""
        hy = -math.sqrt(max(r * r - x * x - ((z - hz) / 0.97) ** 2, 0.0)) * 0.93
        for k in range(500):
            y = -r * 1.6 + k * r * 0.004
            if any((Mi @ Vector((x, y, z))).length <= rr for Mi, rr in shells):
                return Vector((x, y - out, z)) if y < hy - 0.004 else None
        return None
    for k, (u0, u1, v, w, bow) in enumerate(((-0.52, 0.12, 0.8, 0.032, 0.1), (0.24, 0.44, 0.76, 0.026, 0.05))):   # gel shine
        pts = []
        for i in range(15):
            u = u0 + (u1 - u0) * i / 14
            p = front(u * r, hz + (v + bow * math.sin(math.pi * i / 14)) * r, out=0.01)
            if p is not None: pts.append(p)
        if len(pts) > 4: out.append(L.tube(f'{t.name}_hairshine{k}', [tuple(p) for p in pts], r * w, shine, t.root))
    hl = None
    for v in [0.95 - i * 0.02 for i in range(45)]:
        if front(0, hz + v * r) is None: hl = v + 0.02; break
    if hl is not None:
        pk = L.sphere(t.name + '_hairpeak', r * 0.15, (0, 0, 0), black, scale=(1.0, 0.35, 1.2), seg=4, ring=2)
        pk.location = t.surf(0, hl - 0.05, r * 0.01); pk.parent = t.root; out.append(pk)
    return out

HEAD_PARTS = ('_head', '_eye', '_brow', '_mouth', '_must', '_hair', '_hat', '_bob', '_gl', '_beard')
def neck_rig(t):
    """Lets the head tilt (laugh = head thrown back, nod, look up) without touching lib: head + face + hair/hat/glasses
    are re-parented to a neck pivot. Local coordinates are unchanged, so toon.expr()/key() keep working."""
    if getattr(t, 'neck', None): return t.neck
    nz = t.torso_top
    piv = bpy.data.objects.new(t.name + '_neck', None); L.link(piv); parent_keep(piv, t.root, (0, 0, nz))
    off = bpy.data.objects.new(t.name + '_neckoff', None); L.link(off); parent_keep(off, piv, (0, 0, -nz))
    for o in list(t.root.children):
        n = o.name[len(t.name):]
        if any(n.startswith(p) for p in HEAD_PARTS) and o is not piv:
            o.parent = off; o.matrix_parent_inverse = Matrix.Identity(4)
    t.neck = piv; t.neck_off = off
    return piv

def key_head(t, f, back=0.0, turn=0.0, side=0.0):
    """Head tilt in degrees: back>0 throws the head back, turn>0 turns it to the character's left, side rolls it."""
    piv = neck_rig(t); piv.rotation_euler = (rad(-back), rad(side), rad(turn)); piv.keyframe_insert('rotation_euler', frame=f)

def root_matrix(t):
    return Matrix.Translation(t.root.location) @ t.root.rotation_euler.to_matrix().to_4x4()

def hand_world(t, local):
    return root_matrix(t) @ Vector(local)

def to_local(t, world):
    return root_matrix(t).inverted() @ Vector(world)

def seated_legs(t, seat_h=0.46, spread=1.0, fwd=1.0):
    """(legL, legR) for a character sitting on a seat seat_h above the floor; place the root at floor z + seat_h - hip_z."""
    h = t.h; fz = t.hip_z - seat_h
    out = []
    for sx in (1, -1):
        x = sx * t.tw * 0.24 * spread
        out.append(((x, -0.2 * h * fwd, t.hip_z + 0.02), (x * 1.1, -0.24 * h * fwd, fz)))
    return out

def sit_place(t, floor_pt, rot_z, seat_h=0.46):
    p = Vector(floor_pt); t.place((p.x, p.y, p.z + seat_h - t.hip_z), rot_z); return t

def stand_legs(t, wide=1.0):
    h = t.h; out = []
    for sx in (1, -1):
        x = sx * t.tw * 0.24 * wide
        out.append(((x * 1.05, 0.0, t.hip_z * 0.5), (x * 1.25, 0.0, 0.012 * h)))
    return out

def walk_legs(t, phase, stride=0.22):
    """Alternating legs for a walk cycle (phase in 0..1); the character walks towards -Y in root space."""
    h = t.h; out = []
    for sx, ph in ((1, 0.0), (-1, 0.5)):
        a = math.sin((phase + ph) * math.tau); lift = max(0.0, math.cos((phase + ph) * math.tau)) * 0.06 * h
        x = sx * t.tw * 0.24
        foot = (x * 1.1, -a * stride * h, 0.012 * h + lift)
        knee = (x * 1.05, -a * stride * h * 0.5 - 0.04 * h, t.hip_z * 0.52 + lift * 0.5)
        out.append((knee, foot))
    return out

# ---------------------------------------------------------------- props
def lamp(name='table_lamp'):
    """Small café table lamp (root at the bottom of its base): brass base and stem, cream cone shade, warm bulb."""
    root = bpy.data.objects.new(name, None); L.link(root)
    brass = L.pbr('brass', rgb=(0.85, 0.62, 0.25), rough=0.25, metal=1.0)
    shade = plain('lamp_shade', (0.98, 0.9, 0.72), rough=0.8, emit=0.25)
    parts = [L.cyl(name + '_base', 0.08, 0.09, 0.025, (0, 0, 0.0125), brass, seg=24),
             L.cyl(name + '_stem', 0.012, 0.012, 0.2, (0, 0, 0.12), brass, seg=10),
             L.cyl(name + '_shade', 0.1, 0.055, 0.12, (0, 0, 0.25), shade, seg=24),
             L.sphere(name + '_bulb', 0.03, (0, 0, 0.215), L.glow('bulb', (1.0, 0.8, 0.5), 6.0), seg=12, ring=8)]
    for p in parts: p.parent = root
    return root

def coffee_cup(name, loc, parent=None):
    por = L.pbr('porcelain', rgb=(0.95, 0.95, 0.93), rough=0.25)
    root = bpy.data.objects.new(name, None); L.link(root); root.location = loc
    a = L.cyl(name + '_saucer', 0.065, 0.06, 0.012, (0, 0, 0.006), por, seg=20)
    b = L.cyl(name + '_cup', 0.04, 0.032, 0.06, (0, 0, 0.042), por, seg=20)
    c = L.cyl(name + '_coffee', 0.036, 0.036, 0.005, (0, 0, 0.07), L.pbr('coffee', rgb=(0.15, 0.07, 0.03), rough=0.1), seg=16)
    for p in (a, b, c): p.parent = root
    if parent: parent_keep(root, parent, loc)
    return root

def bistro_table(name, loc, parent):
    marble = L.pbr('marble', rgb=(0.93, 0.92, 0.88), rough=0.2)
    iron = L.pbr('iron', rgb=(0.05, 0.06, 0.06), rough=0.4, metal=0.8)
    root = bpy.data.objects.new(name, None); L.link(root); parent_keep(root, parent, loc)
    for p in (L.cyl(name + '_top', 0.42, 0.42, 0.04, (0, 0, 0.74), marble, seg=36),
              L.cyl(name + '_rim', 0.43, 0.43, 0.02, (0, 0, 0.715), L.pbr('brass', rgb=(0.85, 0.62, 0.25), rough=0.25, metal=1.0), seg=36),
              L.cyl(name + '_pole', 0.03, 0.03, 0.72, (0, 0, 0.36), iron, seg=12),
              L.cyl(name + '_foot', 0.24, 0.26, 0.04, (0, 0, 0.02), iron, seg=24)):
        p.parent = root
    return root

def bistro_chair(name, loc, rot, parent, rgb=(0.12, 0.35, 0.22)):
    met = L.pbr('chair_' + str(rgb), rgb=rgb, rough=0.35, metal=0.6)
    cane = L.pbr('rattan', 'coated_pine', scale=0.5, rgb=(0.8, 0.6, 0.35), tint=(1.0, 0.8, 0.55))
    root = bpy.data.objects.new(name, None); L.link(root); parent_keep(root, parent, loc); root.rotation_euler = (0, 0, rot)
    parts = [L.box(name + '_seat', (0.42, 0.42, 0.04), (0, 0, 0.45), cane, bevel=0.01),
             L.box(name + '_back', (0.42, 0.03, 0.36), (0, 0.2, 0.7), cane, bevel=0.01, rot=(rad(-8), 0, 0))]
    for k, (x, y) in enumerate([(-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)]):
        parts.append(L.cyl(f'{name}_leg{k}', 0.014, 0.014, 0.45 if y < 0 else 0.88, (x, y, 0.225 if y < 0 else 0.44), met, seg=8))
    for p in parts: p.parent = root
    return root

def pot_plant(name, loc, parent, kind='lemon', s=1.0):
    terra = L.pbr('pot_terra', 'clay_roof_tiles', scale=0.4, rgb=(0.75, 0.35, 0.2), tint=(1.0, 0.6, 0.45))
    root = bpy.data.objects.new(name, None); L.link(root); parent_keep(root, parent, loc)
    parts = [L.cyl(name + '_pot', 0.32 * s, 0.24 * s, 0.55 * s, (0, 0, 0.275 * s), terra, seg=24),
             L.cyl(name + '_soil', 0.3 * s, 0.3 * s, 0.02, (0, 0, 0.53 * s), L.pbr('soil', rgb=(0.15, 0.09, 0.05), rough=1.0), seg=20)]
    rnd = random.Random(hash(name) % 1000)
    if kind == 'lemon':
        parts.append(L.cyl(name + '_trunk', 0.03 * s, 0.025 * s, 0.9 * s, (0, 0, 0.98 * s), L.pbr('bark', rgb=(0.3, 0.2, 0.12)), seg=8))
        leaf = L.pbr('leaf', rgb=(0.1, 0.38, 0.12), rough=0.6)
        for k in range(7):
            a = k / 7 * math.tau
            parts.append(L.sphere(f'{name}_can{k}', 0.32 * s, (math.cos(a) * 0.22 * s, math.sin(a) * 0.22 * s, 1.55 * s + rnd.uniform(-0.1, 0.15) * s), leaf, seg=14, ring=10))
        parts.append(L.sphere(name + '_cantop', 0.38 * s, (0, 0, 1.75 * s), leaf, seg=14, ring=10))
        lem = L.pbr('lemon', rgb=(1.0, 0.82, 0.08), rough=0.4)
        for k in range(12):
            a = rnd.uniform(0, math.tau); z = rnd.uniform(1.35, 1.95) * s; rr = 0.5 * s
            parts.append(L.sphere(f'{name}_lem{k}', 0.055 * s, (math.cos(a) * rr, math.sin(a) * rr, z), lem, scale=(1, 1, 1.25), seg=10, ring=8))
    else:   # geraniums
        leaf = L.pbr('gleaf', rgb=(0.12, 0.42, 0.15), rough=0.7); red = L.pbr('geranium', rgb=(0.95, 0.12, 0.15), rough=0.6)
        for k in range(9):
            a = rnd.uniform(0, math.tau); r = rnd.uniform(0, 0.22) * s
            parts.append(L.sphere(f'{name}_gl{k}', 0.12 * s, (math.cos(a) * r, math.sin(a) * r, 0.62 * s), leaf, seg=10, ring=8))
        for k in range(11):
            a = rnd.uniform(0, math.tau); r = rnd.uniform(0, 0.25) * s
            parts.append(L.sphere(f'{name}_fl{k}', 0.07 * s, (math.cos(a) * r, math.sin(a) * r, 0.72 * s + rnd.uniform(0, 0.12) * s), red, seg=10, ring=8))
    for p in parts: p.parent = root
    return root

CAFE_LOC = (40.0, 350.0)
def cafe(loc=CAFE_LOC, rot=0.0, clear=True):
    """The rival's café terrace at the front (valley side) of the sunny town: a raised stone terrace with a balustrade looking
    south across the valley, a warm yellow café with a terracotta roof and a striped orange-and-white awning, marble bistro
    tables with green chairs, coffee cups, lemon trees and geraniums, string lights. Faces -Y (the valley) when rot=0.
    Returns dict: root, z (deck height, world), table (world table-top centres: 0 = rival's table, 1 = next table, 2, 3),
    seats (per table: list of (floor point, rot_z facing the table)), lamp (the table lamp on table 0, an object you can move),
    world(p) (local->world), front_y (local y of the balustrade)."""
    if clear: clear_near(loc, 26, ('thouse',))
    x, y = loc
    zs = [L.height(x + dx, y + dy) for dx in (-9, 0, 9) for dy in (-6, 0, 6)]
    z = max(zs) + 0.6          # deck stands proud of the slope everywhere; the retaining wall goes down into it
    root = bpy.data.objects.new('Cafe', None); L.link(root); root.location = (x, y, z); root.rotation_euler = (0, 0, rot)
    W, D = 18.0, 12.0; fy = -D / 2
    stone = L.pbr('terrace_stone', 'old_stone_wall', scale=2.5, rough=0.85, tint=(1.0, 0.9, 0.75))
    tiles = L.pbr('terrace_tiles', 'cobblestone_floor_01', scale=1.2, rough=0.6, tint=(1.0, 0.78, 0.6))
    cream = L.pbr('cream_stone', 'plastered_wall_02', scale=1.0, rough=0.7, tint=(1.0, 0.95, 0.85))
    parts = []
    parts.append(L.box('cafe_wall', (W + 0.6, D + 0.6, 40), (0, 0, -20.05), stone))                   # retaining block into the slope
    parts.append(L.box('cafe_deck', (W, D, 0.1), (0, 0, -0.05), tiles))
    parts.append(L.box('cafe_coping', (W + 0.9, 0.7, 0.18), (0, fy - 0.1, -0.02), cream, bevel=0.03))
    # balustrade: turned balusters, top rail, end piers
    for k in range(int(W / 0.42)):
        bx = -W / 2 + 0.35 + k * 0.42
        parts.append(L.cyl(f'bal{k}', 0.05, 0.075, 0.78, (bx, fy, 0.47), cream, seg=12))
        parts.append(L.sphere(f'balk{k}', 0.075, (bx, fy, 0.58), cream, scale=(1, 1, 0.7), seg=12, ring=8))
    parts.append(L.box('bal_rail', (W + 0.4, 0.3, 0.14), (0, fy, 0.93), cream, bevel=0.03))
    parts.append(L.box('bal_base', (W + 0.4, 0.32, 0.12), (0, fy, 0.06), cream, bevel=0.02))
    for sx in (-1, 1):
        parts.append(L.box(f'pier{sx}', (0.5, 0.5, 1.15), (sx * (W / 2 + 0.05), fy, 0.575), cream, bevel=0.03))
        parts.append(L.box(f'pier_cap{sx}', (0.62, 0.62, 0.1), (sx * (W / 2 + 0.05), fy, 1.2), cream, bevel=0.02))
        # side balustrades (low walls) so the deck reads as a terrace from any angle
        parts.append(L.box(f'side_wall{sx}', (0.3, D, 0.95), (sx * (W / 2 + 0.05), 0, 0.475), cream, bevel=0.03))
    for p in parts: parent_keep(p, root, p.location.copy())
    # the café building behind the terrace (L.house: windows + door on its -Y face)
    wall = L.pbr('cafe_plaster', 'plastered_wall_02', scale=3, rough=0.9, tint=(1.0, 0.82, 0.45))
    terra = L.pbr('terracotta', 'clay_roof_tiles', scale=2.5, rough=0.7, tint=(1.0, 0.75, 0.6))
    hb = L.house('cafe_house', 17, 8, 7.5, (0, 0, 0), 0.0, wall, terra, snowy=False, windows_lit=False, door_rgb=(0.1, 0.3, 0.2))
    parent_keep(hb, root, (0, D / 2 + 4.0, 0))
    # awning: striped orange/white, sloping out from the facade, with a scalloped valance and two arms
    aw = stripes('awning', (0.98, 0.42, 0.04), (0.98, 0.95, 0.9), width=0.55, axis=0)
    ay0, ay1, az0, az1, aw_w = D / 2 - 0.02, D / 2 - 3.6, 3.6, 2.75, 15.0
    a = tri_obj('awning', [(-aw_w / 2, ay0, az0), (aw_w / 2, ay0, az0), (aw_w / 2, ay1, az1), (-aw_w / 2, ay1, az1)], [(0, 1, 2, 3)], aw, root, solid=0.03)
    n_sc = 26
    for k in range(n_sc):
        sx = -aw_w / 2 + (k + 0.5) * aw_w / n_sc
        sc = L.cyl(f'scallop{k}', aw_w / n_sc / 2, aw_w / n_sc / 2, 0.02, (sx, ay1 - 0.01, az1 - 0.02), aw, seg=16, rot=(rad(90), 0, 0))
        parent_keep(sc, root, sc.location.copy())
    iron = L.pbr('iron', rgb=(0.05, 0.06, 0.06), rough=0.4, metal=0.8)
    for sx in (-1, 1):
        av = Vector((sx * aw_w * 0.45, ay1 + 0.1, az1)) - Vector((sx * aw_w * 0.45, ay0, az0 - 1.3))
        arm = L.box(f'aw_arm{sx}', (0.05, 0.05, av.length), (Vector((sx * aw_w * 0.45, ay0, az0 - 1.3)) + Vector((sx * aw_w * 0.45, ay1 + 0.1, az1))) / 2, iron)
        arm.rotation_euler = Vector((0, 0, 1)).rotation_difference(av.normalized()).to_euler(); parent_keep(arm, root, arm.location.copy())
    # string lights: two iron poles at the front corners, a sagging line of warm bulbs to the awning
    bulb = L.glow('string_bulb', (1.0, 0.78, 0.45), 5.0); wire = L.pbr('wire', rgb=(0.03, 0.03, 0.03), rough=0.5)
    for sx in (-1, 1):
        pole = L.cyl(f'lpole{sx}', 0.04, 0.04, 3.6, (sx * (W / 2 - 0.2), fy + 0.35, 1.8), iron, seg=10); parent_keep(pole, root, pole.location.copy())
        a0 = Vector((sx * (W / 2 - 0.2), fy + 0.35, 3.55)); a1 = Vector((sx * 1.0, ay1 + 0.05, az1 + 0.02))
        pts = [a0.lerp(a1, t) - Vector((0, 0, math.sin(t * math.pi) * 0.45)) for t in [i / 10 for i in range(11)]]
        wo = L.tube(f'lwire{sx}', [tuple(p) for p in pts], 0.008, wire, root)
        for i, p in enumerate(pts[1:-1]):
            b = L.sphere(f'lbulb{sx}{i}', 0.045, p - Vector((0, 0, 0.06)), bulb, seg=10, ring=6); parent_keep(b, root, b.location.copy())
    # tables + chairs (0 = the rival's table at the front, 1 = the townspeople's table next to it)
    T = [(-1.0, -2.2), (0.8, -4.55), (-5.6, -2.8), (5.8, 0.8), (-4.2, 2.6)]
    tables, seats = [], []
    for i, (tx, ty) in enumerate(T):
        bistro_table(f'ctable{i}', (tx, ty, 0), root)
        ss = []
        n = 3 if i != 0 else 2
        angs = [210, 270, 330] if i == 1 else [90 + k * 360 / n + i * 25 for k in range(n)]   # table 1: everyone faces north (the café)
        for k, angd in enumerate(angs):
            ang = rad(angd)
            cx, cy = tx + math.cos(ang) * 0.72, ty + math.sin(ang) * 0.72
            face = math.atan2(ty - cy, tx - cx) + math.pi / 2        # Toon faces -Y: rot_z so it faces the table
            bistro_chair(f'cchair{i}{k}', (cx, cy, 0), face, root)
            ss.append(((cx, cy, 0), face))
        tables.append((tx, ty, 0.76)); seats.append(ss)
        for k in range(2 if i else 1):
            a = rad(30 + 140 * k + i * 40)
            coffee_cup(f'cup{i}{k}', (tx + math.cos(a) * 0.22, ty + math.sin(a) * 0.22, 0.76), root)
        vz = L.cyl(f'vase{i}', 0.03, 0.04, 0.12, (tx - 0.12, ty + 0.15, 0.82), L.pbr('vase_glass', rgb=(0.6, 0.8, 0.9), rough=0.05), seg=12)
        parent_keep(vz, root, vz.location.copy())
        fl = L.sphere(f'vflower{i}', 0.045, (tx - 0.12, ty + 0.15, 0.93), L.pbr('geranium', rgb=(0.95, 0.12, 0.15), rough=0.6), seg=10, ring=8)
        parent_keep(fl, root, fl.location.copy())
    # an orange umbrella over the far table
    tx, ty = T[3]
    pole = L.cyl('umb_pole', 0.025, 0.025, 2.4, (tx, ty, 1.2), L.pbr('brass', rgb=(0.85, 0.62, 0.25), rough=0.25, metal=1.0), seg=10)
    parent_keep(pole, root, pole.location.copy())
    um = L.cyl('umbrella', 1.4, 0.05, 0.5, (tx, ty, 2.35), stripes('umb_stripes', (0.98, 0.42, 0.04), (0.98, 0.95, 0.9), width=0.35, axis=0), seg=16, smooth=False)
    parent_keep(um, root, um.location.copy())
    # plants
    for k, (px, py, kind, s) in enumerate([(-W / 2 + 0.7, fy + 0.8, 'lemon', 1.0), (W / 2 - 0.7, fy + 0.8, 'lemon', 1.05),
                                           (-W / 2 + 0.6, D / 2 - 0.8, 'geranium', 1.2), (W / 2 - 0.6, D / 2 - 0.8, 'geranium', 1.2),
                                           (-7.2, D / 2 - 0.6, 'lemon', 0.9), (7.4, D / 2 - 0.6, 'geranium', 1.0)]):
        pot_plant(f'plant{k}', (px, py, 0), root, kind, s)
    for k in range(9):    # geranium boxes on the balustrade rail
        bx = -W / 2 + 1.2 + k * (W - 2.4) / 8
        pb = L.box(f'fbox{k}', (0.7, 0.24, 0.18), (bx, fy, 1.09), L.pbr('pot_terra', 'clay_roof_tiles', scale=0.4, rgb=(0.75, 0.35, 0.2), tint=(1.0, 0.6, 0.45)), bevel=0.02)
        parent_keep(pb, root, pb.location.copy())
        for j in range(5):
            fl = L.sphere(f'fbf{k}{j}', 0.07, (bx - 0.26 + j * 0.13, fy + (0.04 if j % 2 else -0.04), 1.22 + (j % 2) * 0.04),
                          L.pbr('geranium', rgb=(0.95, 0.12, 0.15), rough=0.6) if j % 2 == 0 else L.pbr('gleaf', rgb=(0.12, 0.42, 0.15), rough=0.7), seg=10, ring=8)
            parent_keep(fl, root, fl.location.copy())
    # the table lamp on the rival's table
    lp = lamp('table_lamp'); tx, ty, tz = tables[0]
    bpy.context.view_layer.update()
    M = root.matrix_world.copy()
    world = lambda p: M @ Vector(p)
    lp.location = world((tx + 0.18, ty + 0.12, tz))
    return dict(root=root, z=z, table=[world(t) for t in tables], seats=[[(world(p), r + rot) for p, r in ss] for ss in seats],
                lamp=lp, world=world, front_y=fy, W=W, D=D)

def moon(direction, dist=9000.0, size_deg=3.2, rgb=(0.86, 0.89, 0.96), strength=1.0, alpha=0.82, sun_dir=None):
    """Pale daytime moon (bigger than life so it reads in a vertical frame); visible to the camera only. It is a gibbous
    moon lit from the sun's side with a soft terminator, so it never reads as a second sun."""
    d = Vector(direction).normalized(); r = dist * math.tan(rad(size_deg) / 2)
    S = Vector(sun_dir) if sun_dir else Vector((0, -math.cos(rad(34)), math.sin(rad(34))))
    side = (S - d * S.dot(d)); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    Ldir = (side * 0.8 - d * 0.45).normalized()
    m, nt = L._nt('Moon'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 4
    Ln.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.42; cr.inputs['From Max'].default_value = 0.6
    cr.inputs['To Min'].default_value = 0.6; cr.inputs['To Max'].default_value = 1.0; Ln.new(nz.outputs['Fac'], cr.inputs['Value'])
    cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.blend_type = 'MULTIPLY'; cm.inputs['Factor'].default_value = 1.0
    cm.inputs[6].default_value = (*rgb, 1); Ln.new(cr.outputs[0], cm.inputs[7])
    Ln.new(cm.outputs[2], e.inputs['Color']); e.inputs['Strength'].default_value = strength * L.gain()
    g = N.new('ShaderNodeNewGeometry'); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'
    dt.inputs[1].default_value = tuple(Ldir); Ln.new(g.outputs['Normal'], dt.inputs[0])
    lit = N.new('ShaderNodeMapRange'); lit.inputs['From Min'].default_value = -0.12; lit.inputs['From Max'].default_value = 0.12
    lit.inputs['To Max'].default_value = alpha; Ln.new(dt.outputs['Value'], lit.inputs['Value'])
    Ln.new(lit.outputs[0], mx.inputs['Fac']); Ln.new(tr.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], o.inputs['Surface'])
    s = L.sphere('moon', r, tuple(d * dist), m, seg=32, ring=16)
    for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        setattr(s, a, False)
    return s

def moon_from(origin, azim_deg, elev_deg, dist=9000.0, **kw):
    """Moon seen from origin at a compass azimuth (0 = south, +90 = east) and elevation."""
    a, e = rad(azim_deg), rad(elev_deg)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o = moon(d, dist, **kw); o.location = Vector(origin) + d * dist; return o

def bare_frame(pivot):
    """Shot 4 continuity: the A-frame stands empty on the ledge (no panel, no backing, no ribs) until shot 7."""
    for o in pivot.children_recursive:
        o.hide_render = True
    return pivot

def hat(name='mayor_hat', rgb=(0.06, 0.09, 0.2), band=(0.45, 0.06, 0.08), size=1.0):
    """Felt hat (flat toon colour + ink) for the mayor to hold on in the rotor wind / hold in his hands.
    Root at the brim centre; crown up +Z."""
    root = bpy.data.objects.new(name, None); L.link(root)
    m = L.toon(name + '_felt', rgb); b = L.toon(name + '_band', band)
    s = size
    br = L.cyl(name + '_brim', 0.2 * s, 0.2 * s, 0.022 * s, (0, 0, 0.011 * s), m, seg=32); br.scale = (1, 1.12, 1)
    cr = L.cyl(name + '_crown', 0.125 * s, 0.11 * s, 0.13 * s, (0, 0, 0.085 * s), m, seg=32); cr.scale = (1, 1.1, 1)
    bd = L.cyl(name + '_hband', 0.128 * s, 0.124 * s, 0.035 * s, (0, 0, 0.04 * s), b, seg=32); bd.scale = (1, 1.1, 1)
    for p in (br, cr, bd): p.parent = root; L.outline(p, 0.008 * s)
    return root

def hat_on_head(t):
    """Local (root-space) position of a hat sitting on the top of a toon's head."""
    return Vector((0, 0, t.head_z + t.r * 0.86))

# ---------------------------------------------------------------- helicopter + panel
def helicopter(name='heli', rgb=(0.82, 0.06, 0.05)):
    """Red utility helicopter (about 11 m long). Root at the skids' bottom centre, nose to -Y. Returns dict with root, rotor
    (spin about Z), tail_rotor (spin about X), hook (local point under the belly for the cable)."""
    root = bpy.data.objects.new(name, None); L.link(root)
    red = L.pbr('heli_red', rgb=rgb, rough=0.25, metal=0.3); white = L.pbr('heli_white', rgb=(0.93, 0.93, 0.92), rough=0.3)
    glass = L.pbr('heli_glass', rgb=(0.05, 0.1, 0.16), rough=0.03, metal=0.5); dark = L.pbr('heli_dark', rgb=(0.06, 0.06, 0.07), rough=0.4, metal=0.6)
    P = []
    body = L.sphere(name + '_body', 1.0, (0, -0.2, 1.75), red, scale=(1.15, 2.2, 1.05)); P.append(body)
    P.append(L.sphere(name + '_glass', 1.0, (0, -1.05, 1.95), glass, scale=(1.0, 1.35, 0.8)))
    P.append(L.box(name + '_stripe', (2.36, 3.0, 0.18), (0, 0.2, 1.35), white, bevel=0.08))
    P.append(L.cyl(name + '_boom', 0.38, 0.14, 5.5, (0, 3.9, 2.05), red, seg=20, rot=(rad(-90 + 3), 0, 0)))
    P.append(L.box(name + '_fin', (0.1, 0.9, 1.5), (0, 6.6, 2.75), red, bevel=0.04, rot=(rad(-18), 0, 0)))
    P.append(L.box(name + '_hstab', (1.5, 0.45, 0.07), (0, 6.2, 2.15), red, bevel=0.02))
    P.append(L.cyl(name + '_engine', 0.55, 0.45, 1.6, (0, 0.6, 2.85), red, seg=20, rot=(rad(90), 0, 0)))
    P.append(L.cyl(name + '_mast', 0.1, 0.1, 0.6, (0, 0, 3.3), dark, seg=12))
    for sx in (-1, 1):
        P.append(L.cyl(f'{name}_skid{sx}', 0.07, 0.07, 4.2, (sx * 1.05, -0.2, 0.07), dark, seg=10, rot=(rad(90), 0, 0)))
        for yy in (-1.2, 0.8):
            st = L.box(f'{name}_strut{sx}{yy}', (0.08, 0.08, 1.1), (sx * 0.85, yy, 0.6), dark, rot=(0, rad(sx * 20), 0)); P.append(st)
    for p in P: p.parent = root
    rotor = bpy.data.objects.new(name + '_rotor', None); L.link(rotor); parent_keep(rotor, root, (0, 0, 3.62))
    for k in range(4):
        bl = L.box(f'{name}_blade{k}', (5.2, 0.28, 0.05), (2.6, 0, 0), dark, rot=(rad(4), 0, 0))
        piv = bpy.data.objects.new(f'{name}_bp{k}', None); L.link(piv); piv.parent = rotor; piv.rotation_euler = (0, 0, k * math.pi / 2)
        bl.parent = piv
    hub = L.cyl(name + '_hub', 0.22, 0.22, 0.2, (0, 0, 0), dark, seg=16); hub.parent = rotor
    # motion-blur disc so the spinning rotor reads at 12 fps
    dm, dnt = L._nt('rotor_blur'); dnt.nodes.clear(); o = dnt.nodes.new('ShaderNodeOutputMaterial'); tr = dnt.nodes.new('ShaderNodeBsdfTransparent')
    df = dnt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (0.08, 0.08, 0.09, 1); mx = dnt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.1
    dnt.links.new(tr.outputs[0], mx.inputs[1]); dnt.links.new(df.outputs[0], mx.inputs[2]); dnt.links.new(mx.outputs[0], o.inputs['Surface'])
    disc = L.cyl(name + '_blur', 5.2, 5.2, 0.01, (0, 0, 0.02), dm, seg=48); disc.parent = rotor; disc.visible_shadow = False
    trot = bpy.data.objects.new(name + '_trotor', None); L.link(trot); parent_keep(trot, root, (0.18, 6.85, 2.95))
    for k in range(2):
        b = L.box(f'{name}_tb{k}', (0.03, 0.12, 1.3), (0, 0, 0), dark, rot=(k * math.pi / 2, 0, 0)); b.parent = trot
    hook = Vector((0, -0.2, 0.7))
    return dict(root=root, rotor=rotor, tail_rotor=trot, hook=hook)

def steel_panel(name='panel', w=4.0, h=2.5):
    """A mirror panel on its way up: polished steel face (+ glints) on a grey steel frame, with a 4-strap sling to one hook.
    Root at the sling's hook point; the panel hangs below it."""
    root = bpy.data.objects.new(name, None); L.link(root)
    steel = L.pbr('frame_steel', 'metal_plate', scale=1.5, rough=0.45, metal=0.9, tint=(0.55, 0.57, 0.6))
    drop = 2.2
    face = L.box(name + '_face', (w, 0.06, h), (0, -0.05, -drop - h / 2), L.steel_mirror()); face.parent = root
    back = L.box(name + '_back', (w + 0.2, 0.12, h + 0.2), (0, 0.04, -drop - h / 2), steel, bevel=0.03); back.parent = root
    strap = L.pbr('strap', rgb=(0.95, 0.75, 0.05), rough=0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            L.tube(f'{name}_sling{sx}{sy}', [(0, 0, 0), (sx * (w / 2 - 0.15), sy * 0.06, -drop)], 0.025, strap, root)
    return root

# ---------------------------------------------------------------- cars + luggage
def car(name, rgb, seed=0):
    """Small two-box hatchback (about 3.6 m), nose to -Y, root at ground centre. Returns dict: root, wheels (spin about X),
    brake (material whose emission is keyed for brake lights), rack (local z of the roof rack top)."""
    root = bpy.data.objects.new(name, None); L.link(root)
    paint = L.pbr(name + '_paint', rgb=rgb, rough=0.2, metal=0.4)
    glass = L.pbr('car_glass', rgb=(0.08, 0.12, 0.16), rough=0.03, metal=0.4)
    chrome = L.pbr('chrome', rgb=(0.85, 0.86, 0.88), rough=0.12, metal=1.0); tyre = L.pbr('tyre', rgb=(0.03, 0.03, 0.03), rough=0.7)
    P = []
    lower = L.box(name + '_lower', (1.62, 3.5, 0.62), (0, 0, 0.62), paint, bevel=0.18); lower.modifiers.new('sub', 'SUBSURF').levels = 1; P.append(lower)
    # open cabin (roof + pillars + see-through glass) so the family inside shows through the windows
    P.append(L.box(name + '_roof', (1.42, 2.0, 0.1), (0, 0.3, 1.5), paint, bevel=0.05))
    for sx in (-1, 1):
        for yy, tilt in ((-0.72, -28), (1.28, 14)):
            P.append(L.box(f'{name}_pillar{sx}{yy}', (0.08, 0.1, 0.62), (sx * 0.66, yy + (0.12 if yy < 0 else -0.06), 1.2), paint, rot=(rad(tilt), 0, 0)))
        P.append(L.box(f'{name}_bpil{sx}', (0.07, 0.08, 0.56), (sx * 0.68, 0.3, 1.2), paint))
    gl, gnt = L._nt('car_window'); gnt.nodes.clear(); go = gnt.nodes.new('ShaderNodeOutputMaterial')
    gt = gnt.nodes.new('ShaderNodeBsdfTransparent'); gg = gnt.nodes.new('ShaderNodeBsdfGlossy'); gg.inputs['Roughness'].default_value = 0.05
    gm = gnt.nodes.new('ShaderNodeMixShader'); gm.inputs['Fac'].default_value = 0.22
    gnt.links.new(gt.outputs[0], gm.inputs[1]); gnt.links.new(gg.outputs[0], gm.inputs[2]); gnt.links.new(gm.outputs[0], go.inputs['Surface'])
    for sx in (-1, 1):
        w = L.box(f'{name}_wins{sx}', (0.02, 1.9, 0.52), (sx * 0.69, 0.3, 1.2), gl); w.visible_shadow = False; P.append(w)
    w = L.box(name + '_win_front', (1.3, 0.02, 0.6), (0, -0.62, 1.2), gl, rot=(rad(-28), 0, 0)); w.visible_shadow = False; P.append(w)
    w = L.box(name + '_win_back', (1.3, 0.02, 0.56), (0, 1.25, 1.2), gl, rot=(rad(14), 0, 0)); w.visible_shadow = False; P.append(w)
    P.append(L.box(name + '_seatF', (1.3, 0.5, 0.12), (0, -0.15, 0.6), L.pbr('seat', rgb=(0.15, 0.13, 0.12), rough=0.8)))
    P.append(L.box(name + '_seatB', (1.3, 0.5, 0.12), (0, 0.8, 0.6), L.pbr('seat', rgb=(0.15, 0.13, 0.12), rough=0.8)))
    P.append(L.box(name + '_bumpF', (1.66, 0.14, 0.16), (0, -1.78, 0.38), chrome, bevel=0.05))
    P.append(L.box(name + '_bumpB', (1.66, 0.14, 0.16), (0, 1.78, 0.38), chrome, bevel=0.05))
    head = L.glow('headlight', (1.0, 0.95, 0.8), 2.0)
    for sx in (-1, 1):
        P.append(L.sphere(f'{name}_head{sx}', 0.13, (sx * 0.55, -1.74, 0.68), head, scale=(1, 0.5, 1), seg=16, ring=10))
    bm, bnt = L._nt(name + '_brake'); p = bnt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0.5, 0.02, 0.02, 1)
    p.inputs['Emission Color'].default_value = (1.0, 0.05, 0.03, 1); p.inputs['Emission Strength'].default_value = 0.3 * L.gain()
    for sx in (-1, 1):
        P.append(L.box(f'{name}_tail{sx}', (0.3, 0.08, 0.2), (sx * 0.62, 1.76, 0.75), bm, bevel=0.03))
    wheels = []
    for k, (sx, sy) in enumerate([(-1, -1.15), (1, -1.15), (-1, 1.15), (1, 1.15)]):
        w = bpy.data.objects.new(f'{name}_wheel{k}', None); L.link(w); parent_keep(w, root, (sx * 0.74, sy, 0.31))
        t = L.cyl(f'{name}_tyre{k}', 0.31, 0.31, 0.22, (0, 0, 0), tyre, seg=24, rot=(0, rad(90), 0)); t.parent = w
        hc = L.cyl(f'{name}_hub{k}', 0.16, 0.16, 0.24, (0, 0, 0), chrome, seg=6, rot=(0, rad(90), 0), smooth=False); hc.parent = w
        wheels.append(w)
    for sx in (-1, 1):
        P.append(L.box(f'{name}_rack{sx}', (0.05, 1.9, 0.05), (sx * 0.55, 0.25, 1.53), chrome))
    for yy in (-0.5, 0.5, 1.0):
        P.append(L.box(f'{name}_rackx{yy}', (1.15, 0.05, 0.04), (0, 0.25 + yy * 0.9, 1.53), chrome))
    for p_ in P: p_.parent = root
    return dict(root=root, wheels=wheels, brake=p, rack=1.56)

def key_brake(c, f, on):
    c['brake'].inputs['Emission Strength'].default_value = (14.0 if on else 0.3) * L.gain()
    c['brake'].inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

def suitcase(name, rgb, size=(0.55, 0.25, 0.4)):
    root = bpy.data.objects.new(name, None); L.link(root)
    b = L.box(name + '_body', size, (0, 0, size[2] / 2), L.pbr(name + '_mat', rgb=rgb, rough=0.45), bevel=0.04); b.parent = root
    h = L.box(name + '_handle', (0.16, 0.03, 0.05), (0, 0, size[2] + 0.03), L.pbr('tyre', rgb=(0.03, 0.03, 0.03), rough=0.7)); h.parent = root
    for sx in (-1, 1):
        s = L.box(f'{name}_strap{sx}', (0.04, size[1] + 0.01, size[2] + 0.01), (sx * size[0] * 0.3, 0, size[2] / 2), L.pbr('strap_brown', rgb=(0.3, 0.17, 0.08), rough=0.6)); s.parent = root
    return root

def crib(name='crib'):
    """Small wooden baby crib (1.0 x 0.55 x 0.7), root at the bottom centre."""
    root = bpy.data.objects.new(name, None); L.link(root)
    wood = L.pbr('crib_wood', 'coated_pine', scale=0.6, rgb=(0.9, 0.85, 0.75), tint=(1.0, 0.95, 0.85))
    P = [L.box(name + '_base', (1.0, 0.55, 0.06), (0, 0, 0.2), wood)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(L.box(f'{name}_post{sx}{sy}', (0.05, 0.05, 0.75), (sx * 0.48, sy * 0.25, 0.375), wood))
        P.append(L.box(f'{name}_end{sx}', (0.04, 0.55, 0.45), (sx * 0.48, 0, 0.45), wood))
    for sy in (-1, 1):
        P.append(L.box(f'{name}_rail{sy}', (1.0, 0.04, 0.04), (0, sy * 0.25, 0.7), wood))
        for k in range(9):
            P.append(L.box(f'{name}_slat{sy}{k}', (0.025, 0.025, 0.48), (-0.4 + k * 0.1, sy * 0.25, 0.46), wood))
    P.append(L.box(name + '_blanket', (0.9, 0.46, 0.08), (0, 0, 0.27), L.pbr('blanket', rgb=(0.55, 0.75, 0.95), rough=0.9), bevel=0.03))
    for p in P: p.parent = root
    return root

def rocking_horse(name='rhorse'):
    """Painted wooden rocking horse (about 0.9 m long), root at the bottom centre, facing -X."""
    root = bpy.data.objects.new(name, None); L.link(root)
    wood = L.pbr('rh_wood', 'coated_pine', scale=0.5, rgb=(0.95, 0.95, 0.92), tint=(1.0, 0.98, 0.95))
    red = L.pbr('rh_red', rgb=(0.8, 0.1, 0.08), rough=0.4); mane = L.pbr('rh_mane', rgb=(0.15, 0.08, 0.04), rough=0.8)
    P = [L.sphere(name + '_body', 0.2, (0, 0, 0.55), wood, scale=(1.8, 0.8, 0.9), seg=24, ring=16),
         L.sphere(name + '_neck', 0.1, (-0.32, 0, 0.7), wood, scale=(1, 0.8, 1.8), seg=16, ring=12),
         L.sphere(name + '_head', 0.1, (-0.42, 0, 0.85), wood, scale=(1.7, 0.75, 0.9), seg=16, ring=12),
         L.box(name + '_mane', (0.2, 0.05, 0.25), (-0.27, 0, 0.82), mane, bevel=0.02, rot=(0, rad(-30), 0)),
         L.box(name + '_saddle', (0.22, 0.34, 0.05), (0.02, 0, 0.72), red, bevel=0.02)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(L.cyl(f'{name}_leg{sx}{sy}', 0.03, 0.025, 0.42, (sx * 0.22, sy * 0.1, 0.3), wood, seg=10, rot=(sy * rad(8), sx * rad(-12), 0)))
    for sy in (-1, 1):   # rockers: shallow arcs
        pts = [(math.sin(a) * 0.55, sy * 0.13, 0.62 - math.cos(a) * 0.55) for a in [rad(v) for v in range(-45, 46, 15)]]
        P.append(L.tube(f'{name}_rocker{sy}', pts, 0.025, red))
    for p in P: p.parent = root
    return root

def puff_mat():
    key = ('puff',)
    if key in L._M: return L._M[key]
    m, nt = L._nt('SnowPuff'); nt.nodes.clear(); N, Ln = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (0.88, 0.92, 1.0, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.05; mr.inputs['To Max'].default_value = 0.8
    Ln.new(lw.outputs['Facing'], mr.inputs['Value']); Ln.new(mr.outputs[0], mx.inputs['Fac'])
    Ln.new(d.outputs[0], mx.inputs[1]); Ln.new(tr.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], o.inputs['Surface'])
    L._M[key] = m; return m

def spruce_mesh(name='spruce_mesh', up_y=False):
    """One snowy spruce (about 10 m): trunk, four needle tiers, a snow cap on each tier. up_y=True builds it along +Y,
    which is what lib's hair particles (rotation GLOB_Z) turn to world +Z (tested)."""
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    bm = bmesh.new(); mats = []
    def cone(r1, r2, d, z, segs, mi):
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=d)
        bmesh.ops.translate(bm, vec=(0, 0, z), verts=g['verts'])
        for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mi
    cone(0.3, 0.2, 2.4, 1.0, 8, 0)
    for r, z in [(2.5, 3.2), (2.0, 5.2), (1.4, 7.0), (0.75, 8.5)]:
        cone(r, 0.0, 3.2, z, 10, 1)
        cone(r * 0.62, 0.0, 1.3, z + 1.05, 10, 2)
    if up_y: bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rad(-90), 3, 'X'))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(L.pbr('bark', rgb=(0.25, 0.16, 0.1)))
    me.materials.append(L.pbr('spruce', rgb=(0.06, 0.2, 0.12), rough=0.85))
    me.materials.append(L.pbr('snowcap', rgb=(0.93, 0.95, 1.0), rough=0.6))
    return me

def fix_forest(terrain_obj):
    """lib.forest() bug: its collection instancing picks ONE part per particle and lays it on its side, so the forest renders
    as scattered green shards. Re-point the same particle system (same density map, count, sizes) at a whole spruce built
    along +X so it stands upright."""
    mod = terrain_obj.modifiers.get('forest')
    if mod is None: return None
    st = mod.particle_system.settings
    proto = bpy.data.objects.new('spruce_proto', spruce_mesh('spruce_mesh_y', up_y=True)); L.link(proto)
    proto.location = (0, 0, -2000)
    st.render_type = 'OBJECT'; st.instance_object = proto; st.particle_size = 1.3; st.size_random = 0.45
    st.phase_factor_random = 0.0; st.rotation_factor_random = 0.0
    return st

def spruces(points, seed=1, name='spr'):
    """Upright snowy spruces at world (x, y[, scale]) points, sitting on the terrain (one shared mesh, linked copies).
    Use instead of lib.forest() near the camera: up close lib's particle pines read as flat green shards."""
    me = spruce_mesh()
    rnd = random.Random(seed); out = []
    for k, p in enumerate(points):
        sc = p[2] if len(p) > 2 else rnd.uniform(0.7, 1.4)
        o = bpy.data.objects.new(f'{name}{k}', me); L.link(o)
        o.location = (p[0], p[1], L.height(p[0], p[1]) - 0.3); o.scale = (sc, sc, sc * rnd.uniform(0.9, 1.2)); o.rotation_euler = (0, 0, rnd.uniform(0, 6.3))
        out.append(o)
    return out

def snow_flakes(name, centre, n=140, seed=3, r1=14.0, f0=6, f1=41, height=(0.1, 3.2), size=(0.025, 0.06)):
    """Fine snow whipped outwards by rotor wash: small flakes racing from centre past everything, tumbling up and down."""
    rnd = random.Random(seed); out = []
    mat = L.pbr('flake', rgb=(0.92, 0.95, 1.0), rough=0.7); c = Vector(centre)
    for k in range(n):
        a = rnd.uniform(0, math.tau); st = rnd.randint(f0, max(f0, f1 - 8)); life = rnd.randint(6, 14); en = min(f1, st + life)
        z0 = rnd.uniform(*height) * 0.3; z1 = rnd.uniform(*height)
        d0 = rnd.uniform(1.0, 4.0); d1 = d0 + rnd.uniform(0.5, 1.0) * r1
        o = L.sphere(f'{name}{k}', rnd.uniform(*size), c, mat, seg=8, ring=6); o.visible_shadow = False
        dv = Vector((math.cos(a), math.sin(a), 0))
        for f, p, sc in ((f0, c + dv * d0 + Vector((0, 0, z0)), 0.001), (st, c + dv * d0 + Vector((0, 0, z0)), 1.0),
                         (en, c + dv * d1 + Vector((0, 0, z1)), 1.0), (min(f1, en + 1), c + dv * d1 + Vector((0, 0, z1)), 0.001)):
            o.location = p; o.scale = (sc,) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        if st > f0:
            o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=st - 1)
        out.append(o)
    return out

def snow_puffs(name, centre, n=46, seed=2, r0=1.0, r1=11.0, f0=1, f1=40, rise=3.0, size=(0.4, 1.1)):
    """Rotor wash: snow puffs that blast outwards and up from centre between frames f0 and f1, growing then fading out."""
    rnd = random.Random(seed); out = []
    mat = puff_mat()
    tex = bpy.data.textures.get('puff_clouds') or bpy.data.textures.new('puff_clouds', 'CLOUDS')
    tex.noise_scale = 0.45
    c = Vector(centre)
    for k in range(n):
        a = rnd.uniform(0, math.tau); s = rnd.uniform(*size); d0 = rnd.uniform(0.6, 1.0) * r0; d1 = rnd.uniform(0.6, 1.0) * r1
        st = f0 + rnd.randint(0, max(1, (f1 - f0) // 3)); en = min(f1, st + rnd.randint((f1 - f0) // 2, f1 - f0))
        o = L.sphere(f'{name}{k}', 1.0, c, mat, seg=16, ring=10); o.visible_shadow = False
        dm = o.modifiers.new('lumpy', 'DISPLACE'); dm.texture = tex; dm.strength = 0.55; dm.texture_coords = 'LOCAL'
        o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        dirv = Vector((math.cos(a), math.sin(a), 0))
        o.location = c + dirv * d0; o.scale = (0.001,) * 3; o.keyframe_insert('location', frame=f0); o.keyframe_insert('scale', frame=f0)
        o.location = c + dirv * d0; o.scale = (0.001,) * 3; o.keyframe_insert('location', frame=st); o.keyframe_insert('scale', frame=st)
        mid = (st + en) // 2
        o.location = c + dirv * (d0 + d1) * 0.5 + Vector((0, 0, rise * 0.5)); o.scale = (s, s, s * 0.7); o.keyframe_insert('location', frame=mid); o.keyframe_insert('scale', frame=mid)
        o.location = c + dirv * d1 + Vector((0, 0, rise * rnd.uniform(0.6, 1.2))); o.scale = (0.001,) * 3; o.keyframe_insert('location', frame=en); o.keyframe_insert('scale', frame=en)
        out.append(o)
    return out

# ---------------------------------------------------------------- village lane + road out of the valley
def lane(start, length=46.0, width=5.0, seed=8, clear=True, bend=1, open_end=6.0):
    """A narrow cobbled village lane running north (+Y) from start, lined with old stone houses (lib.house) on both sides,
    ending in a bend (bend=+1 turns east, -1 west). Returns dict: z, pts (the centre line as world points, incl. the bend)."""
    x0, y0 = start; z0 = L.height(x0, y0)
    if clear: clear_near((x0, y0 + length / 2), length * 0.75 + 8, ('house',))
    rnd = random.Random(seed)
    walls = [L.pbr('stone_a', 'old_stone_wall', scale=3, rough=0.85), L.pbr('plaster_a', 'plastered_wall_02', scale=3, rough=0.9, tint=(0.95, 0.9, 0.8)),
             L.pbr('stone_b', 'castle_wall_slates', scale=2.5, rough=0.85, tint=(0.9, 0.88, 0.85))]
    slate = L.pbr('slate', 'grey_roof_tiles', scale=2.5, rough=0.7, tint=(0.75, 0.78, 0.85))
    cob = L.pbr('lane_cobbles', 'cobblestone_floor_01', scale=1.6, rough=0.8, snow=0.35, snow_scale=1)
    # cobbled strip (thick so it never floats on the noisy floor) + snow banks along the walls
    L.box('lane_road', (width, length + 4, 1.0), (x0, y0 + length / 2, z0 - 0.42), cob)
    snowm = L.pbr('snowbank', rgb=(0.9, 0.93, 1.0), rough=0.6)
    for sx in (-1, 1):
        for k in range(int(length / 3)):
            sb = L.sphere(f'bank{sx}{k}', 0.6, (x0 + sx * (width / 2 - 0.1), y0 + 1.5 + k * 3 + rnd.uniform(-0.6, 0.6), z0 + 0.05), snowm, scale=(0.9, 2.2, 0.45), seg=12, ring=8)
    # houses: gable-end rows, doors facing the lane
    y = y0 - 4
    k = 0
    while y < y0 + length - open_end:
        for sx in (-1, 1):
            w = rnd.uniform(6.5, 9); d = rnd.uniform(6.5, 8); h = rnd.choice([6, 6.5, 9, 9.5])
            hx = x0 + sx * (width / 2 + d / 2 + 0.3)
            zmin = min(L.height(hx + dx, y + w / 2 + dy) for dx in (-d / 2, d / 2) for dy in (-w / 2, w / 2))
            L.house(f'lhouse{k}', w, d, h, (hx, y + w / 2, zmin - 0.4), rad(90) * sx * -1 + (0 if sx < 0 else 0), rnd.choice(walls), slate,
                    windows_lit=rnd.random() < 0.7)
            k += 1
        y += rnd.uniform(7.0, 9.0)
    # the bend: the lane opens to the valley floor and turns towards the road out
    end = Vector((x0, y0 + length, z0))
    pts = [Vector((x0, y0 - 6, z0)), Vector((x0, y0 + length * 0.5, z0)), end,
           end + Vector((bend * 6, 7, 0)), end + Vector((bend * 16, 10, 0)), end + Vector((bend * 40, 14, 0))]
    return dict(z=z0, pts=pts, end=end)

def road(pts, width=4.4, name='road', step=2.0):
    """Asphalt-and-snow ribbon road following the terrain through the given XY points (smooth polyline)."""
    asphalt = L.pbr('asphalt', 'brushed_concrete', scale=2, rgb=(0.3, 0.3, 0.32), rough=0.85, tint=(0.45, 0.45, 0.5), snow=0.25, snow_scale=2)
    bm = bmesh.new(); prev = None; dense = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int((Vector(b[:2]) - Vector(a[:2])).length / step))
        for i in range(n): dense.append(Vector(a[:2]).lerp(Vector(b[:2]), i / n))
    dense.append(Vector(pts[-1][:2]))
    rows = []
    for i, p in enumerate(dense):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]
        side = Vector((-q.y, q.x)).normalized() * width / 2
        row = []
        for s in (-1, 1):
            xy = p + side * s; row.append(bm.verts.new((xy.x, xy.y, L.height(xy.x, xy.y) + 0.12)))
        rows.append(row)
    for a, b in zip(rows[:-1], rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    o = L.mesh_obj(name, bm, asphalt); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.3
    return o

def path_pose(pts, u):
    """Point and heading (rot_z for a -Y-facing object) at fraction u along a polyline."""
    segs = [(a, b, (b - a).length) for a, b in zip(pts[:-1], pts[1:])]; tot = sum(s[2] for s in segs); d = max(0.0, min(1.0, u)) * tot
    for a, b, l in segs:
        if d <= l or (a, b, l) == segs[-1]:
            t = d / l if l else 0; p = a.lerp(b, min(t, 1.0)); v = (b - a).normalized()
            return p, math.atan2(v.x, -v.y)
        d -= l
    return pts[-1], 0.0

def path_len(pts): return sum((b - a).length for a, b in zip(pts[:-1], pts[1:]))
