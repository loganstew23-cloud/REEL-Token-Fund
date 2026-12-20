"""World for 'The Slide Tester' (Roblox-style water park, shared by every shot).   import world as W

Layout (metres, Z up, park deck top z = 0; camera "front" = looking +Y from the pool side):
  BIG SLIDE (the new one, 90 ft = 27.4 m): tower legs around (-1.5, 41.5); launch capsule on the top platform (z 27.4) with a
            TRAPDOOR floor; near-vertical DROP from the capsule (x -1.5) curving to run -Y at z 2.6; LOOP (centre y 19, z 8.6,
            R 6, drifts x -1.5 -> +1.5); RUNOUT at x +1.5 to a kicker LIP at (1.5, 10.5, 2.5) over the main pool.
            STAIRS: switchback stair tower at x 4.4..7.6, y 39..44, 12 flights, 200 steps; bridge to the platform.
            Signs: '90' (stair tower front + platform banner), '200' (stair foot).
  MAIN POOL x -7.5..10.5, y -9..9 (water z -0.15). LIFEGUARD CHAIR (12.6, 6.0), seat top z 2.05, faces -X.
  SNACK BAR centre (1.5, -17.5), counter front y -15.2, counter top z 1.1, faces +Y (the pool). Nachos on the counter.
  KIDDIE AREA (west): LAZY RIVER centre (-34, 4) (water ring r 8.5..13), BABY SLIDE (-22, -20), TUBE SLIDE tower (-50, 26)
            with a green closed tube to a splash pool at (-42.5, 18.5) (stink lines H['stink']).
  TWISTY TOWER (background, east) (26, 50): two open spiral slides.
  QUEUE ROPE x 9..15, y 30..40 (kids wait here). FENCE round the park; ENTRANCE GATE at (0, -62); hills + trees outside.
Cast: W.hero() (narrator: teal staff tank top, red board shorts, yellow flip-flops), W.greg() (manager: teal polo, belly, cap,
sunglasses, whistle, clipboard), W.lifeguard() (white helmet), W.kid(i), W.guest(i).
Ride the big slide: W.SLIDE (built by W.big_slide) + W.ride(c, f0, f1, s0, s1) keys a rider lying feet-first along the trough.
Time: keys in 12 fps units. Day = B.sunny() (call W.sky() which wraps it).
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler
SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender')
sys.path.insert(0, SK)
import toolkit as T
import blocky as B
B.NO_FACE = False

rad = math.radians
M = B.mat
SLIDES = {}               # name -> dict(pts, fr, s, L, r, marks): 'big', 'red', 'yellow'
SLIDE = SLIDES.setdefault('big', {})

# ==================================================================================== SKY + GROUND
def sky(elev=48, azim=-30, energy=3.4, clouds=True, seed=4):
    sun = B.sunny(elev=elev, azim=azim, energy=energy)
    if clouds: B.clouds((0, 20, 0), n=16, r=(160, 700), z=(70, 160), size=(22, 50), seed=seed)
    return sun

def deck_mat():
    """Warm concrete deck with big square tiles (checker of two close tones + thin seams)."""
    if 'Deck' in B._M: return B._M['Deck']
    m = bpy.data.materials.new('Deck'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 0.75
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = N.new('ShaderNodeTexBrick'); br.offset = 0.0; br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.012; br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    br.inputs['Color1'].default_value = (*B.lin('#f1e6cf'), 1); br.inputs['Color2'].default_value = (*B.lin('#e6d8bd'), 1)
    br.inputs['Mortar'].default_value = (*B.lin('#cdbb9c'), 1); br.inputs['Bias'].default_value = 0.0
    L.new(mp.outputs[0], br.inputs['Vector']); L.new(br.outputs['Color'], p.inputs['Base Color'])
    T.add_haze(N, L, p); m.diffuse_color = (*B.lin('#efe3cc'), 1); B._M['Deck'] = m; return m

POOLS = {   # name: (kind, centre, size)  box = (sx, sy) ; ring = (r_in, r_out)
    'main': ('box', (1.5, 0.0), (18.0, 18.0)),
    'lazy': ('ring', (-34.0, 4.0), (8.5, 13.0)),
    'baby': ('box', (-22.0, -22.5), (6.0, 4.0)),
    'tube': ('box', (-42.5, 18.5), (6.0, 6.0)),
    'twist': ('box', (26.0, 41.5), (11.0, 8.0)),
}
WATER_Z = -0.15

def water():
    return B.water_mat('PoolWater', deep='#1d8fd0', shallow='#69dcf2', rough=0.05)

def ground(detail=1.0):
    """Grass world + tiled park deck with sunken pools (boolean cut), pool linings and water, fence, gate, hills, trees."""
    H = {}
    g = T.box('Grass', (3000, 3000, 1), (0, 0, -0.52), M('Grass', '#79c94e', rough=0.9)); g.visible_shadow = False
    g.visible_diffuse = False         # no green bounce: clouds and white props were tinting green
    deck = T.box('DeckSlab', (150, 140, 0.6), (0, 8, -0.3), deck_mat())
    Mline = M('PoolLine', '#4fb3e8', rough=0.35); Mfloor = M('PoolFloor', '#7fd6f2', rough=0.4); Mcope = M('Coping', '#ffffff', rough=0.3)
    W = water()
    for k, (kind, c, sz) in POOLS.items():
        if kind == 'box':
            cut = T.box(f'cut_{k}', (sz[0], sz[1], 3), (c[0], c[1], 0));
            T.box(f'pfloor_{k}', (sz[0], sz[1], 0.1), (c[0], c[1], -1.45), Mfloor)
            for j, (s2, o) in enumerate([((sz[0], 0.06, 1.5), (0, sz[1] / 2 - 0.03)), ((sz[0], 0.06, 1.5), (0, -sz[1] / 2 + 0.03)),
                                         ((0.06, sz[1], 1.5), (sz[0] / 2 - 0.03, 0)), ((0.06, sz[1], 1.5), (-sz[0] / 2 + 0.03, 0))]):
                T.box(f'pwall_{k}{j}', s2, (c[0] + o[0], c[1] + o[1], -0.75), Mline)
            for j, (s2, o) in enumerate([((sz[0] + 0.9, 0.45, 0.12), (0, sz[1] / 2 + 0.22)), ((sz[0] + 0.9, 0.45, 0.12), (0, -sz[1] / 2 - 0.22)),
                                         ((0.45, sz[1], 0.12), (sz[0] / 2 + 0.22, 0)), ((0.45, sz[1], 0.12), (-sz[0] / 2 - 0.22, 0))]):
                B.rbox(f'pcope_{k}{j}', s2, (c[0] + o[0], c[1] + o[1], 0.03), Mcope, bevel=0.05)
            w = T.box(f'water_{k}', (sz[0], sz[1], 0.02), (c[0], c[1], WATER_Z), W)
        else:
            r0, r1 = sz
            cut = T.cyl(f'cut_{k}', r1, r1, 3, (c[0], c[1], 0), None, seg=64)
            isl = T.cyl(f'island_{k}', r0, r0, 1.6, (c[0], c[1], -0.8), M('Grass', '#79c94e'), seg=48)
            T.cyl(f'pfloor_{k}', r1, r1, 0.1, (c[0], c[1], -1.45), Mfloor, seg=64)
            for j, rr in enumerate((r0, r1)):     # open tile walls (no caps)
                bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=rr, radius2=rr, depth=1.5)
                o = T.mesh_obj(f'pwall_{k}{j}', bm, Mline); o.location = (c[0], c[1], -0.75)
            for j, rr in enumerate((r0, r1)):     # white coping bands
                tor = T.cyl(f'pcope_{k}{j}', rr + 0.24, rr + 0.24, 0.12, (c[0], c[1], 0.03), Mcope, seg=64)
                inner = T.cyl(f'pcopec_{k}{j}', rr - 0.2, rr - 0.2, 1.0, (c[0], c[1], 0.03), None, seg=64)
                bo = tor.modifiers.new('b', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = inner; bo.solver = 'EXACT'
                inner.hide_render = True; inner.hide_viewport = True
            bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=96, radius=r1, cap_ends=True)
            w = T.mesh_obj(f'water_{k}', bm, W); w.location = (c[0], c[1], WATER_Z)
        for tgt in (deck, g):
            bo = tgt.modifiers.new(f'b_{k}', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
        cut.hide_render = True; cut.hide_viewport = True; cut.display_type = 'WIRE'
        H[k] = w
    # fence round the park + entrance gate (arch, no words)
    Mf = M('FenceW', '#ffffff', rough=0.4); Mf2 = M('FenceTeal', '#1fb5a8', rough=0.4)
    x0, x1, y0, y1 = -72, 72, -60, 76
    def fence_run(a, b, name):
        a, b = Vector(a), Vector(b); n = max(1, int((b - a).length / 3.0))
        for i in range(n + 1):
            p = a.lerp(b, i / n); T.box(f'{name}_p{i}', (0.18, 0.18, 1.6), (p.x, p.y, 0.8), Mf)
        mid = (a + b) / 2; d = b - a; ang = math.atan2(d.y, d.x)
        for z in (0.55, 1.35): T.box(f'{name}_r{z}', (d.length, 0.1, 0.12), (mid.x, mid.y, z), Mf2, rot=(0, 0, ang))
    if detail >= 0.5:
        fence_run((x0, y0), (-6, y0), 'fS1'); fence_run((6, y0), (x1, y0), 'fS2'); fence_run((x1, y0), (x1, y1), 'fE')
        fence_run((x1, y1), (x0, y1), 'fN'); fence_run((x0, y1), (x0, y0), 'fW')
    for sx in (-1, 1):
        B.rbox(f'gate_post{sx}', (1.4, 1.4, 7.5), (sx * 6.2, -62, 3.75), M('GateBlue', '#2e86de'), bevel=0.15)
        T.sphere(f'gate_ball{sx}', 1.0, (sx * 6.2, -62, 8.2), M('GateYellow', '#ffd23f', rough=0.3))
    B.rbox('gate_arch', (14, 1.2, 1.6), (0, -62, 7.2), M('GateYellow', '#ffd23f'), bevel=0.2)
    for i in range(7):
        a = math.pi * i / 6
        T.sphere(f'gate_wave{i}', 0.55, (math.cos(a) * 6.3, -62.8, 7.2 + math.sin(a) * 0.8), M('GateBlue', '#2e86de'))
    H['gate'] = Vector((0, -62, 0))
    # parking lot outside the gate
    T.box('Parking', (90, 40, 0.1), (0, -88, -0.0), M('Asphalt', '#55585e', rough=0.85))
    r = random.Random(9)
    if detail >= 0.5:
        for i in range(18):
            x = -38 + (i % 9) * 9.5; y = -80 - (i // 9) * 13
            car(f'car{i}', (x + r.uniform(-.4, .4), y, 0), 90 if i // 9 == 0 else -90, r.choice(['#e74c3c', '#3498db', '#f1c40f', '#ecf0f1', '#2ecc71', '#9b59b6', '#34495e']))
    # trees outside the fence + hills far away
    n = int(70 * detail)
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(85, 160)
        x, y = math.cos(a) * d, 8 + math.sin(a) * d
        if y < -65 and abs(x) < 50: continue
        tree(f'tree{i}', (x, y, 0), r.uniform(5, 9), seed=i)
    Mh = M('Hill', '#6dbb4a', rough=0.95)
    for i in range(14):
        a = 2 * math.pi * i / 14 + r.uniform(-.1, .1); d = r.uniform(420, 560)
        h = T.sphere(f'hill{i}', 1.0, (math.cos(a) * d, 8 + math.sin(a) * d, -10), Mh, (r.uniform(120, 220), r.uniform(90, 150), r.uniform(40, 80)), seg=16, ring=10)
        for f in h.data.polygons: f.use_smooth = True
    return H

def tree(name, loc, h=7.0, seed=0):
    """Low-poly lollipop tree (round puffy crown)."""
    r = random.Random(seed); root = B.empty(name, loc)
    T.cyl(name + '_t', 0.35 * h / 7, 0.25 * h / 7, h * 0.55, (0, 0, h * 0.27), M('Bark', '#8a5a36', rough=0.9), seg=7).parent = root
    Mg = M(f'Leaf{seed % 3}', ['#4caf50', '#5cbf45', '#3e9e44'][seed % 3], rough=0.8)
    for k in range(3):
        s = h * r.uniform(0.26, 0.34)
        o = T.sphere(f'{name}_c{k}', s, (r.uniform(-.5, .5) * h * 0.15, r.uniform(-.5, .5) * h * 0.15, h * (0.7 + 0.1 * k)), Mg, seg=12, ring=8)
        o.parent = root
    return root

def palm(name, loc, h=7.0, parent=None, lean=6):
    Mt = M('PalmTrunk', '#a87447', rough=0.9); Ml = M('PalmLeaf', '#3fae4a', rough=0.7)
    root = B.empty(name, loc, parent)
    for k in range(5):   # ringed trunk
        z = h * k / 5
        T.cyl(f'{name}_t{k}', (0.42 - 0.04 * k) * h / 7, (0.36 - 0.04 * k) * h / 7, h / 5 + 0.05, (math.sin(rad(lean)) * z, 0, z + h / 10), Mt, seg=8).parent = root
    top = Vector((math.sin(rad(lean)) * h, 0, h))
    for k in range(8):
        a = k * 2 * math.pi / 8
        lf = T.box(f'{name}_l{k}', (0.8 * h / 7, 3.4 * h / 7, 0.1), (top.x + math.sin(a) * 1.5 * h / 7, math.cos(a) * 1.5 * h / 7, h - 0.35), Ml, rot=(rad(-28), 0, -a))
        lf.parent = root
    for k in range(3): T.sphere(f'{name}_n{k}', 0.22 * h / 7, (top.x + 0.2 * math.cos(k * 2.1), 0.2 * math.sin(k * 2.1), h - 0.45), M('Coconut', '#6b4426')).parent = root
    return root

def car(name, loc, rot_z, c):
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mc = M(f'Car{c}', c, rough=0.3)
    B.rbox(name + '_b', (1.9, 4.2, 0.8), (0, 0, 0.75), Mc, root, 0.2)
    B.rbox(name + '_c', (1.7, 2.3, 0.7), (0, 0.2, 1.45), M('CarGlass', '#9fd3ee', rough=0.1), root, 0.15)
    for x in (-0.9, 0.9):
        for y in (-1.3, 1.3): T.cyl(f'{name}_w{x}{y}', 0.38, 0.38, 0.3, (x, y, 0.38), M('Tyre', '#222222'), seg=12, rot=(0, rad(90), 0)).parent = root
    return root

# ==================================================================================== SWEEP (slides)
def _catmull(pts, step=0.3):
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2]); return out

def _frames(pts, hints):
    """Tangent + floor normal (points from the trough floor up to the rider) per point; hint = rough normal."""
    out = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]; t = (b - a).normalized()
        n = hints[i] - t * hints[i].dot(t)
        if n.length < 1e-4: n = out[-1][1] if out else Vector((0, 0, 1))
        out.append((t, n.normalized()))
    return out

def sweep(name, pts, fr, r=0.75, span=110, mat=None, thick=0.09, seg=14, closed=False):
    """Half-pipe (or closed pipe) trough along pts with frames fr. Floor = centre - r*N."""
    bm = bmesh.new(); rows = []
    angs = [rad(-span + 2 * span * k / seg) for k in range(seg + 1)] if not closed else [2 * math.pi * k / seg for k in range(seg)]
    for p, (t, n) in zip(pts, fr):
        bn = t.cross(n)
        rows.append([bm.verts.new(p + r * (math.sin(a) * bn - math.cos(a) * n)) for a in angs])
    m = len(angs)
    for i in range(len(rows) - 1):
        for k in range(m - (0 if closed else 1)):
            k2 = (k + 1) % m
            bm.faces.new([rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k]])
    o = T.mesh_obj(name, bm, mat, smooth=True)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    return o

def _rim(name, pts, fr, r, span, mat, rad_=0.07):
    """Rounded lip along both trough edges."""
    for sd in (-1, 1):
        a = rad(sd * span)
        q = [p + r * (math.sin(a) * t.cross(n) - math.cos(a) * n) for p, (t, n) in zip(pts, fr)]
        q = q[::3] + [q[-1]]
        cu = bpy.data.curves.new(f'{name}{sd}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad_; cu.bevel_resolution = 2
        sp = cu.splines.new('POLY'); sp.points.add(len(q) - 1)
        for pp, qq in zip(sp.points, q): pp.co = (*qq, 1)
        cu.materials.append(mat); o = bpy.data.objects.new(f'{name}{sd}', cu); T.link(o)

# ==================================================================================== THE BIG SLIDE
TOWER = Vector((-1.5, 41.5)); TOP = 27.4
STAIR = dict(x0=4.4, x1=7.6, y0=39.0, y1=44.0, flights=12, steps=200)

def slide_path():
    """Centre line of the big slide (dense points) + floor-normal hints. Section marks in SLIDE['marks'] (arc length)."""
    x0 = -1.5
    drop = [(x0, 41.5, 28.6), (x0, 41.45, 26.0), (x0, 41.1, 22.0), (x0, 39.9, 17.0), (x0, 37.6, 12.0), (x0, 34.4, 7.6),
            (x0, 30.6, 4.4), (x0, 27.0, 3.05), (x0, 24.0, 2.6)]
    a = _catmull(drop, 0.25)
    hint_a = [Vector((0, -1, 1)).normalized()] * len(a)
    # loop: y = cy - R sin(phi), z = cz - R cos(phi), x drifts -1.5 -> +1.5
    cy, cz, R = 19.0, 2.6 + 6.0, 6.0
    lead = [Vector((x0, 24.0 - 0.25 * i, 2.6)) for i in range(1, 21)]          # straight 24 -> 19
    loop, hint_l = [], []
    nL = 160
    for i in range(1, nL + 1):
        ph = 2 * math.pi * i / nL; x = x0 + 3.0 * (0.5 - 0.5 * math.cos(math.pi * i / nL))
        p = Vector((x, cy - R * math.sin(ph), cz - R * math.cos(ph))); loop.append(p)
        hint_l.append(Vector((0, cy - p.y, cz - p.z)).normalized())
    run = _catmull([(1.5, 19.0, 2.6), (1.5, 16.0, 2.45), (1.5, 13.0, 2.25), (1.5, 11.6, 2.3), (1.5, 10.5, 2.55)], 0.25)[1:]
    pts = a + lead + loop + run
    hints = hint_a + [Vector((0, 0, 1))] * len(lead) + hint_l + [Vector((0, 0, 1))] * len(run)
    return pts, hints, (len(a), len(a) + len(lead), len(a) + len(lead) + len(loop))

def big_slide(detail=1.0):
    """Tower + stairs + capsule with trapdoor + the drop/loop/runout trough + supports + number signs. Fills W.SLIDE."""
    H = {}
    Msteel = M('Steel', '#e8ecef', rough=0.35, metal=0.4); Mteal = M('TowerTeal', '#1fb5a8', rough=0.4)
    Mor = M('SlideOrange', '#ff7a1a', rough=0.25); Min = M('SlideInner', '#ffd23f', rough=0.12)
    Myel = M('SignYellow', '#ffd23f', rough=0.4)
    pts, hints, (iA, iB, iC) = slide_path(); fr = _frames(pts, hints)
    # trough: outer shell orange, inner glossy yellow skin, rims
    sweep('BigSlide', pts, fr, r=0.78, span=112, mat=Mor, thick=0.1)
    sweep('BigSlideIn', pts, fr, r=0.69, span=104, mat=Min, thick=0.02)
    _rim('BigSlideRim', pts, fr, 0.78, 112, M('Rim', '#ffffff', rough=0.3))
    # arc lengths
    s = [0.0]
    for i in range(1, len(pts)): s.append(s[-1] + (pts[i] - pts[i - 1]).length)
    SLIDE.update(pts=pts, fr=fr, s=s, L=s[-1], marks=dict(drop_end=s[iA - 1], loop_start=s[iB - 1], loop_top=s[iB + 79], loop_end=s[iC - 1], lip=s[-1]),
                 r=0.69)
    # supports under the trough (never under the loop's top half)
    k = 0
    for i in range(0, len(pts), 10):
        p = pts[i]; t, n = fr[i]
        floor = p - 0.85 * n
        if n.z > 0.75 and floor.z > 0.8 and p.y < 36:
            T.cyl(f'sup{k}', 0.16, 0.16, floor.z, (floor.x, floor.y, floor.z / 2), Msteel, seg=10); k += 1
    # loop A-frame
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = Vector((sx * 4.2, 19 + sy * 3.2, 0)); b = Vector((0, 19, 8.6))
            mid = (a + b) / 2; d = b - a
            o = T.cyl(f'loopleg{sx}{sy}', 0.17, 0.17, d.length, mid, Msteel, seg=10)
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    T.cyl('loopaxle', 0.2, 0.2, 9.0, (0, 19, 8.6), Msteel, seg=10, rot=(0, rad(90), 0))
    # tower legs + ring beams + X braces (open on the -Y face where the drop leaves)
    lx, ly, hw = TOWER.x, TOWER.y, 2.3
    for sx in (-1, 1):
        for sy in (-1, 1): B.rbox(f'leg{sx}{sy}', (0.45, 0.45, TOP), (lx + sx * hw, ly + sy * hw, TOP / 2), Mteal, bevel=0.06)
    for z in [4.6 * i for i in range(1, 6)] + [TOP - 0.3]:
        for sx in (-1, 1): T.box(f'ringx{sx}_{z:.0f}', (0.25, 2 * hw, 0.25), (lx + sx * hw, ly, z), Msteel)
        T.box(f'ringy+_{z:.0f}', (2 * hw, 0.25, 0.25), (lx, ly + hw, z), Msteel)
        if z > 20: T.box(f'ringy-_{z:.0f}', (2 * hw, 0.25, 0.25), (lx, ly - hw, z), Msteel)
    for i in range(6):
        z0, z1 = 4.6 * i, 4.6 * (i + 1)
        for sx in (-1, 1):
            for d in (-1, 1):
                a = Vector((lx + sx * hw, ly - d * hw, z0)); b = Vector((lx + sx * hw, ly + d * hw, min(z1, TOP)))
                mid = (a + b) / 2; v = b - a
                o = T.cyl(f'xb{i}{sx}{d}', 0.08, 0.08, v.length, mid, Msteel, seg=6); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    # platform with a hole for the trapdoor, railings
    Mp = M('Platform', '#2e86de', rough=0.45)
    hole = 0.95
    for j, (sz, off) in enumerate([((6.4, 3.2 - hole, 0.3), (0, (3.2 + hole) / 2)), ((6.4, 3.2 - hole, 0.3), (0, -(3.2 + hole) / 2)),
                                   ((3.2 - hole, 2 * hole, 0.3), ((3.2 + hole) / 2, 0)), ((3.2 - hole, 2 * hole, 0.3), (-(3.2 + hole) / 2, 0))]):
        T.box(f'plat{j}', sz, (lx + off[0], ly + off[1], TOP - 0.15), Mp)
    for sx in (-1, 1):
        T.box(f'prail_x{sx}', (0.08, 6.4, 0.08), (lx + sx * 3.15, ly, TOP + 1.05), Msteel)
    T.box('prail_y-', (6.4, 0.08, 0.08), (lx, ly - 3.15, TOP + 1.05), Msteel); T.box('prail_y+', (6.4, 0.08, 0.08), (lx, ly + 3.15, TOP + 1.05), Msteel)
    for i in range(9):
        for (x, y) in ((lx - 3.15, ly - 3.2 + i * 0.8), (lx + 3.15, ly - 3.2 + i * 0.8), (lx - 3.2 + i * 0.8, ly - 3.15), (lx - 3.2 + i * 0.8, ly + 3.15)):
            if abs(x - (lx + 3.15)) < 0.01 and abs(y - ly) < 0.9: continue    # gap to the bridge
            T.box(f'pbal{i}_{x:.1f}_{y:.1f}', (0.06, 0.06, 1.05), (x, y, TOP + 0.52), Msteel)
    # trapdoor: two halves hinged at x = lx +- hole (rotate pivot .rotation_euler.y: L -> +90, R -> -90 to drop)
    Mtd = M('Trapdoor', '#c0392b', rough=0.4); piv = []
    for sd in (-1, 1):
        p = B.empty(f'trap{sd}', (lx + sd * hole, ly, TOP - 0.05))
        d = T.box(f'trapd{sd}', (hole, 2 * hole, 0.1), (-sd * hole / 2, 0, 0), Mtd); d.parent = p; piv.append(p)
    H['trap'] = piv
    # capsule: tinted see-through tube, posts, roof dome, door gap on +X
    cap = T.cyl('Capsule', 0.95, 0.95, 2.6, (lx, ly, TOP + 1.3), None, seg=32)
    gm = bpy.data.materials.new('CapsuleGlass'); gm.use_nodes = True; p = gm.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*B.lin('#7fe3f0'), 1); p.inputs['Roughness'].default_value = 0.05; p.inputs['Alpha'].default_value = 0.28
    try: gm.blend_method = 'BLEND'
    except Exception: pass
    cap.data.materials.append(gm); cap.visible_shadow = False
    bo = cap.modifiers.new('door', 'BOOLEAN'); bo.operation = 'DIFFERENCE'
    dc = T.box('capdoorcut', (1.0, 1.0, 2.2), (lx + 0.95, ly, TOP + 1.1)); dc.hide_render = True; dc.hide_viewport = True; bo.object = dc
    for i in range(6):
        a = 2 * math.pi * i / 6 + math.pi / 6
        T.cyl(f'cappost{i}', 0.06, 0.06, 2.6, (lx + math.cos(a) * 0.97, ly + math.sin(a) * 0.97, TOP + 1.3), Mteal, seg=8)
    T.cyl('capring', 1.02, 1.02, 0.2, (lx, ly, TOP + 2.6), Mteal, seg=32)
    T.sphere('capdome', 1.02, (lx, ly, TOP + 2.65), Mor, (1, 1, 0.45), seg=24, ring=12)
    H['capsule'] = Vector((lx, ly, TOP))                # feet point of a rider standing on the trapdoor
    # stair tower (switchback), 200 steps, bridge to the platform
    st = STAIR; rise = TOP / st['flights']; per = st['steps'] / st['flights']; Mstep = M('Step', '#f5f5f5', rough=0.5)
    run_len = (st['y1'] - st['y0']) - 1.6
    stepn = 0; H['stairs'] = []
    for fl in range(st['flights']):
        up = fl % 2 == 0; x = st['x0'] + 0.8 if up else st['x1'] - 0.8
        z0 = fl * rise; n = int(round(per * (fl + 1))) - int(round(per * fl))
        ya = st['y0'] + 0.8 if up else st['y1'] - 0.8; yb = st['y1'] - 0.8 if up else st['y0'] + 0.8
        for k in range(n):
            t = (k + 0.5) / n; y = ya + (yb - ya) * t; z = z0 + rise * (k + 1) / n
            T.box(f'step{stepn}', (1.5, run_len / n + 0.02, 0.1), (x, y, z - 0.05), Mstep); stepn += 1
            H['stairs'].append(Vector((x, y, z)))
        # landing at the far end
        T.box(f'landing{fl}', (3.2, 1.6, 0.14), ((st['x0'] + st['x1']) / 2, st['y1'] - 0.8 if up else st['y0'] + 0.8, z0 + rise - 0.07), Mp)
        # handrail tube along the flight (outer side)
        xo = x + (-0.8 if up else 0.8)
        T.tube(f'hrail{fl}', [(xo, ya, z0 + 1.0), (xo, yb, z0 + rise + 1.0)], 0.04, Msteel)
    for sx in (st['x0'], st['x1']):
        for sy in (st['y0'], st['y1']): B.rbox(f'spost{sx}{sy}', (0.3, 0.3, TOP + 1.2), (sx, sy, (TOP + 1.2) / 2), Mteal, bevel=0.04)
    T.box('bridge', (st['x0'] - (lx + 3.2) + 0.2, 1.6, 0.25), ((st['x0'] + lx + 3.2) / 2, ly, TOP - 0.12), Mp)
    for sy in (-0.8, 0.8): T.box(f'bridgerail{sy}', (st['x0'] - (lx + 3.2) + 0.2, 0.06, 0.06), ((st['x0'] + lx + 3.2) / 2, ly + sy, TOP + 1.0), Msteel)
    H['stair_foot'] = Vector((st['x0'] + 0.8, st['y0'] - 0.6, 0)); H['stair_top'] = Vector((st['x0'] - 0.4, ly, TOP))
    # number signs
    H['sign90'] = number_sign('sign90', '90', (st['x0'] + 1.6, st['y0'] - 0.25, 5.0), 0, 2.4, Myel, M('SignInk', '#e74c3c'))
    number_sign('banner90', '90', (lx, ly - 3.3, TOP - 1.4), 0, 1.8, Myel, M('SignInk', '#e74c3c'))
    H['sign200'] = number_sign('sign200', '200', (st['x0'] - 0.2, st['y0'] - 1.4, 1.6), 0, 0.9, M('SignWhite', '#ffffff'), M('SignBlue', '#2e86de'), post=True)
    return H

def number_sign(name, txt, loc, rot_z, size, Mbg, Mtxt, post=False):
    """Board with a big number (the only writing allowed). Faces -Y (before rot_z)."""
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z)))
    w = size * (0.5 + 0.55 * len(txt)); h = size * 1.15
    B.rbox(name + '_b', (w, 0.15, h), (0, 0, 0), Mbg, root, 0.08)
    cu = bpy.data.curves.new(name + '_t', 'FONT'); cu.body = txt; cu.size = size; cu.extrude = 0.03; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    try: cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', check_existing=True)
    except Exception: pass
    cu.materials.append(Mtxt); t = bpy.data.objects.new(name + '_t', cu); T.link(t); t.parent = root
    t.location = (0, -0.11, 0); t.rotation_euler = (rad(90), 0, 0)
    if post:
        T.cyl(name + '_p', 0.06, 0.06, loc[2] - h / 2, (0, 0.1, -(loc[2]) / 2 - h / 4), M('Steel', '#e8ecef'), seg=8).parent = root
    return root

def ride(c, f0, f1, s0, s1, ease_in=0.0, power=1.0, lift=0.0, every=1, arms='cross', over=None, slide='big'):
    """Key rider c (B.Blocky) lying feet-first, back on the big slide's floor, from arc length s0 to s1 over f0..f1.
    power > 1 = accelerating (gravity). arms 'cross' | 'up'. slide 'big' | 'red' | 'yellow'. Returns the per-frame (pos, t, n) list."""
    S = SLIDES[slide]; out = []; prev = None
    pose = dict(la=(25, -35), ra=(25, -35), le=125, re=125, ll=(0, 4), rl=(0, 4), head=(20, 0, 0)) if arms == 'cross' else \
        dict(la=(150, 30), ra=(150, 30), le=20, re=20, ll=(0, 12), rl=(0, 12), head=(-25, 0, 0))
    if over: pose.update(over)
    for f in range(f0, f1 + 1, every):
        u = (f - f0) / max(1, f1 - f0); u = u ** power
        sx = s0 + (s1 - s0) * u
        p, t, n = at_s(sx - 0.45 * c.h, slide)          # orient on the body's middle (no ends poking through tight curves)
        Z = -t; Y = -n; X = Y.cross(Z)
        R = Matrix((X, Y, Z)).transposed()
        e = R.to_euler('XYZ', prev) if prev else R.to_euler('XYZ'); prev = e
        U = c.U
        floor = p - S['r'] * n
        c.root.location = floor + n * (0.72 * U + 0.03 + lift) + t * (0.45 * c.h)   # head radius > torso depth: keep the hair off the floor
        c.root.rotation_euler = e
        c.pose(**pose); c.key(f); out.append((p, t, n))
    return out

def at_s(sx, slide='big'):
    """Centre point, tangent, floor normal of a slide at arc length sx (clamped)."""
    S = SLIDES[slide]; s = S['s']; sx = max(0.0, min(S['L'], sx))
    lo, hi = 0, len(s) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if s[mid] <= sx: lo = mid
        else: hi = mid
    u = (sx - s[lo]) / max(1e-6, s[hi] - s[lo])
    p = S['pts'][lo].lerp(S['pts'][hi], u)
    t = S['fr'][lo][0].lerp(S['fr'][hi][0], u).normalized(); n = S['fr'][lo][1].lerp(S['fr'][hi][1], u).normalized()
    return p, t, n

# ==================================================================================== POOL SIDE
def lifeguard_chair(loc=(12.6, 6.0, 0), rot_z=90):
    """Tall white lifeguard chair; seat top z 2.05; faces -X (rot_z 90) towards the pool. H: seat point."""
    root = B.empty('LGChair', loc, rot=(0, 0, rad(rot_z))); Mw = M('ChairW', '#ffffff', rough=0.35); Mr = M('ChairRed', '#e74c3c', rough=0.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = T.box(f'lgleg{sx}{sy}', (0.14, 0.14, 2.3), (sx * 0.5, sy * 0.45, 1.1), Mw, rot=(rad(-sy * 6), rad(sx * 6), 0)); o.parent = root
    for z in (0.6, 1.2): T.box(f'lgrung{z}', (1.0, 0.08, 0.08), (0, -0.48, z), Mw).parent = root
    T.box('lgseat', (0.9, 0.7, 0.12), (0, 0, 2.0), Mr).parent = root
    T.box('lgback', (0.9, 0.1, 0.9), (0, 0.4, 2.5), Mr).parent = root
    T.cyl('lgumbpole', 0.04, 0.04, 1.8, (0.45, 0.35, 2.9), Mw, seg=8).parent = root
    T.cyl('lgumb', 1.1, 0.05, 0.45, (0.45, 0.35, 3.8), M('UmbRed', '#e74c3c', rough=0.6), seg=8).parent = root
    return root

def snack_bar(loc=(1.5, -17.5, 0), name='Snack'):
    """Snack hut facing +Y: counter front y = loc.y + 2.3, counter top z 1.1, striped awning, giant nacho on the roof.
    Returns H with 'counter' (front-centre top point), 'tray' (main nacho tray root), 'root'."""
    H = {}; root = B.empty(name, loc)
    Mw = M('HutWall', '#fff4dc', rough=0.6); Mwood = M('HutWood', '#c98a4b', rough=0.6); Mroof = M('HutRoof', '#e74c3c', rough=0.5)
    B.rbox(name + '_body', (6.0, 3.6, 2.9), (0, -0.4, 1.45), Mw, root, 0.1)
    B.rbox(name + '_counter', (6.4, 0.9, 1.1), (0, 1.85, 0.55), Mwood, root, 0.06)
    B.rbox(name + '_ctop', (6.6, 1.1, 0.1), (0, 1.9, 1.1), M('CounterTop', '#ffffff', rough=0.3), root, 0.03)
    B.rbox(name + '_win', (5.0, 0.2, 1.2), (0, 1.42, 1.85), M('HutDark', '#5a3a22', rough=0.7), root, 0.04)
    aw = T.box(name + '_awn', (6.8, 1.9, 0.08), (0, 2.1, 3.0), T.stripes('Awning', B.lin('#e74c3c'), B.lin('#ffffff'), width=0.55, axis=0), rot=(rad(-18), 0, 0)); aw.parent = root
    for x in (-3.3, 3.3): T.cyl(f'{name}_pole{x}', 0.06, 0.06, 2.8, (x, 2.9, 1.4), M('ChairW', '#ffffff'), seg=8).parent = root
    B.rbox(name + '_roof', (6.4, 4.0, 0.3), (0, -0.4, 3.05), Mroof, root, 0.08)
    # giant nacho chip on the roof (no words)
    chip = T.tri_obj(name + '_bigchip', [(-1.3, 0, 0), (1.3, 0, 0), (0, 0, 2.3)], [(0, 1, 2)], M('Chip', '#f6c445', rough=0.6), root, solid=0.25)
    chip.location = (0, -0.4, 3.25)
    T.sphere(name + '_bigcheese', 0.55, (0.2, -0.55, 4.6), M('Cheese', '#ff9f1a', rough=0.25), (1.2, 0.6, 0.6)).parent = root
    for k, x in enumerate((-2.0, 2.2)):
        n = nachos(f'{name}_tray{k}', (x, 1.9, 1.15)); n.parent = root
    H['tray'] = nachos(f'{name}_traymain', (0, 1.9, 1.15)); H['tray'].parent = root
    H['counter'] = Vector(loc) + Vector((0, 2.35, 1.15)); H['root'] = root
    # cups + napkin holder
    for k in range(3): T.cyl(f'{name}_cup{k}', 0.07, 0.06, 0.2, (-2.9 + k * 0.18, 1.7, 1.25), M('CupRed', '#e74c3c'), seg=10).parent = root
    return H

def nachos(name, loc):
    """Paper boat tray of chips with melted cheese (root at the tray bottom)."""
    r = random.Random(len(name)); root = B.empty(name, loc)
    T.box(name + '_tray', (0.55, 0.38, 0.1), (0, 0, 0.05), T.stripes('TrayPaper', B.lin('#e74c3c'), B.lin('#ffffff'), width=0.06, axis=0)).parent = root
    Mc = M('Chip', '#f6c445', rough=0.6)
    for k in range(9):
        a = r.uniform(0, 6.28); x, y = r.uniform(-0.18, 0.18), r.uniform(-0.1, 0.1)
        t = T.tri_obj(f'{name}_c{k}', [(-0.08, 0, 0), (0.08, 0, 0), (0, 0, 0.13)], [(0, 1, 2)], Mc, root, solid=0.012)
        t.location = (x, y, 0.1); t.rotation_euler = (rad(r.uniform(-60, 60)), rad(r.uniform(-40, 40)), a)
    T.sphere(name + '_ch', 0.17, (0, 0, 0.13), M('Cheese', '#ff9f1a', rough=0.25), (1.3, 0.8, 0.35)).parent = root
    return root

def lounger(name, loc, rot_z=0.0, c='#ff6b6b'):
    root = B.empty(name, loc, rot=(0, 0, rad(rot_z))); Mf = M('LoungerW', '#ffffff', rough=0.4); Mc = M(f'Cush{c}', c, rough=0.7)
    T.box(name + '_seat', (0.75, 1.4, 0.1), (0, -0.35, 0.38), Mf).parent = root
    T.box(name + '_cush', (0.7, 1.3, 0.08), (0, -0.35, 0.47), Mc).parent = root
    T.box(name + '_back', (0.75, 0.85, 0.1), (0, 0.62, 0.66), Mc, rot=(rad(50), 0, 0)).parent = root
    for x in (-0.32, 0.32):
        for y in (-0.95, 0.3): T.box(f'{name}_leg{x}{y}', (0.06, 0.06, 0.38), (x, y, 0.19), Mf).parent = root
    return root

def umbrella(name, loc, c):
    root = B.empty(name, loc)
    T.cyl(name + '_p', 0.05, 0.05, 2.6, (0, 0, 1.3), M('ChairW', '#ffffff'), seg=8).parent = root
    T.cyl(name + '_c', 1.5, 0.05, 0.55, (0, 0, 2.55), M(f'Umb{c}', c, rough=0.6), seg=8).parent = root
    return root

def tube_ring(name, loc, c='#ff6fa5', r=0.55, rr=0.2):
    bm = bmesh.new()
    segs, ms = 20, 8
    rows = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rows.append([bm.verts.new(((r + rr * math.cos(b)) * math.cos(a), (r + rr * math.cos(b)) * math.sin(a), rr * math.sin(b)))
                     for b in [2 * math.pi * j / ms for j in range(ms)]])
    for i in range(segs):
        for j in range(ms):
            bm.faces.new([rows[i][j], rows[(i + 1) % segs][j], rows[(i + 1) % segs][(j + 1) % ms], rows[i][(j + 1) % ms]])
    o = T.mesh_obj(name, bm, M(f'Ring{c}', c, rough=0.3), smooth=True); o.location = loc; return o

def pool_props(seed=3, detail=1.0):
    """Loungers, umbrellas, palms round the main pool; tables by the snack bar; queue rope by the stairs."""
    r = random.Random(seed); cols = ['#ff6b6b', '#4ecdc4', '#ffd166', '#ff8fab', '#6c8cff']
    for i in range(6):
        y = -6 + i * 2.6
        lounger(f'loungW{i}', (-11.6, y, 0), -90, cols[i % 5])
        if i % 2 == 0: umbrella(f'umbW{i}', (-13.4, y + 1.3, 0), cols[(i + 2) % 5])
    for i in range(4):
        y = -6.5 + i * 2.6
        lounger(f'loungE{i}', (15.2, y, 0), 90, cols[(i + 3) % 5])
    umbrella('umbE0', (17.0, -4.0, 0), '#4ecdc4')
    for i, (x, y, h) in enumerate([(-15, 12, 7.5), (-16, -12, 6.5), (18, 10, 7.0), (19, -13, 8.0), (-9, 16, 6.0), (-24, -6, 7.0), (24, 22, 7.5), (-20, 30, 6.5)]):
        palm(f'palm{i}', (x, y, 0), h, lean=r.uniform(-8, 8))
    for i, (x, y) in enumerate([(-6, -23), (9, -23), (-6, -28), (9, -28)]):
        T.cyl(f'table{i}', 0.6, 0.6, 0.06, (x, y, 0.75), M('ChairW', '#ffffff'), seg=16)
        T.cyl(f'tablel{i}', 0.05, 0.05, 0.75, (x, y, 0.375), M('ChairW', '#ffffff'), seg=8)
        umbrella(f'tumb{i}', (x, y, 0), cols[i % 5])
    # queue rope (posts + sagging ropes)
    Mpost = M('QPost', '#ffd23f', rough=0.3); Mrope = M('QRope', '#2e86de', rough=0.6)
    lanes = [9.4, 11.4, 13.4, 15.4]
    for k, x in enumerate(lanes):
        for j, y in enumerate((30.0, 34.0, 38.0)):
            T.cyl(f'qp{k}{j}', 0.06, 0.06, 1.0, (x, y, 0.5), Mpost, seg=8); T.sphere(f'qpb{k}{j}', 0.09, (x, y, 1.02), Mpost, seg=10, ring=6)
        for j in range(2):
            y0, y1 = 30.0 + 4 * j, 34.0 + 4 * j
            T.tube(f'qr{k}{j}', [(x, y0, 0.92), (x, (y0 + y1) / 2, 0.75), (x, y1, 0.92)], 0.025, Mrope)
    if detail >= 0.5:
        for i in range(10): tube_ring(f'float{i}', (r.uniform(-6, 9), r.uniform(-8, -1) if i % 2 else r.uniform(-8, 6), WATER_Z + 0.08), cols[i % 5], 0.45, 0.16)

# ==================================================================================== KIDDIE AREA + BACKGROUND SLIDES
def lazy_river(n_tubes=9, seed=2):
    """Island + floating tubes. Returns H with 'centre', 'r' (mid radius), 'tubes' (list of (obj, angle))."""
    c = Vector((*POOLS['lazy'][1], 0)); rm = 10.75; H = dict(centre=c, r=rm, tubes=[])
    r = random.Random(seed); cols = ['#ff6fa5', '#ffd166', '#4ecdc4', '#6c8cff', '#ff9f43']
    for i, a in enumerate([2 * math.pi * k / 5 + 0.3 for k in range(5)]):
        palm(f'ipalm{i}', (c.x + math.cos(a) * 4.5, c.y + math.sin(a) * 4.5, 0), r.uniform(5, 7))
    T.cyl('islandrock', 2.0, 1.2, 1.6, (c.x, c.y, 0.8), M('Rock', '#9aa3a8', rough=0.9), seg=7)
    for i in range(n_tubes):
        a = 2 * math.pi * i / n_tubes + r.uniform(-.2, .2)
        o = tube_ring(f'lr_tube{i}', (c.x + math.cos(a) * rm, c.y + math.sin(a) * rm, WATER_Z + 0.08), cols[i % 5], 0.62, 0.24)
        H['tubes'].append((o, a))
    return H

def baby_slide(loc=(-22.0, -20.0, 0)):
    """Tiny plastic slide (top z 1.3) sliding -Y into the baby pool. H: top point, bottom point."""
    root = B.empty('BabySlide', loc); Mp = M('BabyPink', '#ff8fc8', rough=0.3); My = M('BabyYel', '#ffe066', rough=0.3)
    B.rbox('bs_plat', (1.2, 1.0, 0.15), (0, 0.9, 1.25), My, root, 0.05)
    for sx in (-0.5, 0.5):
        for sy in (0.45, 1.35): B.rbox(f'bs_leg{sx}{sy}', (0.12, 0.12, 1.3), (sx, sy, 0.65), My, root, 0.03)
    s = B.rbox('bs_slide', (0.8, 2.2, 0.12), (0, -0.4, 0.68), Mp, root, 0.05, rot=(rad(-32), 0, 0))
    for sx in (-0.42, 0.42): B.rbox(f'bs_side{sx}', (0.08, 2.2, 0.25), (sx, -0.4, 0.8), Mp, root, 0.03, rot=(rad(-32), 0, 0))
    for k in range(4): B.rbox(f'bs_rung{k}', (1.0, 0.08, 0.08), (0, 1.5, 0.3 + k * 0.3), My, root, 0.02)
    return dict(top=Vector(loc) + Vector((0, 0.6, 1.33)), bottom=Vector(loc) + Vector((0, -1.3, 0.12)), root=root)

def tube_slide(loc=(-50.0, 26.0, 0)):
    """6 m tower with a green closed tube spiralling down to a splash pool (exit mouth facing +X/-Y).
    H: 'mouth' (exit point), 'mouth_dir', 'stink' (3 wavy lines to animate)."""
    H = {}; c = Vector(loc); Mg = M('TubeGreen', '#3ccf6a', rough=0.25); Mt = M('TowerTeal', '#1fb5a8')
    for sx in (-1, 1):
        for sy in (-1, 1): B.rbox(f'tst_leg{sx}{sy}', (0.3, 0.3, 6.2), (c.x + sx * 1.2, c.y + sy * 1.2, 3.1), Mt, bevel=0.04)
    T.box('tst_plat', (2.8, 2.8, 0.2), (c.x, c.y, 6.1), M('Platform', '#2e86de'))
    pts = []
    for i in range(41):
        u = i / 40; a = math.pi * 0.25 + u * 2 * math.pi * 1.25; rr = 3.4
        pts.append((c.x + math.cos(a) * rr, c.y + math.sin(a) * rr, 6.4 - u * 5.6))
    end = Vector(pts[-1]); out = Vector((-math.sin(math.pi * 0.25 + 2 * math.pi * 1.25), math.cos(math.pi * 0.25 + 2 * math.pi * 1.25), 0)).normalized()
    pts += [tuple(end + out * 2.2 + Vector((0, 0, -0.35)))]
    cu = bpy.data.curves.new('TubeSlide', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.62; cu.bevel_resolution = 4
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_endpoint_u = True; sp.order_u = 3
    cu.materials.append(Mg); o = bpy.data.objects.new('TubeSlide', cu); T.link(o)
    o.modifiers.new('s', 'SOLIDIFY').thickness = 0.06
    for k in range(5):
        u = (k + 0.5) / 5; a = math.pi * 0.25 + u * 2 * math.pi * 1.25; z = 6.4 - u * 5.6
        T.cyl(f'tst_sup{k}', 0.12, 0.12, max(0.2, z - 0.6), (c.x + math.cos(a) * 3.4, c.y + math.sin(a) * 3.4, max(0.1, z - 0.6) / 2), M('Steel', '#e8ecef'), seg=8)
    H['mouth'] = Vector(pts[-1]); H['mouth_dir'] = out
    # stink lines: wavy pale-green squiggles rising from the mouth (animate .location.z / scale)
    Ms = M('Stink', '#b9f27a', rough=0.6, emit=0.4)
    H['stink'] = []
    for k in range(3):
        base = H['mouth'] + out * 0.3 + Vector(((k - 1) * 0.45, (k - 1) * 0.2, 0.7))
        q = [tuple(base + Vector((0.12 * math.sin(j * 1.7), 0, 0.18 * j))) for j in range(7)]
        H['stink'].append(T.tube(f'stink{k}', q, 0.035, Ms))
    return H

def twisty_tower(loc=(26.0, 50.0, 0)):
    """Background tower with two open spiral slides (red + yellow) into the 'twist' pool."""
    c = Vector(loc); Mt = M('TowerTeal', '#1fb5a8'); h = 15.0
    for sx in (-1, 1):
        for sy in (-1, 1): B.rbox(f'tw_leg{sx}{sy}', (0.35, 0.35, h), (c.x + sx * 1.5, c.y + sy * 1.5, h / 2), Mt, bevel=0.05)
    T.box('tw_plat', (3.6, 3.6, 0.25), (c.x, c.y, h), M('Platform', '#2e86de'))
    T.cyl('tw_roof', 2.8, 0.2, 2.0, (c.x, c.y, h + 2.6), M('TwRoof', '#e74c3c'), seg=8)
    for k in range(4): T.cyl(f'tw_rp{k}', 0.07, 0.07, 2.4, (c.x + 1.6 * math.cos(k * 1.57 + .78), c.y + 1.6 * math.sin(k * 1.57 + .78), h + 1.2), M('Steel', '#e8ecef'), seg=6)
    for j, (col, a0, turns, rr) in enumerate([('#e74c3c', 0.0, 1.6, 4.2), ('#ffd23f', math.pi, 1.3, 6.2)]):
        pts, hints = [], []
        n = 120
        for i in range(n + 1):
            u = i / n; a = a0 + u * 2 * math.pi * turns
            p = Vector((c.x + math.cos(a) * rr, c.y + math.sin(a) * rr - u * 6.0, h - 0.3 - u * (h - 1.6))); pts.append(p)
            hints.append((Vector((c.x, c.y - u * 6.0, p.z + 3)) - p).normalized() * 0.4 + Vector((0, 0, 1)))
        fr = _frames(pts, hints)
        sweep(f'tw_slide{j}', pts, fr, r=0.62, span=100, mat=M(f'TwS{col}', col, rough=0.25), thick=0.08)
        sl = [0.0]
        for i in range(1, len(pts)): sl.append(sl[-1] + (pts[i] - pts[i - 1]).length)
        SLIDES[('red', 'yellow')[j]] = dict(pts=pts, fr=fr, s=sl, L=sl[-1], r=0.58, marks=dict(end=sl[-1]))
        for i in range(10, n, 14):
            p = pts[i]; T.cyl(f'tw_sup{j}_{i}', 0.1, 0.1, p.z - 0.6, (p.x, p.y, (p.z - 0.6) / 2), M('Steel', '#e8ecef'), seg=6)

# ==================================================================================== FX
def splash(name, loc, f, size=1.0, n=14, seed=1, life=8):
    """Water splash at frame f: a crown ring that grows and sinks + droplets thrown up and out (all vanish by f+life)."""
    r = random.Random(seed); Mw = M('SplashW', '#e9fbff', rough=0.05, emit=0.25); loc = Vector(loc)
    crown = T.cyl(name + '_crown', 0.5, 0.3, 0.6, loc, Mw, seg=20); crown.data.polygons.foreach_set('use_smooth', [True] * len(crown.data.polygons))
    for ff, sc, zz in ((f - 1, 0.001, 0), (f, 0.6, 0.2), (f + 2, 1.6, 0.45), (f + life - 2, 2.2, 0.1), (f + life, 0.001, -0.3)):
        crown.scale = (sc * size, sc * size, (sc if sc > 0.01 else 0.001) * size); crown.location = loc + Vector((0, 0, zz * size))
        crown.keyframe_insert('scale', frame=max(1, ff)); crown.keyframe_insert('location', frame=max(1, ff))
    for i in range(n):
        d = T.sphere(f'{name}_d{i}', 0.09 * size * r.uniform(0.7, 1.4), loc, Mw, seg=8, ring=6)
        a = r.uniform(0, 2 * math.pi); sp = r.uniform(0.8, 2.0) * size; up = r.uniform(1.2, 2.6) * size
        for k, ff in enumerate(range(f - 1, f + life + 1)):
            tt = max(0, ff - f) / 12 * 2.4
            p = loc + Vector((math.cos(a) * sp * tt, math.sin(a) * sp * tt, max(-0.2, up * tt - 4.5 * tt * tt)))
            d.location = p; s = 0.001 if ff < f or ff >= f + life else 1.0; d.scale = (s, s, s)
            d.keyframe_insert('location', frame=max(1, ff)); d.keyframe_insert('scale', frame=max(1, ff))
    return crown

def rope_line(name, a, b, posts=None, c='#2e86de'):
    """Queue/keep-back rope between posts (yellow posts every ~3 m from a to b, ground points)."""
    a, b = Vector(a), Vector(b); n = posts or max(1, int((b - a).length / 3.0)); Mp = M('QPost', '#ffd23f', rough=0.3)
    pts = [a.lerp(b, i / n) for i in range(n + 1)]
    for i, p in enumerate(pts):
        T.cyl(f'{name}_p{i}', 0.06, 0.06, 1.0, (p.x, p.y, p.z + 0.5), Mp, seg=8); T.sphere(f'{name}_b{i}', 0.09, (p.x, p.y, p.z + 1.02), Mp, seg=10, ring=6)
    for i in range(n):
        p, q = pts[i], pts[i + 1]
        T.tube(f'{name}_r{i}', [(p.x, p.y, p.z + 0.92), ((p.x + q.x) / 2, (p.y + q.y) / 2, p.z + 0.75), (q.x, q.y, q.z + 0.92)], 0.025, M(f'QRope{c}', c, rough=0.6))

def flipflop(name, c='#ffd23f'):
    """A loose yellow flip-flop (for the one that flies off): sole + Y strap. Root at the sole centre."""
    root = B.empty(name)
    B.rbox(name + '_sole', (0.11, 0.27, 0.03), (0, 0, 0), M('FlipFlop', c, rough=0.5), root, 0.012)
    T.tube(name + '_strap', [(-0.05, 0.03, 0.01), (0, -0.07, 0.05), (0.05, 0.03, 0.01)], 0.008, M('Strap', '#2e86de'), root)
    return root

def clipboard(name='clipboard'):
    """Greg's clipboard (root at the grip end; board along -Z of the hand). Paper has grey lines, no words."""
    root = B.empty(name)
    B.rbox(name + '_b', (0.34, 0.025, 0.46), (0, 0, -0.23), M('Board', '#b07a4c', rough=0.6), root, 0.015)
    T.box(name + '_p', (0.29, 0.006, 0.38), (0, -0.016, -0.25), M('Paper', '#ffffff', rough=0.8)).parent = root
    for k in range(6): T.box(f'{name}_l{k}', (0.2, 0.004, 0.012), (0, -0.021, -0.13 - k * 0.05), M('Lines', '#9aa3a8')).parent = root
    T.box(name + '_clip', (0.12, 0.04, 0.05), (0, -0.016, -0.02), M('Steel', '#e8ecef', rough=0.35, metal=0.4)).parent = root
    return root

def pen(name='pen'):
    root = B.empty(name); T.cyl(name + '_b', 0.008, 0.008, 0.13, (0, 0, -0.065), M('PenBlue', '#2e86de'), seg=8).parent = root; return root

def hold(c, obj, side='R', local=(0, 0, -0.85), rot=(0, 0, 0)):
    """Parent a prop to a hand (elbow empty space; hand centre = (0, 0, -0.86 U))."""
    e = c.el[side]; obj.parent = e; obj.location = Vector(local) * c.U if max(abs(x) for x in local) < 3 else Vector(local); obj.rotation_euler = rot
    return obj

# ==================================================================================== CAST
def hero(name='hero'):
    """THE NARRATOR (slide tester): teen, messy light-brown hair, TEAL staff tank top (bare arms), RED board shorts with a white
    side stripe, bare feet in YELLOW flip-flops. c.flip = {'L': sole, 'R': sole} (hide one when it flies off)."""
    c = B.Blocky(name, 1.62, shirt='#1fb5a8', pants='#e0473c', skin='#f0c9a0', shoes='#f0c9a0', hair='#9a6432', hair_style='messy')
    _bare_upper_arms(c, '#f0c9a0')
    U = c.U; c.flip = {}
    for sd in ('L', 'R'):
        c.flip[sd] = B.rbox(f'{name}.ff{sd}', (1.05 * U, 1.35 * U, 0.1 * U), (0, -0.1 * U, -1.03 * U), M('FlipFlop', '#ffd23f', rough=0.5), c.kn[sd], 0.04 * U)
        T.tube(f'{name}.ffs{sd}', [(-0.4 * U, -0.1 * U, -0.98 * U), (0, -0.55 * U, -0.9 * U), (0.4 * U, -0.1 * U, -0.98 * U)], 0.05 * U, M('Strap', '#2e86de'), c.kn[sd])
        B.rbox(f'{name}.stripe{sd}', (0.1 * U, 1.0 * U, 0.9 * U), ((1 if sd == 'L' else -1) * 0.5 * U, 0, -0.45 * U), M('White', '#ffffff'), c.hip[sd], 0.03 * U)
    return c

def _bare_upper_arms(c, skin):
    Msk = M(f'skin{skin}', skin)
    for sd in ('L', 'R'):
        o = bpy.data.objects[f'{c.name}.uarm{sd}']; o.data.materials.clear(); o.data.materials.append(Msk)
        # tank-top straps cover the shoulder top
        B.rbox(f'{c.name}.tstrap{sd}', (0.5 * c.U, 1.02 * c.U, 0.25 * c.U), ((1 if sd == 'L' else -1) * 0.55 * c.U, 0, 1.92 * c.U), M(f'{c.name}_shirt', '#1fb5a8'), c.pelvis, 0.05 * c.U)

def greg(name='greg'):
    """GREG (manager): big guy, belly, dark-teal staff polo, khaki shorts, teal cap, black sunglasses, silver whistle on a cord,
    white socks + sneakers. Use W.clipboard() + W.hold(g, cb, 'L')."""
    c = B.Blocky(name, 1.85, shirt='#127a72', pants='#cdb68a', skin='#e8b98c', shoes='#f4f4f4', hat=('cap', '#127a72'),
                 hair='#6b6b6b', hair_style='short', glasses='plain', belly=0.7, sleeves='#127a72')
    U = c.U; Ms = M('Whistle', '#cfd6dc', rough=0.25, metal=0.8)
    pts = [(math.sin(a) * 0.62 * U, -(0.5 + 0.7 * 0.6) * U - 0.02 * U * math.cos(a), 2.0 * U - math.cos(a) * 0.5 * U) for a in [rad(-70 + 14 * i) for i in range(11)]]
    T.tube(f'{name}.cord', pts, 0.03 * U, M('Cord', '#111111'), c.pelvis)
    T.cyl(f'{name}.whistle', 0.09 * U, 0.09 * U, 0.28 * U, (0, -(0.5 + 0.42) * U - 0.08 * U, 1.42 * U), Ms, seg=10, rot=(0, rad(90), 0)).parent = c.pelvis
    return c

def lifeguard(name='lifeguard'):
    """LIFEGUARD: red tank + red shorts, tanned, zinc-white nose stripe NO (face stays clean), and a big white crash HELMET
    with a red stripe and chin strap. Holds a red rescue tube (W.rescue_tube)."""
    c = B.Blocky(name, 1.78, shirt='#e8433a', pants='#e8433a', skin='#c98f62', shoes='#c98f62', hair='#2a1d14', hair_style='short')
    _bare_upper_arms(c, '#c98f62')
    for sd in ('L', 'R'): bpy.data.objects[f'{name}.tstrap{sd}'].data.materials[0] = M(f'{name}_shirt', '#e8433a')
    U, hr, hh = c.U, c.hr, c.hh; z = hh + 0.04 * U
    Mw = M('HelmetW', '#ffffff', rough=0.2); Mr = M('HelmetR', '#e74c3c', rough=0.3)
    def dome(nm, r, sx, sy, sz, m, base):          # half-sphere shell sitting on the head above the eyes
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=r)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
        o = T.mesh_obj(nm, bm, m, smooth=True); o.scale = (sx, sy, sz); o.location = (0, 0.04 * U, base); o.parent = c.head
        o.modifiers.new('s', 'SOLIDIFY').thickness = 0.05 * U; return o
    base = z - 0.3 * U                               # just above the eye tops (eyes stay visible for every expression)
    dome(f'{name}.helm', hr * 1.28, 1, 1.06, 1.05, Mw, base)
    dome(f'{name}.hstripe2', hr * 1.3, 0.18, 1.07, 1.06, Mr, base)
    T.cyl(f'{name}.hrim', hr * 1.3, hr * 1.3, 0.12 * U, (0, 0.04 * U, base + 0.04 * U), Mw, seg=28).parent = c.head
    T.box(f'{name}.visor', (1.6 * hr, 0.55 * hr, 0.07 * U), (0, -1.15 * hr, base + 0.02 * U), Mw, rot=(rad(-10), 0, 0)).parent = c.head
    for s in (1, -1): T.box(f'{name}.strap{s}', (0.05 * U, 0.08 * U, 0.6 * U), (s * hr * 1.02, -0.1 * U, base - 0.3 * U), M('Cord', '#111111')).parent = c.head
    return c

def rescue_tube(name='rescue'):
    root = B.empty(name); B.rbox(name + '_b', (0.16, 0.12, 0.85), (0, 0, -0.42), M('RescueRed', '#e74c3c', rough=0.4), root, 0.05); return root

KID_LOOKS = [dict(shirt='#ff6fa5', pants='#ff6fa5', hair='#f2d26a', hair_style='long'),
             dict(shirt='#4ecdc4', pants='#2e86de', hair='#2a1d14', hair_style='spiky', glasses='plain'),
             dict(shirt='#ffd166', pants='#6c8cff', hat=('beanie', '#ff9f43')),
             dict(shirt='#9b59b6', pants='#ff9f43', hair='#c94f2a', hair_style='bun'),
             dict(shirt='#2ecc71', pants='#1d4f91', hair='#4a2c1a', hair_style='quiff'),
             dict(shirt='#ff9f43', pants='#e74c3c', hat=('cap', '#2e86de'), hair='#1e1a18'),
             dict(shirt='#6c8cff', pants='#ffd166', hair='#e8d6a8', hair_style='short', glasses='plain'),
             dict(shirt='#e74c3c', pants='#ffffff', hair='#2a1d14', hair_style='long')]
def kid(i, name=None):
    """Kids in swimwear: bright suits, bare legs, each a different hair/cap/goggles and height (1.15-1.4 m); some wear arm floaties."""
    d = dict(KID_LOOKS[i % len(KID_LOOKS)]); sk = B.SKINS[(i * 3) % 5]
    c = B.Blocky(name or f'kid{i}', 1.15 + (i * 0.07) % 0.26, skin=sk, shoes=sk, **d)
    if i % 3 == 0:
        for sd in ('L', 'R'):
            o = T.cyl(f'{c.name}.floatie{sd}', 0.62 * c.U, 0.62 * c.U, 0.5 * c.U, (0, 0, -0.35 * c.U), M('Floatie', '#ff9f43', rough=0.3), seg=16); o.parent = c.sh[sd]
    return c

GUEST_LOOKS = [dict(shirt='#ffffff', pants='#2e86de', hair='#3a2a1a', hair_style='short', glasses='plain'),
               dict(shirt='#ff8fab', pants='#ff8fab', hair='#f2d26a', hair_style='bun', hat=('sun', '#e9d19a', '#ff8fab')),
               dict(shirt='#ffd166', pants='#1d4f91', hair='#1e1a18', hair_style='quiff'),
               dict(shirt='#4ecdc4', pants='#4ecdc4', hair='#c94f2a', hair_style='long', glasses='plain'),
               dict(shirt='#e74c3c', pants='#34495e', hat=('cap', '#ffffff'), hair='#2a2a2a'),
               dict(shirt='#9b59b6', pants='#ffffff', hair='#d9d9d9', hair_style='short', belly=0.4)]
def guest(i, name=None):
    d = dict(GUEST_LOOKS[i % len(GUEST_LOOKS)]); sk = B.SKINS[(i * 2 + 1) % 5]
    return B.Blocky(name or f'guest{i}', 1.65 + (i * 0.05) % 0.25, skin=sk, shoes=sk, **d)

def extras(specs, f0, f1, seed=2):
    """Background people with life: specs = [(cast, i, loc, rot_z, pose, expr)], cast 'kid'|'guest'; pose may be 'a|b' (alternates)."""
    rr = random.Random(seed); out = []
    for k, (cast, i, loc, rz, pose, expr) in enumerate(specs):
        c = (kid if cast == 'kid' else guest)(i, f'xtra{k}_{cast}{i}')
        ph = rr.uniform(0, 6.28); per = rr.choice((6, 8, 10))
        for j, f in enumerate(range(f0, f1 + per, per)):
            f = min(f, f1); hd = (rr.uniform(-12, 8), 25 * math.sin(ph + j * 1.3), rr.uniform(-6, 6))
            ps = pose.split('|'); pz = ps[j % len(ps)]
            c.at(f, loc, rz, pz, None, head=hd, lift=0.04 * (j % 2) if pz in ('cheer', 'wave_a', 'clap_a', 'panic_a') else 0.0)
        c.face(f0, expr); out.append(c)
    return out

# ==================================================================================== ALL
def park(detail=1.0, kiddie=True, twisty=True, props=True):
    """Build the whole shared park. Returns H (merged handles). detail < 1 drops far trees/cars/fence for cheap far shots."""
    H = dict(ground(detail))
    H.update(big_slide(detail))
    H['chair'] = lifeguard_chair()
    H['snack'] = snack_bar()
    if props: pool_props(detail=detail)
    if kiddie:
        H['lazy'] = lazy_river(); H['baby'] = baby_slide(); H['tube'] = tube_slide()
    if twisty: twisty_tower()
    return H
