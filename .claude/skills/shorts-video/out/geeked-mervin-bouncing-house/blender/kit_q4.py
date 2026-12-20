"""Quarter-4 kit (shots 10-12) for 'Geeked Mervin: the house that bounced' (low-poly).   import kit_q4 as K
Built only from lowpoly.py (LP) + world.py (W) + the previous video's kits; never changes the cast's look.
Living room (shots 10, 12):
- lr_setup(LR, ...)        re-arrange W.living_room(): longer couch under the window, armchair, lamp (with its bulb on the cord),
                           optional wider room (shot 12: 7 elephants have to fit).
- sway_rig(names)          parent the whole room (+ cast) to one empty 'LR_sway' so the room can sway gently as one piece.
- shake_outside(bd, ...)   violent per-frame shake of the backdrop empty seen through the window.
- nose_bubble(c, ...)      cartoon snot bubble on Mervin's nose that grows and shrinks with his breath.
- half_eyes(c, open_)      geeked half-open (droopy) eyes for a napping Mervin.
- elephant_sleep(E)        grey eyelids over an elephant's eyes (asleep).
- raccoon_curl(r)          raccoon curled up asleep (head down, tail wrapped round).
Cut-away diagram (shot 11):
- soil_block(...)          ground block cut open towards the camera: grass, topsoil, clay, rock layers with pebbles.
- ball_rig(balls)          two-level pivots per rubber ball (squash in world axes, roll about Y).
- dbl_arrow(...)           chunky double-headed arrow (shake direction) for the diagram.
General: report() = prev_k4.report (where world points land in frame), hide(), set_interp()."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import toolkit as T, lowpoly as LP
import prev_k4 as K4

rad = math.radians
report = K4.report; hide = K4.hide; set_interp = K4.set_interp; lie_matrix = K4.lie_matrix


def parent_keep(o, p):
    """Parent o to p keeping its world transform; afterwards o's location/rotation keys stay in WORLD-like values
    (matrix_parent_inverse = p's rest matrix inverted), so animate p only after this."""
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()
    o.matrix_basis = mw


def remove_tree(name_prefix):
    for o in [o for o in bpy.data.objects if o.name.startswith(name_prefix)]:
        bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------------------------------- living room (10, 12)
def lr_setup(LR, couch_x=400.6, couch_len=3.0, chair=(397.9, 0.5, -35), lamp=(400.9, 0.7), widen=(0.0, 0.0)):
    """Re-arrange W.living_room(): rebuild the couch longer and centred under the window, move the armchair and the hanging
    lamp (the bulb light rides the cord now), optionally widen the room (left, right metres) with the same wallpaper."""
    O = LR['origin']
    remove_tree('LR_Couch')
    LR['couch'] = K4.couch('LR_Couch', (couch_x, O.y + 2.0, O.z), 0, couch_len, '#b8563a')
    # saggy: the middle cushion sinks a little
    bpy.data.objects['LR_Couch_cush1'].scale.z = 0.7; bpy.data.objects['LR_Couch_cush1'].location.z -= 0.03
    ch = LR['chair']['root']; ch.location = (chair[0], chair[1], O.z); ch.rotation_euler = (0, 0, rad(chair[2]))
    cord = LR['lamp']; cord.location = (lamp[0], lamp[1], O.z + 3.6)
    b = bpy.data.objects['LR_bulb']; b.parent = cord; b.location = (0, 0, -1.3)
    wl, wr = widen
    if wl or wr:
        w, d, h = 7.0, 6.0, 3.6
        Wall = bpy.data.objects['LRr_left'].active_material; Flr = bpy.data.objects['LRr_floor'].active_material
        Ceil = bpy.data.objects['LRr_ceil'].active_material
        x0, x1 = O.x - w / 2 - wl, O.x + w / 2 + wr
        for nm in ('LRr_left', 'LRr_right', 'LRr_floor', 'LRr_ceil'): bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
        LP.box('LRr_floor', (x1 - x0, d, 0.1), ((x0 + x1) / 2, O.y, O.z - 0.05), Flr)
        LP.box('LRr_ceil', (x1 - x0, d, 0.1), ((x0 + x1) / 2, O.y, O.z + h + 0.05), Ceil)
        LP.box('LRr_left', (0.15, d, h), (x0, O.y, O.z + h / 2), Wall)
        LP.box('LRr_right', (0.15, d, h), (x1, O.y, O.z + h / 2), Wall)
        yb = O.y + d / 2
        bl = bpy.data.objects['LR_backL']; br = bpy.data.objects['LR_backR']
        if wl: LP.box('LR_backLx', (wl, 0.15, h), (O.x - w / 2 - wl / 2, yb, O.z + h / 2), Wall)
        if wr: LP.box('LR_backRx', (wr, 0.15, h), (O.x + w / 2 + wr / 2, yb, O.z + h / 2), Wall)
        LR['x0'], LR['x1'] = x0, x1
    else:
        LR['x0'], LR['x1'] = O.x - 3.5, O.x + 3.5
    return LR


def lr_dressing(LR, seed=3):
    """Clutter: a second duck picture, a side table with a lava-lamp-ish glowing duck, a pile of rubber balls in a corner,
    skirting board. All on the floor/walls."""
    O = LR['origin']; yb = O.y + 2.925
    fr = LP.box('LR_pic2', (0.6, 0.06, 0.8), (O.x - 0.5, yb - 0.1, O.z + 2.35), LP.mat('PicFrame', '#5a3a22'))
    LP.box('LR_pic2bg', (0.48, 0.02, 0.66), (0, -0.035, 0), LP.mat('PicBg2', '#e8a8c8'), fr)
    LP.duck('LR_pic2duck', 0.3, fr, (0, -0.05, -0.18), 0).scale = (1, 0.15, 1)
    LP.box('LR_skirt', (LR['x1'] - LR['x0'], 0.05, 0.14), ((LR['x0'] + LR['x1']) / 2, yb - 0.1, O.z + 0.07), LP.mat('Skirt', '#4a2a5e'))
    return LR


def sway_rig(LR, extra=()):
    """Parent every living-room object (not the backdrop outside) and `extra` roots to one empty at the floor centre."""
    O = LR['origin']
    sw = LP.empty('LR_sway', (O.x, O.y + 2.0, O.z))
    bd = LR['outside']
    def in_bd(o):
        p = o
        while p is not None:
            if p == bd: return True
            p = p.parent
        return False
    for o in list(bpy.data.objects):
        if o.parent is None and (o.name.startswith('LR') and o.name != 'LR_sway') and not in_bd(o) and o != bd:
            parent_keep(o, sw)
    for o in extra: parent_keep(o, sw)
    return sw


def shake_outside(bd, frames, amp=0.28, seed=5, f0=1, calm=None):
    """Violent per-frame earthquake on the backdrop empty (alternating left/right + random jolts). calm(f)->0..1 scales it."""
    rr = random.Random(seed); base = bd.location.copy()
    for f in range(f0, frames + 1):
        k = calm(f) if calm else 1.0; sgn = 1 if f % 2 else -1
        bd.location = base + Vector((sgn * amp * k * rr.uniform(0.6, 1.0), rr.uniform(-0.3, 0.3) * amp * k, rr.uniform(-0.4, 0.4) * amp * k))
        bd.rotation_euler = (0, rad(sgn * 1.2 * k * rr.uniform(0.5, 1)), rad(rr.uniform(-1, 1) * k))
        bd.keyframe_insert('location', frame=f); bd.keyframe_insert('rotation_euler', frame=f)
    LP.LINEAR.add(bd.name)


def nose_bubble(c, period=12, f0=1, f1=60, size=0.09, phase=0):
    """Snot bubble on the nose tip: grows while breathing out, shrinks back in. Parented to the nose tip (follows the head)."""
    tip = bpy.data.objects[f'{c.name}_nosetip']
    m = LP.mat('Bubble', '#cfe9ff', floor=0.75, spec=0.9, rough=0.08)
    b = LP.ball(f'{c.name}_bubble', size, (0, 0.0, 0.07), m, tip, seg=8, ring=6)
    hl = LP.ball(f'{c.name}_bubbleHL', size * 0.22, (-size * 0.35, -size * 0.45, size * 0.45), LP.glow_mat('BubbleHL', '#ffffff', 2.0), b, seg=5, ring=3)
    f = f0 - phase
    while f <= f1 + period:
        for df, sc in ((0, 0.15), (period * 0.55, 1.0), (period * 0.7, 1.08), (period, 0.15)):
            ff = f + df
            if f0 - period <= ff <= f1 + period:
                b.scale = (sc, sc, sc); b.location = (0, 0, 0.04 + size * sc * 0.9)
                b.keyframe_insert('scale', frame=ff); b.keyframe_insert('location', frame=ff)
        f += period
    return b


def half_eyes(c, open_=0.45, f=None):
    """Droopy half-open geeked eyes (whites squashed from the top). Call after c.expr(...) and before c.key(f)."""
    for side, w in c.whites.items():
        w.scale = (1.0, 1.12 * open_ + 0.14 * (1 - open_), 0.8)


def elephant_sleep(E, shut=1.0):
    """Grey eyelids over the elephant's eyes (asleep); shut 0..1 is how far they cover."""
    g = bpy.data.objects[f'{E.name}_head'].active_material; s = E.s; out = []
    for side, sy in (('L', 1), ('R', -1)):
        l = LP.ball(f'{E.name}_lid{side}', 0.125 * s, (0.79 * s, sy * 0.335 * s, 0.24 * s), g, E.head, (1, 1, 0.55 + 0.45 * shut), seg=6, ring=4)
        l.location.z += 0.03 * s * (1 - shut); out.append(l)
        LP.box(f'{E.name}_lash{side}', (0.03 * s, 0.17 * s, 0.025 * s), (0.9 * s, sy * 0.34 * s, 0.2 * s), LP.flat_black(), E.head)
    return out


def raccoon_curl(r, s=1.0):
    """Curl a W.raccoon up asleep: head tucked down onto its paws, tail wrapped round the front, eyes as shut lines."""
    r['head'].rotation_euler = (0, rad(35), rad(-25)); r['head'].location.z -= 0.08 * s; r['head'].location.x -= 0.04 * s
    r['tail'].rotation_euler = (rad(-70), rad(-95), 0)
    for sy in (1, -1):
        e = bpy.data.objects[f"{r['root'].name}_eye{sy}"]; e.scale = (0.4, 1.3, 0.25)
    for o in r['root'].children:
        if '_leg' in o.name: o.scale = (1, 1, 0.45); o.location.z = 0.04 * s
    body = bpy.data.objects[f"{r['root'].name}_body"]; body.location.z = 0.15 * s
    return r


def breathe_root(o, base, frames, period=12, amp=0.015, axis=2, f0=1, phase=0.0):
    for f in range(f0, frames + 1, max(1, period // 2)):
        v = base.copy(); v[axis] += amp * (0.5 - 0.5 * math.cos(2 * math.pi * (f - f0) / period + phase))
        o.location = v; o.keyframe_insert('location', frame=f)


# ------------------------------------------------------------------------------------------- cut-away diagram (11)
def soil_block(name, x0, x1, y_cut, y1, depth=3.2):
    """Ground block cut open at y = y_cut (facing -Y): grass top, layered cut face (topsoil, clay, rock) with pebbles and a
    bone and some worms. Everything parented to an empty '<name>' at the origin so the whole ground can shake.
    Returns dict(root, top_z)."""
    root = LP.empty(name, (0, 0, 0))
    yc = (y_cut + y1) / 2; dy = y1 - y_cut; xc = (x0 + x1) / 2; dx = x1 - x0
    G = LP.mat('Grass', '#7a7f3e', LP.pix_noise('grs', 16, 0.72, 1.0, 3), 2.0)
    LP.box(f'{name}_grass', (dx, dy, 0.14), (xc, yc, -0.07), G, root)
    layers = [(0.14, 0.9, '#5a3a24', 'top'), (0.9, 1.9, '#8a5a32', 'clay'), (1.9, depth, '#5c5654', 'rock')]
    for z0, z1, col, nm in layers:
        m = LP.mat(f'Soil_{nm}', col, LP.pix_noise(f'soil{nm}', 16, 0.7, 1.0, len(nm)), 1.2)
        LP.box(f'{name}_{nm}', (dx, dy, z1 - z0), (xc, yc, -(z0 + z1) / 2), m, root)
    # pebbles / rocks poking out of the cut face, a buried bone, worms
    rr = random.Random(7); P = LP.mat('Pebble', '#a49c90', LP.pix_noise('peb', 8, 0.75, 1.0), 1.0); P2 = LP.mat('Rock', '#77716c')
    for i in range(46):
        z = -rr.uniform(0.3, depth - 0.15); r = rr.uniform(0.06, 0.16) * (1.6 if z < -1.9 else 1.0)
        LP.ball(f'{name}_peb{i}', r, (rr.uniform(x0 + 0.3, x1 - 0.3), y_cut - r * 0.25, z), P if i % 3 else P2, root,
                (1.3, 0.6, 0.8), ico=True)
    Bn = LP.mat('Bone', '#efe6cf', floor=0.5)
    bone = LP.empty(f'{name}_bone', (xc - 3.2, y_cut - 0.05, -1.25), root, (0, rad(18), 0))
    LP.cyl(f'{name}_boneS', 0.06, 0.06, 0.8, (0, 0, 0), Bn, seg=6, parent=bone, rot=(0, rad(90), 0))
    for sx in (1, -1):
        for sz in (1, -1):
            LP.ball(f'{name}_boneK{sx}{sz}', 0.08, (sx * 0.42, 0, sz * 0.06), Bn, bone, seg=6, ring=4)
    Wm = LP.mat('Worm', '#e88a9a', floor=0.4)
    for i, (x, z) in enumerate(((xc + 2.4, -0.55), (xc - 1.2, -0.7), (xc + 5.0, -1.4))):
        for k in range(4):
            LP.ball(f'{name}_worm{i}{k}', 0.05, (x + k * 0.08, y_cut - 0.04, z + 0.05 * math.sin(k * 1.6)), Wm, root, seg=5, ring=3)
    # dark edge line along the cut (reads as a diagram section line)
    LP.box(f'{name}_edge', (dx, 0.03, 0.05), (xc, y_cut - 0.01, -0.005), LP.mat('CutEdge', '#2a1a12'), root)
    return dict(root=root, top_z=0.0)


def ball_rig(balls):
    """For each W rubber ball make: '<ball>_sq' (location + squash scale, world-aligned) > '<ball>_roll' (rotation about Y)
    > ball. Returns list of (sq, roll, rest_location)."""
    out = []
    for b in balls:
        bpy.context.view_layer.update()
        c = b.matrix_world.translation.copy(); par = b.parent
        sq = LP.empty(f'{b.name}_sq', c, par); rl = LP.empty(f'{b.name}_roll', (0, 0, 0), sq)
        parent_keep(b, rl)
        out.append((sq, rl, c))
    return out


def dbl_arrow(name, centre, length=3.0, r=0.16, rgb='#ffd21a', parent=None, axis='x'):
    """Chunky low-poly double-headed arrow along X (diagram: 'shakes this way'). Returns its root empty."""
    root = LP.empty(name, centre, parent)
    m = LP.glow_mat(f'Arrow{rgb}', rgb, 1.4, fog=True)
    LP.cyl(f'{name}_shaft', r, r, length - 0.9, (0, 0, 0), m, seg=6, parent=root, rot=(0, rad(90), 0))
    for sx in (1, -1):
        LP.cyl(f'{name}_head{sx}', r * 2.6, 0.0, 0.6, (sx * (length / 2 - 0.3), 0, 0), m, seg=6, parent=root, rot=(0, rad(90 * sx), 0))
    ink = LP.flat_black()
    return root


def lamp_hang(name, parent, loc, cord=1.2, shade_rgb='#f2c86a'):
    """Hanging lamp (cord + shade + bulb glow + point light) whose pivot is at the ceiling hook. Returns the pivot."""
    piv = LP.empty(name, loc, parent)
    LP.cyl(f'{name}_cord', 0.012, 0.012, cord, (0, 0, -cord / 2), LP.flat_black(), seg=4, parent=piv)
    LP.cyl(f'{name}_shade', 0.12, 0.38, 0.32, (0, 0, -cord - 0.12), LP.mat(f'Shade{shade_rgb}', shade_rgb, floor=0.9), seg=7, parent=piv)
    LP.ball(f'{name}_bulb', 0.09, (0, 0, -cord - 0.28), LP.glow_mat('LampGlow', '#ffd28a', 6.0), piv, seg=6, ring=4)
    L = LP.point(f'{name}_L', (0, 0, 0), 60, (1.0, 0.78, 0.5), 0.2); L.parent = piv; L.location = (0, 0, -cord - 0.4)
    return piv


def dawn():
    """Turn W.setup(..., 'night') into early dawn: pink-grey horizon to blue-grey sky, no stars, low warm sun in place of
    the moon, fog matched to the horizon. Call right after W.setup and before building materials."""
    stops = [(0.0, '#e8b9a4'), (0.1, '#c9a9b4'), (0.3, '#8f97b8'), (0.6, '#56628e')]
    LP.FOG[:] = [LP.lin(stops[0][1]), 30, 140, 0.9]
    LP.sky(stops, ambient=(0.2, 0.19, 0.24), amb_strength=1.0, stars=False)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            o.data.color = (1.0, 0.72, 0.6); o.data.energy = 1.2; o.rotation_euler = (rad(90 - 12), 0, rad(170))
    bpy.context.scene.view_settings.exposure = 0.15


def blanket_show(E, zs=0.93):   # superseded by kit_q3.fix_elephant (kept for reference)
    """world.py's elephant blanket sits almost exactly on the body surface, so from above (and on many facets) the red
    blanket disappears into the grey body. Raise its top a little (sides, trim and numbers untouched) so it reads."""
    b = bpy.data.objects[f'{E.name}_blanket']; b.scale = (b.scale.x, b.scale.y, zs)


def lr_front_ext(LR, ext=3.5):
    """Extend floor, ceiling and side walls of the living room towards the camera (-Y) by `ext` m, so a camera pulled
    back past the open front still sees a room all round (no void at the frame edges)."""
    O = LR['origin']; d, h = 6.0, 3.6; x0, x1 = LR['x0'], LR['x1']; y0 = O.y - d / 2
    Wall = bpy.data.objects['LRr_left'].active_material; Flr = bpy.data.objects['LRr_floor'].active_material
    Ceil = bpy.data.objects['LRr_ceil'].active_material
    yc = y0 - ext / 2
    LP.box('LRx_floor', (x1 - x0, ext, 0.1), ((x0 + x1) / 2, yc, O.z - 0.05), Flr)
    LP.box('LRx_ceil', (x1 - x0, ext, 0.1), ((x0 + x1) / 2, yc, O.z + h + 0.05), Ceil)
    LP.box('LRx_left', (0.15, ext, h), (x0, yc, O.z + h / 2), Wall)
    LP.box('LRx_right', (0.15, ext, h), (x1, yc, O.z + h / 2), Wall)


def circus_stool(name, loc, tipped=0.0, rot_z=0.0, r=0.42, h=0.55):
    """Red-and-gold circus elephant stool (drum). tipped = degrees it lies over (90 = on its side, resting on the rim)."""
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    piv = LP.empty(f'{name}_piv', (0, 0, r if tipped > 45 else 0), root, (rad(tipped), 0, 0))
    z0 = -h / 2 if tipped > 45 else 0
    R = LP.mat('CircusRed', '#c0262d', LP.pix_noise('crd', 8, 0.85, 1.0), 2.0); Au = LP.mat('Gold', '#e8b830', metal=0.4, rough=0.35, floor=0.35)
    LP.cyl(f'{name}_drum', r, r, h, (0, 0, z0 + h / 2), R, seg=10, parent=piv)
    for z in (0.04, h - 0.04):
        LP.cyl(f'{name}_band{z:.2f}', r * 1.04, r * 1.04, 0.07, (0, 0, z0 + z), Au, seg=10, parent=piv)
    LP.cyl(f'{name}_top', r * 0.96, r * 0.96, 0.02, (0, 0, z0 + h + 0.01), LP.mat('StoolTop', '#2f5fb0'), seg=10, parent=piv)
    return root


def peanuts(name, centre, n=14, spread=0.7, seed=3):
    rr = random.Random(seed); m = LP.mat('Peanut', '#d8b27a', LP.pix_noise('pnt', 8, 0.8, 1.0), 1.0)
    for i in range(n):
        p = Vector(centre) + Vector((rr.uniform(-spread, spread), rr.uniform(-spread, spread) * 0.7, 0.03))
        LP.ball(f'{name}{i}', 0.045, p, m, None, (1.7, 0.9, 0.8), seg=5, ring=3, rot=(0, 0, rr.uniform(0, 6.28)))
