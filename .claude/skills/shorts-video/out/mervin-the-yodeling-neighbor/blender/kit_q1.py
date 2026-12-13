"""Render quarter 1 kit (shots 2-3) for 'Mervin, the yodeling neighbor' (low-poly).   import kit_q1 as K
holed_walls()  : swap a W house's solid wall box for one with a real opening in the front wall (window / door), same plank
                 texture space, so the camera can pass through or a character can come out of it.
fix_gables()   : fills the open triangle gable ends of every ridge-x house (world.py only fills ridge-y gables).
bedroom()      : your dark bedroom inside your house behind the left front window (bed, blanket, pillows, nightstand
                 with a 3:00 alarm clock, curtains, rug, picture), moonlight through the open window.
mervin_hall()  : warm hallway behind Mervin's green front door (for the door-open shot).
spoon()        : big silver spoon heaped with snow (root at the bowl centre; handle along +Y).
window_pop()   : a lit window that starts dark and pops on (springy scale overshoot) at frame f.
lean_out()     : a neighbour leaning out of a window covering their ears."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy, bmesh
from mathutils import Vector, Matrix
import lowpoly as LP

rad = math.radians


# ------------------------------------------------------------------------------------------- walls with an opening
def holed_walls(house, w, d, h, hole, skew=0.0, t=0.15):
    """Replace '<house>_walls' (closed box) by walls with one rectangular opening in the front (-Y) wall.
    hole = (x0, x1, z0, z1) in house space. Wall thickness t at the front (reveal faces inside the opening)."""
    root = bpy.data.objects[house]; old = bpy.data.objects[f'{house}_walls']; m = old.active_material
    bpy.data.objects.remove(old, do_unlink=True)
    W2, D2 = w / 2, d / 2
    xl = lambda z: -W2 + skew * z / h
    xr = lambda z: W2 + skew * z / h
    x0, x1, z0, z1 = hole
    bm = bmesh.new()
    def q(pts):
        bm.faces.new([bm.verts.new(p) for p in pts])
    for y in (-D2, -D2 + t):
        pcs = []
        if z0 > 1e-4: pcs.append([(xl(0), 0), (xr(0), 0), (xr(z0), z0), (xl(z0), z0)])
        pcs += [[(xl(z0), z0), (x0, z0), (x0, z1), (xl(z1), z1)], [(x1, z0), (xr(z0), z0), (xr(z1), z1), (x1, z1)],
                [(xl(z1), z1), (xr(z1), z1), (xr(h), h), (xl(h), h)]]
        for p in pcs: q([(a, y, b) for a, b in p])
    yf, yb = -D2, -D2 + t
    for (a, b), (c, e) in [((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))]:
        q([(a, yf, b), (c, yf, e), (c, yb, e), (a, yb, b)])
    q([(xl(0), D2, 0), (xr(0), D2, 0), (xr(h), D2, h), (xl(h), D2, h)])
    q([(xl(0), -D2, 0), (xl(0), D2, 0), (xl(h), D2, h), (xl(h), -D2, h)])
    q([(xr(0), -D2, 0), (xr(0), D2, 0), (xr(h), D2, h), (xr(h), -D2, h)])
    q([(xl(h), -D2, h), (xr(h), -D2, h), (xr(h), D2, h), (xl(h), D2, h)])
    return LP._obj(f'{house}_wallsH', bm, m, root)


def fix_gables():
    """world.py's gable_house leaves the two gable-end triangles open when ridge='x' (your house, neighbours, back row):
    from the side you look into the attic. Fill them with the house's wall material."""
    for o in list(bpy.data.objects):
        if not o.name.endswith('_roof') or o.type != 'MESH': continue
        house = o.name[:-5]; wl = bpy.data.objects.get(f'{house}_walls') or bpy.data.objects.get(f'{house}_wallsH')
        if wl is None: continue
        vs = [v.co for v in o.data.vertices]; top = max(v.z for v in vs)
        ridge = [v for v in vs if abs(v.z - top) < 1e-4]
        if abs(ridge[0].x - ridge[-1].x) < 1e-3: continue          # ridge along y: world.py already filled it
        wv = [v.co for v in wl.data.vertices]
        W2 = max(v.x for v in wv); D2 = max(v.y for v in wv); h = max(v.z for v in wv)
        for sx in (1, -1):
            x = sx * (W2 - 0.01)
            LP.poly(f'{house}_gx{sx}', [(x, -D2, h), (x, D2, h), (x, 0, h + top)], [(0, 1, 2)], wl.active_material, wl.parent, solid=0.03)


# ------------------------------------------------------------------------------------------- your bedroom
BR = dict(x=-8.8, y=-1.45, z=0.3, w=3.6, d=3.0, h=2.7)       # room inside your house, behind 'YourWinL' (window x -9.9..-8.7)
BED = dict(x=-9.3, y0=-2.05, y1=-0.12, top=0.73)              # bed under the window axis, head at the back wall

def bedroom():
    """Your dark bedroom. Returns dict(bed_top, pillow, toss_pillow, lamp_light, clock)."""
    o = Vector((BR['x'], BR['y'], BR['z']))
    W.room('BR', BR['w'], BR['d'], BR['h'], LP.mat('BRWall', '#4f6a8c', LP.pix_stripes('brw', '#5a7aa0', '#4a6488', 8, 0, 2), 2.0),
           LP.mat('BRFloor', '#8a6a4a', LP.pix_planks('brf', 16, 4), 1.2), o)
    wood = LP.mat('BedWood', '#7a4e2e', LP.pix_planks('bdw', 16, 2), 2.0)
    x, y0, y1, top = BED['x'], BED['y0'], BED['y1'], BED['top']
    L = y1 - y0; yc = (y0 + y1) / 2; z0 = BR['z']
    LP.box('BedFrame', (1.3, L, 0.15), (x, yc, z0 + 0.175), wood)
    for sx in (-1, 1):
        for yy in (y0 + 0.06, y1 - 0.06):
            LP.box(f'BedLeg{sx}{yy:.1f}', (0.1, 0.1, 0.1), (x + sx * 0.58, yy, z0 + 0.05), wood)
    LP.box('BedHead', (1.4, 0.1, 1.0), (x, y1 + 0.03, z0 + 0.55), wood)
    LP.box('BedHeadTop', (1.5, 0.16, 0.1), (x, y1 + 0.03, z0 + 1.08), wood)
    LP.box('BedFoot', (1.4, 0.1, 0.55), (x, y0 - 0.03, z0 + 0.3), wood)
    LP.box('Mattress', (1.2, L - 0.08, 0.18), (x, yc, top - 0.09), LP.mat('Sheet', '#e6e8f0', LP.pix_noise('sht', 8, 0.88, 1.0), 2))
    # duvet over you up to the chest: low-poly loft along the bed (ring: offset from the foot end, half-width, height over
    # the mattress), pivot at the foot end so scaling its local Z pulls it down to the lap when you sit up
    BL = LP.mat('Quilt', '#ffffff', W.checker('quilt', '#5f4a8e', '#8d6fb0', 8, 2), 2.2)
    prof = [(0.0, 0.66, 0.3), (0.06, 0.68, 0.44), (0.2, 0.68, 0.44), (0.4, 0.68, 0.42), (0.75, 0.68, 0.4), (0.95, 0.69, 0.42),
            (1.15, 0.7, 0.46), (1.3, 0.7, 0.44), (1.38, 0.69, 0.32)]
    duvet = LP.loft('Duvet', [(a, b, c) for a, b, c in prof], BL, None, (x, y0 - 0.02, top - 0.02), seg=8, rot=(rad(-90), 0, 0))
    fold = LP.loft('DuvetFold', [(1.3, 0.71, 0.45), (1.44, 0.7, 0.34)], LP.mat('Sheet', '#e6e8f0', LP.pix_noise('sht', 8, 0.88, 1.0), 2),
                   duvet, (0, 0, 0), seg=8)
    PW = LP.mat('Pillow', '#f2f0e8', LP.pix_noise('pil', 8, 0.85, 1.0), 2)
    pillow = LP.ball('PillowUnder', 0.5, (x, y1 - 0.3, top + 0.06), PW, scale=(0.9, 0.42, 0.18), seg=8, ring=4)
    toss = LP.ball('PillowOver', 0.5, (x, y1 - 0.4, top + 0.4), PW, scale=(0.75, 0.38, 0.17), seg=8, ring=4)
    # nightstand (right of the bed) with a dark lamp and the 3:00 alarm clock facing the bed
    ns = Vector((x + 1.15, y1 - 0.35, z0))
    LP.box('Nightstand', (0.55, 0.45, 0.55), ns + Vector((0, 0, 0.275)), wood)
    LP.box('NightstandDr', (0.45, 0.02, 0.18), ns + Vector((0, -0.23, 0.36)), LP.mat('BedWoodD', '#5a3a22'))
    LP.cyl('NSLampBase', 0.07, 0.09, 0.05, ns + Vector((0.12, 0.08, 0.575)), LP.mat('LampPost', '#2a2d36'), seg=6)
    LP.cyl('NSLampPole', 0.015, 0.015, 0.25, ns + Vector((0.12, 0.08, 0.72)), LP.mat('LampPost', '#2a2d36'), seg=4)
    LP.cyl('NSLampShade', 0.13, 0.08, 0.15, ns + Vector((0.12, 0.08, 0.88)), LP.mat('NSShade', '#d8c890'), seg=6)
    clk = LP.empty('AlarmClock', ns + Vector((-0.1, -0.05, 0.55)), None, (0, 0, rad(25)))
    LP.box('AlarmBody', (0.2, 0.1, 0.2), (0, 0.0, 0.1), LP.mat('AlarmRed', '#c8402a'), clk)
    for sx in (-1, 1):
        LP.ball(f'AlarmBell{sx}', 0.045, (sx * 0.07, 0.0, 0.22), LP.mat('Brass', '#d9a63a', metal=0.6, rough=0.4), clk, seg=6, ring=4)
    LP.clock('AlarmFace', clk, (0, -0.055, 0.1), r=0.075, hour=3, minute=0, rim='#c8402a')
    # rug, picture, curtains
    LP.box('Rug', (1.6, 0.9, 0.02), (x - 0.0, y0 - 0.5, z0 + 0.01), LP.mat('Rug', '#a8453a', LP.pix_stripes('rug', '#b85040', '#e0c070', 8, 1, 2), 2))
    pic = LP.box('BRPic', (0.6, 0.05, 0.45), (x - 1.0, BR['y'] + BR['d'] / 2 - 0.1, z0 + 1.75), LP.mat('PicFrame', '#5a3a22'))
    LP.box('BRPicBg', (0.5, 0.02, 0.36), (0, -0.03, 0), LP.mat('BRPicBg', '#3a6a5a'), pic)
    LP.cyl('BRPicMoon', 0.06, 0.06, 0.02, (0.12, -0.045, 0.08), LP.mat('BRPicMoon', '#f0e6a0'), seg=6, parent=pic, rot=(rad(90), 0, 0))
    CU = LP.mat('Curtain', '#3a4f9a', LP.pix_stripes('cur', '#4560b0', '#34488a', 8, 0, 1), 3)
    wy = -3.0 + 0.15 + 0.06
    for sx in (-1, 1):
        LP.box(f'Curtain{sx}', (0.35, 0.06, 1.45), (-9.3 + sx * 0.62, wy, 1.6 + 0.05), CU)
    LP.cyl('CurtainRod', 0.025, 0.025, 2.2, (-9.3, wy, 2.42), LP.mat('Brass', '#d9a63a', metal=0.6, rough=0.4), seg=5, rot=(0, rad(90), 0))
    # light: cold moon through the window + warm spill from Mervin's lit house, very dim fill
    LP.area('BRMoon', Vector((-9.3, -2.8, 2.3)), Vector((-9.3, -0.6, 0.6)), energy=55, rgb=(0.55, 0.65, 1.0), size=1.0)
    LP.point('BRWarm', Vector((-7.6, -2.5, 2.2)), 12, (1.0, 0.75, 0.45), 0.4)
    return dict(bed_top=top, pillow=pillow, toss=toss, clock=clk, duvet=duvet)


def open_window(win):
    """Turn a W window into an open one: hide the glass pane and the cross bars (keep the frame)."""
    for ch in win.children:
        nm = ch.name[len(win.name):]
        if nm.startswith('_g') or nm.startswith('_x'): ch.hide_render = True; ch.hide_viewport = True


# ------------------------------------------------------------------------------------------- Mervin's hallway
def mervin_hall():
    """Warm hallway behind Mervin's front door (inside his house; door opening must be cut with holed_walls)."""
    o = Vector((5.5, -1.85, 0.28))
    W.room('MHall', 2.4, 2.0, 4.0, LP.mat('MHallWall', '#6e3f8e', LP.pix_stripes('mhw', '#7a4a9c', '#62367e', 8, 0, 2), 2.5),
           LP.mat('MHallFloor', '#a8764a', LP.pix_planks('mhf', 16, 4), 1.2), o)
    LP.box('MHallRug', (1.0, 1.6, 0.02), o + Vector((0, 0.0, 0.01)), LP.mat('GooseTie', '#1f9a3c'))
    pic = LP.box('MHallPic', (0.7, 0.06, 0.55), o + Vector((0.0, 0.92, 2.0)), LP.mat('PicFrame', '#5a3a22'))
    LP.box('MHallPicBg', (0.58, 0.02, 0.44), (0, -0.035, 0), LP.mat('PicBg', '#8ec5e8'), pic)
    LP.duck('MHallPicDuck', 0.3, pic, (0, -0.05, -0.16), 0).scale = (1, 0.15, 1)
    # coat hooks with a spare duck hat stack on one
    LP.box('MHallHookBar', (0.9, 0.06, 0.08), o + Vector((0.85, 0.92, 1.75)), LP.mat('BedWood', '#7a4e2e', LP.pix_planks('bdw', 16, 2), 2.0))
    LP.cyl('MHallLamp', 0.3, 0.12, 0.22, o + Vector((0, 0.1, 3.6)), LP.mat('LampShade', '#e8c84a', floor=0.6), seg=6)
    LP.cyl('MHallLampCord', 0.01, 0.01, 0.3, o + Vector((0, 0.1, 3.85)), LP.flat_black(), seg=4)
    LP.point('MHallLight', o + Vector((0, 0.0, 3.0)), 120, (1.0, 0.78, 0.5), 0.4)
    return o


# ------------------------------------------------------------------------------------------- spoon of snow
def spoon(name, size=1.0):
    """Big silver spoon heaped with snow. Root at the bowl centre, handle along +Y (slightly up), bowl opening +Z."""
    s = size; Ag = LP.mat('Silver', '#cdd5de', metal=0.75, rough=0.25, floor=0.3, spec=0.6)
    root = LP.empty(name)
    LP.ball(f'{name}_bowl', 0.1 * s, (0, 0, 0), Ag, root, (0.8, 1.15, 0.32), seg=8, ring=4)
    LP.box(f'{name}_neck', (0.03 * s, 0.1 * s, 0.018 * s), (0, 0.14 * s, 0.012 * s), Ag, root, rot=(rad(12), 0, 0))
    LP.box(f'{name}_handle', (0.045 * s, 0.3 * s, 0.02 * s), (0, 0.33 * s, 0.05 * s), Ag, root, rot=(rad(6), 0, 0))
    LP.box(f'{name}_end', (0.07 * s, 0.07 * s, 0.022 * s), (0, 0.5 * s, 0.07 * s), Ag, root, rot=(rad(6), 0, rad(45)))
    SN = LP.mat('SnowHeap', '#f4f7ff', LP.pix_snow(), 6, floor=0.45)
    LP.ball(f'{name}_snow', 0.085 * s, (0, 0, 0.035 * s), SN, root, (0.85, 1.05, 0.75), ico=True)
    LP.ball(f'{name}_snow2', 0.05 * s, (0.01 * s, -0.01 * s, 0.085 * s), SN, root, (1, 1, 0.9), ico=True)
    return root


def attach(obj, parent, f):
    """Parent obj to parent keeping its CURRENT world transform as seen at frame f (sets the frame first)."""
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = parent; obj.matrix_parent_inverse = parent.matrix_world.inverted(); obj.matrix_basis = mw
    return obj


def show_keys(objs, ranges, frames):
    """hide_render keys: visible only inside [a, b] ranges (constant interpolation via LP.finish)."""
    for o in objs:
        for f in frames:
            vis = any(a <= f <= b for a, b in ranges)
            o.hide_render = not vis; o.keyframe_insert('hide_render', frame=f)


def tree(o):
    out = [o]
    for c in o.children: out += tree(c)
    return out


# ------------------------------------------------------------------------------------------- windows pop + neighbours
def window_pop(win, f, scale_pop=(1.22, 1.3)):
    """Window that is dark until frame f, then its glowing pane springs on (0 -> overshoot -> 1) in 3 frames."""
    pane = next(c for c in win.children if c.name[len(win.name):].startswith('_g'))
    dim = pane.dimensions
    LP.box(f'{win.name}_dark', (dim.x, 0.02, dim.z), (0, 0.02, 0), LP.mat('DarkGlass', '#1a2238', floor=0.1, spec=0.6, rough=0.2), win)
    for ff, s in ((1, (0.02, 1, 0.02)), (f, (0.02, 1, 0.02)), (f + 1, (scale_pop[0], 1, scale_pop[1])), (f + 2, (0.92, 1, 0.92)), (f + 3, (1, 1, 1))):
        pane.scale = s; pane.keyframe_insert('scale', frame=ff)
    return pane


def smoke_loop(name, base, frames, n=12, period=48, rise=5.0, seed=5, rgb='#9a9cbc'):
    """Chimney smoke that LOOPS (LP.smoke rises without wrapping, so in shots longer than ~1 s the column lifts off the
    chimney and floats). Each puff rises, grows, shrinks away at the top and restarts at the chimney."""
    import random
    rr = random.Random(seed); m = LP.mat('Smoke', rgb, floor=0.45); out = []
    for i in range(n):
        o = LP.ball(f'{name}{i}', 0.3, base, m, ico=True); ph = i / n; jx = rr.uniform(-0.15, 0.15); x0 = Vector(base)
        def put(f, u):
            o.location = x0 + Vector((u * 1.6 + jx, u * 0.5, u * rise)); sc = (0.35 + u * 1.1) * (1.0 if u < 0.75 else max(0.02, (1 - u) / 0.25))
            o.scale = (sc, sc * 0.9, sc * 0.75); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        wraps = [1 + (k - ph) * period for k in range(1, 50) if 1 < 1 + (k - ph) * period <= frames]
        samp = {float(f): None for f in range(1, frames + 1, 4)}; samp[float(frames)] = None
        for fw in wraps:
            for f in list(samp):
                if abs(f - fw) < 0.6: del samp[f]
            samp[fw - 0.02] = 0.9999; samp[fw] = 0.0
        for f in sorted(samp):
            put(f, samp[f] if samp[f] is not None else (ph + (f - 1) / period) % 1.0)
        LP.LINEAR.add(o.name); out.append(o)
    return out


def win_world(win):
    bpy.context.view_layer.update(); return win.matrix_world.translation.copy()


def lean_out(c, win, f, frames, sc=1.0):
    """Neighbour c stands inside behind window `win` (hidden by the wall) and leans out at frame f, hands over the ears,
    shaking the head. The window faces -Y in world (no rotation on street houses)."""
    p = win_world(win); sill = p.z - 0.5
    hip = c.hips.location.z
    c.place((p.x, p.y + 0.32 * sc, sill - hip * sc + 0.05), 0); c.root.scale = (sc, sc, sc)
    ears = {'L': (25, 115, 125), 'R': (25, 115, 125)}
    def P(ff, lean, nod=0, turn=0, tilt=0, arms=None, expr='neutral'):
        c.pose(lean=-lean, nod=-nod, turn=turn, tilt=tilt, arms=arms)   # LP.pose: lean>0 bends BACK, nod>0 tilts head BACK; c.expr(expr); c.key(ff)
    P(1, 0, arms={'L': (0, 6, 10), 'R': (0, 6, 10)})
    P(f, 0, arms={'L': (0, 6, 10), 'R': (0, 6, 10)})
    P(f + 2, 52, nod=-18, arms=ears, expr='yell')
    P(f + 3, 44, nod=-10, arms=ears, expr='yell')
    k = f + 5; i = 0
    while k <= frames:
        P(k, 46 + (3 if i % 2 else -2), nod=-12, turn=18 if i % 2 else -18, tilt=8 if i % 2 else -8, arms=ears, expr='yell' if i % 2 else 'open')
        k += 3; i += 1


# ------------------------------------------------------------------------------------------- reach (tiny IK by search)
def mitten_pos(c, side):
    bpy.context.view_layer.update()
    return bpy.data.objects[f'{c.name}_mit{side}'].matrix_world.translation.copy()


def reach(c, side, target, set_body, start=(60, 10, 30), lim=((-40, 180), (-20, 110), (0, 150))):
    """Find arm angles (fwd, out, elbow) that put the mitten of `side` on `target` (world), with the body posed by
    set_body(arm_tuple) (it must call c.pose with that arm). Call BEFORE the character has keys. Returns (angles, error m)."""
    best = list(start)
    def err(a):
        set_body(tuple(a)); return (mitten_pos(c, side) - Vector(target)).length
    e = err(best)
    for step in (16, 8, 4, 2, 1, 0.5):
        moved = True
        while moved:
            moved = False
            for i in range(3):
                for d in (step, -step):
                    a = best[:]; a[i] = min(lim[i][1], max(lim[i][0], a[i] + d)); ee = err(a)
                    if ee < e - 1e-5: best, e, moved = a, ee, True
    set_body(tuple(best))
    return tuple(best), e
