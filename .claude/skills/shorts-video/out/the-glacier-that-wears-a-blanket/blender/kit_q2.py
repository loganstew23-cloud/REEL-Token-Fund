"""Story builders for quarter 2 (shots 4-6) of "The Glacier That Wears A Blanket".
Only story props and acting helpers; the world and the cast come from world.py (never copied here)."""
import math
import bpy, bmesh
from mathutils import Vector, Matrix
import world as W
T = W.T
rad = math.radians


# ---------------------------------------------------------------- generic acting helpers
def to_loc(t, p):
    """World point -> the character's root space (honours lean and turn of the root)."""
    return T.to_local(t, Vector(p))


def key_curve(o, f):
    for i, _ in enumerate(o.data.splines[0].points):
        o.data.keyframe_insert(f'splines[0].points[{i}].co', frame=f)


def key_obj(o, f):
    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)


def orient(o, d):
    """Point an object's local +Z along world direction d."""
    o.rotation_euler = Vector(d).normalized().to_track_quat('Z', 'Y').to_euler()


def planted_legs(t, feet_w, bend=0.06, fwd_w=None):
    """(legL, legR) from two world foot points (L, R): feet stay planted on the set while the root leans/turns.
    Knees bow forward (the character's front) by `bend` x height."""
    M = T.root_matrix(t); hp = T.hips(t); out = []
    for side, fw in zip(('L', 'R'), feet_w):
        f = to_loc(t, fw); h = hp[side]
        k = (h + f) / 2 + Vector((0, -bend * t.h, 0))
        out.append((k, f))
    return out[0], out[1]


def talk(t, f, kind_open='laugh', kind_shut='grin', every=2):
    """Mouth flaps on twos while speaking."""
    t.expr(kind_open if (f // every) % 2 == 0 else kind_shut)


# ---------------------------------------------------------------- shot 4: sewing props
def needle(name='needle'):
    """Big darning needle: steel shaft along +Z (eye end at z=0, tip at +0.22), inked so it reads at phone size."""
    steel = T.pbr('needle_steel', rgb=(0.82, 0.84, 0.88), rough=0.18, metal=1.0)
    n = T.cyl(name, 0.012, 0.002, 0.22, (0, 0, 0.11), steel, seg=12)
    me = n.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.translate(bm, vec=(0, 0, 0.11), verts=bm.verts); bm.to_mesh(me); bm.free()
    n.location = (0, 0, 0); T.outline(n, 0.004)
    return n


def thread_mat():
    return T.toon('thread', (1.0, 0.97, 0.86), emit=0.6)


def thread(name='thread'):
    """Thick white thread: a 3-point curve (eye -> sag -> anchor), re-set and keyed every frame."""
    o = T.tube(name, [(0, 0, 0)] * 3, 0.0105, thread_mat()); T.outline(o, 0.005); return o


def stitch(name, a, b):
    """One visible stitch over the seam from a to b (world points on the fleece), inked."""
    o = T.tube(name, [Vector(a), (Vector(a) + Vector(b)) / 2 + Vector((0, 0, 0.012)), Vector(b)], 0.013, thread_mat())
    T.outline(o, 0.005)
    return o


def seam_flap(name, xs, y0, y1, top, mat, width=0.42, step=0.25):
    """The overlapping edge of the left strip lying over the right one along a downhill seam at x = xs:
    a thin fleece band from xs - width to xs, its free edge slightly rolled up (reads as 'two strips overlap')."""
    bm = bmesh.new(); us = [i / 8 for i in range(9)]; ys = W.frange(y0, y1, step); rows = []
    for y in ys:
        row = []
        for u in us:
            x = xs - width + width * u
            lip = 0.035 * math.exp(-((1 - u) / 0.18) ** 2)
            row.append(bm.verts.new((x, y, top(x, y) + 0.018 + lip)))
        rows.append(row)
    for j in range(len(ys) - 1):
        for i in range(len(us) - 1):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = T.mesh_obj(name, bm, mat, smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = 0.025
    return o


def folded_strip(name, loc, rot_z=0.0, layers=4, size=(1.25, 0.85), tilt=0.0):
    """A fresh fleece strip folded into a soft stack (white, quilted look), ready to be laid."""
    mat = T.pbr('folded_fleece', rgb=(0.93, 0.93, 0.92), rough=0.95)
    root = bpy.data.objects.new(name, None); T.link(root)
    for k in range(layers):
        w = size[0] * (1 - 0.03 * k); d = size[1] * (1 - 0.02 * k)
        b = T.box(f'{name}_l{k}', (w, d, 0.1), (0.015 * (k % 2), -0.012 * k, 0.05 + 0.095 * k), mat, bevel=0.045)
        b.modifiers.new('sub', 'SUBSURF').levels = 2; b.parent = root
    root.location = loc; root.rotation_euler = (tilt, 0, rot_z)
    return root


def fleece_roll(name, loc, rot_z=0.0, length=4.3, r=0.32):
    """A rolled-up strip (blanket after blanket waiting uphill)."""
    mat = T.pbr('folded_fleece', rgb=(0.93, 0.93, 0.92), rough=0.95)
    o = T.cyl(name, r, r, length, (0, 0, 0), mat, seg=28, rot=(0, rad(90), 0))
    rootp = bpy.data.objects.new(name + '_piv', None); T.link(rootp); o.parent = rootp
    end = T.cyl(name + '_swirl', r * 0.55, r * 0.55, length + 0.01, (0, 0, 0), T.pbr('roll_core', rgb=(0.75, 0.75, 0.76), rough=0.95), seg=20, rot=(0, rad(90), 0))
    end.parent = rootp
    rootp.location = (loc[0], loc[1], loc[2] + r * 0.92); rootp.rotation_euler = (0, 0, rot_z)
    return rootp


def kneel(t, ground_w, rot_z, lean_deg, hip_h=0.27):
    """Place a character kneeling: hips hip_h above ground_w, leaning forward lean_deg. Returns its front (world xy)."""
    p = Vector(ground_w)
    t.root.location = (p.x, p.y, p.z + hip_h - t.hip_z)
    t.root.rotation_euler = (rad(lean_deg), 0, rot_z)
    return Vector((math.sin(rot_z), -math.cos(rot_z), 0))


def kneel_legs(t, front, side_w, top):
    """Knees on the ground just in front of the hips, shins flat behind. top(x, y) = surface height."""
    M = T.root_matrix(t); hp = T.hips(t); out = []
    for s, sx in (('L', 1), ('R', -1)):
        hw = M @ hp[s]
        kx, ky = hw.x + front.x * 0.16 + side_w.x * sx * 0.03, hw.y + front.y * 0.16 + side_w.y * sx * 0.03
        knee = Vector((kx, ky, top(kx, ky) + 0.05))
        fx, fy = kx - front.x * 0.36, ky - front.y * 0.36
        foot = Vector((fx, fy, top(fx, fy) + 0.03))
        out.append((to_loc(t, knee), to_loc(t, foot)))
    return out[0], out[1]


# ---------------------------------------------------------------- shot 6 props
def bench(name, loc, rot_z=0.0, seat_h=0.62, length=1.6):
    """Plain wooden bench (seat + two trestle legs)."""
    wood = T.pbr('bench_wood', 'wood_planks_grey', scale=1.0, rough=0.8, tint=(0.78, 0.56, 0.36))
    root = bpy.data.objects.new(name, None); T.link(root)
    T.box(name + '_seat', (length, 0.42, 0.07), (0, 0, seat_h - 0.035), wood, bevel=0.015).parent = root
    for sx in (-1, 1):
        T.box(name + f'_leg{sx}', (0.08, 0.36, seat_h - 0.07), (sx * (length / 2 - 0.15), 0, (seat_h - 0.07) / 2 - 0.02), wood).parent = root
    T.box(name + '_brace', (length - 0.3, 0.05, 0.06), (0, 0, 0.2), wood).parent = root
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    return root


def swing_legs(t, seat_local_z, phase, amp=1.0):
    """Seated with legs dangling over the bench edge, feet swinging alternately (phase in cycles)."""
    out = []
    for s, sx, off in (('L', 1, 0.0), ('R', -1, 0.5)):
        a = math.sin((phase + off) * math.tau) * amp
        x = sx * t.tw * 0.22
        knee = Vector((x, -0.25 * t.h * 0.55 - 0.02, seat_local_z + 0.02))
        shin = 0.27 * t.h * 0.62
        ang = rad(18) + a * rad(32)                 # 0 = straight down; + = swung forward
        foot = knee + Vector((0, -math.sin(ang) * shin, -math.cos(ang) * shin))
        out.append((knee, foot))
    return out[0], out[1]


def laugh_face(t):
    """Open laughing mouth with high, level brows (reads as joy; inner-up reads worried, inner-down reads angry)."""
    t.expr('laugh')
    for side in 'LR': t.face['eye' + side].scale = (1.45, 0.45, 0.3)          # eyes squeezed shut with laughter
    for side, u in (('L', 0.3), ('R', -0.3)):
        sgn = 1 if side == 'L' else -1
        T.set_tube(t.face['brow' + side], [t.surf(u - sgn * 0.12, 0.44, 0.004), t.surf(u + sgn * 0.12, 0.45, 0.004)])   # high and level: joy, not worry
    return t


def to_local_dir(t, d):
    """World direction -> root-space direction (honours lean and turn)."""
    return (t.root.rotation_euler.to_matrix().inverted() @ Vector(d)).normalized()


def walk_end_posts(walk='her_walk', every=1):
    """world.boardwalk() only puts posts under every 3rd plank, so the planks near the cave end hang in the air:
    add the missing posts under the planks that have none (same wood, same size)."""
    planks = sorted([o for o in bpy.data.objects if o.name.startswith(walk + '_p')], key=lambda o: int(o.name.split('_p')[-1]))
    have = {int(o.name.split('_l')[-1][:-2] if o.name.endswith('-1') else o.name.split('_l')[-1][:-1]) for o in bpy.data.objects if o.name.startswith(walk + '_l')}
    wood = bpy.data.materials.get('walk_wood'); out = []
    for pl in planks:
        i = int(pl.name.split('_p')[-1])
        if i in have: continue
        rz = pl.rotation_euler.z; ax = Vector((math.cos(rz), math.sin(rz), 0))
        for sx in (-1, 1):
            q = pl.location + ax * sx * 0.72
            z0 = W.bed(q.x, q.y)
            h = pl.location.z - 0.04 - z0 + 0.15
            out.append(T.box(f'{walk}_xpost{i}{sx}', (0.12, 0.12, h), (q.x, q.y, z0 - 0.15 + h / 2), wood))
    return out


# ---------------------------------------------------------------- snappy timing (BLENDER.md "Timing")
def snap(f, f0, dur=5, ant=2, a_amt=0.12, over=0.1):
    """Action progress for pose-to-pose acting: 0 before, a small counter-move (anticipation, `ant` key frames before f0),
    a fast move over `dur` key frames that overshoots to 1 + over at ~70 %, settles, then holds at 1.
    Use it as a lerp factor between two poses (Vector.lerp extrapolates, so the anticipation and overshoot show)."""
    if f <= f0 - ant: return 0.0
    if f < f0: return -a_amt * math.sin((f - (f0 - ant)) / ant * math.pi / 2)
    u = (f - f0) / float(dur)
    if u >= 1.0: return 1.0
    if u < 0.7:
        w = u / 0.7; return -a_amt + (1 + over + a_amt) * (1 - (1 - w) ** 2)
    w = (u - 0.7) / 0.3; return 1 + over * (1 - T.ease(w))


def mixp(a, b, w):
    """Blend two (elbow, hand) / (knee, foot) joint pairs."""
    return (Vector(a[0]).lerp(Vector(b[0]), w), Vector(a[1]).lerp(Vector(b[1]), w))


def chain(f, v0, acts, ant=2, a_amt=0.12, over=0.1):
    """Chained snappy actions: v0, then each (f0, dur, target) in turn (start f0, `dur` key frames, anticipation + overshoot,
    hold). Works on numbers (angles in radians are fine if close), Vectors and (elbow, hand) pairs."""
    v = v0
    for a in acts:
        f0, dur, tgt = a[:3]; kw = a[3] if len(a) > 3 else {}
        w = snap(f, f0, dur, kw.get('ant', ant), kw.get('a_amt', a_amt), kw.get('over', over))
        if w == 0.0: continue
        if isinstance(v, tuple): v = mixp(v, tgt, w)
        elif isinstance(v, Vector): v = v.lerp(Vector(tgt), w)
        else: v = v + (tgt - v) * w
    return v
