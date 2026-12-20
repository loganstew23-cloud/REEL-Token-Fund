"""Story helpers for Sneeze Town shots 01-04 (build agent q1).   import kit_q1 as K
Generic acting on top of blocky.py / blocky_act.py: a sneeze that keeps any base pose (sitting, flexing, holding a prop),
non-uniform growth pops, props (pizza slice, coin), arm bulk-up, ground sit, bite cutter."""
import bpy, bmesh, math, random
from mathutils import Vector
import toolkit as T
import blocky as B
import blocky_act as A

rad = math.radians
M = B.mat

def pd(name='stand', **over):
    """Pose dict = POSES[name] + overrides."""
    d = dict(B.POSES[name]); d.update(over); return d

def add(d, head=(0, 0, 0), body=(0, 0, 0), **over):
    """Copy of pose dict d with head/body deltas added (nod, turn, tilt) / (lean, twist, side) and overrides."""
    e = dict(d); h = tuple(e.get('head', (0, 0, 0))) + (0,) * 3; b = tuple(e.get('body', (0, 0, 0))) + (0,) * 3
    e['head'] = tuple(h[i] + head[i] for i in range(3)); e['body'] = tuple(b[i] + body[i] for i in range(3)); e.update(over)
    return e

def kp(c, f, d, expr=None, loc=None, rot=None):
    """Key pose dict d at f; loc / rot = root location / full root euler in degrees (or rot_z number)."""
    if loc is not None: c.root.location = loc
    if rot is not None:
        c.root.rotation_euler = (0, 0, rad(rot)) if isinstance(rot, (int, float)) else tuple(rad(a) for a in rot)
    c.pose(**d); c.key(f)
    if expr: c.face(f, expr)

def sneeze(c, f, base, target=None, build=6, after=None, after_expr='shock', puff_kw=None, seed=1, loc=None, rot=None,
           pre_expr='flat', ah=(-26, -12), achoo=(30, 22), achoo_over=None, keep_start=False):
    """Sneeze that keeps the base pose (arms holding props, sitting legs...): head + chest go back for the 'ah' build-up
    (f-build .. f-1), snap forward at f ('achoo' face), recover to `after` (default base) by f+5. The puff flies from the
    mouth to `target` (world point) if given, else along the face. Returns (origin, direction)."""
    after = after or base
    if not keep_start: kp(c, f - build, base, pre_expr, loc, rot)
    kp(c, f - build * 0.55, add(base, (ah[0] * 0.7, 0, 0), (ah[1] * 0.7, 0, 0)), 'ah', loc, rot)
    kp(c, f - 1, add(base, (ah[0], 0, 0), (ah[1], 0, 0)), 'ah', loc, rot)
    d = add(base, (achoo[0], 0, 0), (achoo[1], 0, 0)); d.update(achoo_over or {})
    kp(c, f, d, 'achoo', loc, rot)
    kp(c, f + 2, add(base, (achoo[0] * 0.6, 0, 0), (achoo[1] * 0.6, 0, 0)), None, loc, rot)
    kp(c, f + 5, after, after_expr, loc, rot)
    o = B.mouth_world(c, f); dd = B.facing(c, f)
    kw = dict(reach=1.4 * c.h / 1.8, size=0.11 * c.h / 1.8)
    if target is not None:
        v = Vector(target) - o; kw['reach'] = v.length * 1.05; dd = v.normalized()
    kw.update(puff_kw or {})
    B.puff(f'{c.name}_puff{int(f)}', o, dd, f, seed=seed, **kw)
    return o, dd

def grow_v(o, f, fac=(10, 10, 10), n=(1.5, 4, 7), anticip=0.9, base=None):
    """B.grow with a per-axis factor (e.g. a pizza that spreads 10x but only thickens 4x)."""
    b = Vector(base) if base is not None else o.scale.copy(); fac = Vector(fac)
    for ff, k in ((max(1, f - 1), 'b'), (f, 'a'), (f + n[0], 1.18), (f + n[1], 0.93), (f + n[2], 1.0)):
        if k == 'b': s = b.copy()
        elif k == 'a': s = b * anticip
        else: s = Vector([b[i] * (1 + (fac[i] - 1) * k) for i in range(3)])
        o.scale = s; o.keyframe_insert('scale', frame=ff)
    o.scale = b

def ground_sit(lk=36, rk=30, **over):
    """Sitting on the floor, knees a little up, soles on the floor in front (use with sit_on_floor / c.sit_at((x, y, ground_z),
    rot, pose='sit', ...)). Lower leg angle from straight down = ll - lk."""
    d = dict(la=(15, 12), ra=(15, 12), le=20, re=20, ll=(108, 8), rl=(104, 8), lk=lk, rk=rk, lift=0.0); d.update(over); return d

def sitk(c, f, seat, rot, d, expr=None, dz=0.0):
    """Key a seated pose (c.sit_at) at f; dz lowers/raises the whole body (hard-landing squash)."""
    c.sit_at(seat, rot, 'sit', None, None, **d); c.root.location.z += dz; c.key(f)
    if expr: c.face(f, expr)

def slice_prop(name, r=0.45, ang=40):
    """Pizza slice wedge lying flat, tip at the origin pointing -Y... origin at the crust middle (for holding), tip along -Z local."""
    root = B.empty(name); a = rad(ang / 2); th = r * 0.07
    bm = bmesh.new(); pts = [(0, 0)] + [(math.sin(t) * r, math.cos(t) * r) for t in [-a + 2 * a * i / 6 for i in range(7)]]
    vb = [bm.verts.new((x, y, 0)) for x, y in pts]; vt = [bm.verts.new((x, y, th)) for x, y in pts]
    bm.faces.new(vb[::-1]); bm.faces.new(vt)
    for i in range(len(pts)):
        j = (i + 1) % len(pts); bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    o = T.mesh_obj(name + '_w', bm, M('Cheese', '#ffcf4a', rough=0.45)); o.parent = root; o.location = (0, -r, 0)
    T.cyl(name + '_crust', th * 1.0, th * 1.0, 2 * math.sin(a) * r * 1.02, (0, -0.02 * r, th * 0.5), M('Crust', '#d39a4c', rough=0.6), seg=10,
          rot=(0, rad(90), 0)).parent = root
    for k, (x, y) in enumerate([(0.0, -0.35), (-0.07, -0.6), (0.07, -0.55), (0.0, -0.8)]):
        T.cyl(f'{name}_pep{k}', r * 0.07, r * 0.07, th * 0.4, (x * r * (1 - y * 0.2), y * r, th * 1.05), M('Pepperoni', '#c0392b', rough=0.5), seg=14).parent = root
    return root

def coin(name, r=0.035):
    """Gold coin standing on its edge, origin at the bottom edge (held between finger + thumb)."""
    root = B.empty(name)
    T.cyl(name + '_c', r, r, r * 0.18, (0, 0, r), M('Gold', '#e0b23a', rough=0.3, metal=0.8), seg=28, rot=(rad(90), 0, 0)).parent = root
    T.cyl(name + '_r', r * 0.72, r * 0.72, r * 0.22, (0, 0, r), M('GoldIn', '#f4cf55', rough=0.25, metal=0.8), seg=28, rot=(rad(90), 0, 0)).parent = root
    return root

def arm_parts(c, side):
    """The arm's mesh pieces (upper arm, lower arm, hand)."""
    n = c.name
    return [bpy.data.objects[f'{n}.uarm{side}'], bpy.data.objects[f'{n}.larm{side}'], bpy.data.objects[f'{n}.hand{side}']]

def bulk_arm(c, side, f, fac=((3.0, 3.0, 1.4), (2.4, 2.4, 1.15), (2.1, 2.1, 1.3))):
    """Sneeze-grown arm: each piece thickens in place (x, y) and a little in length; squash, overshoot, settle like B.grow."""
    for o, fc in zip(arm_parts(c, side), fac): grow_v(o, f, fc)

def bite_cutter(name, loc, f, targets, r=0.22, axis=(0, 1, 0)):
    """Boolean bite (3 overlapping balls in a row along `axis` => scalloped notch) on every mesh in targets, switched on at f.
    The cut faces get a pale crumb colour."""
    ax = Vector(axis).normalized(); bm = bmesh.new()
    for k in (-1, 0, 1):
        g = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r * (0.85 if k else 1.0))
        bmesh.ops.translate(bm, verts=g['verts'], vec=ax * (k * r * 0.95))
    cut = T.mesh_obj(name, bm, M('Crumb', '#f6dcae', rough=0.8)); cut.location = loc
    cut.hide_render = True; cut.display_type = 'WIRE'
    mods = []
    for t in targets:
        m = t.modifiers.new('bite', 'BOOLEAN'); m.object = cut; m.operation = 'DIFFERENCE'
        try: m.solver = 'EXACT'; m.material_mode = 'TRANSFER'
        except Exception: pass
        m.show_render = False; m.show_viewport = False
        m.keyframe_insert('show_render', frame=1); m.keyframe_insert('show_viewport', frame=1)
        m.show_render = True; m.show_viewport = True
        m.keyframe_insert('show_render', frame=f); m.keyframe_insert('show_viewport', frame=f)
        mods.append(t)
    return cut, mods

def snap_keys(objs, path_part):
    """After B.finish: CONSTANT interpolation on fcurves whose data_path contains path_part."""
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in B._fcurves(ad.action):
            if path_part in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def chew(c, f0, f1, d, step=2, expr_a='happy', expr_b='meh', amp=6):
    """Chewing: small head nods + mouth toggles between two faces, on pose dict d."""
    k = 0; f = f0
    while f <= f1:
        s = 1 if k % 2 else -1; kp(c, f, add(d, (amp * s, 0, 0)), expr_a if k % 2 == 0 else expr_b); k += 1; f += step

def hold_world(c, obj, side, f, loc_off=(0, 0, 0), rot=(0, 0, 0), fwd=0.0):
    """Parent obj to c's hand so that at frame f (after c's keys) its origin sits at the hand centre + loc_off (world) + fwd
    along c's facing, with world rotation rot (deg). Keeps the prop upright in the hand pose of frame f."""
    from mathutils import Matrix, Euler
    sc = bpy.context.scene; sc.frame_set(int(f)); bpy.context.view_layer.update()
    e = c.el[side]; hw = c.hand_world(side) + Vector(loc_off) + B.facing(c, f) * fwd
    W = Matrix.Translation(hw) @ Euler(tuple(rad(a) for a in rot)).to_matrix().to_4x4() @ Matrix.Diagonal((*obj.scale, 1.0))
    obj.parent = e; obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = e.matrix_world.inverted() @ W
    return obj

def mesh_world_pts(objs, f):
    """World vertex positions of evaluated meshes at frame f."""
    sc = bpy.context.scene; sc.frame_set(int(f)); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
        out += [mw @ v.co for v in me.vertices]; oe.to_mesh_clear()
    return out

def closest(pts, p):
    p = Vector(p); best = min(pts, key=lambda q: (q - p).length); return best, (best - p).length

def lowest_z(c):
    """Lowest world z over all of c's mesh parts (evaluated bound boxes) at the current pose."""
    bpy.context.view_layer.update(); z = 1e9
    for o in c.root.children_recursive:
        if o.type == 'MESH':
            for v in o.bound_box: z = min(z, (o.matrix_world @ Vector(v)).z)
    return z
