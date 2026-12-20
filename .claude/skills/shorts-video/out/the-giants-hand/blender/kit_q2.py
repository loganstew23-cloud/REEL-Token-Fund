"""Quarter-2 story props + helpers for 'The Giant's Hand' (shots 04-06).   import kit_q2 as K
Built only from toolkit / blocky / world primitives; never edits the shared kits.
  dry_line(dz)           lowers the lava sea so the CONTRACT red line (wrist top y -52) sits on dry rock at hand z -18
                         (at the contract numbers the line is ~0.4 m UNDER the lava surface; see report)
  clear_line(H)          removes the shacks that stand on the red-line strip (y -53.3..-50.7) + crowd people on it / near spots
  red_line(H)            the CONTRACT RedLine (same box, same place) with its origin at the +x end, so it can grow toward -x
  grow_line(line, f, x)  key the painted end of the line at hand-space x
  paint_bucket(name)     tin bucket of red paint with drips + wire handle; origin = the handle top (where a fist grips)
  roller(name, L)        big paint roller: drum (axis local X, spins), fork, pole (DAMPED_TRACK to a hand empty) -> dict
  fingers(c, side)       5 finger pivots on a Blocky mitt (thumb last) that pop up one by one: count(fs, f, n)
  eyes_dart(c, f, deg)   slide the open eyes round the cylinder head (counting glances), snapped
  hang(c, prop, frames)  keep a prop hanging upright from a moving hand (counter-rotate per key) with a little swing lag
  goblet(name, s)        gold goblet for the Mayor / rich guests
  hold(c, prop, side, local, rot)   parent a prop to a Blocky hand
  stride(c, f0, f1, a, b, arms)     run/walk legs + root travel with the ARMS GIVEN (holding things)
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B

rad = math.radians
M = B.mat
LINE_Y, LINE_Z, LINE_W, LINE_L = -52.0, 0.47, 1.2, 120.0
LINE_TOP = 0.432          # top of the thin paint film

# ------------------------------------------------------------------ set fixes
def dry_line(dz=-2.6):
    """Lower the lava sea (both the rolling grid and the far plane) by dz metres."""
    for n in ('Lava', 'Lava_far'):
        o = bpy.data.objects.get(n)
        if o: o.location.z += dz

def _kill(o):
    for c in list(o.children_recursive) + [o]:
        bpy.data.objects.remove(c, do_unlink=True)

def clear_line(H, keep_out=(), band=(-53.3, -50.7)):
    """Delete shacks (and their roof/door/chimney/pipe) whose footprint touches the red-line strip, and crowd instances on
    the strip or within r of keep_out spots [(x, y, r)] (hand space)."""
    root = H['root']; dead = set()
    for o in list(root.children):
        n = o.name
        if n.startswith('shack') and '_' not in n and 'pipe' not in n:
            lo = o.location.y - o.dimensions.y / 2; hi = o.location.y + o.dimensions.y / 2
            if hi > band[0] and lo < band[1]: dead.add(n[5:])
    for o in list(root.children):
        n = o.name
        if n.startswith('shackpipe') and n[9:] in dead: _kill(o); continue
        if n.startswith('shack') and n[5:].split('_')[0] in dead: _kill(o)
    for o in list(bpy.data.objects):
        if o.name.startswith('hcrowd') and o.instance_type == 'COLLECTION':
            x, y = o.location.x, o.location.y
            if band[0] - 0.8 < y < band[1] + 0.8 or any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keep_out):
                bpy.data.objects.remove(o, do_unlink=True)
    return sorted(dead)

def red_line(H, thin=True):
    """CONTRACT: T.box('RedLine', (120, 1.2, 0.12), (0, -52, 0.47), M('RedPaint', '#e0231c')) parented to H['root'].
    Same box, but the mesh is shifted so the origin is its +x end (x = 60): scale.x = painted fraction from +x.
    thin=True (close-ups): a 3 cm film of paint on the rock (top z 0.43) instead of a 12 cm slab, which reads as a carpet."""
    th = 0.03 if thin else 0.12; z = 0.4 + th / 2 + 0.002 if thin else LINE_Z
    o = T.box('RedLine', (LINE_L, LINE_W, th), (0, LINE_Y, z), M('RedPaint', '#e0231c'))
    for v in o.data.vertices: v.co.x -= LINE_L / 2
    o.location.x = LINE_L / 2; o.parent = H['root']
    return o

def grow_line(line, f, x_end):
    line.scale.x = max(0.0005, min(1.0, (LINE_L / 2 - x_end) / LINE_L)); line.keyframe_insert('scale', index=0, frame=f)

# ------------------------------------------------------------------ props
def paint_bucket(name='bucket', s=1.0, parent=None):
    """Tin bucket, red paint inside and dripping down the side. Origin = handle top (grip). Height ~0.34*s."""
    root = B.empty(name, (0, 0, 0), parent)
    Mt = M('BucketTin', '#a9b0b6', rough=0.35, metal=0.75); Mp = M('RedPaint', '#e0231c')
    h, r0, r1 = 0.3 * s, 0.13 * s, 0.16 * s; top = -0.17 * s          # rim z (below the handle top)
    T.cyl(name + '_body', r0, r1, h, (0, 0, top - h / 2), Mt, seg=20).parent = root
    T.cyl(name + '_rim', r1 + 0.012 * s, r1 + 0.012 * s, 0.025 * s, (0, 0, top), Mt, seg=20).parent = root
    T.cyl(name + '_paint', r1 - 0.006 * s, r1 - 0.006 * s, 0.02 * s, (0, 0, top - 0.025 * s), Mp, seg=20).parent = root
    rr = random.Random(len(name))
    for i in range(5):                                                      # drips down the outside
        a = rr.uniform(0, 6.28); ln = rr.uniform(0.06, 0.18) * s; rr_ = r1 - (r1 - r0) * (ln / h) * 0.5
        d = T.box(f'{name}_drip{i}', (0.03 * s, 0.012 * s, ln), (math.cos(a) * (rr_ + 0.004 * s), math.sin(a) * (rr_ + 0.004 * s), top - ln / 2),
                  Mp, rot=(0, 0, a + math.pi / 2)); d.parent = root
        T.sphere(f'{name}_dripb{i}', 0.018 * s, (math.cos(a) * (rr_ + 0.006 * s), math.sin(a) * (rr_ + 0.006 * s), top - ln), Mp, seg=8, ring=6).parent = root
    pts = [(-(r1 + 0.01 * s), 0, top), (-(r1 * 0.7), 0, top + 0.12 * s), (0, 0, 0.0), (r1 * 0.7, 0, top + 0.12 * s), (r1 + 0.01 * s, 0, top)]
    T.tube(name + '_handle', pts, 0.008 * s, M('BucketWire', '#5a5e63', rough=0.4, metal=0.8), root)
    return root

def roller(name='roller', L=1.35, width=1.24, R=0.17, parent=None):
    """Big paint roller. head (empty, origin = drum axis centre; axis = local X) > drum (spins about X) + pole pivot.
    pole: from the drum axis up its local +Z to L, with a fork to both axle ends; give it a DAMPED_TRACK to the hand."""
    head = B.empty(name, (0, 0, 0), parent)
    Mp = M('RedPaint', '#e0231c'); Mf = M('RollerFrame', '#c9ced3', rough=0.3, metal=0.8); Mh = M('RollerHandle', '#2d6fb8', rough=0.5)
    drum = B.empty(name + '_drum', (0, 0, 0), head)
    d = T.cyl(name + '_cover', R, R, width, (0, 0, 0), M('RollerNap', '#d81f19', rough=0.85), seg=24, rot=(0, rad(90), 0)); d.parent = drum
    for k, x in enumerate((-0.36, 0.0, 0.36)):                                # paint streaks that show the spin
        T.box(f'{name}_streak{k}', (0.05, 0.02, 0.012), (x * width, 0, R + 0.004), M('RollerWet', '#ff5a46', rough=0.25)).parent = drum
    for sx in (-1, 1): T.cyl(f'{name}_cap{sx}', R * 0.55, R * 0.55, 0.03, (sx * (width / 2 + 0.015), 0, 0), Mf, seg=16, rot=(0, rad(90), 0)).parent = drum
    pole = B.empty(name + '_pole', (0, 0, 0), head)
    fork = 0.32
    for sx in (-1, 1):
        T.tube(f'{name}_fork{sx}', [(sx * (width / 2 + 0.03), 0, 0), (sx * (width / 2 + 0.03), 0, fork * 0.35), (0, 0, fork)], 0.018, Mf, pole)
    T.cyl(name + '_rod', 0.025, 0.025, L - fork, (0, 0, fork + (L - fork) / 2), Mf, seg=10).parent = pole
    T.cyl(name + '_grip', 0.04, 0.04, 0.32, (0, 0, L - 0.16), Mh, seg=12).parent = pole
    return dict(head=head, drum=drum, pole=pole, L=L, R=R, width=width)

def goblet(name, s=1.0, parent=None, c='#ffd36e'):
    """Gold goblet with fizzy drink. Origin at the stem middle (grip), up = +Z."""
    root = B.empty(name, (0, 0, 0), parent); Mg = M('GobletGold', '#e8b830', rough=0.2, metal=0.9)
    T.cyl(name + '_foot', 0.06 * s, 0.07 * s, 0.02 * s, (0, 0, -0.09 * s), Mg, seg=14).parent = root
    T.cyl(name + '_stem', 0.014 * s, 0.018 * s, 0.16 * s, (0, 0, -0.01 * s), Mg, seg=10).parent = root
    T.cyl(name + '_cup', 0.075 * s, 0.03 * s, 0.13 * s, (0, 0, 0.13 * s), Mg, seg=16).parent = root
    T.cyl(name + '_fizz', 0.068 * s, 0.068 * s, 0.01 * s, (0, 0, 0.185 * s), M(f'Fizz{c}', c, rough=0.15, emit=0.15), seg=16).parent = root
    return root

def hold(c, prop, side='R', local=(0, 0, 0), rot=(0, 0, 0)):
    """Parent a prop to a Blocky's hand (elbow empty). local = offset from the hand centre in forearm space (-Z = down the arm)."""
    prop.parent = c.el[side]; prop.matrix_parent_inverse.identity()
    prop.location = Vector((0, 0, -0.86 * c.U)) + Vector(local); prop.rotation_euler = rot
    return prop

def hand_empty(c, side='L', name=None):
    return B.empty(name or f'{c.name}.grip{side}', (0, 0, -0.86 * c.U), c.el[side])

# ------------------------------------------------------------------ fingers (counting)
def fingers(c, side='L', name=None):
    """4 fingers in a row across the end of the mitt + a thumb on the outside; pivots at their bases (scale to pop).
    Returns [index, middle, ring, little, thumb] pivots, all hidden (fist)."""
    U = c.U; name = name or f'{c.name}.fing{side}'; Msk = bpy.data.objects[f'{c.name}.hand{side}'].data.materials[0]
    out = []; sx = 1 if side == 'L' else -1
    xs = (-0.36, -0.12, 0.12, 0.36) if side == 'R' else (0.36, 0.12, -0.12, -0.36)
    for k, x in enumerate(xs):
        p = B.empty(f'{name}{k}', (x * U, 0, -1.03 * U), c.el[side])
        B.rbox(f'{name}{k}_f', (0.17 * U, 0.32 * U, (0.62 - 0.08 * abs(k - 1.2)) * U), (0, 0, -0.28 * U), Msk, p, 0.07 * U)
        p.scale = (1, 1, 0.001); out.append(p)
    p = B.empty(f'{name}T', (sx * 0.42 * U, 0, -0.8 * U), c.el[side], rot=(0, rad(sx * 50), 0))
    B.rbox(f'{name}T_f', (0.2 * U, 0.34 * U, 0.48 * U), (0, 0, -0.24 * U), Msk, p, 0.07 * U)
    p.scale = (1, 1, 0.001); out.append(p)
    return out

def count(fs, f, n, pop=True):
    """Show the first n fingers from frame f (snapped; the newest one pops 1.25 -> 1.0)."""
    for k, p in enumerate(fs):
        on = k < n
        p.scale = (1, 1, 1.0 if on else 0.001); p.keyframe_insert('scale', frame=f)
        B.FACE.add(p.name)
        if pop and on and k == n - 1:
            p.scale = (1.15, 1.15, 1.3); p.keyframe_insert('scale', frame=f)
            p.scale = (1, 1, 1); p.keyframe_insert('scale', frame=f + 1)

def eyes_dart(c, f, deg):
    """Slide the open eyes round the head (deg > 0 = toward the character's left = screen right when facing camera)."""
    g = c.faces['eyes']; g.rotation_euler = (0, 0, rad(deg)); g.keyframe_insert('rotation_euler', frame=f)
    for k in ('eyes_wide',):
        h = c.faces[k]; h.rotation_euler = (0, 0, rad(deg)); h.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ motion helpers
def stride(c, f0, f1, a, b, arms, period=8, kind='run', rot_z=None, expr=None, step=None, body=None, head=None):
    """B.cycle legs/root travel, but arms (dict la/ra/le/re) stay as given (holding props). Returns the key frames."""
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y))
    sw, kn, lean, up = (44, 75, 10, 0.06) if kind == 'run' else (26, 42, 3, 0.035)
    q = step or max(1, period // 4); f = f0; i = 0; fr = []
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); s = [1, 0, -1, 0][i % 4]
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z))
        c.pose(ll=(s * sw * 0.9, 0), rl=(-s * sw * 0.9, 0), lk=kn * (0.25 if s > 0 else (1 if s < 0 else 0.7)),
               rk=kn * (0.25 if s < 0 else (1 if s > 0 else 0.7)), body=body or (lean, s * 5, 0),
               lift=(up if s == 0 else -up * 0.4), head=head or (-lean * 0.5, 0, 0), **arms)
        c.key(f); fr.append(f)
        if expr and i == 0: c.face(f, expr)
        f += q; i += 1
    return fr

def hang(c, prop, frames, side='R', lag=0.6, seed=1):
    """Counter-rotate a prop parented to c's hand so it hangs plumb (character-upright) at every key in frames, swinging
    a little behind the hand's motion."""
    s = bpy.context.scene; prev = None; ph = random.Random(seed).uniform(0, 6)
    for i, f in enumerate(frames):
        s.frame_set(f); bpy.context.view_layer.update()
        P = c.el[side].matrix_world.to_quaternion(); D = c.root.matrix_world.to_quaternion()
        hp = c.el[side].matrix_world @ Vector((0, 0, -0.86 * c.U))
        sw = 0.0
        if prev is not None: sw = max(-25, min(25, -(hp - prev).dot(c.root.matrix_world.to_3x3() @ Vector((0, -1, 0))) * 60 * lag))
        prev = hp
        Dq = D @ Euler((rad(sw), 0, rad(4 * math.sin(ph + i))), 'XYZ').to_quaternion()
        prop.rotation_mode = 'QUATERNION'; prop.rotation_quaternion = P.inverted() @ Dq
        prop.keyframe_insert('rotation_quaternion', frame=f)

def world_pt(o, local=(0, 0, 0)):
    bpy.context.view_layer.update(); return o.matrix_world @ Vector(local)

def wrist_dressing(H, seed=3, spatter=(-60, -38), crates=(), barrels=(), rocks=()):
    """Small set dressing on the wrist rock: red paint spatter dots along the line's edges, crates, rusty barrels, pebbles."""
    root = H['root']; rr = random.Random(seed); Mp = M('RedPaint', '#e0231c')
    for i in range(int((spatter[1] - spatter[0]) * 1.4)):
        x = rr.uniform(*spatter); y = LINE_Y + rr.choice((-1, 1)) * rr.uniform(0.62, 1.1); r = rr.uniform(0.03, 0.11)
        T.cyl(f'spat{i}', r, r, 0.012, (x, y, 0.406), Mp, seg=10).parent = root
    Mw = M('CrateWood', '#9a6a3c', rough=0.8); Mw2 = M('CrateSlat', '#7a4e2a', rough=0.8)
    for i, (x, y, rz, sz) in enumerate(crates):
        c = B.rbox(f'crate{i}', (sz, sz, sz), (x, y, 0.4 + sz / 2), Mw, root, 0.03, rot=(0, 0, rad(rz)))
        for k in (-1, 1):
            T.box(f'crate{i}_s{k}', (sz * 1.02, sz * 1.02, sz * 0.12), (0, 0, k * sz * 0.3), Mw2).parent = c
    Mb = M('RustBarrel', '#8a4a2f', rough=0.6, metal=0.4); Mbr = M('BarrelRim', '#5a3424', rough=0.5, metal=0.5)
    for i, (x, y, tilt) in enumerate(barrels):
        b = T.cyl(f'barrel{i}', 0.3, 0.3, 0.88, (x, y, 0.4 + 0.44), Mb, seg=18); b.parent = root
        for z in (-0.3, 0.3): T.cyl(f'barrel{i}_r{z}', 0.31, 0.31, 0.05, (0, 0, z), Mbr, seg=18).parent = b
    Mr = M('WristPebble', '#6a5a4a', rough=0.95)
    for i, (x, y, n) in enumerate(rocks):
        for k in range(n):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
            o = T.mesh_obj(f'peb{i}_{k}', bm, Mr); s_ = rr.uniform(0.08, 0.3)
            o.location = (x + rr.uniform(-1.5, 1.5), y + rr.uniform(-1.5, 1.5), 0.4 + s_ * 0.3); o.scale = (s_, s_ * rr.uniform(0.7, 1.2), s_ * 0.6)
            o.rotation_euler = (0, 0, rr.uniform(0, 6)); o.parent = root

def balcony_dressing(H, bx=22.0, by=280.5, bz=12.3, wall_y=283.0):
    """The Mayor's balcony wall: gold-framed french doors with warm light inside, two lit windows, string lights sagging
    across the wall, two potted palms at the balcony corners."""
    root = H['root']; Mg = M('Gold', '#e0b23a', rough=0.25, metal=0.9); Mwarm = B.glow('WarmInside', '#ffc070', 0.7)
    y = wall_y - 0.06
    T.box('MDoorFrame', (3.4, 0.16, 4.4), (bx, y, bz + 2.2), Mg).parent = root
    T.box('MDoorGlow', (2.8, 0.12, 3.9), (bx, y - 0.03, bz + 1.95), Mwarm).parent = root
    for k in (-0.7, 0.0, 0.7):
        T.box(f'MDoorMull{k}', (0.08, 0.1, 3.9), (bx + k, y - 0.08, bz + 1.95), Mg).parent = root
    T.box('MDoorBar', (2.8, 0.1, 0.08), (bx, y - 0.08, bz + 2.6), Mg).parent = root
    for sx in (-1, 1):
        x = bx + sx * 5.0
        T.box(f'MWinFrame{sx}', (2.2, 0.14, 2.6), (x, y, bz + 2.3), Mg).parent = root
        T.box(f'MWinGlow{sx}', (1.8, 0.1, 2.2), (x, y - 0.03, bz + 2.3), Mwarm).parent = root
        T.box(f'MWinMull{sx}', (0.07, 0.1, 2.2), (x, y - 0.07, bz + 2.3), Mg).parent = root
        p = B.empty(f'MPot{sx}', (bx + sx * 7.0, by + 1.4, bz), root)
        T.cyl(f'MPotC{sx}', 0.45, 0.32, 0.7, (0, 0, 0.35), Mg, seg=16).parent = p
        import world as W
        W.BW.palm(f'MPalm{sx}', (bx + sx * 7.0, by + 1.4, bz + 0.65), 2.6, root)
    # string lights across the wall above the doors
    pts = []; n = 9; x0, x1 = bx - 7.5, bx + 7.5; zt = bz + 4.9
    for i in range(n):
        t = i / (n - 1); pts.append((x0 + (x1 - x0) * t, y - 0.25, zt - 0.9 * math.sin(math.pi * t)))
    T.tube('MLightsWire', pts, 0.02, M('Wire', '#2a2a2a'), root)
    cols = ['#fff2b0', '#ffd36e', '#ff9f6e', '#fff2b0']
    for i in range(1, 16):
        t = i / 16; x = x0 + (x1 - x0) * t; z = zt - 0.9 * math.sin(math.pi * t) - 0.12
        T.sphere(f'MBulb{i}', 0.09, (x, y - 0.25, z), B.glow(f'Bulb{cols[i % 4]}', cols[i % 4], 6.0), seg=10, ring=6).parent = root

KEEP = ('Palm', 'Wrist', 'Finger', 'Thumb', 'Forearm', 'Tower', 'Mayor', 'mansion', 'goldtower', 'gtfloor', 'pool', 'tippalm', 'num',
        'Crease', 'PalmLine', 'Red', 'spat', 'bucket', 'crate', 'barrel', 'peb', 'Gate', 'Balcony', 'toby', 'roller', 'xtra', 'MDoor', 'MWin',
        'MPot', 'MPalm', 'MLights', 'MBulb', 'rulermark')
def sight_line(H, cam_xy, target_xy, half_deg=7.0, near=9.0, y_max=200.0):
    """Remove from the render (no stray shadows) the wrist shacks / palm houses / crowd standing in a narrow wedge from cam_xy
    toward target_xy (hand space): from the low wrist the fingertip towers are otherwise completely hidden behind the palm town.
    Leaves a street-canyon look: the town still fills the frame either side of the wedge."""
    c = Vector(cam_xy); d0 = (Vector(target_xy) - c).normalized(); cs = math.cos(rad(half_deg)); n = 0; gone = set()
    objs = [o for o in H['root'].children if not o.name.startswith(KEEP)]
    objs += [o for o in bpy.data.objects if o.name.startswith('hcrowd') and o.instance_type == 'COLLECTION']
    for o in objs:
        p = Vector((o.location.x, o.location.y)) - c
        if p.length < near or o.location.y > y_max or p.length < 1e-3: continue
        if p.normalized().dot(d0) > cs:
            for x in [o] + list(o.children_recursive): x.hide_render = True
            gone.add(o.name); n += 1
    for o in H['root'].children:          # parts built as separate objects: roofs, doors, chimneys, roof props, pipes
        nm = o.name
        for g in gone:
            if nm.startswith(g + '_') or nm == 'aptr' + g[3:] or nm.startswith('aptr' + g[3:] + '_') or (g.startswith('shack') and nm == 'shackpipe' + g[5:]):
                for x in [o] + list(o.children_recursive): x.hide_render = True
    return n
