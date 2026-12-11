"""Quarter-3 kit (shots 7-9) for The Mirror That Gave a Village Sunlight. Builds on lib.py (never edits it) and reuses
kit_q2 (cafe, townsperson, neck_rig/key_head, cam_key), kit_q4 (the joke sunglasses, so shots 7, 9 and 12 match) and
kit_q1 (tower door, walk legs, arm_to).

Here: world() (the shared set), face_square() (lib bug work-around: village houses face away from the square),
ground() (exact surface height under a point, ignoring characters), shades on hand / face / head, a cardboard box of
sunglasses, a toon cat, the thin sweeping stripe of reflected sunlight, falling snow, a frozen brook with a stone footbridge,
a walking cane, walk / fold-arms / point helpers.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import lib as L
import kit_q1 as Q1
import kit_q2 as Q2
import kit_q4 as Q4

rad = math.radians
SKIP = ('towns', 'rival', 'mayor', 'villager', 'shades', 'cat', 'snow', 'cane', 'Cam', 'Key', 'stripe')


# ---------------------------------------------------------------- set
def threads1(s):
    s.render.threads_mode = 'FIXED'; s.render.threads = 1


def world(cafe=False, tilt=26.0, village=True, forest=True):
    """The shared world exactly as shot01 builds it (sun south 34 deg, village in shadow), mirror panel up at rest tilt."""
    L.sky(elev=34, azim=0, strength=0.45)
    sunl = L.sun(elev=34, azim=0, energy=5.0, color=(1.0, 0.86, 0.68))
    ter = L.terrain(); L.peaks()
    if village: L.village(); face_square()
    L.sunny_town()
    L.village_shadow(sunl)
    L.ledge()
    mroot, pivot = L.mirror(rot_z=math.pi, tilt=rad(tilt))
    C = Q2.cafe() if cafe else None
    if forest:
        ko = [(L.VILLAGE_C, 175), (L.TOWN_C, 120), (L.LEDGE, 26)] + ([(Q2.CAFE_LOC, 40)] if cafe else [])
        L.forest(ter, keep_out=ko)
    return dict(sun=sunl, ter=ter, mirror=mroot, pivot=pivot, cafe=C)


def face_square():
    """lib.village() turns every house's door and windows AWAY from the square (face angle is off by pi). Turning each house
    by pi about its own centre keeps the footprint identical and puts the lit windows and doors on the square side."""
    n = 0
    for o in bpy.data.objects:
        if o.type == 'EMPTY' and o.parent is None and o.name.startswith('house') and o.name[5:].isdigit():
            o.rotation_euler.z += math.pi; n += 1
    return n


def ground(x, y, top=400.0):
    """Highest surface under (x, y), skipping characters and loose props (feet and props sit exactly on it)."""
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    o = Vector((x, y, top))
    for _ in range(12):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not ok: return L.height(x, y)
        if ob.visible_camera and not ob.name.startswith(SKIP) and not ob.name.startswith('VillageShadow') and not ob.hide_render:
            return loc.z
        o = loc - Vector((0, 0, 0.001))
    return L.height(x, y)


# ---------------------------------------------------------------- sunglasses (kit_q4's joke shades, sized to each head)
def shades(name, t):
    return Q4.sunglasses(name, s=t.h / 1.95)


def shades_on(sh, t, where='face'):
    """Parent a pair to the head (follows neck tilts): where = 'face' (over the eyes) or 'head' (pushed up)."""
    Q2.neck_rig(t)
    if where == 'face':
        p = Q4.glasses_on_face(t); rot = (0, 0, 0)
    else:
        top = t.head_z + t.r * (1.02 if ('_hat' in ''.join(c.name for c in t.root.children_recursive)) else 0.96)
        p = Vector((0, -t.r * 0.42, top - t.r * 0.06)); rot = (rad(-38), 0, 0)
    Q2.parent_keep(sh, t.neck_off, p); sh.rotation_euler = rot
    return sh


def vis_key(o, f, on):
    """Show/hide an object (and its children) from a frame on."""
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = not on; ob.keyframe_insert('hide_render', frame=f)


def cardboard_box(name='shades_box', loc=(0, 0, 0), rot=0.0, size=(0.56, 0.42, 0.3), n_pairs=9):
    """Big open cardboard box brim-full of joke sunglasses (a few pairs spill over the rim)."""
    root = bpy.data.objects.new(name, None); L.link(root); root.location = loc; root.rotation_euler = (0, 0, rot)
    card = L.pbr('cardboard', 'coated_pine', scale=0.6, rgb=(0.62, 0.43, 0.24), rough=0.9, tint=(1.0, 0.72, 0.45), bump=0.3)
    inside = L.pbr('cardboard_in', rgb=(0.42, 0.28, 0.15), rough=0.95)
    w, d, h = size; th = 0.012; parts = []
    parts.append(L.box(name + '_floor', (w, d, th), (0, 0, th / 2), inside))
    for k, (sx, sy, lx, ly) in enumerate([(w, th, 0, -d / 2), (w, th, 0, d / 2), (th, d, -w / 2, 0), (th, d, w / 2, 0)]):
        parts.append(L.box(f'{name}_wall{k}', (sx, sy, h), (lx, ly, h / 2), card))
    # flaps folded open and down the outside
    for k, (sx, sy, lx, ly, rx, ry) in enumerate([(w, d * 0.48, 0, -d / 2 - d * 0.2, rad(-118), 0), (w, d * 0.48, 0, d / 2 + d * 0.2, rad(118), 0),
                                                  (w * 0.45, d, -w / 2 - w * 0.18, 0, 0, rad(118)), (w * 0.45, d, w / 2 + w * 0.18, 0, 0, rad(-118))]):
        fl = L.box(f'{name}_flap{k}', (sx, sy, th), (0, 0, 0), card)
        piv = bpy.data.objects.new(f'{name}_hinge{k}', None); L.link(piv)
        hx = (-w / 2 if lx < 0 else w / 2) if lx else 0; hy = (-d / 2 if ly < 0 else d / 2) if ly else 0
        piv.location = (hx, hy, h); piv.rotation_euler = (rx, ry, 0); piv.parent = root
        fl.parent = piv; fl.location = ((-sx / 2 if hx < 0 else sx / 2) if hx else 0, (-sy / 2 if hy < 0 else sy / 2) if hy else 0, 0)
    tape = L.pbr('tape', rgb=(0.75, 0.6, 0.4), rough=0.3)
    parts.append(L.box(name + '_tape', (0.06, d + 0.004, 0.08), (0, 0, h - 0.03), tape))
    for p in parts: p.parent = root
    # the pile of shades inside (heaped up above the rim)
    rnd = random.Random(7); pile = []
    for k in range(n_pairs):
        sh = Q4.sunglasses(f'{name}_pair{k}', s=0.62)
        sh.parent = root
        sh.location = (rnd.uniform(-w * 0.3, w * 0.3), rnd.uniform(-d * 0.28, d * 0.28), h * 0.55 + k * 0.022)
        sh.rotation_euler = (rad(rnd.uniform(60, 100)), rad(rnd.uniform(-20, 20)), rad(rnd.uniform(0, 360)))
        pile.append(sh)
    return root, pile


# ---------------------------------------------------------------- the cat
def cat(name='cat', fur=(0.52, 0.53, 0.58), chest=(0.95, 0.95, 0.93)):
    """Flat toon cat lying in a loaf, front = -Y, root at its belly. head pivot: rotate x>0 to rest the chin on its paws.
    Returns dict(root, head, eyes=[L, R], tail, ears)."""
    h = 0.5; t = 0.0085
    fm = L.toon(name + '_fur', fur); wm = L.toon(name + '_chest', chest); ink = L.toon('limb', L.BLACK)
    pink = L.toon(name + '_nose', (0.95, 0.5, 0.55))
    root = bpy.data.objects.new(name, None); L.link(root)
    body = L.sphere(name + '_body', 0.13, (0, 0.02, 0.1), fm, scale=(0.95, 1.55, 0.78)); body.parent = root; L.outline(body, t)
    bib = L.sphere(name + '_bib', 0.07, (0, -0.15, 0.1), wm, scale=(1, 0.6, 1.1)); bib.parent = root
    for sx in (1, -1):
        p = L.sphere(f'{name}_paw{sx}', 0.034, (sx * 0.05, -0.2, 0.025), wm, scale=(1, 1.5, 0.7)); p.parent = root; L.outline(p, t * 0.7)
    neck = bpy.data.objects.new(name + '_neck', None); L.link(neck); neck.parent = root; neck.location = (0, -0.14, 0.14)
    head = L.sphere(name + '_head', 0.085, (0, -0.06, 0.06), fm, scale=(1.08, 0.95, 0.9)); head.parent = neck; L.outline(head, t)
    muz = L.sphere(name + '_muzzle', 0.04, (0, -0.135, 0.035), wm, scale=(1.3, 0.7, 0.8)); muz.parent = neck
    nose = L.sphere(name + '_nosept', 0.012, (0, -0.163, 0.05), pink, scale=(1.3, 0.8, 0.8)); nose.parent = neck
    ears = []
    for sx in (1, -1):
        e = L.cyl(f'{name}_ear{sx}', 0.04, 0.0, 0.07, (sx * 0.05, -0.05, 0.135), fm, seg=4, smooth=False)
        e.rotation_euler = (rad(-8), sx * rad(-22), rad(45)); e.parent = neck; L.outline(e, t * 0.8); ears.append(e)
        ie = L.cyl(f'{name}_inear{sx}', 0.022, 0.0, 0.04, (sx * 0.05, -0.058, 0.125), pink, seg=4, smooth=False)
        ie.rotation_euler = e.rotation_euler; ie.parent = neck
    eyes = []
    for sx in (1, -1):
        ey = L.sphere(f'{name}_eye{sx}', 0.012, (sx * 0.034, -0.137, 0.08), ink, scale=(1, 0.5, 1.3)); ey.parent = neck; eyes.append(ey)
    for sx in (1, -1):
        for k, dz in enumerate((0.0, 0.012)):
            L.tube(f'{name}_wh{sx}{k}', [(sx * 0.03, -0.16, 0.035 + dz), (sx * 0.11, -0.15, 0.03 + dz * 2.2)], 0.0018, ink, neck)
    tail = L.tube(name + '_tail', [(0.1, 0.2, 0.06), (0.17, 0.05, 0.03), (0.14, -0.12, 0.03), (0.06, -0.2, 0.04)], 0.022, fm, root)
    return dict(root=root, head=neck, eyes=eyes, ears=ears, body=body)


def cat_key(c, f, head_down=0.0, turn=0.0, eyes=1.0, tilt=0.0):
    """head_down 0..1 (1 = chin on the paws, eyes shut), turn = head yaw in degrees, eyes = openness (1 normal, 1.5 wide)."""
    c['head'].location = (0, -0.14, 0.14 - 0.06 * head_down)
    c['head'].rotation_euler = (rad(28 * head_down - tilt), 0, rad(turn))
    c['head'].keyframe_insert('location', frame=f); c['head'].keyframe_insert('rotation_euler', frame=f)
    for e in c['eyes']:
        e.scale = (1.0 * max(eyes, 0.6), 0.5, 1.3 * eyes if eyes > 0.2 else 0.15)
        e.keyframe_insert('scale', frame=f)


# ---------------------------------------------------------------- the stripe of reflected sunlight
def stripe_light(name='stripe', cone=0.7, stretch=30.0, rgb=(1.0, 0.9, 0.72)):
    """A thin vertical blade of light: a hard-edged spot light squeezed into a sliver by non-uniform object scale
    (cone degrees wide, `stretch` times taller). Aim it with aim_stripe(); key .data.energy for the flicker."""
    d = bpy.data.lights.new(name, 'SPOT'); d.spot_size = rad(cone); d.spot_blend = 0.0; d.shadow_soft_size = 0.0
    d.color = rgb; d.energy = 0.0; d.show_cone = False
    o = bpy.data.objects.new(name, d); L.link(o); o.scale = (1.0, stretch, 1.0)
    return o


def aim_stripe(o, src, target):
    """Light at src emitting towards target, the long side kept vertical."""
    o.location = src; o.rotation_euler = (Vector(target) - Vector(src)).to_track_quat('-Z', 'Y').to_euler()


# ---------------------------------------------------------------- falling snow
def snowfall(centre, size=(40, 40, 30), n=2500, fall=6.0, seed=3, r=(0.018, 0.04), name='snow'):
    """Light snow: n flakes in a box above centre. Animate with key_snow(); the field drifts down `fall` m over the shot,
    the box is tall enough that it never empties."""
    rnd = random.Random(seed); bm = bmesh.new()
    sx, sy, sz = size
    for k in range(n):
        p = Vector((rnd.uniform(-sx / 2, sx / 2), rnd.uniform(-sy / 2, sy / 2), rnd.uniform(0, sz + fall)))
        rr = rnd.uniform(*r)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr, matrix=Matrix.Translation(p))
    m = L.glow('snowflake', (0.93, 0.96, 1.0), 0.9)
    o = L.mesh_obj(name, bm, m, smooth=True); o.location = centre
    for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy'):
        setattr(o, a, False)
    return o


def key_snow(o, f0, f1, fall=6.0, drift=(0.8, 0.3)):
    base = o.location.copy()
    for f, u in ((f0, 0.0), (f1, 1.0)):
        o.location = base + Vector((drift[0] * u, drift[1] * u, -fall * u)); o.keyframe_insert('location', frame=f)
    o.location = base
    return o


# ---------------------------------------------------------------- frozen brook + stone footbridge
def brook(pts, width=3.2, depth=0.55, name='brook'):
    """A frozen brook: a sunken ice ribbon with snowy rock banks following a polyline (x, y)."""
    ice = L.pbr('brook_ice', rgb=(0.62, 0.76, 0.88), rough=0.08)
    rock = L.pbr('bank_rock', 'rock_face_03', scale=1.5, rough=0.9, snow=1.0, snow_scale=0.6)
    bm = bmesh.new(); left, right = [], []
    P = [Vector((p[0], p[1], 0)) for p in pts]
    dense = []
    for a, b in zip(P[:-1], P[1:]):
        k = max(2, int((b - a).length / 1.5))
        for i in range(k): dense.append(a.lerp(b, i / k))
    dense.append(P[-1])
    for i, p in enumerate(dense):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]; nrm = Vector((-q.y, q.x, 0)).normalized()
        zl = ground(*(p + nrm * width / 2).xy, top=3.0) + 0.03; zr = ground(*(p - nrm * width / 2).xy, top=3.0) + 0.03
        left.append(bm.verts.new(p + nrm * width / 2 + Vector((0, 0, zl))))
        right.append(bm.verts.new(p - nrm * width / 2 + Vector((0, 0, zr))))
    for i in range(len(dense) - 1):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    o = L.mesh_obj(name, bm, ice); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.3
    # banks: a row of snowy stones each side, half buried, plus a snow lip
    rnd = random.Random(5); stones = []
    for i, p in enumerate(dense[::1]):
        q = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]; nrm = Vector((-q.y, q.x, 0)).normalized()
        for s in (-1, 1):
            for j in range(2):
                c = p + nrm * s * (width / 2 + 0.15 + j * 0.5) + q.normalized() * rnd.uniform(-0.6, 0.6)
                rr = rnd.uniform(0.25, 0.5)
                st = L.sphere(f'{name}_st{i}{s}{j}', rr, (c.x, c.y, L.height(c.x, c.y) - rr * 0.25), rock,
                              scale=(1.3, 1.0, 0.65), seg=10, ring=7)
                stones.append(st)
    return o, dense


def footbridge(centre, rot=0.0, span=6.0, width=2.0, rise=0.7, name='footbridge'):
    """Small humped stone footbridge with low parapets; root at deck centre on the bank level. Walkway height: deck_z(u)."""
    stone = L.pbr('bridge_stone', 'castle_wall_slates', scale=1.2, rough=0.85, tint=(0.92, 0.9, 0.86))
    snow = L.pbr('snowroof', rgb=(0.93, 0.95, 1.0), rough=0.55)
    root = bpy.data.objects.new(name, None); L.link(root); root.location = centre; root.rotation_euler = (0, 0, rot)
    n = 12; bm = bmesh.new(); top, bot = [], []
    for i in range(n + 1):
        u = i / n; x = -span / 2 - 0.8 + u * (span + 1.6)
        zt = rise * math.sin(math.pi * u) ** 0.8 - 0.05
        zb = zt - 0.35 - (0.0 if 0.12 < u < 0.88 else 1.2)
        top.append((x, zt)); bot.append((x, zb))
    vs = {}
    for i in range(n + 1):
        for j, sy in enumerate((-width / 2, width / 2)):
            vs[(i, j, 0)] = bm.verts.new((top[i][0], sy, top[i][1])); vs[(i, j, 1)] = bm.verts.new((bot[i][0], sy, bot[i][1]))
    for i in range(n):
        bm.faces.new((vs[(i, 0, 0)], vs[(i + 1, 0, 0)], vs[(i + 1, 1, 0)], vs[(i, 1, 0)]))
        bm.faces.new((vs[(i, 0, 1)], vs[(i, 1, 1)], vs[(i + 1, 1, 1)], vs[(i + 1, 0, 1)]))
        for j in (0, 1):
            bm.faces.new((vs[(i, j, 0)], vs[(i, j, 1)], vs[(i + 1, j, 1)], vs[(i + 1, j, 0)]))
    for i in (0, n):
        bm.faces.new((vs[(i, 0, 0)], vs[(i, 1, 0)], vs[(i, 1, 1)], vs[(i, 0, 1)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    deck = L.mesh_obj(name + '_deck', bm, stone); deck.parent = root
    # arch opening under the middle
    arch = L.cyl(name + '_archhole', 1.7, 1.7, width + 0.4, (0, 0, rise - 0.42 - 1.7), None, rot=(rad(90), 0, 0), seg=32)
    arch.hide_render = True; arch.hide_viewport = True; arch.parent = root
    b = deck.modifiers.new('arch', 'BOOLEAN'); b.object = arch; b.operation = 'DIFFERENCE'
    # parapets following the hump, snow on top
    for sy in (-width / 2 - 0.12, width / 2 + 0.12):
        for i in range(n):
            (x0, z0), (x1, z1) = top[i], top[i + 1]
            if i in (0, n - 1): continue
            seg = L.box(f'{name}_par{sy:.0f}{i}', (x1 - x0 + 0.02, 0.24, 0.5), ((x0 + x1) / 2, sy, (z0 + z1) / 2 + 0.25), stone,
                        rot=(0, -math.atan2(z1 - z0, x1 - x0), 0)); seg.parent = root
            sn = L.box(f'{name}_psnow{sy:.0f}{i}', (x1 - x0 + 0.02, 0.3, 0.07), ((x0 + x1) / 2, sy, (z0 + z1) / 2 + 0.53), snow,
                       rot=(0, -math.atan2(z1 - z0, x1 - x0), 0)); sn.parent = root
    for sx in (-1, 1):
        for sy in (-1, 1):
            po = L.box(f'{name}_post{sx}{sy}', (0.34, 0.34, 0.9), (sx * (span / 2 - 0.2), sy * (width / 2 + 0.12), top[1][1] + 0.4), stone, bevel=0.03)
            po.parent = root
            cap = L.sphere(f'{name}_cap{sx}{sy}', 0.2, (sx * (span / 2 - 0.2), sy * (width / 2 + 0.12), top[1][1] + 0.9), snow, scale=(1, 1, 0.55))
            cap.parent = root
    def deck_z(u):          # u = -1..1 along the span -> local walkway height
        x = u * span / 2; uu = (x + span / 2 + 0.8) / (span + 1.6)
        return rise * math.sin(math.pi * min(max(uu, 0), 1)) ** 0.8 - 0.05
    return root, deck_z


# ---------------------------------------------------------------- props
def cane(name='cane'):
    wood = L.pbr('cane_wood', rgb=(0.32, 0.18, 0.08), rough=0.5)
    root = bpy.data.objects.new(name, None); L.link(root)
    L.tube(name + '_shaft', [(0, 0, 0), (0, 0, 0.82)], 0.012, wood, root)
    L.tube(name + '_crook', [(0, 0, 0.8), (0, -0.02, 0.88), (0, -0.09, 0.86)], 0.013, wood, root)
    tip = L.cyl(name + '_tip', 0.016, 0.016, 0.03, (0, 0, 0.015), L.toon('limb', L.BLACK)); tip.parent = root
    return root


# ---------------------------------------------------------------- acting helpers (root space, front = -Y)
def rot_to(d):
    """rot_z so a Toon (front -Y) faces world direction d (x, y)."""
    return math.atan2(d[0], -d[1])


def to_local_dir(t, rot_z, wd):
    """World direction -> root-space direction for a Toon standing with rot_z (and no lean)."""
    return Matrix.Rotation(-rot_z, 3, 'Z') @ Vector(wd)


def point_arm(t, side, local_dir, reach=1.0):
    """Straight pointing arm along a root-space direction."""
    sh = Q1.shoulders(t)[side]; d = Vector(local_dir).normalized(); ln = 0.3 * t.h * reach
    return (sh + d * ln * 0.5 + Vector((0, 0, 0.01)), sh + d * ln)


def folded_arms(t):
    """Arms folded across the chest (forearms crossed in front of the torso)."""
    tt = t.torso_top; tw, td, h = t.tw, t.td, t.h
    zc = tt - 0.11 * h
    armL = ((tw * 0.62, -td * 0.35, zc - 0.035 * h), (-tw * 0.3, -td * 0.72, zc + 0.01 * h))
    armR = ((-tw * 0.62, -td * 0.35, zc - 0.02 * h), (tw * 0.3, -td * 0.78, zc + 0.03 * h))
    return armL, armR


def hand_on_hip(t, side):
    sx = 1 if side == 'L' else -1; tw, h = t.tw, t.h
    return ((sx * tw * 0.95, 0.02, t.hip_z + 0.17 * h), (sx * tw * 0.52, -0.02, t.hip_z + 0.06 * h))


def walk_arms(t, phase, swing=0.09):
    """Arms swinging opposite to the legs."""
    out = {}
    for side, sx, off in (('L', 1, 0.5), ('R', -1, 0.0)):
        s = math.sin((phase + off) * math.tau); sh = Q1.shoulders(t)[side]; h = t.h
        out[side] = (sh + Vector((sx * 0.06 * h, -s * swing * h * 0.5, -0.14 * h)), sh + Vector((sx * 0.08 * h, -s * swing * h, -0.28 * h)))
    return out['L'], out['R']


def path_at(pts, u):
    """Point and heading along a polyline at fraction u (0..1 of its length)."""
    P = [Vector((p[0], p[1], 0)) for p in pts]; segs = [(b - a).length for a, b in zip(P[:-1], P[1:])]
    d = max(0.0, min(1.0, u)) * sum(segs)
    for i, sl in enumerate(segs):
        if d <= sl or i == len(segs) - 1:
            a, b = P[i], P[i + 1]; return a.lerp(b, min(1.0, d / max(sl, 1e-6))), (b - a).normalized()
        d -= sl


def path_len(pts):
    P = [Vector(p) for p in pts]; return sum((b - a).length for a, b in zip(P[:-1], P[1:]))


# ---------------------------------------------------------------- per-frame acting tracks
class Track:
    """Pose schedule sampled every frame: add(f, key=value...) at story beats; get(f) eases numbers, vectors and
    (elbow, hand) pairs between beats (smoothstep) and holds strings (expressions) from their beat on."""
    def __init__(self): self.k = {}
    def add(self, f, **vals):
        for n, v in vals.items(): self.k.setdefault(n, []).append((f, v))
        return self
    def get(self, f):
        out = {}
        for n, ks in self.k.items():
            ks = sorted(ks, key=lambda a: a[0])
            if isinstance(ks[0][1], str) or ks[0][1] is None:
                out[n] = [v for ff, v in ks if ff <= f][-1] if any(ff <= f for ff, _ in ks) else ks[0][1]; continue
            if f <= ks[0][0]: out[n] = ks[0][1]; continue
            if f >= ks[-1][0]: out[n] = ks[-1][1]; continue
            for (fa, a), (fb, b) in zip(ks[:-1], ks[1:]):
                if fa <= f <= fb:
                    u = (f - fa) / max(fb - fa, 1e-6); u = u * u * (3 - 2 * u)
                    out[n] = _mix(a, b, u); break
        return out


def _mix(a, b, u):
    if isinstance(a, (int, float)): return a + (b - a) * u
    if isinstance(a, Vector): return a.lerp(b, u)
    if isinstance(a, (tuple, list)) and a and isinstance(a[0], (tuple, list, Vector)):
        return tuple(Vector(x).lerp(Vector(y), u) for x, y in zip(a, b))
    return tuple(Vector(a).lerp(Vector(b), u))


def root_mat(loc, rot_z, lean=0.0):
    from mathutils import Euler
    return Matrix.Translation(Vector(loc)) @ Euler((lean, 0.0, rot_z)).to_matrix().to_4x4()
