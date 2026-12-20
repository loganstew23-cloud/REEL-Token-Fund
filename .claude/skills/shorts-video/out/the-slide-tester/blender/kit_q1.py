"""Story kit for shots 01-04 of 'The Slide Tester' (q1).   import kit_q1 as K
Only small story props + helpers; the shared world is world.py (never edited here). Workarounds for world.py bugs live here:
  fix_baby_slide()   world.baby_slide() builds the slide chute tilted the wrong way (high end over the pool, low end under the
                     platform): flip the chute + side rails to +32 deg so it runs from the platform down into the baby pool.
  tube_splash_pool() world.tube_slide()'s mouth is at (-54.0, 26.8) pointing (-0.71, -0.71): 15 m away from POOLS['tube'].
                     Cut a small round in-ground splash pool right in front of the mouth (same lining/coping/water look).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ world fixes
def fix_baby_slide():
    for n in ('bs_slide', 'bs_side-0.42', 'bs_side0.42'):
        o = bpy.data.objects.get(n)
        if o: o.rotation_euler.x = rad(32)
    # slide surface line (world): high end by the platform, low end over the baby pool
    return dict(top=Vector((-22.0, -19.5, 1.33)), low=Vector((-22.0, -21.3, 0.17)))

def tube_splash_pool(H, r=2.1, dist=2.7):
    """Round in-ground splash pool in front of the green tube's mouth. Returns its centre (water level)."""
    m = H['tube']['mouth']; d = H['tube']['mouth_dir']
    c = Vector((m.x + d.x * dist, m.y + d.y * dist, 0))
    cut = T.cyl('cut_tubesplash', r, r, 3, (c.x, c.y, 0), None, seg=48)
    for tn in ('DeckSlab', 'Grass'):
        tgt = bpy.data.objects[tn]; bo = tgt.modifiers.new('b_tubesplash', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    cut.hide_render = True; cut.hide_viewport = True
    T.cyl('pfloor_tubesplash', r, r, 0.1, (c.x, c.y, -1.45), M('PoolFloor', '#7fd6f2', rough=0.4), seg=48)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=r, radius2=r, depth=1.5)
    o = T.mesh_obj('pwall_tubesplash', bm, M('PoolLine', '#4fb3e8', rough=0.35)); o.location = (c.x, c.y, -0.75)
    tor = T.cyl('pcope_tubesplash', r + 0.24, r + 0.24, 0.12, (c.x, c.y, 0.03), M('Coping', '#ffffff', rough=0.3), seg=48)
    inner = T.cyl('pcopec_tubesplash', r - 0.02, r - 0.02, 1.0, (c.x, c.y, 0.03), None, seg=48)
    bo = tor.modifiers.new('b', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = inner; bo.solver = 'EXACT'
    inner.hide_render = True; inner.hide_viewport = True
    bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=48, radius=r, cap_ends=True)
    w = T.mesh_obj('water_tubesplash', bm, W.water()); w.location = (c.x, c.y, W.WATER_Z)
    return Vector((c.x, c.y, W.WATER_Z))

# ------------------------------------------------------------------------------------------------ acting helpers
def thumb(c, side='R'):
    """A thumb on a blocky fist (the rig has box hands). Hidden (scale 0) until thumb_key(..., True)."""
    U = c.U; Msk = bpy.data.objects[f'{c.name}.hand{side}'].data.materials[0]
    t = B.rbox(f'{c.name}.thumb{side}', (0.34 * U, 0.75 * U, 0.34 * U), (0, -0.72 * U, -0.8 * U), Msk, c.el[side], 0.12 * U)
    B.FACE.add(t.name)            # snaps on/off (constant keys)
    t.scale = (0.001,) * 3; t.keyframe_insert('scale', frame=1)
    return t

def thumb_key(t, f, on=True):
    t.scale = (1, 1, 1) if on else (0.001,) * 3; t.keyframe_insert('scale', frame=f)

def walk(c, f0, f1, a, b, period=10, rot_z=None, over=None, up=0.035, sw=26, expr=None):
    """Walk cycle like B.walk but with per-key pose overrides (e.g. an arm resting on someone's shoulder)."""
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y))
    q = max(1, period // 4); f = f0; i = 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); s = [1, 0, -1, 0][i % 4]
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z))
        d = dict(la=(-s * sw, 8), ra=(s * sw, 8), le=20, re=20, ll=(s * sw * 0.9, 0), rl=(-s * sw * 0.9, 0),
                 lk=45 * (0.25 if s > 0 else (1 if s < 0 else 0.7)), rk=45 * (0.25 if s < 0 else (1 if s > 0 else 0.7)),
                 body=(3, s * 5, 0), lift=(up if s == 0 else -up * 0.4), head=(-1, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        c.pose(**d); c.key(f)
        if expr and i == 0: c.face(f, expr)
        f += q; i += 1
    return c

def key_vis(objs, f, scale=1.0):
    for o in objs:
        o.scale = (scale,) * 3 if scale > 0.01 else (0.001,) * 3; o.keyframe_insert('scale', frame=f)

def stink_wobble(lines, f0, f1, base_z=0.0):
    """Animate the tube's stink squiggles: rise, wiggle, fade (scale) and loop every 8 frames."""
    for o in lines: curve_origin_bottom(o)
    for k, o in enumerate(lines):
        z0 = o.location.z; x0 = o.location.x
        for f in range(f0, f1 + 1, 2):
            ph = (f - f0 + k * 3) % 8 / 8.0
            o.location.z = z0 + 0.9 * ph
            o.location.x = x0 + 0.08 * math.sin((f + k * 2) * 1.3)
            o.rotation_euler = (0, rad(10 * math.sin((f + k) * 1.1)), rad(15 * math.sin((f + k * 3) * 0.7)))
            sc = 0.4 + 0.9 * math.sin(math.pi * ph) ** 0.6
            o.scale = (sc, sc, sc)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)

def curve_origin_bottom(o):
    """T.tube curves have their origin at the world origin: move it to the curve's bottom centre so scale/rotate act in place."""
    if o.get('_orig_fixed'): return
    sp = o.data.splines[0]; P = [Vector(p.co[:3]) for p in sp.points]
    c = sum(P, Vector()) / len(P); c.z = min(p.z for p in P)
    for p in sp.points: p.co = (p.co[0] - c.x, p.co[1] - c.y, p.co[2] - c.z, 1)
    o.location = o.location + c; o['_orig_fixed'] = 1

# ------------------------------------------------------------------------------------------------ render block
def render_block(s, mode, KEYF, script_file):
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)

def lie_key(c, f, pos, t, n=(0, 0, 1), pose=None, prev=None):
    """Key c lying on his back, feet-first along t, back towards -n; pos = point under his middle on the surface."""
    from mathutils import Matrix
    t = Vector(t).normalized(); n = Vector(n); n = (n - t * n.dot(t)).normalized()
    Z = -t; Y = -n; X = Y.cross(Z); R = Matrix((X, Y, Z)).transposed()
    e = R.to_euler('XYZ', prev) if prev else R.to_euler('XYZ')
    c.root.location = Vector(pos) + n * (0.72 * c.U + 0.03) + t * (0.45 * c.h); c.root.rotation_euler = e
    if pose: c.pose(**pose)
    c.key(f); return e

def clear_lazy_tubes(H, ang_lo, ang_hi, push=0.45):
    """Move the lazy river's floating tubes out of an angle range (radians) where the hero floats."""
    c = H['lazy']['centre']; r = H['lazy']['r']
    for o, a in H['lazy']['tubes']:
        aa = math.atan2(math.sin(a), math.cos(a))
        if ang_lo - 0.3 < aa < ang_hi + 0.3:
            na = ang_hi + push if aa > (ang_lo + ang_hi) / 2 else ang_lo - push
            o.location = (c.x + math.cos(na) * r, c.y + math.sin(na) * r, o.location.z)
