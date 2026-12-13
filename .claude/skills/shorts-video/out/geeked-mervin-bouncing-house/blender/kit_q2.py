"""Quarter-2 kit (shots 4-6) for 'Geeked Mervin: the house that bounced' (low-poly).   import kit_q2 as K
Built only from lowpoly.py (LP) + world.py (W); everything that belongs to Mervin's house is parented to its root, so it
rides along when 'MervinFloat' wobbles.
- holes_walls(holes)          Mervin's walls with several real openings in the front wall (door, a window), same planks.
- hall()                      warm purple hallway behind Mervin's raised front door (inside the house, parented to it).
- upstairs()                  small lit room behind the upper-right window (Mervin leans out of it in shots 5-6).
- open_window(win)            hide a W window's glass + cross bars (frame stays).
- pupils(c, l, r)             googly pupils, each eye on its own (geeked eyes drifting apart).
- door_key(door, f, deg)      key Mervin's door angle (0 shut, -100 wide open towards the street).
- jelly(fl, balls, keys)      key the whole house's jelly wobble on MervinFloat + matching ball squash/roll.
- raccoons(...)               the 3 raccoons poking out of the front gaps of the ball bed.
- local(c, root)              parent a character to the house root (rides the wobble).
LP.pose signs are reversed vs its docstring: the shot wrappers flip them (lean>0 = bend forward, nod>0 = chin down)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy, bmesh
from mathutils import Vector, Euler
import lowpoly as LP

rad = math.radians
M = W.MERVIN_HOUSE
DOOR_HOLE = (-0.55, 0.55, 0.2, 2.4)                 # house space (x0, x1, z0, z1)
WIN3_HOLE = (1.62, 2.68, 3.68, 4.92)                # upper-right window 'MervinWin3' at (2.15, 4.3), 1.0 x 1.2


def holes_walls(holes, house='MervinHouse', t=0.15):
    """Replace '<house>_walls' by walls whose front (-Y) wall has rectangular openings `holes` [(x0, x1, z0, z1)] in house
    space. The front wall is cut on the grid of all hole edges; reveal faces line every opening."""
    w, d, h, skew = M['w'], M['d'], M['h'], M['skew']
    root = bpy.data.objects[house]; old = bpy.data.objects.get(f'{house}_walls') or bpy.data.objects.get(f'{house}_wallsH')
    m = old.active_material; bpy.data.objects.remove(old, do_unlink=True)
    W2, D2 = w / 2, d / 2
    xl = lambda z: -W2 + skew * z / h
    xr = lambda z: W2 + skew * z / h
    zs = sorted({0.0, h} | {z for hh in holes for z in hh[2:]})
    bm = bmesh.new()
    def q(pts): bm.faces.new([bm.verts.new(p) for p in pts])
    for y in (-D2, -D2 + t):
        for za, zb in zip(zs, zs[1:]):
            # x cuts of the holes that span this band
            cuts = sorted([(x0, x1) for x0, x1, z0, z1 in holes if z0 <= za + 1e-6 and z1 >= zb - 1e-6])
            xs = [(xl(za), xl(zb))]
            for x0, x1 in cuts: xs += [(x0, x0), (x1, x1)]
            xs += [(xr(za), xr(zb))]
            for i in range(0, len(xs), 2):
                (a0, a1), (b0, b1) = xs[i], xs[i + 1]
                if b0 - a0 > 1e-4: q([(a0, y, za), (b0, y, za), (b1, y, zb), (a1, y, zb)])
    yf, yb = -D2, -D2 + t
    for x0, x1, z0, z1 in holes:
        for (a, b), (c, e) in [((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))]:
            q([(a, yf, b), (c, yf, e), (c, yb, e), (a, yb, b)])
    q([(xl(0), D2, 0), (xr(0), D2, 0), (xr(h), D2, h), (xl(h), D2, h)])
    q([(xl(0), -D2, 0), (xl(0), D2, 0), (xl(h), D2, h), (xl(h), -D2, h)])
    q([(xr(0), -D2, 0), (xr(0), D2, 0), (xr(h), D2, h), (xr(h), -D2, h)])
    q([(xl(h), -D2, h), (xr(h), -D2, h), (xr(h), D2, h), (xl(h), D2, h)])
    return LP._obj(f'{house}_wallsH', bm, m, root)


def open_window(win):
    for ch in win.children:
        nm = ch.name[len(win.name):]
        if nm.startswith('_g') or nm.startswith('_x'): ch.hide_render = True; ch.hide_viewport = True


def hall(root):
    """Warm hallway behind the front door, in house space (floor at z 0.28 = world LIFT + 0.28). Returns floor z (house)."""
    z = 0.28
    Wl = LP.mat('MHallWall', '#6e3f8e', LP.pix_stripes('mhw', '#7a4a9c', '#62367e', 8, 0, 2), 2.5)
    Fl = LP.mat('MHallFloor', '#a8764a', LP.pix_planks('mhf', 16, 4), 1.2)
    y0, y1 = -2.85, -0.6; x0, x1 = -1.3, 1.3; hh = 3.6
    LP.box('MHall_floor', (x1 - x0, y1 - y0, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.05), Fl, root)
    LP.box('MHall_back', (x1 - x0, 0.12, hh), ((x0 + x1) / 2, y1, z + hh / 2), Wl, root)
    for sx, x in ((-1, x0), (1, x1)):
        LP.box(f'MHall_side{sx}', (0.12, y1 - y0, hh), (x, (y0 + y1) / 2, z + hh / 2), Wl, root)
    LP.box('MHall_ceil', (x1 - x0, y1 - y0, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z + hh), LP.mat('Ceiling', '#d9d4c8'), root)
    LP.box('MHall_rug', (1.0, 1.6, 0.02), (0, -1.6, z + 0.01), LP.mat('GooseTie', '#1f9a3c'), root)
    pic = LP.box('MHall_pic', (0.7, 0.06, 0.55), (-0.3, y1 - 0.08, z + 2.0), LP.mat('PicFrame', '#5a3a22'), root)
    LP.box('MHall_picbg', (0.58, 0.02, 0.44), (0, -0.035, 0), LP.mat('PicBg', '#8ec5e8'), pic)
    LP.duck('MHall_picduck', 0.3, pic, (0, -0.05, -0.16), 0).scale = (1, 0.15, 1)
    # coat rack with a spare (smaller) duck stack hanging on it
    LP.box('MHall_hooks', (0.9, 0.06, 0.08), (0.75, y1 - 0.08, z + 1.75), LP.mat('BedWood', '#7a4e2e', LP.pix_planks('bdw', 16, 2), 2.0), root)
    LP.cyl('MHall_lamp', 0.3, 0.12, 0.22, (0, -1.6, z + 3.35), LP.mat('LampShade', '#e8c84a', floor=0.6), seg=6, parent=root)
    L = LP.point('MHall_light', (0, -1.7, z + 2.9), 160, (1.0, 0.78, 0.5), 0.4); L.parent = root
    L.location = (0, -1.7, z + 2.9)
    return z


def upstairs(root):
    """Small lit room behind the upper-right window: floor at house z 2.68, so the sill (3.68) sits at Mervin's hip."""
    z = 2.68; x0, x1 = 0.9, 3.2; y0, y1 = -2.88, -1.2
    Wl = LP.mat('MUpWall', '#e0a93a', LP.pix_stripes('muw', '#e6b04a', '#c9932a', 8, 0, 2), 2.5)
    LP.box('MUp_floor', (x1 - x0, y1 - y0, 0.1), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.05), LP.mat('MHallFloor', '#a8764a', LP.pix_planks('mhf', 16, 4), 1.2), root)
    LP.box('MUp_back', (x1 - x0, 0.12, 2.6), ((x0 + x1) / 2, y1, z + 1.3), Wl, root)
    LP.box('MUp_side', (0.12, y1 - y0, 2.6), (x0, (y0 + y1) / 2, z + 1.3), Wl, root)
    pic = LP.box('MUp_pic', (0.6, 0.06, 0.5), (2.6, y1 - 0.08, z + 1.7), LP.mat('PicFrame', '#5a3a22'), root)
    LP.box('MUp_picbg', (0.5, 0.02, 0.4), (0, -0.035, 0), LP.mat('PicBg', '#8ec5e8'), pic)
    LP.duck('MUp_picduck', 0.26, pic, (0, -0.05, -0.14), 0).scale = (1, 0.15, 1)
    L = LP.point('MUp_light', (0, 0, 0), 90, (1.0, 0.8, 0.55), 0.3); L.parent = root; L.location = (2.0, -1.8, z + 2.2)
    return z


def local(c, root):
    """Parent a character's root to the house root: c.place() is then in house space."""
    c.root.parent = root
    return c


def pupils(c, l=(0, 0), r=(0, 0)):
    """Googly pupils one by one: (dx, dz) per eye, dx>0 towards its left, dz>0 up (fractions of the eyeball)."""
    for side, (dx, dz) in (('L', l), ('R', r)):
        c.eyes[side].location = c.pupil_rest[side] + Vector((dx, 0, dz)) * c.head_r * 0.13


def door_key(door, f, deg):
    door.rotation_euler = (0, 0, rad(deg)); door.keyframe_insert('rotation_euler', frame=f)


def jelly(fl, balls, keys, overlap=0.07):
    """Keys [(f, roll_deg, shift_x, squash)]: the house leans side to side on its float (rotation about Y; roll>0 dips the
    +X side), slides a little in X and squashes/stretches (squash>0 = shorter + wider). Every ball is keyed to stay
    squeezed between the ground and the house bottom under it (squashes where the house dips) and rolls with the slide."""
    base = fl.location.copy()
    bx0 = {b.name: (b.location.copy(), b.rotation_euler.copy()) for b in balls}
    R = W.BALL_R
    for f, a, dx, sq in keys:
        sx, sz = 1 + sq * 0.5, 1 - sq
        dz = -0.1 * sq
        fl.rotation_euler = (0, rad(a), 0); fl.location = base + Vector((dx, 0, dz)); fl.scale = (sx, 1 + sq * 0.25, sz)
        for dp in ('rotation_euler', 'location', 'scale'): fl.keyframe_insert(dp, frame=f)
        for b in balls:
            p0, r0 = bx0[b.name]
            u = p0.x - base.x
            bottom = base.z + dz + (-0.075 * sz) * math.cos(rad(a)) - u * sx * math.sin(rad(a))
            H = max(0.7, bottom + overlap)                    # ball height from the ground to just inside the house bottom
            kz = H / (2 * R); kx = 1 + (0.92 - kz) * 0.7
            b.scale = (kx, kx, kz); b.location = Vector((p0.x + dx * 0.5, p0.y, H / 2))
            b.rotation_euler = (r0.x, r0.y + dx * 0.5 / R, r0.z)
            for dp in ('rotation_euler', 'location', 'scale'): b.keyframe_insert(dp, frame=f)


def damped(f0, f1, amp, period, decay, step=None, phase=0.0, shift=0.0, squash=0.0, lead=None):
    """Damped side-to-side jelly keys between f0 and f1: one key per half period (peaks), alternating sign.
    Returns [(f, roll, shift_x, squash)]."""
    out = [(f0, 0.0, 0.0, 0.0)]
    hp = period / 2.0; k = 0; f = f0 + hp / 2
    while f <= f1:
        a = amp * math.exp(-decay * (f - f0)) * (1 if k % 2 == 0 else -1)
        out.append((round(f), a, shift * a / max(amp, 1e-6), squash * abs(a) / max(amp, 1e-6) * (1 if k % 2 == 0 else -0.6)))
        k += 1; f += hp
    return out


def raccoons(spots, s=0.8):
    """3 raccoons sitting in the front gaps of the ball bed, facing the street. spots [(x, y)]; returns list of dicts."""
    out = []
    for i, (x, y) in enumerate(spots):
        r = W.raccoon(f'Racc{i}', (x, y, 0.0), -90, s)
        out.append(r)
    return out


def racc_key(r, f, z=0.0, nod=0.0, turn=0.0, tail=-120, lean=0.0, roll=0.0):
    """Raccoon pose: z hop, head nod (deg, + = down), head turn (deg), tail angle, body lean/roll (deg)."""
    root, head, tl = r['root'], r['head'], r['tail']
    root.location.z = z; root.rotation_euler = (rad(roll), rad(lean), root.rotation_euler.z)
    head.rotation_euler = (0, rad(nod), rad(turn)); tl.rotation_euler = (0, rad(tail), 0)
    for o in (root, head, tl):
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)


def leaves_burst(name, centre, f0, n=14, seed=3, spread=(2.5, 1.2), up=2.2, life=14):
    """Fallen leaves kicked up (truck wind): flutter up and settle back, keyed."""
    r = random.Random(seed); cols = ['#d9772b', '#e0a93a', '#b0482a']; out = []
    for i in range(n):
        p0 = Vector(centre) + Vector((r.uniform(-spread[0], spread[0]), r.uniform(-spread[1], spread[1]), 0.03))
        o = LP.box(f'{name}{i}', (0.18, 0.13, 0.012), p0, LP.mat(f'Leaf{i % 3}', cols[i % 3], floor=0.25))
        st = f0 + r.randint(0, 4); h = up * r.uniform(0.5, 1.0); dx = r.uniform(1.0, 3.5)
        for f, u, hz in ((st - 1, 0.0, 0.0), (st + 2, 0.25, 0.8), (st + life * 0.45, 0.6, 1.0), (st + life, 1.0, 0.0)):
            o.location = p0 + Vector((dx * u, r.uniform(-0.3, 0.3) * u, h * hz))
            o.rotation_euler = (r.uniform(0, 6) * u, r.uniform(0, 6) * u, r.uniform(0, 6))
            o.keyframe_insert('location', frame=round(f)); o.keyframe_insert('rotation_euler', frame=round(f))
        out.append(o)
    return out


def exhaust(name, pipe, f0, f1, every=3, seed=5, frames=None):
    """Dark puffs from a moving exhaust pipe (an empty): each puff pops at the pipe's world spot and swells, rises, fades."""
    r = random.Random(seed); m = LP.mat('Exhaust', '#9a9aa2', floor=0.5); out = []; sc = bpy.context.scene
    for k, f in enumerate(range(f0, f1, every)):
        sc.frame_set(f); bpy.context.view_layer.update(); p = pipe.matrix_world.translation.copy()
        o = LP.ball(f'{name}{k}', 0.25, p, m, ico=True)
        for ff, u, s in ((f - 1, 0.0, 0.001), (f, 0.0, 0.5), (f + 3, 0.5, 1.2), (f + 7, 1.0, 0.001)):
            o.location = p + Vector((-0.6 * u, r.uniform(-0.2, 0.2) * u, 1.0 * u)); o.scale = (s, s, s * 0.85)
            o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)
        out.append(o)
    return out


def screen(cam, pts, frames, scene):
    """Print where world points land in the camera (x, y in 0..1) at the given frames (framing checks before rendering)."""
    from bpy_extras.object_utils import world_to_camera_view
    for f in frames:
        scene.frame_set(f); bpy.context.view_layer.update()
        row = []
        for nm, p in pts:
            P = p() if callable(p) else p
            v = world_to_camera_view(scene, cam, Vector(P)); row.append(f'{nm}=({v.x:.2f},{v.y:.2f},{v.z:.1f})')
        print('SCREEN f', f, ' '.join(row))


def reach2(c, side, target, set_body, lim=((-40, 180), (-20, 110), (0, 150)), step=6, start=None):
    """Arm solve with fast forward kinematics (no depsgraph updates in the loop): the body is posed once by set_body(any arm)
    (it must call c.pose with that arm), then a grid over (fwd, out, elbow) + local refine finds the angles that put the
    mitten of `side` on `target` (world). Call before the character has keys. Leaves the body posed with the result.
    Returns (angles, error m)."""
    from mathutils import Euler
    sh, el, hd = c.arm[side]; sx = 1 if side == 'L' else -1
    mit = bpy.data.objects[f'{c.name}_mit{side}']
    set_body((0, 8, 10)); bpy.context.view_layer.update()
    P = sh.parent.matrix_world.copy(); T_ = Vector(target)
    tail = hd.matrix_parent_inverse @ hd.matrix_basis @ mit.matrix_parent_inverse @ mit.matrix_basis
    def err(a):
        sh.rotation_euler = Euler((rad(-a[0]), rad(-a[1] * sx), 0), 'ZYX'); el.rotation_euler = (rad(-a[2]), 0, 0)
        Mw = P @ sh.matrix_parent_inverse @ sh.matrix_basis @ el.matrix_parent_inverse @ el.matrix_basis @ tail
        return (Mw.translation - T_).length
    def refine(best, be, steps):
        for st in steps:
            moved = True
            while moved:
                moved = False
                for i in range(3):
                    for dd in (st, -st):
                        t = best[:]; t[i] = min(lim[i][1], max(lim[i][0], t[i] + dd)); d = err(t)
                        if d < be - 1e-6: best, be, moved = t, d, True
        return best, be
    if start is not None:                                  # continuity: refine from the previous key's arm
        best, be = refine(list(start), err(list(start)), (8, 4, 2, 1, 0.5))
        if be < 0.08: set_body(tuple(best)); return tuple(best), be
    best, be = None, 1e9
    for a in range(lim[0][0], lim[0][1] + 1, step):
        for b in range(lim[1][0], lim[1][1] + 1, step):
            for e in range(lim[2][0], lim[2][1] + 1, step):
                d = err((a, b, e))
                if d < be: best, be = [a, b, e], d
    best, be = refine(best, be, (3, 1.5, 0.5))
    set_body(tuple(best))
    return tuple(best), be


# ------------------------------------------------------------------------------------------- shots 5-6: one continuous jelly wobble
WOB = dict(t0=11.0, P=7.0, A=7.5, k=0.04, ramp=5.0)        # t in shot-5 key frames (shot 6 frame f -> t = 46 + f)
def wobble_at(t, fade_end=None):
    """Mervin's house jelly wobble at time t (shot-5 key frames): (roll deg, shift x m, squash). Starts when the truck's
    rumble arrives (t0), swells over `ramp`, then dies away exponentially; squash pumps at double rate. fade_end: force it
    to rest by that t (shot 6 ending)."""
    w = WOB; u = t - w['t0']
    if u <= 0: return 0.0, 0.0, 0.0
    env = min(1.0, u / w['ramp']) * math.exp(-w['k'] * max(0.0, u - w['ramp']))
    if fade_end is not None: env *= max(0.0, min(1.0, (fade_end - t) / 12.0))
    ph = 2 * math.pi * u / w['P']
    roll = w['A'] * env * math.sin(ph)
    dx = -0.3 * env * math.sin(ph - 0.9)                     # the bed slides a little against the lean (jelly lag)
    sq = 0.07 * env * math.cos(2 * ph)
    return roll, dx, sq


def key_wobble(H, frames, t_of_f, fade_end=None, chimney_lag=1.4, chimney_amp=1.8):
    """Key the wobble every frame on MervinFloat + balls (via jelly) + an extra lagging sway on the chimney."""
    keys = []
    for f in range(1, frames + 1):
        r, dx, sq = wobble_at(t_of_f(f), fade_end); keys.append((f, r, dx, sq))
    jelly(H['float'], H['balls'], keys)
    ch = H['chimney']; r0 = ch.rotation_euler.copy()
    for f in range(1, frames + 1):
        r, _, _ = wobble_at(t_of_f(f) - chimney_lag, fade_end)
        ch.rotation_euler = (r0.x, r0.y + rad(r * (chimney_amp - 1.0)), r0.z); ch.keyframe_insert('rotation_euler', frame=f)
    return keys


def smoke_follow(name, H, frames):
    """Chimney smoke that rides along with the swaying chimney (prev_k1.smoke_loop puffs under an anchor that copies the
    chimney top's world position, not its rotation, so the column stays upright)."""
    import prev_k1 as K1
    tip = LP.empty(f'{name}_tip', (0, 0, 4.1), H['chimney'])
    anc = LP.empty(f'{name}_anchor', H['smoke_base'])
    c = anc.constraints.new('COPY_LOCATION'); c.target = tip
    puffs = K1.smoke_loop(name, Vector((0, 0, 0)), frames)
    for p in puffs: p.parent = anc
    return puffs
