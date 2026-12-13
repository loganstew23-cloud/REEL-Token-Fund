"""Quarter-4 kit for 'Geeked Mervin at the airport' (shots 10-12), low-poly, built only from lowpoly.py (LP) + world.py (W).
   import kit_q4 as K
general : key_tf, key_vis, report (where world points land in frame), wpos (world position of an object at frame f).
gate    : plane_clear (same +2.6 m move as kit_q3: world.Plane's near wing tip pokes 0.5 m through the window wall),
          chair_row (extra hot-pink chair row), sit (LPChar seated on a chair, feet on the carpet), traveller extras
          (sun_hat, neck_pillow, pretzel, phone with a flash light), trash_bits (banana peel, fish skeleton, soda cup),
          glass_mat/glass_pane (one real glass pane in a window bay, as kit_q3), smudge.
shot 11 : streaks (wind lines that fly across the frame left -> right, looping), curved_arrow (big yellow bent arrow),
          windsock (striped sock on a pole) + sock_flap.
shot 12 : big_window (cut an oversized window seat hole into the fuselage with a boolean, frame ring that hugs the hull,
          a little lit cabin behind it with a pink seat), goose_shades (tiny pink sunglasses), goose_lei (flower lei).
Keys in 12 fps units. LP.finish() eases everything; hide_render keys are constant."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import lowpoly as LP
import world as W

rad = math.radians


# ================================================================================================ general
def key_tf(o, f, loc=None, rot=None, sc=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if sc is not None:
        o.scale = sc if hasattr(sc, '__len__') else (sc,) * 3; o.keyframe_insert('scale', frame=f)


def key_vis(o, f, show, recursive=True):
    for x in ([o] + (list(o.children_recursive) if recursive else [])):
        x.hide_render = not show; x.keyframe_insert('hide_render', frame=f)


def wpos(o, f=None):
    if f is not None: bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update(); return o.matrix_world.translation.copy()


def report(cam, pts, frames):
    """Debug: print where named world points land in the camera frame (x, y in 0..1)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    for f in frames:
        sc.frame_set(f); row = []
        for nm, p in pts.items():
            p = p() if callable(p) else p
            v = world_to_camera_view(sc, cam, Vector(p))
            ok = 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0
            row.append(f'{nm}=({v.x:.2f},{v.y:.2f}){"" if ok else "!OUT"}')
        print(f'[f{f}]', ' '.join(row))


# ================================================================================================ gate
def plane_clear(gt, dy=2.6):
    """world.Plane's near wing tip sits at y 6.48, 0.5 m INSIDE the window wall (y 7). Move the plane back +Y by dy
    (same value as kit_q3, so shots 9-12 match)."""
    gt['plane'].root.location.y += dy


def chair_row(name, x0, y, n, dx=0.75, rot_z=0.0):
    """Row of hot-pink plastic chairs on a grey bench rail, facing -Y (rot_z turns the row). Returns seat-top points."""
    root = LP.empty(name, (x0, y, 0), None, (0, 0, rad(rot_z)))
    Ch = LP.mat('PinkChair', W.PINK, floor=0.3); Leg = LP.mat('ChairLeg', '#5a5f66')
    seats = []
    for k in range(n):
        x = k * dx
        LP.box(f'{name}_seat{k}', (0.62, 0.55, 0.08), (x, 0, 0.48), Ch, root)
        LP.box(f'{name}_back{k}', (0.62, 0.08, 0.6), (x, 0.28, 0.8), Ch, root)
        seats.append(k)
    LP.box(f'{name}_bench', ((n - 1) * dx + 0.4, 0.12, 0.08), ((n - 1) * dx / 2, 0, 0.3), Leg, root)
    for x in (-0.1, (n - 1) * dx + 0.1):
        LP.box(f'{name}_leg{x:.1f}', (0.08, 0.4, 0.3), (x, 0, 0.15), Leg, root)
    bpy.context.view_layer.update()
    M = root.matrix_world
    return [M @ Vector((k * dx, 0.02, 0.52)) for k in range(n)]


def sit(c, seat, rot_z, f, turn=0.0, nod=0.0, tilt=0.0, lean=0.0, arms=None, expr='neutral', look=None, eyes=None):
    """LPChar sitting on a chair seat point (hips on the seat, shins down, feet on the carpet). Keys at f."""
    c.place(seat, rot_z); c.hips.location.z = 0.0
    c.root.location.z = seat.z + 0.07 - 0.0
    # thigh tilts down so the sole reaches the floor: knee height = shin + foot
    th = -c.leg['L'][1].location.z; sn = -c.leg['L'][2].location.z
    drop = max(0.0, (seat.z + 0.07) - (sn + 0.07))
    a = math.degrees(math.asin(min(1.0, drop / th))) if th > 0 else 0
    fwd = 90 - a
    c.pose(lean=lean, nod=nod, turn=turn, tilt=tilt, arms=arms or {'L': (35, 10, 60), 'R': (35, 10, 60)},
           legs={'L': (fwd, 4, fwd), 'R': (fwd, 4, fwd)})
    c.expr(expr, eyes=eyes)
    if look: c.look_at(*look)
    c.key(f)


def sun_hat(c, rgb='#ffd84a'):
    h = LP.empty(f'{c.name}_sunhat', (0, 0, c.head_r * 1.75), c.head, (rad(-6), 0, 0))
    LP.cyl(f'{c.name}_brim', c.head_r * 2.1, c.head_r * 2.1, 0.03, (0, 0, 0), LP.mat('StrawHat', rgb, LP.pix_noise('straw', 8, 0.75, 1.0), 4), seg=10, parent=h)
    LP.cyl(f'{c.name}_crown', c.head_r * 0.85, c.head_r * 0.75, 0.16, (0, 0, 0.08), LP.mat('StrawHat', rgb), seg=8, parent=h)
    LP.cyl(f'{c.name}_band', c.head_r * 0.87, c.head_r * 0.87, 0.04, (0, 0, 0.03), LP.mat('HatBand', W.PINK), seg=8, parent=h)
    return h


def neck_pillow(c, rgb='#3fd0ff'):
    M = LP.mat('NeckPillow', rgb, LP.pix_noise('np', 8, 0.8, 1.0), 4)
    for k in range(7):
        a = rad(-150 + k * 50)
        LP.ball(f'{c.name}_pil{k}', 0.07, (math.sin(a) * 0.12, math.cos(a) * 0.1, 0.03), M, c.neck, (1, 1, 0.9), seg=6, ring=4)


def pretzel(name, parent, loc=(0, 0, -0.1), s=1.0):
    """Giant brown pretzel (three loops) held in a mitten."""
    root = LP.empty(name, loc, parent, (rad(90), 0, 0))
    M = LP.mat('Pretzel', '#a8612a', LP.pix_noise('prz', 8, 0.7, 1.0), 4, floor=0.25)
    for k, (x, z, r) in enumerate(((-0.1, 0.05, 0.11), (0.1, 0.05, 0.11), (0, -0.1, 0.12))):
        for j in range(8):
            a = j / 8 * 2 * math.pi
            LP.ball(f'{name}_b{k}{j}', 0.035 * s, ((x + math.cos(a) * r) * s, 0, (z + math.sin(a) * r) * s), M, root, seg=5, ring=4)
    for j in range(5):   # salt
        LP.box(f'{name}_salt{j}', (0.02, 0.02, 0.02), (((j - 2) * 0.06) * s, -0.04 * s, 0.1 * s), LP.mat('Salt', '#ffffff', floor=0.6), root)
    return root


def phone(name, parent, loc=(0, -0.02, -0.12)):
    """Phone held up filming: black slab, glowing screen towards the holder, a white flash on the back."""
    p = LP.box(name, (0.09, 0.012, 0.17), loc, LP.mat('PhoneBlack', '#15161c'), parent)
    LP.box(f'{name}_scr', (0.078, 0.004, 0.15), (0, 0.008, 0), LP.glow_mat('PhoneScreen', '#7fd8ff', 1.4), p)
    fl = LP.ball(f'{name}_flash', 0.012, (0.025, -0.009, 0.065), LP.glow_mat('Flash', '#ffffff', 8.0), p, seg=5, ring=3)
    return p, fl


def trash_bits(name, loc):
    """Things that fly out of the trash can: banana peel, fish skeleton, soda cup with straw. Returns dict of roots."""
    o = Vector(loc); out = {}
    Y = LP.mat('Banana', '#ffd21f', LP.pix_noise('ban', 8, 0.8, 1.0), 4, floor=0.3)
    b = LP.empty(f'{name}_banana', o); out['banana'] = b
    for k, a in enumerate((0, 120, 240)):
        p = LP.empty(f'{name}_bpiv{k}', (0, 0, 0.06), b, (rad(70), 0, rad(a)))
        LP.cyl(f'{name}_peel{k}', 0.035, 0.015, 0.2, (0, 0, 0.1), Y, seg=4, parent=p).scale = (1, 0.35, 1)
    LP.cyl(f'{name}_bstem', 0.03, 0.02, 0.08, (0, 0, 0.06), Y, seg=5, parent=b)
    f = LP.empty(f'{name}_fish', o); out['fish'] = f
    Bn = LP.mat('FishBone', '#f1eee2', floor=0.4)
    LP.box(f'{name}_spine', (0.36, 0.02, 0.02), (0, 0, 0), Bn, f)
    for k in range(5):
        LP.box(f'{name}_rib{k}', (0.015, 0.015, 0.12), (-0.12 + k * 0.05, 0, 0), Bn, f)
    LP.ball(f'{name}_skull', 0.06, (0.22, 0, 0), Bn, f, (1.2, 0.4, 0.9), seg=6, ring=4)
    LP.poly(f'{name}_tail', [(-0.18, 0, 0), (-0.3, 0, 0.08), (-0.3, 0, -0.08)], [(0, 1, 2)], Bn, f, solid=0.015)
    c = LP.empty(f'{name}_cup', o); out['cup'] = c
    LP.cyl(f'{name}_cupm', 0.06, 0.08, 0.2, (0, 0, 0.1), LP.mat('Cup', W.PINK, LP.pix_stripes('cupst', '#ff4fa3', '#fbfbf4', 8, 1, 2), 3), seg=7, parent=c)
    LP.cyl(f'{name}_straw', 0.01, 0.01, 0.2, (0.02, 0, 0.25), LP.mat('Straw', W.LIME), seg=4, parent=c, rot=(0, rad(15), 0))
    return out


def toss(o, f0, f1, p0, p1, h=1.0, spin=(0, 0, 720), n=6, land_rot=None):
    """Throw o in an arc from p0 (f0) to p1 (f1), spinning; then it rests."""
    p0, p1 = Vector(p0), Vector(p1)
    for i in range(n + 1):
        t = i / n; f = f0 + (f1 - f0) * t
        p = p0.lerp(p1, t) + Vector((0, 0, 4 * h * t * (1 - t)))
        r = Vector(spin) * t if i < n or land_rot is None else Vector(land_rot)
        key_tf(o, f, loc=p, rot=tuple(rad(x) for x in r))


def glass_mat(name='Q4Glass', rgb=(0.75, 0.9, 1.0), alpha=0.14):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.05; gl.inputs['Color'].default_value = (*rgb, 1)
    tr.inputs['Color'].default_value = (0.95, 0.98, 1.0, 1)
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
    L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    try: m.blend_method = 'BLEND'
    except Exception: pass
    return m


def glass_pane(name, x0, x1, y, z0, z1):
    g = LP.box(name, (x1 - x0, 0.02, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), glass_mat())
    G = LP.glow_mat('Glare', '#f4fbff', 0.6)
    for k, (dx, dz, w) in enumerate(((-0.4, 0.38, 0.025), (-0.33, 0.33, 0.012), (0.4, -0.36, 0.02))):
        s = LP.box(f'{name}_glare{k}', (w * (x1 - x0), 0.004, (z1 - z0) * 0.22), (dx * (x1 - x0), 0.014, dz * (z1 - z0)), G, g)
        s.rotation_euler = (0, rad(35), 0)
    return g


def smudge(name, loc, size=(0.16, 0.12), rgb='#cfc6b4'):
    o = LP.cyl(name, 0.5, 0.5, 0.003, loc, LP.glow_mat('Smudge', rgb, 0.3), seg=7, rot=(rad(90), 0, 0))
    o.scale = (size[0], size[1], 1); return o


# ================================================================================================ shot 11
def streaks(name, centre, right, up, fwd, frames, n=16, seed=5, span=(14.0, 10.0), depth=(-3.0, 6.0), speed=1.6, length=(1.2, 3.0)):
    """Wind lines: thin light-grey bars flying along `right` (screen left -> right) through a box around centre
    (span = width along right, height along up; depth along fwd). Each loops; the jump back happens between frames."""
    r = random.Random(seed); right, up, fwd = Vector(right).normalized(), Vector(up).normalized(), Vector(fwd).normalized()
    G = LP.glow_mat('WindLine', '#eef2f4', 1.1)
    rot = Matrix((right, up, fwd)).transposed().to_euler()
    objs = []
    for i in range(n):
        L = r.uniform(*length); th = r.uniform(0.025, 0.05)
        o = LP.box(f'{name}{i}', (L, th, th), (0, 0, 0), G); o.rotation_euler = rot; LP.LINEAR.add(o.name)
        v = r.uniform(0.25, 1.0) * up * span[1] * 0.5 * r.choice((-1, 1)) + fwd * r.uniform(*depth)
        x0 = -span[0] * 0.5 - L; x1 = span[0] * 0.5 + L; per = (x1 - x0) / (speed * r.uniform(0.8, 1.25))
        ph = r.uniform(0, per); f = 1 - ph
        while f < frames + per:
            a = Vector(centre) + v + right * x0; b = Vector(centre) + v + right * x1
            o.location = a; o.keyframe_insert('location', frame=f + 0.02)
            o.location = b; o.keyframe_insert('location', frame=f + per)
            f += per
        objs.append(o)
    return objs


def _arc_mesh(name, radius, a0, a1, width, head, m, parent, y=0.0, thick=0.08, n=10, ext=0.0):
    bm = bmesh.new(); top, bot = [], []
    a0e = a0 - (ext * 57.3 / radius) * (1 if a1 > a0 else -1)
    for i in range(n + 1):
        a = rad(a0e + (a1 - a0e) * i / n)
        for lst, rr in ((top, radius + width / 2), (bot, radius - width / 2)):
            lst.append(bm.verts.new((math.cos(a) * rr, y, math.sin(a) * rr)))
    for i in range(n): bm.faces.new([bot[i], bot[i + 1], top[i + 1], top[i]])
    a = rad(a1); d = 1 if a1 > a0 else -1; t = Vector((-math.sin(a) * d, 0, math.cos(a) * d))
    c = Vector((math.cos(a), 0, math.sin(a))); yy = Vector((0, y, 0))
    bm.faces.new([bm.verts.new(c * (radius + head * 0.6) + yy), bm.verts.new(c * (radius - head * 0.6) + yy), bm.verts.new(c * radius + t * head + yy)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = LP._obj(name, bm, m, parent)
    s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    return o


def curved_arrow(name, centre, radius, a0, a1, width=0.35, thick=0.08, head=0.8, rgb='#ffd21f', parent=None, rot=(0, 0, 0), n=10):
    """Fat curved arrow in the local XZ plane (faces -Y): an arc of the circle (centre, radius) from angle a0 to a1 (deg,
    0 = +X, 90 = +Z) with a triangle head at a1, on a dark-brown rim so it reads on the sky. Pivot at centre."""
    root = LP.empty(name, centre, parent, rot)
    _arc_mesh(f'{name}_m', radius, a0, a1, width, head, LP.glow_mat('ArrowYellow', rgb, 1.6), root, 0.0, thick, n)
    _arc_mesh(f'{name}_rim', radius, a0, a1 + (0.12 * 57.3 / radius) * (1 if a1 > a0 else -1), width + 0.16, head + 0.25,
              LP.mat('ArrowRim', '#6a3c00', floor=0.4), root, 0.07, thick, n, ext=0.08)
    return root


def windsock(name, loc, n=4, rot_z=0.0):
    """Orange-and-white striped windsock on a grey pole (pole 4 m). Returns the sock segment pivots (root first)."""
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    LP.cyl(f'{name}_pole', 0.06, 0.05, 4.0, (0, 0, 2.0), LP.mat('Rod', '#6a6e76'), seg=5, parent=root)
    piv = []; par = LP.empty(f'{name}_p0', (0, 0, 3.9), root); piv.append(par)
    cols = [W.ORANGE, '#f4f1e8']
    for k in range(n):
        r0 = 0.32 - k * 0.05; r1 = r0 - 0.05
        LP.cyl(f'{name}_s{k}', r0, r1, 0.55, (0.275, 0, 0), LP.mat(f'Sock{k % 2}', cols[k % 2], floor=0.35), seg=7, parent=par, rot=(0, rad(90), 0))
        if k < n - 1:
            par = LP.empty(f'{name}_p{k + 1}', (0.55, 0, 0), par); piv.append(par)
    return piv


def sock_flap(piv, frames, amp=14.0, period=5.0, droop=6.0, seed=2):
    r = random.Random(seed)
    for f in range(1, frames + 1, 2):
        g = 1.0 + 0.4 * math.sin(f * 0.31)
        for k, p in enumerate(piv):
            a = amp * g * math.sin(f / period * 2 * math.pi - k * 0.9) + r.uniform(-2, 2)
            p.rotation_euler = (rad(a * 0.4), rad(droop * (k + 1) * 0.5 - 2), rad(a)); p.keyframe_insert('rotation_euler', frame=f)


# ================================================================================================ shot 12
def big_window(plane, k=2, w=0.9, h=1.2, zc=0.55):
    """Oversized 'your window seat' window on the near (-Y) side at window slot k: boolean hole through the hull, a teal
    frame ring hugging the hull (ray-cast), an inner reveal, and a small lit cabin behind it (pink seat, back wall).
    Returns dict(centre (local), cabin (empty, local frame of the plane root), light)."""
    root = plane.root; nm = plane.name
    L = 28.0; R = 1.9; x = -L / 2 + 5 + k * 1.15
    old = bpy.data.objects.get(f'{nm}_win-1_{k}')
    if old: bpy.data.objects.remove(old, do_unlink=True)
    # cutter
    cut = LP.cyl(f'{nm}_cut', 0.5, 0.5, 5.2, (x, 0.0, zc), LP.mat('Cut', '#000000'), seg=12, parent=root, rot=(rad(90), 0, 0))
    cut.scale = (w, h, 1); cut.display_type = 'WIRE'
    # NOT hide_render: a render-hidden operand drops out of the render depsgraph and the hole vanishes; make it ray-invisible
    for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'):
        setattr(cut, a, False)
    body = bpy.data.objects[f'{nm}_body']
    mod = body.modifiers.new('hole', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = cut
    try: mod.solver = 'EXACT'
    except Exception: pass
    bpy.context.view_layer.update()
    # frame ring: ray-cast onto the hull (local space of the root; plane at rest)
    Mw = root.matrix_world; Mi = Mw.inverted()
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    body.hide_render = False
    bm = bmesh.new(); outer, inner = [], []
    N = 16
    # temporarily disable the boolean so rays hit the full hull
    mod.show_viewport = False; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    def hit(lx, lz):
        o = Mw @ Vector((lx, -R - 2.0, lz)); d = (Mw.to_3x3() @ Vector((0, 1, 0))).normalized()
        ok, loc, nrm, idx, ob, mm = sc.ray_cast(dg, o, d)
        if ok and ob.name == body.name: return Mi @ loc
        return Vector((lx, -math.sqrt(max(0.01, R * R - lz * lz)), lz))
    for i in range(N):
        a = 2 * math.pi * i / N
        for lst, s in ((outer, 1.22), (inner, 1.0)):
            lx = x + math.cos(a) * w / 2 * s; lz = zc + math.sin(a) * h / 2 * s
            p = hit(lx, lz) + Vector((0, -0.04, 0))
            lst.append(bm.verts.new(p))
    mod.show_viewport = True; bpy.context.view_layer.update()
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new([inner[i], inner[j], outer[j], outer[i]])
    # reveal: inner ring pushed into the hull
    deep = [bm.verts.new(v.co + Vector((0, 0.35, 0))) for v in inner]
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new([inner[j], inner[i], deep[i], deep[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ring = LP._obj(f'{nm}_bigwinRing', bm, LP.mat('WinRing', W.TEAL, floor=0.35), root)
    sm = ring.modifiers.new('t', 'SOLIDIFY'); sm.thickness = 0.04; sm.offset = 0
    # cabin behind the hole
    cab = LP.empty(f'{nm}_cabin', (x, -R + 0.9, zc), root)
    Wh = LP.mat('CabinWall', '#6fb6e8', LP.pix_stripes('cabst', '#6fb6e8', '#8fd0f4', 8, 1, 2), 3, floor=0.3)
    LP.box(f'{nm}_cabBack', (2.6, 0.1, 2.2), (0, 1.2, 0.1), Wh, cab)
    LP.box(f'{nm}_cabFloor', (2.4, 1.6, 0.1), (0, 0.6, -1.25), LP.mat('CabCarpet', '#3a4a8a', LP.pix_noise('cc', 8, 0.8, 1.0), 2), cab)
    S = LP.mat('SeatPink', W.PINK, LP.pix_noise('sp', 8, 0.85, 1.0), 3, floor=0.3)
    LP.box(f'{nm}_seatCush', (0.75, 0.6, 0.16), (0, 0.15, -0.72), S, cab)
    LP.box(f'{nm}_seatBack', (0.75, 0.18, 1.2), (0, 0.5, -0.1), S, cab)
    LP.box(f'{nm}_seatHead', (0.55, 0.2, 0.25), (0, 0.48, 0.55), LP.mat('Headrest', '#fbfbf4', floor=0.4), cab)
    LP.box(f'{nm}_seatArm', (0.1, 0.55, 0.08), (0.42, 0.15, -0.45), LP.mat('SeatArm', '#5a5f66'), cab)
    lt = LP.point(f'{nm}_cabLight', (0, -0.5, 0.6), 60, (1.0, 0.9, 0.75), 0.2); lt.parent = cab; lt.location = (0, -0.3, 0.7)
    return dict(centre=Vector((x, -R, zc)), cabin=cab, light=lt)


def goose_shades(g, rgb='#ff4fa3'):
    """Tiny pink star-ish sunglasses on the goose's face (dark lenses + frame + arms). Parented to the head."""
    s = g.s; hd = g.head
    F = LP.mat('ShadeFrame', rgb, floor=0.45); Ln = LP.mat('ShadeLens', '#101018', metal=0.2, rough=0.15, spec=0.8)
    root = LP.empty(f'{g.name}_shades', (0, -0.085 * s, 0.065 * s), hd)
    for sx in (1, -1):
        LP.cyl(f'{g.name}_lensF{sx}', 0.042 * s, 0.042 * s, 0.012 * s, (sx * 0.045 * s, 0, 0), F, seg=6, parent=root, rot=(rad(90), 0, 0))
        LP.cyl(f'{g.name}_lens{sx}', 0.034 * s, 0.034 * s, 0.016 * s, (sx * 0.045 * s, -0.003 * s, 0), Ln, seg=6, parent=root, rot=(rad(90), 0, 0))
        LP.box(f'{g.name}_arm{sx}', (0.008 * s, 0.09 * s, 0.01 * s), (sx * 0.083 * s, 0.045 * s, 0.005 * s), F, root)
    LP.box(f'{g.name}_bridge', (0.03 * s, 0.01 * s, 0.01 * s), (0, 0, 0.015 * s), F, root)
    return root


def goose_lei(g):
    """Flower lei around the goose's neck base: a ring of pink/yellow/orange/white blossoms."""
    s = g.s; cols = [W.PINK, '#ffd21f', W.ORANGE, '#ffffff', '#c86bff']
    root = LP.empty(f'{g.name}_lei', (0, 0.0, 0.02 * s), g.neck, (rad(25), 0, 0))
    for k in range(12):
        a = 2 * math.pi * k / 12
        LP.ball(f'{g.name}_lei{k}', 0.032 * s, (math.cos(a) * 0.1 * s, math.sin(a) * 0.09 * s, 0), LP.mat(f'Lei{k % 5}', cols[k % 5], floor=0.45),
                root, seg=5, ring=4)
    return root


def bend_up(plane, f, deg):
    """world.Plane.bend sends BOTH wing tips DOWN for +deg (its docstring says up: a = deg * k * -sy rotates the -Y wing
    towards -Z and the +Y wing towards -Z too). This keys the bend so +deg really lifts the tips."""
    plane.bend(f, -deg)


def smooth_wing(plane, sy=1, n=16):
    """Replace one of world.Plane's 5-box wings (stair-stepped when seen up close) with ONE smooth tapered wing mesh
    (+ engine + winglet in the same mesh) bent by a SimpleDeform BEND modifier, like a diving board. The originals of
    that side are hidden. Returns (obj, mod); key the bend with wing_bend(). Use only in shots where the wing is close."""
    nm = plane.name; pv = plane.wing[sy][0]
    for o in list(pv.children_recursive):
        if o.type == 'MESH': o.hide_render = True; o.hide_viewport = True
    bm = bmesh.new(); L = 16.0
    rows = []
    for i in range(n + 1):
        y = L * i / n; c = 4.2 - 2.4 * y / L; xc = -y / 3.2 * 0.95; th = 0.3 - 0.14 * y / L
        rows.append([bm.verts.new((xc + c / 2, sy * y, th / 2)), bm.verts.new((xc - c / 2, sy * y, th / 2)),
                     bm.verts.new((xc - c / 2, sy * y, -th / 2)), bm.verts.new((xc + c / 2, sy * y, -th / 2))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4): bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
    bm.faces.new(rows[0]); bm.faces.new(list(reversed(rows[-1])))
    # winglet at the tip (teal is applied via a second material slot)
    yt = sy * L; xt = -L / 3.2 * 0.95
    wl = [bm.verts.new(p) for p in ((xt + 0.7, yt, 0.0), (xt - 0.7, yt, 0.0), (xt - 0.7, yt + sy * 0.15, 1.6), (xt - 0.2, yt + sy * 0.15, 1.6))]
    f = bm.faces.new(wl); f.material_index = 1
    # engine pod under the wing
    eb = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.85, radius2=0.75, depth=2.8)['verts']
    bmesh.ops.rotate(bm, verts=eb, cent=(0, 0, 0), matrix=Matrix.Rotation(rad(90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=eb, vec=Vector((0.3, sy * 4.8, -0.85)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = LP._obj(f'{nm}_smoothWing{sy}', bm, bpy.data.materials.get('PlaneWhite'), pv)
    o.data.materials.append(bpy.data.materials.get('PlaneTeal'))
    sm = o.modifiers.new('slab', 'SOLIDIFY'); sm.thickness = 0.0
    o.modifiers.remove(sm)
    # SimpleDeform BEND about local Z curls the local X extent in the local XY plane: give it an origin whose X = span
    # (+Y*sy), Y = up, Z = chord axis, so the wing curls up/down along its span from the root.
    org = LP.empty(f'{nm}_bendOrg{sy}', (0, 0, 0), pv)
    org.rotation_euler = Matrix((Vector((0, sy, 0)), Vector((0, 0, 1)), Vector((sy, 0, 0)))).transposed().to_euler()
    mod = o.modifiers.new('bend', 'SIMPLE_DEFORM'); mod.deform_method = 'BEND'; mod.deform_axis = 'Z'; mod.origin = org; mod.angle = 0.0
    return o, mod


def wing_bend(mod, f, deg, sign=1.0):
    mod.angle = rad(deg) * sign; mod.id_data.keyframe_insert(f'modifiers["{mod.name}"].angle', frame=f)
