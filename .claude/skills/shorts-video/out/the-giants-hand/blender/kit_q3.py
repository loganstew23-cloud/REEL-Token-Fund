"""Quarter-3 props + helpers (shots 07-09: tower 37 is finished, lava over the red line, the hand tips).   import kit_q3 as K
- hand_keys(H, [(f, z, tilt_deg), ...]): key the hand root (CONTRACT pose table).
- cam_hand(cam, H, f, loc_h, look_h, ...): camera key from HAND-space points at frame f's hand pose (world-level horizon).
- crane(...): yellow tower crane (lattice mast, cab, jib, counter-jib, trolley, cable, hook) on a fingertip.
- tower37_split(H): hides W's Tower37 and rebuilds it identically as body (44 m) + the last top block (8 m, on the crane)
  + a gold plinth that seats it on the rounded fingertip. Final assembled look == W's Tower37.
- hold(obj, c, side, grip, rot): prop in a Blocky's fist.  champagne(...), pop(...): bottle, cork, foam spray.
- confetti(...): gold/white/pink paper burst + flutter.  lava_sheet(...): lava creeping up the wrist top.
- clear_crowd(H, spots): remove crowd instances near hero spots.  slide_crowd(...): every crowd instance slides -Y down the
  tilted hand until it hits a wall (ray-cast in hand space), tumbling.  slide(...): key any hand-space object sliding.
- cart(...): rich folks' gold market cart.  relinear(names): keep drift curves linear after B.finish().
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Euler, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import toolkit as T, blocky as B

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------ hand + camera
def hand_keys(H, keys):
    r = H['root']
    for f, z, tilt in keys:
        r.location = (0, 0, z); r.rotation_euler = (rad(tilt), 0, 0)
        r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)

def hw(H, p):
    """Hand-space point -> world at the current frame."""
    return H['root'].matrix_world @ Vector(p)

def cam_hand(cam, H, f, loc_h, look_h, lens=None, focus_h=None, fstop=None):
    s = bpy.context.scene; s.frame_set(f)
    loc = hw(H, loc_h); look = hw(H, look_h)
    foc = None
    if focus_h is not None: foc = (hw(H, focus_h) - loc).length
    T.cam_key(cam, f, loc, look, lens=lens, focus=foc, fstop=fstop)

def relinear(prefixes):
    for o in bpy.data.objects:
        if any(o.name.startswith(p) for p in prefixes) and o.animation_data and o.animation_data.action:
            for fc in B._fcurves(o.animation_data.action):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ------------------------------------------------------------------------------------------ props in hands
def hold(obj, c, side='R', grip=(0, 0, 0), rot=(0, 0, 0)):
    obj.parent = c.el[side]; obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.location = Vector((0, 0, -0.86 * c.U)) + Vector(grip); obj.rotation_euler = Euler(rot)
    return obj

# ------------------------------------------------------------------------------------------ tower crane
def _lattice(name, p0, p1, w, m, parent, step=4.0):
    """Square lattice girder from p0 to p1 (hand space), width w: 4 chords + rungs + diagonals."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length; ax = d.normalized()
    up = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    u = ax.cross(up).normalized(); v = ax.cross(u).normalized()
    cs = [(u * s1 + v * s2) * (w / 2) for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    r = w * 0.06
    tb = lambda nm, pts, rr: setattr(T.tube(nm, [tuple(p) for p in pts], rr, m, parent).data, 'bevel_resolution', 1)
    for i, c in enumerate(cs): tb(f'{name}_ch{i}', [p0 + c, p1 + c], r)
    n = max(1, int(L / step))
    for k in range(n + 1):
        q = p0 + ax * (L * k / n)
        for i in range(4):
            a, b = q + cs[i], q + cs[(i + 1) % 4]
            tb(f'{name}_r{k}_{i}', [a, b], r * 0.7)
            if k < n:
                q2 = p0 + ax * (L * (k + 1) / n)
                tb(f'{name}_d{k}_{i}', [a, q2 + cs[(i + 1) % 4]], r * 0.6)

def crane(H, base=(36.5, 312.0), top_z=78.0, hook_x=22.0, name='Crane'):
    """Yellow tower crane on the middle fingertip, jib along -X over tower 37. Returns dict(root, trolley, cable, hook_z0)."""
    root = H['root']; Y = M('CraneYellow', '#f2b51b', rough=0.45, metal=0.2); K = M('CraneDark', '#2b2b30', rough=0.5, metal=0.4)
    Cw = M('CraneConc', '#b9b2a6', rough=0.9)
    bx, by = base
    T.box(name + '_foot', (8, 8, 9), (bx, by, -4.2), Cw).parent = root                       # footing sunk into the finger
    _lattice(name + '_mast', (bx, by, 0.3), (bx, by, top_z), 3.0, Y, root, step=4.5)
    cab = B.rbox(name + '_cab', (3.6, 3.6, 3.2), (bx + 0.5, by - 2.6, top_z - 1.0), Y, root, 0.25)
    T.box(name + '_win', (3.0, 0.1, 1.6), (bx + 0.5, by - 4.42, top_z - 0.6), M('CraneGlass', '#9fd8f0', rough=0.05, metal=0.3)).parent = root
    T.box(name + '_turn', (4.2, 4.2, 1.2), (bx, by, top_z + 0.6), K).parent = root
    _lattice(name + '_jib', (bx + 1.5, by, top_z + 2.2), (hook_x - 12, by, top_z + 2.2), 2.4, Y, root, step=4.0)
    _lattice(name + '_cj', (bx - 1.5, by, top_z + 2.2), (bx + 14, by, top_z + 2.2), 2.4, Y, root, step=4.0)
    for k in range(3): B.rbox(f'{name}_cw{k}', (1.6, 3.2, 3.6), (bx + 10 + k * 1.7, by, top_z + 0.4), Cw, root, 0.1)
    _lattice(name + '_apex', (bx, by, top_z + 1.2), (bx, by, top_z + 11), 2.0, Y, root, step=3.3)
    for tx in (hook_x - 12, bx + 14): T.tube(f'{name}_tie{tx}', [(bx, by, top_z + 11), (tx, by, top_z + 3.4)], 0.12, K, root)
    tr = B.rbox(name + '_trolley', (2.6, 3.0, 1.0), (hook_x, by, top_z + 0.6), K, root, 0.15)
    # cable: unit-length cylinder hanging DOWN from the trolley; scale z = length
    cb = T.cyl(name + '_cable', 0.09, 0.09, 1.0, (0, 0, 0), K, seg=6)
    for vv in cb.data.vertices: vv.co.z -= 0.5
    cb.parent = root; cb.location = (hook_x, by, top_z + 0.1)
    return dict(root=root, trolley=tr, cable=cb, top=top_z + 0.1)

# ------------------------------------------------------------------------------------------ tower 37 in two pieces
def tower37_split(H, name='T37'):
    """W's Tower37 (12x12x52 on the middle tip, '37' on its -Y face) hidden and rebuilt as body (z 0.4..44.4) + top block (8 m,
    incl. the gold cap) that the crane lowers. Plinth under it so it sits on the rounded fingertip (W's tower floats over a
    3 m dip at y 308-316). Returns dict(body, top, top_rest_z)."""
    t = H['tower37']
    for o in [t] + list(t.children_recursive): o.hide_render = True; o.hide_viewport = True
    root = H['root']; Mg = M('Gold', '#e0b23a', rough=0.25, metal=0.9); Mg2 = M('Gold2', '#f3cd55', rough=0.2, metal=0.9)
    x, y = t.location.x, t.location.y
    B.rbox(name + '_plinth', (16, 16, 12), (x, y, 0.4 - 6 + 0.9), M('GoldPlinth', '#b98a22', rough=0.35, metal=0.8), root, 0.4)
    body = B.rbox(name + '_body', (12, 12, 44), (x, y, 0.4 + 22), Mg, root, 0.6)
    for fl in range(8): T.box(f'{name}_fl{fl}', (12.3, 12.3, 0.4), (0, 0, -22 + 4.4 + fl * 5.5), Mg2).parent = body     # same floor lines as W (z rel. W centre 26.4)
    W.number('37', (0, -6.25, 34.4 - 22.4), size=8, parent=body, rot=(rad(90), 0, 0), c='#3a2a10')
    top_rest = 0.4 + 44 + 4
    top = B.rbox(name + '_top', (12, 12, 8), (x, y, top_rest), Mg, root, 0.6)
    T.box(name + '_cap', (13, 13, 2), (0, 0, 27 - 22), Mg).parent = top          # W's cap: centre z 26.4+27 = 53.4 -> top-local 5.0
    T.box(name + '_tfl', (12.3, 12.3, 0.4), (0, 0, -22 + 8 * 5.5 + 26.4 - 48.4), Mg2).parent = top
    # lifting lugs + slings (4 cables up to the hook ring)
    hook = B.empty(name + '_hookpt', (0, 0, 13.0), top)
    Kc = M('CraneDark', '#2b2b30', rough=0.5, metal=0.4)
    for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        T.tube(f'{name}_sling{sx}{sy}', [(sx * 5.2, sy * 5.2, 6.1), (0, 0, 12.6)], 0.07, Kc, top)
    B.rbox(name + '_hookblk', (1.4, 0.8, 2.2), (0, 0, 13.8), M('CraneYellow', '#f2b51b', rough=0.45, metal=0.2), top, 0.2)
    T.cyl(name + '_hook', 0.5, 0.5, 0.25, (0, 0, 12.6), Kc, seg=12, rot=(rad(90), 0, 0)).parent = top
    return dict(body=body, top=top, top_rest_z=top_rest, hook_rel=14.9)

def lower_block(cr, tw, keys):
    """keys = [(f, z_of_top_block_centre, sway_x_deg)]: lowers the block; cable length follows."""
    top = tw['top']
    for f, z, sway in keys:
        top.location.z = z; top.rotation_euler = (0, rad(sway), 0)
        top.keyframe_insert('location', frame=f); top.keyframe_insert('rotation_euler', frame=f)
        L = cr['top'] - (z + tw['hook_rel']); cr['cable'].scale = (1, 1, max(L, 0.1)); cr['cable'].keyframe_insert('scale', frame=f)

# ------------------------------------------------------------------------------------------ champagne, confetti
def champagne(name, c, side='R', k=1.6):
    """Big cartoon champagne bottle gripped round its body; the neck points out of the fist along the forearm.
    Returns the root; root['tip'] = neck top in root space."""
    root = B.empty(name, (0, 0, 0)); hold(root, c, side, grip=(0, 0, 0.0), rot=(rad(180), 0, 0))
    G = M('BottleGreen', '#1f5a32', rough=0.12, metal=0.25); F = M('Foil', '#e0b23a', rough=0.3, metal=0.9)
    s = c.U * k
    T.cyl(name + '_b', 0.2 * s, 0.2 * s, 0.75 * s, (0, 0, 0.1 * s), G, seg=16).parent = root
    T.cyl(name + '_sh', 0.2 * s, 0.08 * s, 0.22 * s, (0, 0, 0.58 * s), G, seg=16).parent = root
    T.cyl(name + '_n', 0.08 * s, 0.08 * s, 0.32 * s, (0, 0, 0.84 * s), F, seg=12).parent = root
    T.box(name + '_lab', (0.32 * s, 0.05 * s, 0.26 * s), (0, -0.2 * s, 0.1 * s), M('Label', '#f6eed8')).parent = root
    root['tip'] = 1.0 * s
    return root

def pop(name, bottle, f, seed=1, n=16, up=4.0):
    """Cork flies + foam spray from the bottle neck at frame f (world-space, from the bottle's pose at f)."""
    s = bpy.context.scene; s.frame_set(f); bpy.context.view_layer.update()
    mw = bottle.matrix_world; tip = mw @ Vector((0, 0, bottle['tip'])); ax = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    rr = random.Random(seed); Fm = M('Foam', '#fff8e6', rough=0.3, emit=0.2)
    ck = T.cyl(name + '_cork', 0.09, 0.09, 0.16, tip, M('Cork', '#c8a06a'), seg=8)
    for t in (0, 0.5, 1):
        ck.location = tip + ax * (up * 2.5 * t) + Vector((0, 0, 4.0 * t * (1.3 - t))); ck.rotation_euler = (t * 9, t * 5, 0)
        ck.keyframe_insert('location', frame=f + t * 8); ck.keyframe_insert('rotation_euler', frame=f + t * 8)
    ck.scale = (0.01,) * 3; ck.keyframe_insert('scale', frame=f - 1); ck.scale = (1,) * 3; ck.keyframe_insert('scale', frame=f)
    out = []
    for i in range(n):
        b = T.sphere(f'{name}_fm{i}', 1.0, tip, Fm, seg=8, ring=6)
        d = (ax + Vector((rr.uniform(-.35, .35), rr.uniform(-.35, .35), rr.uniform(-.1, .3)))).normalized()
        sp = up * rr.uniform(0.6, 1.1); d0 = f + rr.randint(0, 6); dur = 8; sc = rr.uniform(0.04, 0.09)
        b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=d0 - 1)
        for t in (0.0, 0.33, 0.66, 1.0):
            b.location = tip + d * sp * t + Vector((0, 0, -1.4 * t * t)); z = sc * (0.6 + t) if t < 1 else 0.001
            b.scale = (z, z, z); b.keyframe_insert('location', frame=d0 + t * dur); b.keyframe_insert('scale', frame=d0 + t * dur)
        out.append(b)
    return out

def confetti(name, centre, f0, f1, n=160, box=(30, 30, 10), burst=12.0, fall=1.6, parent=None, seed=3, size=0.55):
    """Paper confetti: bursts out of `centre` (hand space if parent) at f0, then flutters down (fall m per frame)."""
    rr = random.Random(seed); cols = ['#ffd23f', '#ffe9a3', '#ffffff', '#ff7aa8', '#e0b23a', '#7fe0ff']
    mats = [M(f'Conf{c}', c, rough=0.4, metal=0.3 if c in ('#e0b23a', '#ffd23f') else 0.0, emit=0.08) for c in cols]
    me = bpy.data.meshes.new(name + 'M'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    me.materials.append(mats[0])
    out = []
    for i in range(n):
        o = bpy.data.objects.new(f'{name}{i}', me); T.link(o)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mats[i % len(mats)]
        o.scale = (size, size * 0.6, 0.03)
        if parent: o.parent = parent
        c = Vector(centre); d0 = f0 + rr.randint(0, 3)
        dirv = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.2, 1.2))).normalized()
        p1 = c + Vector((dirv.x * box[0] / 2, dirv.y * box[1] / 2, dirv.z * box[2])) * rr.uniform(0.4, 1.0)
        o.location = c; o.rotation_euler = (rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6))
        o.keyframe_insert('location', frame=d0); o.keyframe_insert('rotation_euler', frame=d0)
        o.location = p1; o.keyframe_insert('location', frame=d0 + 4)
        f = d0 + 4; ph = rr.uniform(0, 6); k = 0
        while f < f1 + 6:
            f += 4; k += 1
            o.location = p1 + Vector((math.sin(ph + k * 1.3) * 1.2, math.cos(ph + k) * 1.0, -fall * (f - d0 - 4)))
            o.rotation_euler = (rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6))
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=d0 - 1); o.scale = (size, size * 0.6, 0.03); o.keyframe_insert('scale', frame=d0)
        out.append(o)
    return out

# ------------------------------------------------------------------------------------------ lava on the wrist
def lava_sheet(H, keys, x0=-70, x1=70, name='LavaSheet', seed=2):
    """A glowing lava flood on the wrist top (hand space), back edge at y -62, wavy front edge. keys = [(f, y_front)]."""
    rr = random.Random(seed); bm = bmesh.new(); n = 28
    back = [bm.verts.new((x0 + (x1 - x0) * i / n, 0.0, 0.0)) for i in range(n + 1)]
    front = [bm.verts.new((x0 + (x1 - x0) * i / n, 1.0 + rr.uniform(-0.12, 0.12) + 0.08 * math.sin(i * 1.7), 0.0)) for i in range(n + 1)]
    for i in range(n): bm.faces.new((back[i], back[i + 1], front[i + 1], front[i]))
    o = T.mesh_obj(name, bm, hot_lava_mat()); o.parent = H['root']
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.9; so.offset = 1.0
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.35; bv.segments = 2
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    for p in o.data.polygons: p.use_smooth = True
    o.location = (0, -62, 0.05)
    for f, yf in keys:
        o.scale = (1, max(0.01, yf + 62), 1); o.keyframe_insert('scale', frame=f)
    return o

# ------------------------------------------------------------------------------------------ crowd
def crowd_objs():
    return [o for o in bpy.data.objects if o.name.startswith('hcrowd') and o.instance_type == 'COLLECTION']

def clear_crowd(spots, r=4.0):
    """Remove crowd instances within r m (hand space XY) of any spot."""
    for o in crowd_objs():
        if any((Vector((o.location.x, o.location.y)) - Vector(s[:2])).length < r for s in spots):
            bpy.data.objects.remove(o)

def slide_crowd(H, f0, f1, dist=(18, 55), seed=9, ymin=-8, fext=None):
    """Every crowd instance on the hand slides -Y (down the tilted hand) from f0 (+0..6 frame delay) to f1, accelerating,
    and stops 1 m before the first wall it meets (ray-cast along -Y at knee height). Keys one frame past f1 (fext) keep it moving at the cut."""
    rr = random.Random(seed); sc = bpy.context.scene; bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
    mw = H['root'].matrix_world; d_w = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
    fext = fext or f1 + 10
    for o in crowd_objs():
        if o.location.y < ymin: continue
        org = mw @ Vector((o.location.x, o.location.y - 0.6, 1.0))
        ok, loc, nrm, idx, ob, mx = sc.ray_cast(deps, org, d_w, distance=200)
        lim = ((loc - org).length - 1.0) if ok else 200
        want = rr.uniform(*dist); d0 = f0 + rr.randint(0, 6); y0 = o.location.y; rz = o.rotation_euler.z
        spin = rr.uniform(-2.5, 2.5); lean = rr.uniform(-0.6, 0.5)
        o.keyframe_insert('location', frame=d0); o.keyframe_insert('rotation_euler', frame=d0)
        for f, frac in ((d0 + (f1 - d0) * 0.5, 0.22), (f1, 1.0), (fext, 1.9)):
            dd = min(want * frac, max(lim, 0))
            o.location.y = y0 - dd; o.rotation_euler = (lean * min(1, frac), 0, rz + spin * frac * (dd / max(want, 1)))
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

def slide(obj, f0, f1, dist, fext=None, spin=0.0):
    """Key a hand-space object sliding -Y by dist (accelerating) from f0 to f1 (+ one key past the cut)."""
    fext = fext or f1 + 10; y0 = obj.location.y; rz = obj.rotation_euler.z
    obj.keyframe_insert('location', frame=f0); obj.keyframe_insert('rotation_euler', frame=f0)
    for f, frac in ((f0 + (f1 - f0) * 0.5, 0.25), (f1, 1.0), (fext, 1.9)):
        obj.location.y = y0 - dist * frac; obj.rotation_euler.z = rz + spin * frac
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)

def slide_y(f, f0, f1, dist):
    """Same accelerating profile as slide(): offset at frame f (for characters keyed per frame)."""
    if f <= f0: return 0.0
    t = (f - f0) / max(1, f1 - f0)
    return dist * (t * t * 0.9 + 0.1 * t)

# ------------------------------------------------------------------------------------------ carts
def cart(name, loc, parent, rot_z=0.0, c='#e0b23a'):
    """Rich folks' gold-and-white snack cart with a striped awning (length along X), wheels on the street."""
    root = B.empty(name, loc, parent, (0, 0, rad(rot_z)))
    G = M('Gold', '#e0b23a', rough=0.25, metal=0.9); Wt = M('CartWhite', '#fbf8f0', rough=0.4); K = M('Tyre', '#1e1e22', rough=0.8)
    B.rbox(name + '_box', (2.4, 1.3, 1.1), (0, 0, 1.15), Wt, root, 0.1)
    T.box(name + '_trim', (2.45, 1.35, 0.18), (0, 0, 1.62), G).parent = root
    for sx in (-1, 1):
        T.cyl(f'{name}_w{sx}', 0.42, 0.42, 0.16, (sx * 0.75, -0.72, 0.42), K, seg=14, rot=(rad(90), 0, 0)).parent = root
        T.cyl(f'{name}_w2{sx}', 0.42, 0.42, 0.16, (sx * 0.75, 0.72, 0.42), K, seg=14, rot=(rad(90), 0, 0)).parent = root
        T.cyl(f'{name}_p{sx}', 0.04, 0.04, 1.3, (sx * 1.1, 0, 2.3), G, seg=6).parent = root
    for k in range(4):
        T.box(f'{name}_aw{k}', (0.62, 1.6, 0.08), (-0.93 + k * 0.62, 0, 3.0), M(f'Awn{k % 2}', ['#ff7aa8', '#ffffff'][k % 2], rough=0.6)).parent = root
    for k in range(5): T.sphere(f'{name}_ice{k}', 0.16, (-0.8 + k * 0.4, 0, 1.78), M(f'Scoop{k}', ['#ffd1dc', '#fff3c4', '#b8f0d8', '#ffd1dc', '#e9c7ff'][k])).parent = root
    return root

# ------------------------------------------------------------------------------------------ more rich (party extras)
EXTRA_RICH = [dict(shirt='#ffe3ec', pants='#ffffff', hair='#3a2416', hair_style='long', hat=('sun', '#f7e7b0', '#ff7aa8'), glasses='gold', chain='#e0b23a'),
              dict(shirt='#d8f3ff', pants='#f4f0e8', hat=('top', '#f4f4f0', '#e0b23a'), glasses='plain', tie='#e0b23a', belly=0.4),
              dict(shirt='#fff1c2', pants='#ffffff', hair='#e8c46a', hair_style='bun', glasses='gold', chain='#e0b23a'),
              dict(shirt='#e2d4ff', pants='#ffffff', hat=('crown', '#e0b23a'), hair='#6b4a2f', hair_style='short', glasses='plain'),
              dict(shirt='#c9f2d8', pants='#fbf8f0', hair='#1e1a18', hair_style='quiff', glasses='gold', tie='#ff7aa8'),
              dict(shirt='#ffffff', pants='#ffd1dc', hair='#f2d26a', hair_style='long', glasses='gold', chain='#e0b23a'),
              dict(shirt='#ffd8b8', pants='#ffffff', hat=('top', '#2a2a30', '#ff7aa8'), glasses='plain', belly=0.6, chain='#e0b23a'),
              dict(shirt='#bfe6ff', pants='#ffffff', hair='#c94f2a', hair_style='spiky', glasses='gold')]
def rich_extra(i, name=None):
    """More rich partygoers (pastel/white, gold, shades), each with its own hat/hair and height."""
    d = dict(EXTRA_RICH[i % len(EXTRA_RICH)]); sk = B.SKINS[(i * 3 + 1) % 5]
    return B.Blocky(name or f'richx{i}', 1.62 + (i * 0.07) % 0.3, skin=sk, shoes='#f2efe6', **d)

# ------------------------------------------------------------------------------------------ molten lava (splashes, the wrist flood)
def hot_lava_mat():
    """Freshly splashed molten lava: bright orange-yellow glow with darker cooling streaks (W.lava_mat on small blobs is
    mostly dark crust, so splashes read as rocks)."""
    if 'HotLava' in B._M: return B._M['HotLava']
    m = bpy.data.materials.new('HotLava'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.35
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], ramp.inputs['Fac']); e = ramp.color_ramp.elements
    e[0].position = 0.3; e[0].color = (*B.lin('#ffe27a'), 1); e[1].position = 0.72; e[1].color = (*B.lin('#c2300c'), 1)
    mid = e.new(0.5); mid.color = (*B.lin('#ff7a1a'), 1)
    L.new(ramp.outputs['Color'], p.inputs['Base Color']); L.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 3.2 * T.gain()
    T.add_haze(N, L, p); B._M['HotLava'] = m; return m

def recolor(prefix, m):
    for o in bpy.data.objects:
        if o.name.startswith(prefix) and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m)

def sea_level(keys, name='Lava'):
    """Key the lava sea's height (world z) for this shot only: keys [(f, z)]."""
    o = bpy.data.objects[name]
    for f, z in keys: o.location.z = z; o.keyframe_insert('location', index=2, frame=f)

def molten_pool(name, centre, radius, keys_z, f0, f1, flow=(0.0, 0.6), stretch=(1.0, 1.0)):
    """World-space disc of bright molten lava floating just over the sea around the wrist (the sea near the hand boils and
    glows). Soft noisy edge fades to the crusted sea (transparent). keys_z = [(f, z)]; texture flows `flow` m / frame."""
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0)
    o = T.mesh_obj(name, bm, None); o.location = (centre[0], centre[1], keys_z[0][1]); o.scale = (radius * stretch[0], radius * stretch[1], 1)
    m = bpy.data.materials.new(name + 'M'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs['Vector'])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    wob = N.new('ShaderNodeTexNoise'); wob.inputs['Scale'].default_value = 3.0; L.new(mp.outputs[0], wob.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(wob.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.5; L.new(ln.outputs['Value'], ad.inputs[2])
    edge = N.new('ShaderNodeMapRange'); L.new(ad.outputs[0], edge.inputs['Value']); edge.inputs['From Min'].default_value = 1.15; edge.inputs['From Max'].default_value = 0.7
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], nz.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 14.0; L.new(mp.outputs[0], vo.inputs['Vector'])
    cr = N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'], cr.inputs['Value']); cr.inputs['From Min'].default_value = 0.02; cr.inputs['From Max'].default_value = 0.12
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(cr.outputs[0], mul.inputs[0]); L.new(nz.outputs['Fac'], mul.inputs[1])
    ramp = N.new('ShaderNodeValToRGB'); L.new(mul.outputs[0], ramp.inputs['Fac']); e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*B.lin('#fff0a0'), 1); e[1].position = 0.75; e[1].color = (*B.lin('#5a160a'), 1)
    m1 = e.new(0.22); m1.color = (*B.lin('#ffb02e'), 1); m2 = e.new(0.45); m2.color = (*B.lin('#ff4a10'), 1)
    em = N.new('ShaderNodeEmission'); L.new(ramp.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 2.6 * T.gain()
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(edge.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m)
    o.visible_shadow = False
    for f, z in keys_z: o.location.z = z; o.keyframe_insert('location', index=2, frame=f)
    mp.inputs['Location'].default_value = (0, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f0)
    mp.inputs['Location'].default_value = (-flow[0] * (f1 - f0) / radius, -flow[1] * (f1 - f0) / radius, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f1)
    for fc in B._fcurves(nt.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    return o
