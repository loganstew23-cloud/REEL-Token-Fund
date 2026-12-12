"""Story builders for quarter 1 (shots 2-3) of "The Glacier That Wears A Blanket".
Pickaxe + two-handed digging swing, flying ice chips, cave-floor and shell fixes, surface ray helpers,
laughing/pointing helpers for the rival on his balcony. Built on world.py + toolkit (never edits them)."""
import math, random
import bpy
from mathutils import Vector, Matrix
import world as W
T = W.T

# ---------------------------------------------------------------- surface helpers
def ray_hit(origin, d, names):
    """First hit along d on an object whose name starts with one of names (evaluated meshes, booleans included)."""
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    o = Vector(origin); d = Vector(d).normalized()
    for _ in range(60):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, o, d)
        if not ok: return None
        if ob.name.startswith(names) and not ob.hide_render: return loc
        o = loc + d * 0.003
    return None

FLOOR_NAMES = ('Terrain', 'her_cave_floor', 'his_cave_floor', 'her_cave_icefloor', 'his_cave_icefloor', 'her_cave_trough', 'his_cave_trough', 'road', 'her_walk', 'his_walk', 'his_hotel_deck')

def floor_z(x, y, names=FLOOR_NAMES, up=1.6):
    """Ground under (x, y) cast from just above the bed, so a cave roof or a balcony overhead is ignored."""
    h = ray_hit((x, y, W.bed(x, y) + up), (0, 0, -1), names)
    return h.z if h else W.bed(x, y)

# ---------------------------------------------------------------- cave fixes (work-arounds, world.py untouched)
def cave_fix(name):
    """The meadow terrain shows as green grass inside the tunnel beside the planks: cover it with an ice floor.
    """
    root = bpy.data.objects[name]; L = W.CAVE_LEN / math.cos(math.atan(W.BED_SLOPE))
    fl = T.box(name + '_icefloor', (5.7, L - 0.6, 0.04), (0, L / 2 + 0.3, -1.0), W.ice_mat()); fl.parent = root
    return fl

def smooth_cut_normals(names=('Fleece', 'Glacier')):
    """The cave booleans leave long thin faces round each mouth that smooth-shade into a dark smudge on the fleece:
    area-weighted custom normals (added after the booleans) keep the big faces' shading."""
    for n in names:
        o = bpy.data.objects.get(n)
        if o is None: continue
        m = o.modifiers.new('wnorm', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA'; m.weight = 100; m.keep_sharp = True

# ---------------------------------------------------------------- pickaxe
def pickaxe(name):
    """Toon pickaxe (thick ink like the cast). Origin at the handle's bottom end, handle along local +Z,
    the sharp pick points along local -Y (curving down), a flat adze along +Y."""
    root = bpy.data.objects.new(name, None); T.link(root)
    wood = T.toon('pick_wood', (0.58, 0.34, 0.14)); steel = T.toon('pick_steel', (0.46, 0.5, 0.58))
    hd = T.cyl(name + '_handle', 0.024, 0.028, 0.86, (0, 0, 0.43), wood, seg=12); hd.parent = root; T.outline(hd, 0.009)
    col = T.box(name + '_collar', (0.075, 0.1, 0.11), (0, 0, 0.84), steel, bevel=0.01); col.parent = root; T.outline(col, 0.008)
    pk = T.cyl(name + '_pick', 0.038, 0.004, 0.38, (0, -0.19, 0.80), steel, seg=10, rot=(math.radians(100), 0, 0)); pk.parent = root; T.outline(pk, 0.008)
    ad = T.box(name + '_adze', (0.075, 0.2, 0.026), (0, 0.13, 0.83), steel, bevel=0.006); ad.rotation_euler = (math.radians(-10), 0, 0); ad.parent = root; T.outline(ad, 0.008)
    return root

PICK_TIP = Vector((0, -0.375, 0.80 - 0.066))    # pickaxe-local tip of the pick
GRIP = 0.12                                       # grip point, metres up the handle from its bottom end

def swing_frame(t, s, far):
    """Grip point G, handle direction U and swing axis A in root space for swing amount s (0 wind-up over the far
    shoulder, 1 strike: head forward and down at chest-low height). far = +1 if the far (away from camera) shoulder is L."""
    h = t.h; sx = far
    # the swing runs in a plane beside the big head (x = 0.22 h on the far side), so the handle never cuts through it
    X = sx * max(0.22 * h, t.r * 1.08)
    Gw = Vector((X, 0.1 * h, t.torso_top - 0.02 * h)); Uw = Vector((0.0, 0.6, 0.79)).normalized()   # cocked up and back
    Gs = Vector((X, -0.22 * h, t.hip_z + 0.15 * h)); Us = Vector((0.0, -0.8, 0.6)).normalized()     # pick tip leads, into the wall
    A = Uw.cross(Us).normalized()
    ang = Uw.angle(Us); U = (Matrix.Rotation(ang * s, 3, A) @ Uw).normalized()
    G = Gw.lerp(Gs, s) + Vector((0, -0.06 * h, 0.07 * h)) * math.sin(math.pi * min(1.0, max(0.0, s)))   # hands arc up mid-swing
    return G, U, A

def pick_matrix(G, U, A):
    """Root-space matrix of the pickaxe (bottom end, local Z = U, tip along local -Y = swing direction)."""
    X = (A - A.project(U)).normalized(); Y = U.cross(X)   # tip (-Y) = X x U leads the swing
    M = Matrix((X, Y, U)).transposed().to_4x4(); M.translation = G - U * GRIP
    return M

def tip_local(t, far, s=1.0):
    G, U, A = swing_frame(t, s, far); return pick_matrix(G, U, A) @ PICK_TIP

def pose_dig(t, s, far, lean_deg=0.0):
    """Two-handed pickaxe pose (elbows real), wide stance with the near foot forward, feet kept on the ground under lean."""
    h = t.h; G, U, A = swing_frame(t, s, far)
    near = -far; ns = 'L' if near > 0 else 'R'; fs = 'L' if far > 0 else 'R'
    hn = G - U * 0.05; hf = G + U * 0.09
    arm_n = T.arm_to(t, ns, hn, bend=(near * 0.6, -0.6, -1.0)); arm_f = T.arm_to(t, fs, hf, bend=(far * 0.9, 0.1, -1.0))
    a = math.radians(lean_deg)
    def foot(xl, yl):
        z = (0.012 * h - yl * math.sin(a)) / math.cos(a); return Vector((xl, yl, z))
    hp = T.hips(t)
    fn = foot(hp[ns].x + near * 0.03 * h, -0.13 * h); ff = foot(hp[fs].x + far * 0.05 * h, 0.1 * h)
    kn = (hp[ns] + fn) / 2 + Vector((near * 0.015 * h, -0.06 * h, -0.01 * h)); kf = (hp[fs] + ff) / 2 + Vector((far * 0.02 * h, -0.03 * h, 0))
    legs = {ns: (kn, fn), fs: (kf, ff)}; arms = {ns: arm_n, fs: arm_f}
    T.pose_true(t, armL=arms['L'], armR=arms['R'], legL=legs['L'], legR=legs['R'])
    return pick_matrix(G, U, A)

def swing_s(f, impacts):
    """Swing amount per frame (0 wind-up over the shoulder, 1 the hit): hit, small recoil, eased lift back to the
    wind-up, a short hold, then ONE fast frame of swing down into the next hit (cartoon on twos)."""
    nxt = [fi for fi in impacts if fi >= f]; prv = [fi for fi in impacts if fi < f]
    dn = (nxt[0] - f) if nxt else None; dp = (f - prv[-1]) if prv else None
    if dn == 0: return 1.0
    if dn == 1: return 0.55
    if dn is not None and dn <= 3: return -0.05 if dn == 3 else 0.0
    if dp is None: return 0.0
    if dp == 1: return 0.9
    span = (dn - 4 + dp - 1) if dn is not None else 4      # frames from the recoil to the wind-up hold
    u = min(1.0, (dp - 1) / max(1, span)); return 0.9 * (1 - T.ease(u))

# ---------------------------------------------------------------- ice chips
def chip_mat():
    return T.toon('ice_chip', (0.78, 0.92, 1.0))

def chip_burst(name, f0, origin, out_dir, n=10, seed=0, life=10, speed=(2.2, 4.2), fps=12.0, ground=None):
    """Chips of ice flying out of the strike point (ballistic, spinning), landing and fading. Keyed every frame."""
    rnd = random.Random(seed); m = chip_mat(); out = []
    od = Vector(out_dir).normalized(); side = Vector((-od.y, od.x, 0))
    for k in range(n):
        sz = rnd.uniform(0.035, 0.075)
        o = T.sphere(f'{name}_{k}', sz, origin, m, scale=(1.0, rnd.uniform(0.5, 0.9), rnd.uniform(0.6, 1.2)), seg=6, ring=4)
        T.outline(o, 0.008)
        v = od * rnd.uniform(*speed) + side * rnd.uniform(-1.6, 1.6) + Vector((0, 0, rnd.uniform(1.0, 3.2)))
        spin = Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
        p = Vector(origin); vel = v.copy(); landed = False; gz = ground(p.x, p.y) if ground else origin[2] - 1.0
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1); o.location = origin; o.keyframe_insert('location', frame=f0 - 1)
        base = o.scale.copy()
        for j in range(life + 1):
            f = f0 + j; dt = 1.0 / fps
            if j > 0 and not landed:
                p = p + vel * dt; vel.z -= 9.8 * dt
                gz = ground(p.x, p.y) if ground else gz
                if p.z < gz + sz * 0.5: p.z = gz + sz * 0.5; landed = True
            o.location = p; o.rotation_euler = (spin * dt * min(j, 99)).to_tuple() if not landed else o.rotation_euler
            fade = 1.0 if j < life - 2 else max(0.0, (life - j) / 2.0)
            o.scale = (fade, fade * 0.7, fade * 0.9)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 + life + 1)
        out.append(o)
    return out

def dust_puff(name, f0, origin, out_dir, n=5, seed=0, life=7):
    """Small white frost puffs at the strike (expanding, drifting out, shrinking away)."""
    rnd = random.Random(seed + 99); m = T.toon('frost_puff', (0.93, 0.97, 1.0), emit=0.9); out = []
    od = Vector(out_dir).normalized()
    for k in range(n):
        o = T.sphere(f'{name}_p{k}', 0.07, origin, m, seg=10, ring=6)
        d = od * rnd.uniform(0.25, 0.6) + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0.0, 0.35)))
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
        for j in range(life + 1):
            u = j / life; o.location = Vector(origin) + d * (1 - (1 - u) ** 2)
            sc = (0.6 + 1.6 * u) * (1 - u ** 3); o.scale = (sc, sc, sc)
            o.keyframe_insert('location', frame=f0 + j); o.keyframe_insert('scale', frame=f0 + j)
        out.append(o)
    return out

# ---------------------------------------------------------------- acting helpers
def fix_hat(t):
    """Toolkit townsperson hats sit over the eyes: lift and flatten the knit hat (and its bobble) so brows and eyes show,
    like world.head_cap(). Call BEFORE T.neck_rig (parts keep their names, so the neck carries them)."""
    hat = bpy.data.objects.get(t.name + '_hat'); bob = bpy.data.objects.get(t.name + '_bob')
    if hat is None: return t
    hat.location.z = t.head_z + 0.56 * t.r; hat.scale = (1.0, 1.0, 0.6)
    if bob is not None: bob.location.z = t.head_z + 1.16 * t.r
    return t

def tame_ice_glint(rough=0.34):
    """The glossy ice mirrors the sun as a big white disc when the camera faces the snout head-on: soften it (this shot only)."""
    m = bpy.data.materials.get('ice')
    if m:
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = rough
        p.inputs['Coat Weight'].default_value = 0.15

def key_extra(o, f, loc=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=f)

def tear(t, name, side='L'):
    """A blue cartoon tear at the outer corner of one eye (child of the neck so it rides with the head)."""
    m = T.toon(name + '_m', (0.35, 0.7, 1.0), emit=0.85)
    u = 0.42 if side == 'L' else -0.42
    o = T.sphere(name, t.r * 0.085, t.surf(u, 0.04, t.r * 0.06), m, scale=(0.8, 0.6, 1.25)); T.outline(o, 0.006 * t.h)
    o.parent = getattr(t, 'neck_off', None) or t.root
    return o
