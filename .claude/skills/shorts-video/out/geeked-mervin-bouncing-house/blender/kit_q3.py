"""Quarter-3 kit for 'Geeked Mervin: the house that bounced' (shots 7-9, night), low-poly, built only from lowpoly.py (LP) + world.py (W).
   import kit_q3 as K
shot 7 : open_glass (open-top water glass: W's glass has a closed lid that hides the water), ripple rings, jump drop, rail leaf,
         house_jelly (MervinFloat wobble + ball squash).
shot 8 : window_clock (alarm clock in your lit window at 3:00), chimney_crash (chimney cracks, flies, lands on the car),
         crumple_car, bricks (bounce across the driveway), dust puff, shake / jitter helpers.
shot 9 : south_row (houses on the other side of the street), wagon_burst, stampede helpers, fling (mailbox / leaf piles flying).
checks : screen(), visible() (from prev_k3).
Camera shake: key the camera path with LP.cam_key, then shake() keys delta_location / delta_rotation_euler every frame."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import lowpoly as LP
import world as W
from prev_k3 import screen, visible, pop, parent_keep      # noqa: F401  (re-exported)

rad = math.radians


def key_tf(o, f, loc=None, rot=None, sc=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if sc is not None:
        o.scale = sc if hasattr(sc, '__len__') else (sc, sc, sc); o.keyframe_insert('scale', frame=f)


def vis_keys(o, ranges, frames, recursive=True):
    """hide_render keyed: visible only inside [a, b] ranges (constant via LP.finish)."""
    objs = [o]
    if recursive:
        st = [o]
        while st:
            x = st.pop(); objs += list(x.children); st += list(x.children)
    for ob in objs:
        for f in sorted(set([1] + [a for a, b in ranges] + [b + 1 for a, b in ranges] + [frames])):
            ob.hide_render = not any(a <= f <= b for a, b in ranges); ob.keyframe_insert('hide_render', frame=f)


# ================================================================================================ camera shake
def shake(cam, frames, amp_fn, seed=3, rot_scale=1.0, every=1):
    """Hard camera shake on top of the keyed path: delta_location (m) and delta_rotation_euler (deg) keyed every `every`
    frames with random jolts. amp_fn(f) -> amplitude in metres (rotation = amp * 6 deg * rot_scale)."""
    rr = random.Random(seed)
    for f in range(1, frames + 1, every):
        a = amp_fn(f)
        cam.delta_location = (rr.uniform(-a, a), rr.uniform(-a, a) * 0.6, rr.uniform(-a, a))
        cam.delta_rotation_euler = (rad(rr.uniform(-a, a) * 6 * rot_scale), rad(rr.uniform(-a, a) * 3 * rot_scale), rad(rr.uniform(-a, a) * 6 * rot_scale))
        cam.keyframe_insert('delta_location', frame=f); cam.keyframe_insert('delta_rotation_euler', frame=f)


def jitter(o, frames, amp_fn, seed=5, rot=0.0, z_only=False, base_loc=None, base_rot=None, every=1):
    """Ground-shake jitter of a prop: small random location (and rotation, deg) offsets every frame around its rest pose."""
    rr = random.Random(seed); L0 = Vector(base_loc) if base_loc is not None else o.location.copy()
    R0 = Euler(base_rot) if base_rot is not None else o.rotation_euler.copy()
    for f in range(1, frames + 1, every):
        a = amp_fn(f)
        d = Vector((0, 0, abs(rr.uniform(0, a)))) if z_only else Vector((rr.uniform(-a, a), rr.uniform(-a, a), abs(rr.uniform(0, a))))
        o.location = L0 + d; o.keyframe_insert('location', frame=f)
        if rot:
            o.rotation_euler = (R0.x + rad(rr.uniform(-rot, rot) * a / max(1e-4, a if a else 1)), R0.y + rad(rr.uniform(-rot, rot)) * (1 if a else 0), R0.z)
            if not a: o.rotation_euler = R0
            o.keyframe_insert('rotation_euler', frame=f)


# ================================================================================================ shot 7
def open_glass(st):
    """W's water glass is a capped cylinder: its lid hides the water. Hide it and build an open cup (outer wall, inner wall,
    rim, bottom) in the same spot, plus the water surface on its own pivot. Returns dict(cup, water, top_z, r_in)."""
    g = st['your']['glass']; bpy.context.view_layer.update(); M0 = g.matrix_world.copy()
    for o in (g, st['your']['water']): o.hide_render = True; o.hide_viewport = True
    base = M0 @ Vector((0, 0, -0.08)); cup = LP.empty('Q3Cup', base)
    seg = 10; r0, r1, h, t = 0.046, 0.058, 0.165, 0.006
    bm = bmesh.new()
    def ring(r, z): return [bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)]
    ob, ot, it, ib = ring(r0, 0), ring(r1, h), ring(r1 - t, h), ring(r0 - t, t)
    for a, b in ((ob, ot), (ot, it), (it, ib)):
        for k in range(seg):
            k2 = (k + 1) % seg; bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(ob))); bm.faces.new(ib)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    G = LP.mat('Q3Glass', '#bfe0f0', rough=0.08, spec=1.0, floor=0.35)
    LP._obj('Q3CupMesh', bm, G, cup)
    wz = 0.115; rw = r0 - t + (r1 - r0) * wz / h
    water = LP.empty('Q3Water', (0, 0, wz), cup)
    LP.cyl('Q3WaterTop', rw - 0.001, rw - 0.001, 0.004, (0, 0, 0), LP.mat('Q3WaterM', '#3a86d6', LP.pix_noise('wtr', 8, 0.8, 1.0), 40, rough=0.04, spec=1.0, floor=0.45),
           seg=seg, parent=water)
    LP.cyl('Q3WaterBody', rw - 0.002, r0 - t - 0.001, wz - t, (0, 0, -(wz - t) / 2 - 0.002), LP.mat('Q3WaterDeep', '#1f5ea8', floor=0.3), seg=seg, parent=water)
    return dict(cup=cup, water=water, top_z=base.z + h, r_in=rw)


def annulus(name, r_in, r_out, m, parent, seg=14, z=0.0):
    bm = bmesh.new(); a = []; b = []
    for k in range(seg):
        c, s_ = math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg)
        a.append(bm.verts.new((r_in * c, r_in * s_, z))); b.append(bm.verts.new((r_out * c, r_out * s_, z)))
    for k in range(seg):
        k2 = (k + 1) % seg; bm.faces.new((a[k], a[k2], b[k2], b[k]))
    return LP._obj(name, bm, m, parent)


def ripples(water, r_max, starts, life=7, seed=2, name='Rip', strong=None):
    """Expanding rings on the water surface: one ring per start frame, growing 0 -> r_max over `life` frames, then gone.
    strong: set of start frames whose rings are brighter/thicker."""
    m = LP.mat('RippleLight', '#d8f0ff', floor=0.9, spec=1.0, rough=0.05); out = []
    for i, f0 in enumerate(starts):
        big = strong and f0 in strong
        o = annulus(f'{name}{i}', 0.80 if not big else 0.70, 1.0, m, water, z=0.0032 + 0.0002 * i)
        for f, s in ((1, 0.001), (f0 - 1, 0.001), (f0, 0.12), (f0 + life * 0.5, 0.62), (f0 + life, 1.0)):
            o.scale = (s * r_max, s * r_max, 1); o.keyframe_insert('scale', frame=round(f))
        LP.LINEAR.add(o.name)
        for f, hid in ((1, True), (f0, False), (f0 + life + 1, True)):
            o.hide_render = hid; o.keyframe_insert('hide_render', frame=round(f))
        out.append(o)
    return out


def water_bob(water, keys):
    """Key the water surface height (local z offset from rest) [(f, dz)]."""
    z0 = water.location.z
    for f, dz in keys:
        water.location.z = z0 + dz; water.keyframe_insert('location', frame=f)
    water.location.z = z0


def jump_drop(name, water, f0, height=0.07, r=0.012):
    """A droplet hops out of the water centre (f0) and drops back (splash crown at landing)."""
    m = LP.mat('Q3Drop', '#7fc0ff', floor=0.7, spec=1.0, rough=0.05)
    d = LP.ball(name, r, (0, 0, 0), m, water, seg=6, ring=4)
    for f, z, s in ((1, 0, 0.001), (f0 - 1, 0, 0.001), (f0, 0.01, 1.0), (f0 + 2, height * 0.85, 1.0), (f0 + 3, height, 1.0), (f0 + 4, height * 0.85, 1.0),
                    (f0 + 6, 0.004, 1.0), (f0 + 7, 0, 0.001)):
        d.location = (0, 0, z); d.scale = (s, s, s * (1.3 if 0 < z < height * 0.9 else 1)); d.keyframe_insert('location', frame=f); d.keyframe_insert('scale', frame=f)
    crown = []
    for k in range(6):
        a = 2 * math.pi * k / 6
        c = LP.ball(f'{name}_c{k}', r * 0.55, (0, 0, 0), m, water, seg=5, ring=3)
        p = Vector((math.cos(a), math.sin(a), 0))
        for f, u, zz, s in ((1, 0, 0, 0.001), (f0 + 6, 0, 0, 0.001), (f0 + 7, 0.012, 0.012, 1.0), (f0 + 8, 0.022, 0.016, 0.9), (f0 + 9, 0.03, 0.006, 0.5),
                            (f0 + 10, 0.032, 0.0, 0.001)):
            c.location = p * u + Vector((0, 0, zz)); c.scale = (s,) * 3; c.keyframe_insert('location', frame=f); c.keyframe_insert('scale', frame=f)
        crown.append(c)
    return d, crown


def leaf(name, loc, rot_z=0.0, size=0.09, rgb='#d9772b'):
    """Low-poly autumn leaf (pointed oval, centre vein) lying flat; pivot at its centre."""
    m = LP.mat(f'Q3Leaf{rgb}', rgb, LP.pix_noise('q3lf', 8, 0.75, 1.0), 30, floor=0.3)
    pts = [(-size * 0.55, 0, 0), (-size * 0.25, size * 0.28, 0.004), (size * 0.15, size * 0.32, 0.006), (size * 0.55, 0, 0.0),
           (size * 0.15, -size * 0.32, 0.006), (-size * 0.25, -size * 0.28, 0.004), (0, 0, 0.012)]
    faces = [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]
    o = LP.poly(name, pts, faces, m, loc=loc)
    o.rotation_euler = (0, 0, rad(rot_z))
    LP.cyl(f'{name}_stem', 0.004, 0.003, size * 0.3, (-size * 0.68, 0, 0.004), LP.mat('Bark', '#4a3226'), seg=4, parent=o, rot=(0, rad(90), 0))
    return o


def house_jelly(st, keys, balls_squash=True):
    """Mervin's house wobbles on its balls: keys [(f, roll_y_deg, roll_x_deg, dz)] on MervinFloat; the balls squash with dz."""
    fl = st['mervin']['float']; L0 = fl.location.copy(); R0 = fl.rotation_euler.copy()
    for f, ry, rx, dz in keys:
        fl.location = L0 + Vector((0, 0, dz)); fl.rotation_euler = (R0.x + rad(rx), R0.y + rad(ry), R0.z)
        fl.keyframe_insert('location', frame=f); fl.keyframe_insert('rotation_euler', frame=f)
        if balls_squash:
            for b in st['mervin']['balls']:
                sq = 0.92 * (1 + dz / 0.6 * 0.8); sx = 1 - dz / 0.6 * 0.35
                b.scale = (sx, sx, sq); b.keyframe_insert('scale', frame=f)
    fl.location = L0; fl.rotation_euler = R0


# ================================================================================================ shot 8
def window_clock(st, hour=3, minute=0):
    """Round alarm clock with two bells and little feet, standing on a sill board in front of your lit right window (3:00).
    Returns its root (pivot under its feet: jitter / hop it)."""
    Y = W.YOUR_HOUSE; fy = -Y['d'] / 2 - 0.02
    root_h = st['your']['root']
    x, z = Y['x'] + 2.3, 1.6 - 0.55 - 0.04
    sill = LP.box('Q3Sill', (1.5, 0.3, 0.07), (x, Y['y'] + fy - 0.13, z), LP.mat('Frame_#f4efe2', '#f4efe2'))
    root = LP.empty('Q3Clock', (x, Y['y'] + fy - 0.18, z + 0.035))
    Rm = LP.mat('ClockRed', '#c8302a', LP.pix_noise('ckr', 8, 0.85, 1.0), 6.0, rough=0.4, spec=0.6, floor=0.3)
    body = LP.empty('Q3ClockBody', (0, 0, 0.36), root)
    LP.cyl('Q3ClockCase', 0.3, 0.3, 0.16, (0, 0.04, 0), Rm, seg=12, parent=body, rot=(rad(90), 0, 0))
    LP.clock('Q3ClockFace', body, (0, -0.045, 0), r=0.25, hour=hour, minute=minute, rim='#c8302a')
    St = LP.mat('NeedleSteel', '#c9ced6', metal=0.6, rough=0.3)
    bells = []
    for sx in (1, -1):
        b = LP.empty(f'Q3Bell{sx}', (sx * 0.2, 0.04, 0.26), body, (0, rad(sx * 35), 0))
        LP.ball(f'Q3BellM{sx}', 0.12, (0, 0, 0.06), LP.mat('BellGold', '#e8b830', metal=0.5, rough=0.3, floor=0.35), b, (1, 1, 0.7), seg=8, ring=5)
        bells.append(b)
        LP.cyl(f'Q3Foot{sx}', 0.04, 0.05, 0.12, (sx * 0.17, 0.04, -0.3), St, seg=5, parent=body, rot=(0, rad(sx * 20), 0))
    LP.box('Q3Hammer', (0.03, 0.03, 0.16), (0, 0.04, 0.33), St, body)
    root.parent = None
    return dict(root=root, body=body, bells=bells, sill=sill)


def ring_clock(ck, frames, f0, f1, seed=7):
    """Alarm clock rattles: body hops and rocks, bells shiver, between f0..f1."""
    rr = random.Random(seed); b = ck['body']; L0 = b.location.copy()
    for f in range(1, frames + 1):
        on = f0 <= f <= f1
        b.location = L0 + (Vector((rr.uniform(-0.02, 0.02), 0, abs(rr.uniform(0, 0.06)) if f % 2 else 0)) if on else Vector())
        b.rotation_euler = (0, rad(rr.uniform(-12, 12)) if on else 0, rad(rr.uniform(-6, 6)) if on else 0)
        b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
        for k, bl in enumerate(ck['bells']):
            sx = 1 if k == 0 else -1
            bl.rotation_euler = (0, rad(sx * 35 + (rr.uniform(-15, 15) if on else 0)), 0); bl.keyframe_insert('rotation_euler', frame=f)


def detach(o):
    """Unparent keeping the world transform."""
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; return o


def car_info(car):
    """World positions for the car (root, cabin top centre, body top)."""
    bpy.context.view_layer.update()
    cab = bpy.data.objects[f'{car.name}_cabin']
    return dict(root=car.matrix_world.translation.copy(), cab=cab.matrix_world.translation.copy(),
                cab_top=cab.matrix_world @ Vector((0, 0, 0.62)), fwd=(car.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized())


def crumple_car(car, f_hit, frames=None, final=False):
    """The chimney lands on the car: cabin squashes (Z 1 -> 0.32 overshoot -> 0.45), body slams down on its springs, wheels
    splay out, glass roof dents. final=True: just set the crumpled state from frame 1 (later shots)."""
    cab = bpy.data.objects[f'{car.name}_cabin']; body = bpy.data.objects[f'{car.name}_body']
    wheels = [bpy.data.objects[f'{car.name}_w{i}'] for i in range(4)]
    if final:
        cab.scale = (1.06, 1.12, 0.45); car.location.z -= 0.08
        for i, w in enumerate(wheels): w.rotation_euler.x = rad(90 + (14 if w.location.y > 0 else -14))
        return
    L0 = car.location.copy()
    for f, s, dz, spl in ((1, (1, 1, 1), 0, 0), (f_hit - 1, (1, 1, 1), 0, 0), (f_hit, (1.12, 1.2, 0.3), -0.22, 22), (f_hit + 1, (1.04, 1.1, 0.5), -0.05, 10),
                          (f_hit + 2, (1.08, 1.13, 0.4), -0.12, 16), (f_hit + 4, (1.06, 1.12, 0.45), -0.08, 14)):
        cab.scale = s; cab.keyframe_insert('scale', frame=f)
        car.location = L0 + Vector((0, 0, dz)); car.keyframe_insert('location', frame=f)
        for w in wheels:
            w.rotation_euler = (rad(90 + (spl if w.location.y > 0 else -spl)), 0, 0); w.keyframe_insert('rotation_euler', frame=f)
    car.location = L0


def car_eyes(car, f_look, f_hit):
    """The car 'sees it coming': headlamps grow wide (scared eyes) and the nose lifts just before the hit, then pop dark."""
    lamps = [bpy.data.objects[f'{car.name}_lamp{sy}'] for sy in (1, -1)]
    for lp in lamps:
        for f, s in ((1, 1.0), (f_look - 1, 1.0), (f_look, 1.9), (f_look + 1, 1.6), (f_hit - 1, 1.7), (f_hit, 0.6), (f_hit + 1, 0.9)):
            lp.scale = (s,) * 3; lp.keyframe_insert('scale', frame=f)
    R0 = car.rotation_euler.copy()
    fwd = car.matrix_world.to_3x3() @ Vector((1, 0, 0))
    # nose up = rotate about the car's local Y (pitch)
    for f, a in ((1, 0), (f_look - 1, 0), (f_look + 1, -7), (f_hit - 1, -8), (f_hit, 4), (f_hit + 2, -1), (f_hit + 4, 0)):
        car.rotation_mode = 'XYZ'
        Mr = Matrix.Rotation(R0.z, 3, 'Z') @ Matrix.Rotation(rad(a), 3, 'Y')
        car.rotation_euler = Mr.to_euler('XYZ'); car.keyframe_insert('rotation_euler', frame=f)
    car.rotation_euler = R0


def chimney_crash(st, f_crack, f_tip, f_fly, f_hit, target, end_rot):
    """Your chimney: wobbles and cracks at its base (crack shards pop), tips over, breaks free and flies in an arc onto
    `target` (world point of its centre at impact), lands lying on its side with world rotation end_rot (radians XYZ), bounces
    once and settles. Returns the chimney object (detached from the house root)."""
    ch = st['your']['chimney']; cap = bpy.data.objects['YourChimneyCap']
    bpy.context.view_layer.update(); base = ch.matrix_world.translation.copy(); R0 = ch.matrix_world.to_euler()
    detach(ch)
    # pivot at the base: centre is 1.1 m up the local Z
    d = Vector(target) - base; dirh = Vector((d.x, d.y, 0)).normalized()
    tipax = Vector((0, 0, 1)).cross(dirh).normalized()           # rotation axis for tipping towards the car
    def tip_rot(a):
        return (Matrix.Rotation(rad(a), 3, tipax) @ R0.to_matrix()).to_euler('XYZ')
    for f, a in ((1, 0), (f_crack - 4, 0), (f_crack - 3, 4), (f_crack - 2, -3), (f_crack - 1, 5), (f_crack, -2), (f_crack + 1, 6),
                 (f_crack + 2, 3), (f_tip - 1, 8), (f_tip, 22), (f_fly, 48)):
        key_tf(ch, f, loc=base, rot=tip_rot(a))
    # flight: from the tipped pose to the impact pose along an arc (base point moves so the centre follows a parabola)
    c_at = lambda loc, rot: loc + rot.to_matrix() @ Vector((0, 0, 1.1))
    c0 = c_at(base, tip_rot(48)); c1 = Vector(target)
    rot_end = Euler(end_rot)
    n = f_hit - f_fly
    for i in range(1, n + 1):
        u = i / n
        c = c0.lerp(c1, u) + Vector((0, 0, 1.6 * 4 * u * (1 - u)))
        q = tip_rot(48).to_quaternion().slerp(rot_end.to_quaternion(), u ** 1.3)
        e = q.to_euler('XYZ'); loc = c - e.to_matrix() @ Vector((0, 0, 1.1))
        key_tf(ch, f_fly + i, loc=loc, rot=e)
    # bounce + settle on the crushed cabin
    for k, (dz, da) in enumerate(((0.35, 6), (0.0, -2), (0.1, 2), (0.0, 0))):
        f = f_hit + 1 + k * 1 + (k // 2)
        e = (rot_end.to_matrix() @ Matrix.Rotation(rad(da), 3, 'X')).to_euler('XYZ')
        loc = c1 + Vector((0, 0, dz)) - e.to_matrix() @ Vector((0, 0, 1.1))
        key_tf(ch, f, loc=loc, rot=e)
    # the cap pops off at impact and tumbles to the ground
    capc = cap.copy(); capc.data = cap.data; LP.link_obj(capc); capc.parent = None
    cap_rest = lambda f: None
    return ch, cap


def crack_bits(name, centre, f0, n=8, seed=4, size=0.12, spread=1.2, ground=0.0, m=None):
    """Brick chips / mortar bits bursting from `centre` at f0 in arcs and bouncing to rest on z=ground."""
    rr = random.Random(seed); m = m or LP.mat('Brick', '#9a4a3a', LP.pix_bricks('brk', 16), 2.0); out = []
    for i in range(n):
        b = LP.box(f'{name}{i}', (size, size * 0.5, size * 0.45), centre, m)
        a = rr.uniform(0, 2 * math.pi); v = Vector((math.cos(a), math.sin(a), 0)) * rr.uniform(0.4, 1.0) * spread
        up = rr.uniform(0.4, 1.0)
        for f, u, h, sc in ((1, 0, 0, 0.001), (f0 - 1, 0, 0, 0.001), (f0, 0.05, 0.05, 1), (f0 + 2, 0.4, up, 1), (f0 + 4, 0.8, up * 0.5, 1),
                            (f0 + 6, 1.0, 0, 1)):
            z = max(ground + size * 0.25, centre.z * (1 - u) + ground * u + h) if f > f0 + 3 else centre.z + h
            if f == f0 + 6: z = ground + size * 0.22
            key_tf(b, f, loc=Vector((centre.x, centre.y, 0)) + v * u + Vector((0, 0, z)), rot=(rr.uniform(-3, 3) * u, rr.uniform(-3, 3) * u, a), sc=sc)
        out.append(b)
    return out


def bricks_burst(name, centre, f0, n=14, seed=9, ground=0.0, spread=3.2, dir_bias=None, size=0.24, m=None):
    """Loose bricks flying out of the impact at f0, each bouncing twice across the driveway before lying still.
    dir_bias: Vector to push the spray (e.g. away from the house). Returns list."""
    rr = random.Random(seed); m = m or LP.mat('Brick', '#9a4a3a', LP.pix_bricks('brk', 16), 2.0); out = []
    for i in range(n):
        b = LP.box(f'{name}{i}', (size, size * 0.48, size * 0.3), centre, m)
        a = rr.uniform(0, 2 * math.pi); v = Vector((math.cos(a), math.sin(a), 0))
        if dir_bias is not None: v = (v + Vector(dir_bias)).normalized()
        dist = rr.uniform(0.5, 1.0) * spread; h1 = rr.uniform(0.8, 1.8); fl = rr.randint(4, 6)
        p0 = Vector(centre); pts = [(0, 0.0)]
        # three hops: 60% of the distance in the first, 28% in the second, 12% in the third
        seq = [(fl, 0.6, h1), (3, 0.28, h1 * 0.35), (2, 0.12, h1 * 0.12)]
        f = f0; u = 0.0; spin = rr.uniform(-1, 1) * 9
        key_tf(b, 1, loc=p0, rot=(0, 0, a), sc=0.001); key_tf(b, f0 - 1, loc=p0, rot=(0, 0, a), sc=0.001)
        key_tf(b, f0, loc=p0, rot=(0, 0, a), sc=1)
        z_start = p0.z
        for k, (df, du, hh) in enumerate(seq):
            mid_u = u + du / 2; fm = f + df / 2
            zm = (z_start + ground) / 2 + hh if k == 0 else ground + size * 0.15 + hh
            key_tf(b, round(fm), loc=Vector((p0.x, p0.y, 0)) + v * dist * mid_u + Vector((0, 0, zm)), rot=(spin * (mid_u), spin * 0.6 * mid_u, a))
            u += du; f += df
            key_tf(b, round(f), loc=Vector((p0.x, p0.y, 0)) + v * dist * u + Vector((0, 0, ground + size * 0.15)),
                   rot=(round(spin * u / (math.pi / 2)) * math.pi / 2, 0, a + spin * 0.2 * u))
            z_start = ground
        out.append(b)
    return out


def dust_puff(name, centre, f0, n=9, seed=12, r=0.5, spread=1.6, life=10, rgb='#8d8a96'):
    """Grey dust balls billowing out from the impact and fading (shrinking) away."""
    rr = random.Random(seed); m = LP.mat('Q3Dust', rgb, floor=0.45); out = []
    for i in range(n):
        o = LP.ball(f'{name}{i}', r, centre, m, ico=True)
        a = rr.uniform(0, 2 * math.pi); v = Vector((math.cos(a), math.sin(a), rr.uniform(0.1, 0.6))) * spread * rr.uniform(0.6, 1.0)
        for f, u, s in ((1, 0, 0.001), (f0 - 1, 0, 0.001), (f0, 0.1, 0.5), (f0 + life * 0.4, 0.7, 1.1), (f0 + life, 1.0, 0.001)):
            key_tf(o, round(f), loc=Vector(centre) + v * u, sc=s)
        out.append(o)
    return out


# ================================================================================================ shot 9
def south_row(xs=(-26, -13, 0, 13, 26, 39, 52), y=-19.5, seed=17):
    """Houses on the far side of the street (facing +Y, towards the road) so the street reads as a street from road level.
    Lit windows, gables filled by the caller (prev_k1.fix_gables)."""
    r = random.Random(seed); cols = ['#7f9a72', '#a8836f', '#6f8fa8', '#b0a07a', '#8a7aa0', '#a06f6f']; out = []
    for i, x in enumerate(xs):
        w, h = 6.5 + r.random() * 2, 3.3 + r.random() * 2.4
        hs = LP.gable_house(f'sr{i}', w, 6.0, h, 2.0 + r.random() * 1.4, (x + r.uniform(-1.5, 1.5), y, 0), 180,
                            LP.mat(f'nbw{i % 6}', cols[i % 6], LP.pix_planks('pl', 16, 4), 1.0), LP.mat('RoofDark', '#3a3542', LP.pix_shingles(), 1.5),
                            ridge='x', snow=False, ice=False)
        for j, wx in enumerate((-w / 4, w / 4)):
            LP.window(f'sr{i}w{j}', 0.9, 1.0, hs['root'], (wx, -3.05, 1.6), lit=r.random() < 0.8)
        LP.door(f'sr{i}door', hs['root'], (0, -3.05, 0.2), 0.9, 2.0, ['#2f4f7a', '#7a3b2a', '#3d6a4a'][i % 3])
        LP.mailbox(f'srMail{i}', (x + 2.2, -12.0, 0), 180, rgb=['#2c4f8c', '#7a3b2a', '#3d6a4a'][i % 3])
        out.append(hs)
    return out


def wagon_burst(wg, f_bulge, f_burst, frames, seed=3):
    """Circus wagon at the end of the street: rattles/hops with the quake, doors bulge (thump thump), then burst open
    flat against the sides with an overshoot at f_burst."""
    rr = random.Random(seed); L0 = wg.location.copy(); R0 = wg.rotation_euler.copy()
    for f in range(1, frames + 1):
        a = 0.12 if f < f_burst + 6 else 0.05
        if f in (f_bulge, f_bulge + 3): a = 0.35
        wg.location = L0 + Vector((rr.uniform(-a, a) * 0.3, rr.uniform(-a, a) * 0.3, abs(rr.uniform(0, a)) if f % 2 else 0))
        wg.rotation_euler = (R0.x + rad(rr.uniform(-2, 2) * a * 8), R0.y + rad(rr.uniform(-2, 2) * a * 8), R0.z)
        wg.keyframe_insert('location', frame=f); wg.keyframe_insert('rotation_euler', frame=f)
    for side, sy in (('L', 1), ('R', -1)):
        d = bpy.data.objects[f'{wg.name}_door{side}']
        for f, a in ((1, 0), (f_bulge - 1, 0), (f_bulge, 12), (f_bulge + 1, 2), (f_bulge + 3, 16), (f_bulge + 4, 3), (f_burst - 1, 6), (f_burst, 115),
                     (f_burst + 1, 92), (f_burst + 2, 104), (f_burst + 4, 98)):
            d.rotation_euler = (0, 0, rad(sy * a)); d.keyframe_insert('rotation_euler', frame=f)


def padlock_fly(wg, f_burst, to=Vector((-6, 0.5, 3.0))):
    """A gold padlock on the wagon doors snaps off and pings away."""
    Au = LP.mat('Gold', '#e8b830', metal=0.4, rough=0.35, floor=0.35)
    bpy.context.view_layer.update(); p0 = wg.matrix_world @ Vector((3.12, 0, 2.2))
    lk = LP.box('Q3Padlock', (0.08, 0.3, 0.3), p0, Au)
    LP.cyl('Q3Shackle', 0.1, 0.1, 0.05, (0, 0, 0.17), Au, seg=6, parent=lk, rot=(rad(90), 0, 0))
    p1 = p0 + to
    for f, u, h in ((1, 0, 0), (f_burst, 0, 0), (f_burst + 3, 0.45, 2.0), (f_burst + 6, 0.85, 1.2), (f_burst + 8, 1.0, 0)):
        key_tf(lk, f, loc=p0.lerp(p1, u) + Vector((0, 0, h)), rot=(u * 9, u * 5, 0))
    return lk


def elephant_run(e, path, f_start, f_end, frames, cycle=7.0, phase=0.0, hop=None, trumpet=None):
    """Run an Elephant along path [(f, Vector)] (root positions, heading follows the path), trotting with `cycle` frames per
    stride. Before f_start it stands (shuffling), after f_end it keeps its last pose. hop: [(f, dz)] extra body lift
    (jumping down from the wagon). trumpet: frame(s) for a trumpet pose."""
    pts = sorted(path, key=lambda t: t[0])
    def at(f):
        if f <= pts[0][0]: return pts[0][1], 0
        for (fa, pa), (fb, pb) in zip(pts, pts[1:]):
            if fa <= f <= fb:
                u = (f - fa) / max(1e-6, fb - fa); return pa.lerp(pb, u), (pb - pa)
        return pts[-1][1], 0
    last_dir = None; trumps = set(trumpet or [])
    hopd = dict(hop or [])
    for f in range(1, frames + 1):
        p, d = at(f)
        if isinstance(d, Vector) and d.length > 1e-4: last_dir = d
        e.root.location = p
        if last_dir is not None:
            e.root.rotation_euler = (0, 0, math.atan2(last_dir.y, last_dir.x))
        e.root.keyframe_insert('location', frame=f); e.root.keyframe_insert('rotation_euler', frame=f)
        if f in trumps:
            e.trumpet(f)
        elif f_start <= f <= f_end:
            e.trot(f, phase + (f - f_start) / cycle)
        else:
            e.pose(legs=(5 * math.sin(f + phase * 6), -5 * math.sin(f + phase * 6), 0, 0), ears=(30 + 15 * math.sin(f * 1.3), 30 + 15 * math.sin(f * 1.1)),
                   trunk=(25, 25, 30), head=-4)
            e.key(f)
        if f in hopd:
            e.body.location.z += hopd[f] * e.s; e.body.keyframe_insert('location', frame=f)


def fling(objs, f0, vel, spin, frames, g=-1.0, seed=1, land_z=None):
    """Knock objects flying at f0 with velocity vel (m per frame, Vector) and spin (deg per frame); simple ballistic arc
    (g in m/frame^2); optional landing at land_z (stops there, lying). Objects keep rest pose before f0."""
    rr = random.Random(seed)
    for o in objs:
        L0 = o.location.copy(); R0 = o.rotation_euler.copy(); v = Vector(vel) + Vector((rr.uniform(-.1, .1), rr.uniform(-.1, .1), 0)); landed = None
        key_tf(o, 1, loc=L0, rot=R0); key_tf(o, f0, loc=L0, rot=R0)
        for f in range(f0 + 1, frames + 1):
            t = f - f0
            p = L0 + v * t + Vector((0, 0, 0.5 * g * t * t))
            if land_z is not None and p.z < land_z:
                if landed is None: landed = (Vector((p.x, p.y, land_z)), f)
                p = landed[0]; t = landed[1] - f0
            o.location = p
            o.rotation_euler = (R0.x + rad(spin[0] * t), R0.y + rad(spin[1] * t), R0.z + rad(spin[2] * t))
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)


def leaf_spray(name, centre, f0, n=24, seed=5, spread=3.0, up=2.5, life=12, frames=60):
    """Burst of autumn leaves kicked up at f0 (elephant through a leaf pile): flutter up and drift down, spinning."""
    rr = random.Random(seed); cols = ['#d9772b', '#e0a93a', '#b0482a']; out = []
    for i in range(n):
        o = leaf(f'{name}{i}', Vector(centre), rr.uniform(0, 360), size=rr.uniform(0.14, 0.22), rgb=cols[i % 3])
        a = rr.uniform(0, 2 * math.pi); v = Vector((math.cos(a), math.sin(a), 0)) * rr.uniform(0.4, 1.0) * spread
        hh = rr.uniform(0.5, 1.0) * up; sp = rr.uniform(-1, 1)
        for f, u, z in ((1, 0, 0), (f0 - 1, 0, 0), (f0 + life * 0.3, 0.5, hh), (f0 + life * 0.6, 0.8, hh * 0.75), (f0 + life, 1.0, hh * 0.25),
                        (min(frames, f0 + life * 1.6), 1.15, 0.05)):
            key_tf(o, round(f), loc=Vector(centre) + v * u + Vector((0, 0, z)), rot=(sp * u * 6, sp * u * 4, sp * u * 9))
        out.append(o)
    return out
