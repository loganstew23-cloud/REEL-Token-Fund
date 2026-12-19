"""Part 2 world for 'Taller Every Month': Part 1's world.py (same town, house, school, cast) + what Part 2 adds.   import world2 as W2

    import world2 as W2; W = W2.W      # W = Part 1 world (town, hero_house, school, downtown, cast, props), unchanged
Everything of Part 1 is still at the same spot (see ../../taller-every-month/blender/world.py docstring). Part 2 adds:
  W2.giant(h, name='hero')   the narrator at any height h (m): Part 1 look + skin at wrists/ankles (clothes outgrown).
                             Heights: 10 m (shot 1), 12 m (2-9: the house ridge, z 5.4, reaches his belly), 14 m (10-17, night).
  W2.night()                 night sky + moon + soft blue fill (call INSTEAD of W.sky, before any material). Lamps: W2.lamp_glow().
  W2.mountains(breather=True) low-poly range far north (y 380..700) seen behind the town and the back yard. The middle one is
                             the BREATHER: a sleeping giant under rock/grass/trees, head at x -60 y 470 facing -Y.
                             H['breather'] (root; breathe with W2.breathe(f0, f1)), H['eye_lid_L'] / H['eye_lid_R'] (scale z 1 -> 0.08 opens
                             the eye), H['eye_L'] / H['eye_R'] (yellow glowing irises, hidden behind the lids until they open).
  W2.scientist()             lab coat (long white coat with tails), wild white hair, black glasses, 1.78 m.
  W2.boy30(h)                the boy from thirty years ago (flashback): buzz-cut brown hair, green-white striped tee, light jeans, red sneakers.
  W2.cat(name)               orange blocky cat (0.5 m long), H[name] = root, tail empty H[name+'_tail'].
  W2.van(name, loc, rot_z)   black van, glowing headlights (front = -Y before rot_z).
  W2.helicopter(name, loc, rot_z)  white-red news helicopter, the number 7 on both doors; spin its rotors with W2.spin(name, f0, f1).
  W2.wheelbarrow(name, loc, rot_z) + W2.pancakes(name, n, parent, z0)   (a tower of pancakes with butter + syrup).
  W2.tape_measure(name, length)  yellow tape with a foot tick every 0.3 m and a number every 10 ft (numbers allowed), case at its end.
  W2.classroom(o=(0,-400,0))  classroom 9 x 7 x 3.2 m: WEST wall has two big windows (H['class_win'] centre), desks + kids, teacher,
                             green board (no writing). Outside the west window: lawn + sky, so a giant eye can fill it from outside.
  W2.old_photo(name)         an old square photo (0.20 m, white border) of a giant boy beside a small house, sepia (prop for shot 12).
  W2.lean()                  render-cost fix: non-glow materials stop being sampled as lights (cuts ~25 %); call just before render.
Flashback (shot 13): render in normal colours; the lead turns those frames sepia in post.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector
P1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'taller-every-month', 'blender')
sys.path.append(os.path.abspath(P1))   # append, not insert: Part 1 has its own kit_q1..q4.py
import world as W
T, B, M, H = W.T, W.B, W.M, W.H
rad = math.radians

# ==================================================================================== CAST
def giant(h, name='hero'):
    """The narrator at height h (m): Part 1 hero (orange hoodie...) with skin showing at wrists and ankles."""
    old = W.hero_h
    W.hero_h = lambda m: h
    try: c = W.hero(18, name)
    finally: W.hero_h = old
    c.month = None; return c

def scientist(name='sci'):
    """SCIENTIST: long white lab coat with tails, grey trousers, wild white hair, black glasses, 1.78 m."""
    c = B.Blocky(name, 1.78, shirt='#f4f4f0', pants='#55585e', skin='#f0c9a0', shoes='#2b2b2b', hair='#eeeeee', hair_style='messy',
                 glasses='black', tie='#2e86de')
    U = c.U; Mc = M('LabCoat', '#f4f4f0', rough=0.6)
    for sd, s in (('L', 1), ('R', -1)):           # coat tails hang from the hips, ride on the thighs
        B.rbox(f'{name}.tail{sd}', (1.02 * U, 1.08 * U, 1.0 * U), (0, 0, -0.42 * U), Mc, c.hip[sd], 0.05 * U)
    B.rbox(f'{name}.pen', (0.08 * U, 0.08 * U, 0.4 * U), (0.55 * U, -0.53 * U, 1.55 * U), M('PenBlue', '#2e86de'), c.pelvis, 0.02 * U)
    return c

def boy30(h, name='boy30'):
    """The boy from thirty years ago: buzz-cut brown hair, green-and-white striped tee, light-blue jeans, red sneakers."""
    c = B.Blocky(name, h, shirt='#2f9e5b', pants='#7fa7d6', skin='#e7b68c', shoes='#d63031', hair='#5a3a22', hair_style='short')
    U = c.U; Mw = M('StripeW', '#f7f7f2')
    for k in range(3):
        B.rbox(f'{name}.stripe{k}', (2.04 * U, 1.04 * U, 0.16 * U), (0, 0, (0.5 + 0.5 * k) * U), Mw, c.pelvis, 0.03 * U)
    return c

def cat(name='cat', loc=(0, 0, 0), rot_z=0):
    """Orange blocky cat, 0.5 m long, facing -Y. H[name] root, H[name+'_tail'] tail pivot."""
    r = B.empty(name, loc, rot=(0, 0, rad(rot_z))); H[name] = r
    O = M('CatOrange', '#f39c32', rough=0.7); Wt = M('CatWhite', '#fff4e6'); K = M('CatEye', '#1b1b1b', rough=0.2)
    B.rbox(name + '_body', (0.24, 0.42, 0.22), (0, 0, 0.24), O, r, 0.05)
    B.rbox(name + '_belly', (0.2, 0.3, 0.04), (0, 0, 0.13), Wt, r, 0.02)
    hd = B.empty(name + '_neck', (0, -0.22, 0.34), r)
    B.rbox(name + '_head', (0.24, 0.2, 0.2), (0, -0.06, 0.04), O, hd, 0.05)
    B.rbox(name + '_muzzle', (0.12, 0.04, 0.07), (0, -0.17, 0.0), Wt, hd, 0.02)
    for s in (1, -1):
        bm = bmesh.new(); vv = [bm.verts.new(p) for p in [(s * 0.04, -0.06, 0.13), (s * 0.11, -0.06, 0.13), (s * 0.09, -0.06, 0.22)]]
        bm.faces.new(vv); e = T.mesh_obj(f'{name}_ear{s}', bm, O); e.modifiers.new('s', 'SOLIDIFY').thickness = 0.04; e.parent = hd
        B.rbox(f'{name}_eye{s}', (0.04, 0.02, 0.06), (s * 0.06, -0.165, 0.06), K, hd, 0.01)
    for sx in (1, -1):
        for sy in (1, -1):
            B.rbox(f'{name}_leg{sx}{sy}', (0.07, 0.07, 0.14), (sx * 0.08, sy * 0.15, 0.07), O, r, 0.02)
    tl = B.empty(name + '_tail', (0, 0.2, 0.3), r); H[name + '_tail'] = tl
    T.tube(name + '_tailtube', [(0, 0, 0), (0, 0.08, 0.1), (0, 0.06, 0.24), (0, 0.0, 0.3)], 0.03, O, tl)
    return r

def van(name, loc, rot_z=0):
    """Black van, 5.2 x 2.1 x 2.3 m, front at -Y before rot_z, headlights glow. Returns root."""
    r = B.empty(name, loc, rot=(0, 0, rad(rot_z))); H[name] = r
    Kb = M('VanBlack', '#15161a', rough=0.25, metal=0.3); Gl = M('VanGlass', '#0b0c10', rough=0.05, metal=0.4)
    B.rbox(name + '_body', (2.1, 5.2, 1.8), (0, 0, 1.25), Kb, r, 0.12)
    B.rbox(name + '_hood', (2.06, 1.0, 0.9), (0, -2.9, 0.8), Kb, r, 0.12)
    B.rbox(name + '_ws', (1.9, 0.08, 0.75), (0, -2.55, 1.65), Gl, r, 0.05, rot=(rad(-20), 0, 0))
    for s in (1, -1):
        B.rbox(f'{name}_win{s}', (0.06, 1.2, 0.6), (s * 1.06, -1.7, 1.7), Gl, r, 0.03)
        B.rbox(f'{name}_hl{s}', (0.4, 0.06, 0.2), (s * 0.7, -3.42, 0.95), B.glow('VanLight', '#fff6d8', 8.0), r, 0.03)
        for y in (-2.4, 1.6):
            T.cyl(f'{name}_wh{s}{y}', 0.42, 0.42, 0.3, (s * 1.0, y, 0.42), M('Tyre', '#111111', rough=0.9), rot=(0, rad(90), 0)).parent = r
    B.rbox(name + '_grille', (1.4, 0.06, 0.35), (0, -3.42, 0.6), M('Grille', '#2c2c2c', metal=0.5), r, 0.03)
    return r

def helicopter(name='heli', loc=(0, 0, 20), rot_z=0):
    """News helicopter (white body, red stripe, 7 on both doors), nose at -Y before rot_z. Rotor empties H[name+'_rot'], H[name+'_trot']."""
    r = B.empty(name, loc, rot=(0, 0, rad(rot_z))); H[name] = r
    Wh = M('HeliWhite', '#f5f6f8', rough=0.3); Rd = M('HeliRed', '#d63031', rough=0.4); Gl = M('HeliGlass', '#2a4a6a', rough=0.05, metal=0.3)
    Dk = M('HeliDark', '#2b2d33', rough=0.5)
    T.sphere(name + '_cab', 1.0, (0, 0, 0), Wh, scale=(1.0, 1.6, 0.95)).parent = r
    T.sphere(name + '_glass', 0.85, (0, -0.75, 0.15), Gl, scale=(0.95, 0.9, 0.8)).parent = r
    B.rbox(name + '_stripe', (2.02, 2.4, 0.22), (0, 0.2, -0.25), Rd, r, 0.06)
    T.tube(name + '_boom', [(0, 1.3, 0.2), (0, 3.5, 0.45), (0, 4.6, 0.55)], 0.2, Wh, r)
    B.rbox(name + '_fin', (0.1, 0.6, 0.9), (0, 4.6, 0.9), Rd, r, 0.03)
    for s in (1, -1):
        T.tube(f'{name}_skid{s}', [(s * 0.7, -1.2, -1.15), (s * 0.7, 1.2, -1.15)], 0.06, Dk, r)
        for y in (-0.6, 0.6): T.tube(f'{name}_strut{s}{y}', [(s * 0.55, y, -0.7), (s * 0.7, y, -1.15)], 0.05, Dk, r)
        W.text(f'{name}_num{s}', '7', (s * 1.0, 0.25, 0.25), (90, 0, s * 90), 0.7, Rd, r, extrude=0.02)
    T.cyl(name + '_mast', 0.12, 0.12, 0.4, (0, 0.1, 1.05), Dk).parent = r
    rot = B.empty(name + '_rot', (0, 0.1, 1.25), r); H[name + '_rot'] = rot
    for a in (0, 90):
        B.rbox(f'{name}_blade{a}', (0.22, 7.0, 0.05), (0, 0, 0), Dk, rot, 0.02, rot=(0, 0, rad(a + 45)))
    tr = B.empty(name + '_trot', (0.18, 4.6, 0.75), r); H[name + '_trot'] = tr
    B.rbox(name + '_tblade', (0.04, 1.2, 0.12), (0, 0, 0), Dk, tr, 0.01)
    return r

def spin(name, f0, f1, rps=4.0):
    """Spin the main and tail rotors at a steady rate (keys in 12 fps units). Motion blur makes them read."""
    for k, ax in ((name + '_rot', 2), (name + '_trot', 0)):
        o = H[k]; n = (f1 - f0) / 12.0 * rps * 360
        o.rotation_euler[ax] = 0; o.keyframe_insert('rotation_euler', index=ax, frame=f0)
        o.rotation_euler[ax] = rad(n); o.keyframe_insert('rotation_euler', index=ax, frame=f1)
        for fc in B._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    # B.finish() eases every key; re-run lin_after_finish(name) after B.finish()

def lin_after_finish(name):
    for k in (name + '_rot', name + '_trot'):
        for fc in B._fcurves(H[k].animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

def wheelbarrow(name, loc, rot_z=0):
    """Green wheelbarrow, wheel at -Y, handles at +Y (before rot_z). Tray top z 0.75. Returns root; H[name+'_tray'] = tray empty."""
    r = B.empty(name, loc, rot=(0, 0, rad(rot_z))); H[name] = r
    G = M('BarrowGreen', '#27ae60', rough=0.4, metal=0.2); Dk = M('BarrowDark', '#2b2b2b', rough=0.6)
    bm = bmesh.new()
    t0 = [(-0.35, -0.45, 0.35), (0.35, -0.45, 0.35), (0.35, 0.45, 0.35), (-0.35, 0.45, 0.35)]
    t1 = [(-0.5, -0.7, 0.75), (0.5, -0.7, 0.75), (0.5, 0.6, 0.75), (-0.5, 0.6, 0.75)]
    v0 = [bm.verts.new(p) for p in t0]; v1 = [bm.verts.new(p) for p in t1]
    bm.faces.new(v0[::-1])
    for i in range(4): bm.faces.new([v0[i], v0[(i + 1) % 4], v1[(i + 1) % 4], v1[i]])
    o = T.mesh_obj(name + '_tray', bm, G); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.03; o.parent = r
    T.cyl(name + '_wheel', 0.25, 0.25, 0.12, (0, -0.85, 0.25), M('Tyre', '#111111', rough=0.9), rot=(0, rad(90), 0)).parent = r
    for s in (1, -1):
        T.tube(f'{name}_h{s}', [(s * 0.25, -0.85, 0.25), (s * 0.3, 0.0, 0.32), (s * 0.32, 1.3, 0.6)], 0.035, Dk, r)
        T.tube(f'{name}_leg{s}', [(s * 0.3, 0.35, 0.33), (s * 0.3, 0.4, 0.0)], 0.03, Dk, r)
    H[name + '_tray'] = B.empty(name + '_trayc', (0, -0.05, 0.38), r)
    return r

def pancakes(name, n=14, parent=None, z0=0.0, r=0.42):
    """A tower of n fat pancakes, butter on top, syrup dripping. Returns root (bottom at z0)."""
    root = B.empty(name, (0, 0, z0), parent)
    P = M('Pancake', '#e1a95f', rough=0.6); Pe = M('PancakeEdge', '#c98a3e', rough=0.6)
    Sy = M('Syrup', '#8a4b12', rough=0.08); Bu = M('Butter', '#ffe27a', rough=0.3)
    rr = random.Random(7); z = 0.0
    for k in range(n):
        d = 0.07
        o = T.cyl(f'{name}_{k}', r * rr.uniform(0.95, 1.03), r * rr.uniform(0.95, 1.03), d, (rr.uniform(-0.02, 0.02), rr.uniform(-0.02, 0.02), z + d / 2),
                  Pe if k % 2 else P, seg=24); o.parent = root; z += d * 0.96
    T.cyl(name + '_syrup', r * 0.9, r * 0.85, 0.03, (0, 0, z + 0.01), Sy, seg=24).parent = root
    for k in range(5):
        a = k * 1.3; T.tube(f'{name}_drip{k}', [(r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), z), (r * 1.0 * math.cos(a), r * 1.0 * math.sin(a), z - 0.12 - 0.05 * k)],
                           0.025, Sy, root)
    B.rbox(name + '_butter', (0.14, 0.14, 0.07), (0, 0, z + 0.06), Bu, root, 0.02)
    root['top'] = z + 0.1
    return root

def tape_measure(name, length, ft_per_m=None):
    """Tape measure standing straight up from z 0: yellow tape 'length' m tall, ticks, and a number every 10 ft (cartoon scale:
    1 ft = 0.42 m, so his 12 m reads about 28 ft and the tape ends short). Case at the bottom. Returns root (move/rotate it)."""
    root = B.empty(name)
    Y = M('TapeYellow', '#f7c815', rough=0.45); K = M('TapeInk', '#111111', rough=0.6)
    T.box(name + '_tape', (0.18, 0.012, length), (0, 0, length / 2), Y).parent = root
    fpm = ft_per_m or (1 / 0.42); nft = int(length * fpm)
    for f in range(1, nft + 1):
        z = f / fpm; big = f % 10 == 0
        T.box(f'{name}_t{f}', (0.09 if big else 0.05, 0.016, 0.018), (-0.045 if big else -0.065, 0, z), K).parent = root
        if big: W.text(f'{name}_n{f}', str(f), (0.03, -0.012, z), (90, 0, 0), 0.09, K, root, extrude=0.002)
    B.rbox(name + '_case', (0.35, 0.18, 0.35), (0, 0, 0.175), M('TapeCase', '#f39c12', rough=0.4), root, 0.04)
    B.rbox(name + '_hook', (0.2, 0.04, 0.04), (0, -0.02, length), M('TapeMetal', '#b8bcc2', metal=0.8, rough=0.3), root, 0.0)
    return root

# ==================================================================================== NIGHT / MOUNTAINS
def night(moon=(-0.3, 1.0, 0.55)):
    """Night: deep blue sky, cool moon key, a big moon disc in the north sky, faint stars. Call instead of W.sky."""
    sun = B.night(moon_energy=2.6)
    sun.rotation_euler = (rad(50), 0, rad(200))
    nt = bpy.context.scene.world.node_tree      # storybook night: readable blue, not black
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (*B.lin('#2a4685'), 1); bg.inputs['Strength'].default_value = 2.2
    T.HAZE[:] = [B.lin('#2a3f78'), 150.0, 3500.0, 0.85]
    fl = T.sun(elev=35, azim=-40, energy=0.9, color=(0.55, 0.65, 1.0), angle=8.0)   # soft blue front fill so faces read
    d = Vector(moon).normalized() * 900
    T.sphere('moon', 34, tuple(d), B.glow('MoonGlow', '#f3f0dc', 6.0), seg=32, ring=16)
    rr = random.Random(3); st = B.glow('Star', '#ffffff', 10.0)
    for k in range(70):
        a = rr.uniform(-1.4, 1.4); e = rr.uniform(0.25, 1.1)
        p = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * 950
        T.sphere(f'star{k}', rr.uniform(0.8, 1.8), tuple(p), st, seg=8, ring=6)
    return sun

def lamp_glow():
    """Turn Part 1's street lamps on: a warm point light under every lamp head."""
    for o in list(bpy.data.objects):
        if o.name.endswith('_bulb'):
            ld = bpy.data.lights.new(o.name + '_L', 'POINT'); ld.energy = 120 * T.gain(); ld.color = (1.0, 0.78, 0.5); ld.shadow_soft_size = 0.4
            L = bpy.data.objects.new(o.name + '_L', ld); T.link(L); L.location = o.matrix_world.translation + Vector((0, 0, -0.4))

def _mount(name, loc, h, r, seed, m_low, m_rock, snow=True):
    rr = random.Random(seed); bm = bmesh.new(); n = 11
    ring = []
    for i in range(n):
        a = i / n * 6.283; rad_ = r * rr.uniform(0.8, 1.15)
        ring.append(bm.verts.new((loc[0] + rad_ * math.cos(a), loc[1] + rad_ * math.sin(a), 0)))
    mid = []
    for i in range(n):
        a = (i + 0.5) / n * 6.283; rad_ = r * rr.uniform(0.42, 0.55)
        mid.append(bm.verts.new((loc[0] + rad_ * math.cos(a), loc[1] + rad_ * math.sin(a), h * rr.uniform(0.45, 0.6))))
    tx, ty = loc[0] + rr.uniform(-0.1, 0.1) * r, loc[1] + rr.uniform(-0.1, 0.1) * r
    top = bm.verts.new((tx, ty, h))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([ring[i], ring[j], mid[i]]); bm.faces.new([ring[j], mid[j], mid[i]]); bm.faces.new([mid[i], mid[j], top])
    o = T.mesh_obj(name, bm, m_low)
    o.data.materials.append(m_rock)
    for f in o.data.polygons:
        if f.center.z > h * 0.42: f.material_index = 1
    if snow:
        T.cyl(name + '_snow', r * 0.2, 0.01, h * 0.2, (tx, ty, h * 0.9), M('Snow', '#f4f7fb', rough=0.6), seg=11, smooth=False)
    return o

def mountains(breather=True, detail=1.0):
    """Low-poly range far north of town (y 380..700). With breather=True the middle hill is a sleeping giant (see docstring)."""
    G = M('MountGreen', '#4e8f3a', rough=0.9); R = M('MountRock', '#7d7f86', rough=0.9); G2 = M('MountDark', '#3f7a30', rough=0.9)
    spots = [(-420, 640, 230, 260), (-250, 600, 180, 200), (140, 610, 200, 220), (320, 660, 260, 280), (520, 620, 190, 230),
             (-600, 590, 170, 220), (40, 720, 240, 260)]
    for k, (x, y, h, r) in enumerate(spots):
        _mount(f'mt{k}', (x, y), h, r, k, G if k % 2 else G2, R)
    if breather: sleeping_giant()

def sleeping_giant(o=(-60.0, 470.0, 0.0), h=190.0, r=210.0):
    """The BREATHER: looks exactly like the other low-poly mountains (green slopes, grey rock top, snow cap, trees) until its eyes
    open: two glowing yellow eyes on its south face at z ~75 (y = o.y - 127), under rock lids. Root H['breather'] at the base:
    W2.breathe() keys its scale z (the whole mountain rises and falls); W2.open_eyes() lifts the lids."""
    rt = B.empty('breather', o); H['breather'] = rt
    G = M('MountDark', '#3f7a30', rough=0.9); R = M('MountRock', '#7d7f86', rough=0.9)
    m = _mount('br_mount', (0, 0), h, r, 99, G, R); m.parent = rt
    sn = bpy.data.objects.get('br_mount_snow'); sn.parent = rt
    ez, ey = 75.0, -127.0
    for s_, sd in ((1, 'L'), (-1, 'R')):
        e = T.sphere(f'eye_{sd}', 1.0, (s_ * 26, ey + 3.0, ez), B.glow('GiantEye', '#ffd24a', 12.0), scale=(11, 3, 6), seg=16, ring=8)
        e.parent = rt; H['eye_' + sd] = e
        T.sphere(f'pupil_{sd}', 1.0, (s_ * 26, ey - 0.2, ez - 0.5), M('GiantPupil', '#1a1206', rough=0.4), scale=(3.2, 0.8, 4.4), seg=12, ring=8).parent = rt
        lp = B.empty(f'eye_lid_{sd}', (s_ * 26, ey - 1.5, ez + 7.0), rt); H['eye_lid_' + sd] = lp      # hinge at the lid's top edge
        B.rbox(f'lid_{sd}', (26, 6.0, 14.5), (0, 0, -7.0), G, lp, 2.0)
    rr = random.Random(11)
    for k in range(34):   # pines on its south slope (they shake when it breathes)
        a = rr.uniform(-2.3, -0.85); d = rr.uniform(0.62, 0.95) * r
        x, y = d * math.cos(a), d * math.sin(a)
        if abs(x) < 50 and -150 < y < -100: continue          # keep the eye zone clear
        z = max(0.0, h * 0.5 * (1 - (d - 0.5 * r) / (0.5 * r)))
        tr = W.tree(f'br_tree{k}', (0, 0, 0), h=rr.uniform(10, 16), seed=k); tr.parent = rt; tr.location = (x, y, z - 0.5)
    return rt

def breathe(f0, f1, period=36, amp=0.045, eye=None):
    """Slow breaths on H['breather'] (scale z of the whole hill) from f0 to f1 (12 fps units). Rise half the period, fall half."""
    rt = H['breather']; f = f0; up = True
    while f <= f1:
        rt.scale = (1.0, 1.0, 1.0 + (amp if up else 0.0)); rt.keyframe_insert('scale', frame=f); f += period // 2; up = not up

def open_eyes(f0, f1):
    """Lids from closed (scale z 1) at f0 to open (0.08) at f1."""
    for sd in ('L', 'R'):
        lp = H['eye_lid_' + sd]; lp.scale = (1, 1, 1); lp.keyframe_insert('scale', frame=f0)
        lp.scale = (1, 1, 0.08); lp.keyframe_insert('scale', frame=f1)

# ==================================================================================== CLASSROOM / PHOTO
def classroom(o=(0.0, -400.0, 0.0), detail=1.0, kids=True):
    """Classroom 9 (x) x 7 (y) x 3.2 m centred on o. WEST wall (x = o.x - 4.5) has two big windows (y o.y-1.6 and o.y+1.6, 2.4 x 1.8 m,
    sill z 0.9). Board on the EAST wall. Desks face east. Outside west: lawn and sky (the giant's eye fills a window from outside).
    H['class_win'] = centre of the north window (outside face), H['class_board'], H['teacher'], H['kids'] (list)."""
    ox, oy, oz = o
    Mw = M('ClassWall', '#f1e6cf', rough=0.8); Mf = W.tex_mat('ClassFloor', '#d8c7a6', '#cdbb98', '#b9a680', scale=0.8, msize=0.01, rough=0.4)
    w, d, h = 9.0, 7.0, 3.2
    W.room('class', o, w, d, h, Mw, Mf, holes={'W': [(d / 2 - 1.6, 2.4, 0.9, 2.7), (d / 2 + 1.6, 2.4, 0.9, 2.7)]}, light=140)
    Fr = M('FrameWhite', '#ffffff', rough=0.4); xw = ox - w / 2 - 0.075
    for k, dy in enumerate((-1.6, 1.6)):       # open frames (no glass) so the eye outside is seen clearly
        yc = oy + dy
        for (sy, sz, y, z) in [(2.56, 0.1, 0, 2.75), (2.56, 0.16, 0, 0.87), (0.1, 1.8, -1.23, 1.8), (0.1, 1.8, 1.23, 1.8), (0.06, 1.8, 0, 1.8)]:
            T.box(f'class_wf{k}_{y}_{z}', (0.2, sy, sz), (xw, yc + y, z), Fr)
    H['class_win'] = Vector((ox - w / 2 - 0.1, oy + 1.6, 1.8))
    # outside: lawn + sky backdrop (bright)
    T.box('class_lawn', (40, 30, 0.1), (ox - w / 2 - 20, oy, -0.05), W.grass_mat())
    W.area('class_sun', (ox - 6, oy, 4.0), 260, 5.0, rot=(0, rad(-70), 0))
    # board on the east wall
    bd = B.rbox('class_board', (0.08, 4.2, 1.4), (ox + w / 2 - 0.12, oy, 1.7), M('Chalkboard', '#2f5d46', rough=0.9), None, 0.03)
    B.rbox('class_boardframe', (0.06, 4.4, 1.6), (ox + w / 2 - 0.08, oy, 1.7), M('Wood', '#a0703c'), None, 0.02); H['class_board'] = bd
    Desk = M('DeskTop', '#d9a066', rough=0.5); Leg = M('DeskLeg', '#5d6d7e', metal=0.4)
    H['desks'] = []
    for i in range(3):
        for j in range(3):
            x = ox - 2.6 + i * 1.8; y = oy - 2.2 + j * 2.2
            B.rbox(f'desk{i}{j}', (0.7, 1.0, 0.06), (x, y, 0.74), Desk, None, 0.02)
            for sx in (1, -1):
                for sy in (1, -1): T.box(f'dleg{i}{j}{sx}{sy}', (0.04, 0.04, 0.72), (x + sx * 0.3, y + sy * 0.45, 0.36), Leg)
            B.rbox(f'chair{i}{j}', (0.45, 0.45, 0.05), (x - 0.6, y, 0.45), M('ChairBlue', '#2e86de'), None, 0.02)
            H['desks'].append((x, y))
    H['kids'] = []
    if kids:
        looks = [('girl', 0), ('townie', 2), ('friend', 0), ('girl', 1), ('townie', 6), ('friend', 1), ('girl', 2), ('townie', 0), ('friend', 2)]
        mk = dict(girl=W.girl, townie=W.townie, friend=W.friend)
        for k, (cast, i) in enumerate(looks):
            c = mk[cast](i, f'kid{k}'); H['kids'].append(c)
    H['teacher'] = B.Blocky('teacher', 1.74, shirt='#c0392b', pants='#2c3e50', skin='#d9a06b', shoes='#2b2b2b', hair='#2a1d14', hair_style='bun',
                            glasses='gold')
    return H

def old_photo(name='photo'):
    """Old square photo, 0.20 m, white border, sepia picture in low relief: a giant boy (boy30 colours, sepia) beside a small house.
    Faces -Y; hold it with W.hold or parent to a hand. Returns root."""
    r = B.empty(name)
    B.rbox(name + '_card', (0.2, 0.006, 0.23), (0, 0, 0), M('PhotoPaper', '#f3ead8', rough=0.8), r, 0.004)
    S1 = M('Sepia1', '#c9a878', rough=0.9); S2 = M('Sepia2', '#8f6c45', rough=0.9); S3 = M('Sepia3', '#5b4128', rough=0.9)
    T.box(name + '_bg', (0.17, 0.004, 0.17), (0, -0.004, 0.015), S1).parent = r
    T.box(name + '_ground', (0.17, 0.005, 0.04), (0, -0.006, -0.05), S2).parent = r
    B.rbox(name + '_house', (0.05, 0.005, 0.03), (0.04, -0.008, -0.025), S3, r, 0.0)
    for (sx, sz, x, z) in ((0.04, 0.05, -0.03, 0.0), (0.035, 0.03, -0.03, 0.045), (0.015, 0.05, -0.055, 0.005), (0.015, 0.05, -0.005, 0.005),
                           (0.016, 0.05, -0.04, -0.05), (0.016, 0.05, -0.02, -0.05)):
        B.rbox(name + f'_boy{x}{z}', (sx, 0.005, sz), (x, -0.009, z), S3, r, 0.0)
    return r

# ==================================================================================== RENDER COST
GLOW_KEYS = ('Glow', 'Light', 'Screen', 'Flash', 'Moon', 'Star', 'GiantEye', 'Panel', 'Lamp', 'Headlight')
def lean():
    """Every Blocky material has haze emission mixed in, so Cycles samples every mesh as a light. Switch that off except on real glows."""
    for m in bpy.data.materials:
        try:
            if not any(k in m.name for k in GLOW_KEYS): m.cycles.emission_sampling = 'NONE'
        except Exception: pass
