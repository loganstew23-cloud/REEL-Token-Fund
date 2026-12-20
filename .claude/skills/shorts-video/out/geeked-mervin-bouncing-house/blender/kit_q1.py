"""Render quarter 1 kit (shots 2-3) for 'Geeked Mervin: the house that bounced' (low-poly).   import kit_q1 as K
deck_chair()   : striped canvas deck chair (wood frame, reclined sling seat). Returns dict root/seat_z/seat_pt.
newspaper()    : open low-poly newspaper (two pages, 'text' as grey bars + a photo block, no letters). Root at the spine bottom.
mug()          : coffee mug with coffee disc, handle and looping steam.
stool()        : small wooden side stool.
party_hat()    : striped cone party hat with a pompom (for the raccoons).
squash_rig()   : wraps a ball in an empty at its ground contact so it squashes in WORLD z (balls are randomly rotated).
squash_key()   : keys a squash rig (s<1 squash, s>1 stretch; volume kept, bottom stays on the ground).
leaf_burst()   : orange leaves fly up out of a pile at frame f and flutter down.
ground_to()    : moves a character's root so its lowest contact part (mittens / boots) sits at a given z.
set_xform()    : place a character root by a world-space pivot (hip) + rotation (cartwheels, flips).
wobble_house() : keys the MervinFloat empty (jelly wobble with overshoot)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Matrix, Euler
import lowpoly as LP

rad = math.radians


# ------------------------------------------------------------------------------------------- props
def deck_chair(name, loc, rot_z=0.0, stripe=('#e8562f', '#f4efe2')):
    """Low beach-style deck chair facing -Y (local). Seat sling low (0.3 m), back reclined ~35 deg.
    Returns dict(root, seat_z (local seat height), back) ."""
    root = LP.empty(name, loc, rot=(0, 0, rad(rot_z)))
    Wd = LP.mat('ChairWood', '#b88a55', LP.pix_planks('cwd', 8, 2), 3.0)
    C = LP.mat('ChairCanvas', '#ffffff', LP.pix_stripes('cnv', stripe[0], stripe[1], 8, 0, 2), 4.0)
    for sx in (1, -1):
        x = sx * 0.3
        LP.box(f'{name}_legF{sx}', (0.05, 0.05, 0.42), (x, -0.32, 0.21), Wd, root, rot=(rad(-8), 0, 0))     # front legs
        LP.box(f'{name}_rail{sx}', (0.05, 0.8, 0.05), (x, 0.0, 0.33), Wd, root, rot=(rad(-8), 0, 0))       # seat rails
        LP.box(f'{name}_back{sx}', (0.05, 0.05, 0.95), (x, 0.52, 0.62), Wd, root, rot=(rad(-35), 0, 0))    # back uprights
        LP.box(f'{name}_legB{sx}', (0.05, 0.05, 0.5), (x, 0.45, 0.22), Wd, root, rot=(rad(25), 0, 0))
        LP.box(f'{name}_arm{sx}', (0.07, 0.62, 0.04), (sx * 0.33, 0.05, 0.56), Wd, root)                   # armrests
        LP.box(f'{name}_armP{sx}', (0.04, 0.04, 0.24), (sx * 0.33, -0.22, 0.44), Wd, root)
    LP.box(f'{name}_seat', (0.56, 0.62, 0.02), (0, -0.02, 0.29), C, root, rot=(rad(-6), 0, 0))
    LP.box(f'{name}_backC', (0.56, 0.02, 0.8), (0, 0.5, 0.66), C, root, rot=(rad(-35), 0, 0))
    return dict(root=root, seat_z=0.3)


def _paper_img():
    """Pixel newspaper page: off-white, grey 'text' bars, one dark headline bar, a photo block (no letters)."""
    r = random.Random(3)
    def f(x, y):
        if 22 <= y <= 27 and 2 <= x <= 29: return (0.22, 0.22, 0.24)          # headline bar
        if 9 <= y <= 19 and 2 <= x <= 13: return (0.45 + 0.1 * ((x // 3 + y // 3) % 2), 0.52, 0.6)   # photo block
        if y % 3 == 0 and 2 <= x <= 29 and y < 21 and not (x <= 14 and 8 <= y <= 20) and r.random() > 0.12: return (0.55, 0.55, 0.57)
        return (0.93, 0.91, 0.85)
    return LP._img('pix_paper', 32, 32, f)


def newspaper(name, w=0.34, h=0.46, open_deg=150):
    """Open newspaper: two pages hinged at a vertical spine. Root at the spine centre; the pages face -Y (towards the
    reader is +Y). Return root."""
    root = LP.empty(name)
    P = LP.mat('Paper', '#ffffff', _paper_img(), 1.0 / w, floor=0.35)
    half = (180 - open_deg) / 2
    for sx in (1, -1):
        hg = LP.empty(f'{name}_hinge{sx}', (0, 0, 0), root, (0, 0, rad(sx * half)))
        pg = LP.box(f'{name}_page{sx}', (w, 0.006, h), (sx * w / 2, 0, 0), P, hg)
        pg.rotation_euler.y = rad(sx * 1.5)
    return root


def mug(name, loc, parent=None, frames=60, rgb='#c4402f', steam=True):
    root = LP.empty(name, loc, parent)
    M = LP.mat('MugRed', rgb, LP.pix_noise('mug', 8, 0.85, 1.0), 4.0, spec=0.4, rough=0.4)
    LP.cyl(f'{name}_body', 0.06, 0.055, 0.12, (0, 0, 0.06), M, seg=8, parent=root)
    LP.cyl(f'{name}_coffee', 0.052, 0.052, 0.005, (0, 0, 0.112), LP.mat('Coffee', '#3a2214', rough=0.2, spec=0.7), seg=8, parent=root)
    h = LP.cyl(f'{name}_handle', 0.04, 0.04, 0.02, (0.07, 0, 0.065), M, seg=6, parent=root, rot=(rad(90), 0, 0))
    h.scale = (0.8, 1.0, 1.0)
    out = [root]
    if steam:
        S = LP.mat('Steam', '#f4f2ee', floor=0.6)
        for i in range(4):
            o = LP.ball(f'{name}_steam{i}', 0.045, (0, 0, 0.13), S, root, ico=True)
            ph = i / 4
            for f in range(1, frames + 1, 3):
                u = (ph + (f - 1) / 18.0) % 1.0
                o.location = (0.04 * math.sin(u * 7 + i * 1.7), 0.03 * math.cos(u * 5 + i), 0.13 + u * 0.36)
                sc = (0.5 + u * 1.3) * (1.0 if u < 0.7 else max(0.02, (1 - u) / 0.3))
                o.scale = (sc, sc, sc); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
            LP.LINEAR.add(o.name)
    return root


def stool(name, loc, h=0.42):
    root = LP.empty(name, loc)
    Wd = LP.mat('ChairWood', '#b88a55', LP.pix_planks('cwd', 8, 2), 3.0)
    LP.cyl(f'{name}_top', 0.2, 0.2, 0.05, (0, 0, h - 0.025), Wd, seg=8, parent=root)
    for k in range(3):
        a = k * 2 * math.pi / 3
        LP.box(f'{name}_leg{k}', (0.04, 0.04, h - 0.04), (math.cos(a) * 0.13, math.sin(a) * 0.13, (h - 0.04) / 2), Wd, root)
    return root


def party_hat(name, parent, loc, rgb=('#f2c21a', '#d8336a'), size=1.0, rot=(0, 0, 0)):
    """Striped cone party hat with a pompom. Pivot at its base centre."""
    root = LP.empty(name, loc, parent, rot)
    S = LP.mat(f'Party{rgb[0]}', '#ffffff', LP.pix_stripes(f'party{rgb[0]}', rgb[0], rgb[1], 8, 1, 2), 30.0 / size, floor=0.4)
    LP.cyl(f'{name}_cone', 0.075 * size, 0.0, 0.2 * size, (0, 0, 0.1 * size), S, seg=7, parent=root)
    LP.ball(f'{name}_pom', 0.025 * size, (0, 0, 0.205 * size), LP.mat('PartyPom', '#f4efe2', floor=0.5), root, seg=5, ring=4)
    return root


# ------------------------------------------------------------------------------------------- balls / house
def squash_rig(ball, r=W.BALL_R):
    """Parent a (randomly rotated) ball to an empty at its ground contact so scaling the empty squashes it in world Z
    with the bottom on the ground. Returns the empty."""
    bpy.context.view_layer.update()
    c = ball.matrix_world.translation.copy(); par = ball.parent
    e = LP.empty(f'{ball.name}_sq', (c.x, c.y, 0.0))
    if par is not None:
        mw = ball.matrix_world.copy(); e.parent = par; e.matrix_parent_inverse = par.matrix_world.inverted()
        e.location = (c.x, c.y, 0.0)
    mw = ball.matrix_world.copy(); ball.parent = e; ball.matrix_parent_inverse = Matrix(); bpy.context.view_layer.update()
    ball.matrix_basis = e.matrix_world.inverted() @ mw
    return e


def squash_key(e, f, s=1.0):
    k = 1.0 / math.sqrt(max(s, 0.05))
    e.scale = (k, k, s); e.keyframe_insert('scale', frame=f)


def wobble_house(fl, keys):
    """keys: [(f, tilt_x_deg, tilt_y_deg, dz)] keyed on the MervinFloat empty (rotation about its bed-centre pivot)."""
    z0 = W.LIFT
    for f, ax, ay, dz in keys:
        fl.rotation_euler = (rad(ax), rad(ay), 0); fl.location.z = z0 + dz
        fl.keyframe_insert('rotation_euler', frame=f); fl.keyframe_insert('location', frame=f)


def leaf_burst(name, centre, f0, n=14, seed=2, spread=1.4, up=1.6, life=14, frames=60):
    """Leaves burst up out of a pile at f0 and flutter down (each hidden before f0)."""
    r = random.Random(seed); cols = ['#d9772b', '#e0a93a', '#b0482a']; out = []
    c = Vector(centre)
    for i in range(n):
        m = LP.mat(f'Leaf{i % 3}', cols[i % 3], floor=0.25)
        o = LP.box(f'{name}{i}', (0.16, 0.12, 0.012), c, m)
        a = r.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(0.3, 1.0) * spread
        h = up * r.uniform(0.6, 1.2); L = life * r.uniform(0.8, 1.2)
        spin = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 9
        for k in range(0, 9):
            u = k / 8; f = f0 + u * L
            if f > frames: break
            p = c + d * u + Vector((0.25 * math.sin(u * 7 + i), 0, h * 4 * u * (1 - u) * (1 - 0.35 * u) + 0.03 * u))
            p.z = max(p.z, 0.03); o.location = p; o.rotation_euler = spin * u
            o.keyframe_insert('location', frame=round(f, 2)); o.keyframe_insert('rotation_euler', frame=round(f, 2))
        o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f0 - 1); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f0)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=1); o.hide_render = False; o.keyframe_insert('hide_render', frame=f0)
        out.append(o)
    return out


# ------------------------------------------------------------------------------------------- character placement
def _minz(objs):
    bpy.context.view_layer.update(); z = 1e9
    for o in objs:
        mw = o.matrix_world
        for v in o.data.vertices: z = min(z, (mw @ v.co).z)
    return z


def contact_parts(c):
    """Mesh parts that can touch the ground: mittens + soles/feet."""
    names = [f'{c.name}_mit{s}' for s in 'LR'] + [f'{c.name}_bsole{s}' for s in 'LR'] + [f'{c.name}_btoe{s}' for s in 'LR'] + \
            [f'{c.name}_ft{s}' for s in 'LR']
    return [bpy.data.objects[n] for n in names if n in bpy.data.objects]


def ground_to(c, z=0.0, parts=None):
    """Shift the root in Z so the lowest contact part sits at z. Returns the shift."""
    dz = z - _minz(parts or contact_parts(c)); c.root.location.z += dz; bpy.context.view_layer.update(); return dz


def set_xform(c, pivot, rot, pivot_h=None):
    """Put c so that the point pivot_h above its root (default: hip height) is at world `pivot`, the body rotated by
    Euler `rot` (radians, XYZ) about that point. Root rotation set from `rot`."""
    ph = c.hip if pivot_h is None else pivot_h
    R = Euler(rot, 'XYZ').to_matrix()
    c.root.rotation_euler = Euler(rot, 'XYZ'); c.root.location = Vector(pivot) - R @ Vector((0, 0, ph))


def hand_world(c, side):
    bpy.context.view_layer.update()
    return bpy.data.objects[f'{c.name}_mit{side}'].matrix_world.translation.copy()


def keep_euler(o, prev):
    """Make o.rotation_euler compatible with prev (no 360 flips between keys)."""
    e = o.rotation_euler.copy(); e.make_compatible(prev); o.rotation_euler = e


def falling_leaves(name, centre, size, n, frames, seed=5, fall=1.2, avoid=(), avoid_r=0.8):
    """Autumn leaves drifting down and swaying through a box (centre, size) for the whole shot (loop: each leaf wraps
    to the top when it reaches the bottom). avoid: camera points to keep clear (no leaf right on the lens)."""
    r = random.Random(seed); cols = ['#d9772b', '#e0a93a', '#b0482a']; out = []
    c = Vector(centre); sx, sy, sz = size
    for i in range(n):
        while True:
            p0 = c + Vector((r.uniform(-sx, sx) / 2, r.uniform(-sy, sy) / 2, 0))
            if all((Vector((p0.x, p0.y)) - Vector((a.x, a.y))).length > avoid_r for a in avoid): break
        m = LP.mat(f'Leaf{i % 3}', cols[i % 3], floor=0.25)
        o = LP.box(f'{name}{i}', (0.15, 0.11, 0.01), p0, m)
        z0 = r.uniform(0, sz); sp = fall * r.uniform(0.7, 1.3) / 12.0; ph = r.uniform(0, 6.28); spin = r.uniform(0.3, 0.6)
        for f in range(1, frames + 1, 2):
            z = (z0 - sp * (f - 1)) % sz
            o.location = p0 + Vector((0.3 * math.sin(ph + f * 0.35), 0.2 * math.cos(ph + f * 0.3), z - sz / 2))
            o.rotation_euler = (math.sin(ph + f * spin) * 1.2, math.cos(ph + f * spin * 0.7) * 1.0, ph + f * 0.2)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        out.append(o)
    return out
