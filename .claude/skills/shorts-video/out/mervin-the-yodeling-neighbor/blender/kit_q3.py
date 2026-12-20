"""Quarter-3 props for 'Mervin, the yodeling neighbor' (shots 7-9), low-poly, built only from lowpoly.py (LP) + world.py (W).
goose_in_sleeve (shot 7), frost_pipe / icicle / pipe_rig (shot 8), blizzard / frost_box / thermo_frost / sweater_glow (shot 9),
screen() for framing checks."""
import math, random
import bpy
from mathutils import Vector, Matrix
import lowpoly as LP

rad = math.radians

def frost_mat():
    return LP.mat('Frost', '#eef6ff', LP.pix_noise('frn', 8, 0.82, 1.0), 6.0, floor=0.5, spec=0.6, rough=0.25)

def pop(o, f, s=1.0, over=1.18, lead=2):
    """Scale 0 -> overshoot -> s: key a quick pop that lands at frame f (snappy, 12 fps units)."""
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=max(1, f - lead))
    o.scale = (s * over,) * 3; o.keyframe_insert('scale', frame=f)
    o.scale = (s,) * 3; o.keyframe_insert('scale', frame=f + 1)

def parent_keep(o, p):
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw

# ------------------------------------------------------------------------------------------------ shot 7
def goose_in_sleeve(st, sx=-1, scale=1.0, stretch=1.0):
    """W.goose() with only its neck + head (+ bow tie) used: the neck is re-parented to a pivot at the bottom of the
    sweater cuff, so the head can poke out of the sleeve (key it with key_sleeve_goose). scale: whole puppet (far shots read
    better), stretch: neck length factor (cartoon periscope neck). Returns (goose, pivot, cuff_bottom, cuff_axis_down)."""
    import world as W
    g = W.goose()
    for o in bpy.data.objects:
        if o.name.startswith(g.name + '_') and o.type == 'MESH':
            keep = any(o.name.startswith(f'{g.name}_{k}') for k in ('n1', 'hm', 'beak', 'eye', 'tie'))
            if not keep: o.hide_render = True; o.hide_viewport = True
    n1 = bpy.data.objects[f'{g.name}_n1']; n1.scale.z = stretch; n1.location.z = 0.15 * stretch; g.head.location.z = 0.3 * stretch
    bpy.context.view_layer.update()
    cuff = bpy.data.objects[f'SweaterCuff{sx}']
    M = cuff.matrix_world
    bottom = M @ Vector((0, 0, -0.225)); down = (M.to_3x3() @ Vector((0, 0, -1))).normalized()
    piv = LP.empty('GooseSleevePivot', bottom); piv.scale = (scale,) * 3
    g.neck.parent = piv; g.neck.location = (0, 0, 0); g.neck.rotation_euler = (0, 0, 0)
    g.neck_len = 0.3 * stretch * scale
    return g, piv, bottom, down

def key_sleeve_goose(g, piv, f, loc, neck_dir, target, tilt=0.0, beak=0.0):
    """Key the sleeve goose: pivot at loc, straight neck along neck_dir, head level (world up) with the beak aimed at target
    (horizontal), rolled by tilt degrees; beak opening in degrees."""
    from mathutils import Quaternion
    nd = Vector(neck_dir).normalized(); q = nd.to_track_quat('Z', 'Y')
    piv.location = loc; piv.rotation_mode = 'QUATERNION'; piv.rotation_quaternion = q
    hp = Vector(loc) + nd * g.neck_len
    fw = Vector(target) - hp; fw.z = 0; fw.normalize()
    rd = (-fw).to_track_quat('Y', 'Z') if False else None
    # head frame: -Y = forward (beak), +Z = up
    y = -fw; z = Vector((0, 0, 1)); x = y.cross(z).normalized()
    from mathutils import Matrix as Mx
    R = Mx((x, y, z)).transposed().to_quaternion()
    R = Quaternion(fw, rad(tilt)) @ R
    g.neck.rotation_euler = (0, 0, 0)
    g.head.rotation_mode = 'QUATERNION'; g.head.rotation_quaternion = q.inverted() @ R
    g.jaw.rotation_euler = (rad(-beak), 0, 0)
    piv.keyframe_insert('location', frame=f); piv.keyframe_insert('rotation_quaternion', frame=f)
    g.head.keyframe_insert('rotation_quaternion', frame=f); g.jaw.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------------------------------------ shot 8
def pipe_rig(name='PipeRig'):
    """Parent the copper pipe (segments, joints, valve) of W.your_kitchen() to one empty so it can shudder."""
    objs = [o for o in bpy.data.objects if o.name.startswith(('YK_pipe', 'YK_joint', 'YK_valve'))]
    bpy.context.view_layer.update()
    rig = LP.empty(name, (0, 0, 0))
    for o in objs: parent_keep(o, rig)
    return rig

def frost_pipe(name, pts, f0, f1, r=0.04, step=0.022, rig=None, seed=8):
    """White frost creeping along the polyline pts from pts[0] to pts[-1] between frames f0..f1: a crunchy white coat
    (short fat 6-gon sleeves) plus jagged low-poly crystal shards sticking out, each popping in when the front passes.
    Returns list of (object, frame)."""
    rr = random.Random(seed); m = frost_mat(); mc = LP.mat('FrostCoat', '#dfeaf8', LP.pix_noise('frc', 8, 0.82, 1.0), 4.0, floor=0.3, spec=0.5, rough=0.3)
    segs = [(Vector(a), Vector(b)) for a, b in zip(pts, pts[1:])]
    total = sum((b - a).length for a, b in segs); out = []; acc = 0.0
    for si, (a, b) in enumerate(segs):
        d = b - a; L = d.length; q = d.to_track_quat('Z', 'Y'); n = max(1, int(L / step))
        for k in range(n):
            u = (k + 0.5) / n; p = a + d * u; t = (acc + L * u) / total
            f = round(f0 + t * (f1 - f0) + rr.uniform(-0.6, 0.6))
            if rr.random() > 0.22:      # patchy white coat (copper peeks through the gaps)
                c = LP.cyl(f'{name}_c{si}_{k}', r + 0.004 + rr.uniform(0, 0.005), r + 0.004 + rr.uniform(0, 0.005), L / n * rr.uniform(0.8, 1.15), p, mc, seg=6)
                c.rotation_euler = q.to_euler(); c.rotation_euler.rotate_axis('Z', rr.uniform(0, 1)); pop(c, f, 1.0, 1.08); out.append((c, f))
            for j in range(rr.choice((1, 2, 2, 3))):
                ang = rr.uniform(0, 2 * math.pi)
                rad_dir = (q @ Vector((math.cos(ang), math.sin(ang), 0))).normalized()
                tip = (rad_dir + d.normalized() * rr.uniform(-0.5, 0.5) + Vector((rr.uniform(-.3, .3),) * 3)).normalized()
                ln = rr.uniform(0.025, 0.06)
                s_ = LP.cyl(f'{name}_s{si}_{k}_{j}', rr.uniform(0.008, 0.014), 0.0, ln, p + rad_dir * (r + 0.004), m, seg=rr.choice((3, 4)), base=True)
                s_.rotation_euler = tip.to_track_quat('Z', 'Y').to_euler(); fj = f + rr.randint(0, 2); pop(s_, fj, 1.0, 1.3); out.append((s_, fj))
        acc += L
        if si < len(segs) - 1:      # frost knot on the joint ball
            fj = round(f0 + acc / total * (f1 - f0))
            j = LP.ball(f'{name}_j{si}', 0.06, b, mc, seg=6, ring=4); pop(j, fj, 1.0, 1.1); out.append((j, fj))
    if rig:
        bpy.context.view_layer.update()
        for o, _ in out: parent_keep(o, rig)
    return out

def icicle(name, top, f0, f1, length=0.13, r=0.02, rig=None):
    """Tiny icicle hanging from `top`, growing in three stepped spurts between f0 and f1."""
    m = LP.mat('IcicleBlue', '#d6ecff', floor=0.6, spec=0.7, rough=0.15)
    o = LP.cyl(name, r, 0.0, length, top, m, seg=5, base=True, rot=(math.pi, 0, 0))
    for f, s in ((f0 - 1, 0.001), (f0, 0.001), (f0 + (f1 - f0) * 0.3, 0.45), (f0 + (f1 - f0) * 0.45, 0.45), (f0 + (f1 - f0) * 0.7, 0.75),
                 (f0 + (f1 - f0) * 0.85, 0.75), (f1, 1.0)):
        o.scale = (max(0.3, min(1, s * 1.4)) if s > 0.01 else 0.001, max(0.3, min(1, s * 1.4)) if s > 0.01 else 0.001, s)
        o.keyframe_insert('scale', frame=round(f))
    if rig:
        bpy.context.view_layer.update(); parent_keep(o, rig)
    return o

def shudder(rig, f, amp=0.012, n=4):
    """One sharp shudder starting at frame f: rest, then alternating jolts decaying over n frames, then rest."""
    base = rig.location.copy()
    rig.location = base; rig.keyframe_insert('location', frame=f - 1)
    for i in range(n):
        s = (1 if i % 2 == 0 else -1) * amp * (1 - i / n)
        rig.location = base + Vector((s, 0, s * 0.5)); rig.keyframe_insert('location', frame=f + i)
    rig.location = base; rig.keyframe_insert('location', frame=f + n)

# ------------------------------------------------------------------------------------------------ shot 9
def blizzard(name, centre, size, n, frames, wind=(10.0, 0.0), fall=3.0, flake=(0.025, 0.06), avoid=(), avoid_r=0.6, seed=21, streak=2.6):
    """Dense sideways snow: flakes travel wind[0] m in X (wind[1] in Y) and `fall` m down over the shot at constant speed,
    starting upwind of the box so the box stays full the whole time."""
    rr = random.Random(seed); m = LP.glow_mat('Flake', '#eef2ff', 1.6, fog=True)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=0, radius=1.0)
    proto = LP._obj(f'{name}_proto', bm, m); proto.hide_render = True
    cx, cy, cz = centre; W = Vector((wind[0], wind[1], -fall)); out = []
    for i in range(n):
        x = cx + rr.uniform(-size[0] / 2, size[0] / 2) - wind[0] * rr.random()
        y = cy + rr.uniform(-size[1] / 2, size[1] / 2) - wind[1] * rr.random()
        z = cz + rr.uniform(-size[2] / 2, size[2] / 2) + fall * rr.random()
        p0 = Vector((x, y, z)); p1 = p0 + W
        if any(min((p0.lerp(p1, k / 8) - Vector(a)).length for k in range(9)) < avoid_r for a in avoid): continue
        if p1.z < -0.2 and p0.z < 0: continue
        o = proto.copy(); o.name = f'{name}{i}'; LP.link_obj(o); o.hide_render = False
        s = rr.uniform(*flake); o.scale = (s * streak, s * 0.7, s * 0.7)   # streaks stretched along the wind
        o.rotation_euler = (0, math.atan2(fall, math.hypot(*wind)) * 0.8, math.atan2(wind[1], wind[0]))
        o.location = p0; o.keyframe_insert('location', frame=1)
        o.location = p1; o.keyframe_insert('location', frame=frames)
        LP.LINEAR.add(o.name); out.append(o)
    return out

def frost_box(name, centre, size, f0, f1, n=40, seed=31, parent=None, faces=('-y', '+x', '-x', '+z'), cap=True):
    """Frost spreading over a box (mailbox): flat white hex plates scattered on the given faces pop in from frames f0..f1
    (first near the bottom edges, then upward), plus a snow cap growing on top. centre/size in world space."""
    rr = random.Random(seed); m = frost_mat(); C = Vector(centre); S = Vector(size) / 2; out = []
    axes = {'-y': (Vector((0, -1, 0)), 0, 2), '+y': (Vector((0, 1, 0)), 0, 2), '+x': (Vector((1, 0, 0)), 1, 2), '-x': (Vector((-1, 0, 0)), 1, 2),
            '+z': (Vector((0, 0, 1)), 0, 1)}
    for i in range(n):
        fc = faces[i % len(faces)]; nrm, a1, a2 = axes[fc]
        p = C.copy()
        for ax in range(3):
            if abs(nrm[ax]) > 0.5: p[ax] += nrm[ax] * (S[ax] + 0.004)
        u, v = rr.uniform(-1, 1), rr.uniform(-1, 1)
        p[a1] += u * S[a1] * 0.92; p[a2] += v * S[a2] * 0.92
        hgt = (p.z - (C.z - S.z)) / (2 * S.z) if fc != '+z' else 0.3
        f = round(f0 + (f1 - f0) * min(1, max(0, hgt * 0.8 + rr.uniform(0, 0.35))))
        o = LP.cyl(f'{name}_{i}', rr.uniform(0.035, 0.07), rr.uniform(0.03, 0.06), 0.008, p, m, seg=6)
        o.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler(); o.rotation_euler.rotate_axis('Z', rr.uniform(0, 1))
        pop(o, f, 1.0, 1.2); out.append(o)
    if cap:
        c = LP.box(f'{name}_cap', (size[0] + 0.06, size[1] + 0.06, 0.07), (C.x, C.y, C.z + S.z), LP.mat('Snow', '#e9eef8', LP.pix_snow(), 0.5),
                   origin=(0, 0, -1))
        for f, s in ((f0, 0.001), (f0 + (f1 - f0) * 0.5, 0.6), (f1, 1.0)):
            c.scale = (1, 1, s); c.keyframe_insert('scale', frame=round(f))
        out.append(c)
    if parent:
        for o in out: o.parent = parent
    return out

def thermo_frost(thermo, f0, f1, h=0.7, w=0.22, n=46, seed=41):
    """Frost creeping in from the edges of the thermometer board (local space of its root, front face at y -0.015):
    white shards along all four edges, popping in from the corners towards the middle. Keeps the centre (column + numbers) clear."""
    rr = random.Random(seed); m = frost_mat(); out = []
    for i in range(n):
        side = i % 4
        if side < 2:     # left / right edge
            x = (-1 if side == 0 else 1) * (w / 2 - rr.uniform(0.0, 0.02)); z = rr.uniform(-h / 2, h / 2); edge_t = abs(z) / (h / 2)
            if side == 0 and -0.26 < z < -0.13: z += 0.14 if z > -0.2 else -0.1     # keep the -31 label clear
        else:            # top / bottom edge
            z = (-1 if side == 2 else 1) * (h / 2 - rr.uniform(0.0, 0.02)); x = rr.uniform(-w / 2, w / 2); edge_t = abs(x) / (w / 2)
        f = round(f0 + (f1 - f0) * (1 - edge_t) * 0.8 + rr.uniform(0, (f1 - f0) * 0.2))
        o = LP.cyl(f'{thermo.name}_frost{i}', rr.uniform(0.014, 0.03), 0.0, rr.uniform(0.004, 0.008), (x, -0.022, z), m, seg=rr.choice((4, 5, 6)),
                   parent=thermo, rot=(rad(90), 0, rr.uniform(0, 1)))
        o.scale = (1, 1, 1); pop(o, f, 1.0, 1.25); out.append(o)
    # frosty rim: thin white frame around the glass that grows in
    for nm, sz, loc in (('fl', (0.024, 0.012, h + 0.02), (-w / 2, -0.02, 0)), ('fr', (0.024, 0.012, h + 0.02), (w / 2, -0.02, 0)),
                        ('ft', (w + 0.02, 0.012, 0.024), (0, -0.02, h / 2)), ('fb', (w + 0.02, 0.012, 0.024), (0, -0.02, -h / 2))):
        o = LP.box(f'{thermo.name}_rim{nm}', sz, loc, m, thermo); pop(o, round(f0 + (f1 - f0) * 0.3), 1.0, 1.1, lead=4); out.append(o)
    return out

def sweater_glow(st, strength=1.6):
    """Mervin's windows glowing warm through the knit (warm patches on the sweater front) + warm lights in front of the house."""
    import world as W
    M = W.MERVIN_HOUSE; G = LP.glow_mat('SweaterGlow', '#ffb35a', strength, fog=True); out = []
    fy = M['y'] - (M['d'] + 0.3) / 2 - 0.035
    for i, (x, z) in enumerate([(-1.8, 1.7), (1.8, 1.7), (-1.6, 4.3), (1.9, 4.3)]):
        xs = M['x'] + x + M['skew'] * (z / M['h'])
        o = LP.box(f'SweaterWinGlow{i}', (0.95, 0.02, 1.1), (xs, fy, z), G); out.append(o)
    out.append(LP.cyl('SweaterAtticGlow', 0.45, 0.45, 0.02, (M['x'] + M['skew'] * 0.85 + 0.1, fy - 0.0, M['h'] + 1.4), G, seg=8, rot=(rad(90), 0, rad(22.5))))
    LP.point('SweaterWarm1', (M['x'] - 1.0, M['y'] - 5.0, 2.5), 260, (1.0, 0.62, 0.3), 1.0)
    LP.point('SweaterWarm2', (M['x'] + 1.5, M['y'] - 4.5, 5.0), 180, (1.0, 0.6, 0.3), 1.0)
    return out

# ------------------------------------------------------------------------------------------------ checks
def screen(points, frames, cam=None):
    """Print where points land in the frame (0..1, x right, y up) at the given frames: framing checks without a render."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene; cam = cam or s.camera
    for f in frames:
        s.frame_set(f); line = []
        for nm, p in points.items():
            p = p() if callable(p) else p
            v = world_to_camera_view(s, cam, Vector(p)); line.append(f'{nm}=({v.x:.2f},{v.y:.2f},{v.z:.1f})')
        print(f'f{f}:', ' '.join(line))

def visible(points, frames, cam=None):
    """Ray-cast from the camera to each point: prints the name of the first object hit (or 'clear') per frame."""
    s = bpy.context.scene; cam = cam or s.camera
    for f in frames:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); line = []
        for nm, p in points.items():
            p = Vector(p() if callable(p) else p); o = cam.matrix_world.translation; d = p - o
            hit, loc, n, i, ob, mtx = s.ray_cast(dg, o, d.normalized(), distance=d.length - 0.05)
            line.append(f"{nm}:{ob.name if hit else 'clear'}")
        print(f'vis f{f}:', ' '.join(line))

THERMO_W = 0.36
def fix_thermo(name='PorchThermo', w=THERMO_W):
    """Work-around for LP.thermometer: its board is 0.22 wide but the '-20' and '-31' labels are wider and hang off the
    edges. Widen the board to w (labels, ticks, column untouched) so every number sits on the white board."""
    bd = bpy.data.objects[f'{name}_bd']; bd.scale.x = w / 0.22
    return bd
