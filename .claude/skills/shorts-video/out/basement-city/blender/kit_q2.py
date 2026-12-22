"""Helpers for shots 05-07 of basement-city (quarter 2).   import kit_q2 as Q   (after import world as W)
GENERAL  Q.path(P) smooth camera path | Q.run(s, mode, KEYF, file) render switch (adds 's:1,8,15' = contact strip) | Q.ik / Q.act hands on points | Q.chain rope that can hang, sway or float
MARKET   mush_mesh / mushroom / grow_light giant glowing mushrooms | stall(kind) | mask(k) + mask_rack | top_mesh spinning top | wet_floor
SEA      sea water, whale, jetty, cave roof with moving light, tiny cliff houses, boat with real oars
FLIP     ceiling town, plaza, dust clouds
"""
import bpy, bmesh, math, random, os, subprocess
from mathutils import Vector, Euler, Matrix, noise
import world as W
T, B, BT, A, K, V, M, put, join, two = W.T, W.B, W.BT, W.A, W.K, W.V, W.M, W.put, W.join, W.two; NT, mk, light = V.NT, V.mk, V.light; rad = math.radians; _P = W._P
Vec = Vector

# ============================================================================================ GENERAL
def threads(s):
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '2'))
def path(P):
    """P = [(frame, camera xyz, target xyz, lens[, roll])] -> fn(f) = (loc, target, lens, roll). Catmull-Rom: one smooth move."""
    rows = [(p[0], (*p[1], *p[2], p[3], p[4] if len(p) > 4 else 0.0)) for p in P]
    def fn(f):
        n = len(rows); i = next((k for k in range(n - 1) if rows[k][0] <= f <= rows[k + 1][0]), 0 if f < rows[0][0] else n - 2); f0, f1 = rows[i][0], rows[i + 1][0]; t = min(1, max(0, (f - f0) / (f1 - f0))); R = [rows[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2)]; o = []
        for j in range(8):
            q = [r[1][j] for r in R]; ts = [r[0] for r in R]; m0 = (q[2] - q[0]) / max(1, ts[2] - ts[0]) * (f1 - f0); m1 = (q[3] - q[1]) / max(1, ts[3] - ts[1]) * (f1 - f0)
            o.append(q[1] * (2 * t ** 3 - 3 * t * t + 1) + m0 * (t ** 3 - 2 * t * t + t) + q[2] * (3 * t * t - 2 * t ** 3) + m1 * (t ** 3 - t * t))
        return Vector(o[:3]), Vector(o[3:6]), o[6], o[7]
    return fn
def run(s, mode, KEYF, file):
    """A.render_block plus 's:1,8,15' = several test frames in one process and one picture strip renders/tmp/shotNN-strip.jpg."""
    threads(s)
    if not mode.startswith('s:'): return A.render_block(s, mode, KEYF, file)
    fs = mode[2:].split(','); D = os.path.dirname(os.path.dirname(os.path.abspath(file))); NN = os.path.basename(file)[4:6]
    for f in fs: A.render_block(s, f, {}, file)
    subprocess.run(['montage'] + [f'{D}/renders/tmp/shot{NN}-f{int(f):02d}.jpg' for f in fs] + ['-tile', f'{min(4, len(fs))}x', '-geometry', '+3+3', f'{D}/renders/tmp/shot{NN}-strip.jpg'], check=False)

def ik(c, side, target):
    """Arm angles ((fwd, out), bend) that put c's hand on target (space of c.root's parent). Call after c.root + pose are set. (from every-volcano kit_q2)"""
    mx = lambda o: Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); t = (mx(c.root) @ mx(c.pelvis)).inverted() @ Vector(target) - c.sh[side].location; sx = 1 if side == 'L' else -1; L1, L2 = .75 * c.U, .86 * c.U
    r2 = math.hypot(t.x, t.z); th, z = min(((math.atan2(t.x, t.z), r2), (math.atan2(-t.x, -t.z), -r2)), key=lambda q: abs(q[0])); d = min(math.hypot(t.y, z), (L1 + L2) * .999); b = math.acos(max(-1, min(1, (d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2))))
    return (math.degrees(math.atan2(-t.y, -z) - math.atan2(L2 * math.sin(b), L1 + L2 * math.cos(b))), -sx * math.degrees(th)), math.degrees(b)
def act(c, f, loc, rz, pose='stand', R=None, L=None, expr=None, **ov):
    """One key in the space of c.root's parent; R / L = points the hands must hold."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.P(pose, **ov)
    if R is not None: ov['ra'], ov['re'] = ik(c, 'R', R)
    if L is not None: ov['la'], ov['le'] = ik(c, 'L', L)
    c.P(pose, **ov); c.key(f)
    if expr: c.face(f, expr)
def chain(name, loc, parent, n, seg, r, m, tip=True):
    """Rope of n stiff links hanging along -Z from loc. Returns the empties: rotate each to bend it (keys: Q.bend)."""
    L = []; p = parent
    for k in range(n):
        e = B.empty(f'{name}{k}', loc if k == 0 else (0, 0, -seg), p); T.cyl(f'{name}c{k}', r, r, seg * 1.12, (0, 0, -seg / 2), m, seg=8).parent = e
        if tip and k == n - 1: T.sphere(f'{name}t', r * 1.9, (0, 0, -seg), m, seg=10, ring=8).parent = e
        L.append(e); p = e
    return L
def bend(L, f, a, sway=0.0, ph=0.0, base=None):
    """Key a chain: a = total bend about X (deg, 180 = straight up), spread over the links, plus a sway wave."""
    n = len(L)
    for k, e in enumerate(L): e.rotation_euler = (rad(a / n * 1.0) if base is None or k else rad(base), rad(sway * math.sin(ph + k * .9)), 0); e.keyframe_insert('rotation_euler', frame=f)

# ============================================================================================ MARKET
def wet_floor(name='WetStone', cols=('#4a3a7c', '#6a4a8e', '#3d5a94', '#7d5486'), scale=1.05, wet=.5, grout='#171033'):
    """Irregular flagstones, rounded edges, dark joints, smooth puddles that mirror the lights."""
    if name in B._M: return B._M[name]
    g = mk(name); N, L, p = g.N, g.L, g.p; P = g.g.outputs['Position']; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .74, 1); L.new(P, mp.inputs['Vector']); wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 1.4; L.new(mp.outputs[0], wn.inputs['Vector']); wm = N.new('ShaderNodeVectorMath'); wm.operation = 'MULTIPLY_ADD'; L.new(wn.outputs['Color'], wm.inputs[0]); wm.inputs[1].default_value = (.16, .16, 0); L.new(mp.outputs[0], wm.inputs[2])
    v = [N.new('ShaderNodeTexVoronoi') for _ in range(2)]; v[0].feature = 'DISTANCE_TO_EDGE'
    for q in v: q.inputs['Scale'].default_value = scale; q.inputs['Randomness'].default_value = .62; q.voronoi_dimensions = '2D'; L.new(wm.outputs[0], q.inputs['Vector'])
    e = g.rng(v[0].outputs['Distance'], .012, .055); rnd = N.new('ShaderNodeSeparateColor'); L.new(v[1].outputs['Color'], rnd.inputs[0]); c = g.ramp(rnd.outputs[0], [(0, cols[0]), (.33, cols[1]), (.66, cols[2]), (1, cols[3])], 'CONSTANT' if 0 else 'LINEAR'); fine = g.noise(P, 5.0, 5); c = g.mix(g.rng(fine, .35, .7, .35, 0), c, '#1c1440'); c = g.mix(e, grout, c); L.new(c, p.inputs['Base Color'])
    pud = g.noise(P, .55, 3, .4); w = g.rng(pud, .46 - (wet - .5) * .3, .56 - (wet - .5) * .3); L.new(g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', 1.0, w), .34), .07), p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value = .75
    h = g.math('ADD', g.math('MULTIPLY', g.rng(v[0].outputs['Distance'], .0, .12), .8), g.math('MULTIPLY', fine, .35)); b = N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .05; L.new(g.math('MULTIPLY', g.math('SUBTRACT', 1.0, g.math('MULTIPLY', w, .85)), .9), b.inputs['Strength']); L.new(h, b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p); return g.m

def _mush_mats():
    if 'MuCap' in B._M: return [B._M[k] for k in ('MuCap', 'MuSpot', 'MuGill', 'MuStem')]
    out = []
    for nm in ('MuCap', 'MuSpot', 'MuGill', 'MuStem'):
        g = mk(nm); N, L, p = g.N, g.L, g.p; oi = N.new('ShaderNodeObjectInfo'); C, lv = oi.outputs['Color'], oi.outputs['Alpha']; O = g.tc.outputs['Object']; q = g.xyz(O); r = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Y'], q['Y'])))
        p.inputs['Roughness'].default_value = .42
        if nm == 'MuCap':
            nz = g.noise(O, 7.0, 4, .5); c = g.mix(g.rng(nz, .34, .68, 0, .45), C, '#2a1160'); L.new(c, p.inputs['Base Color']); L.new(g.mix(g.rng(nz, .3, .7, .0, .35), C, '#ffffff', 'SCREEN'), p.inputs['Emission Color']); e = g.math('MULTIPLY', g.rng(r, .12, .50, .16, .80), g.rng(nz, .25, .75, 1.15, .75)); k = .95
        elif nm == 'MuSpot': c = g.mix(.72, C, '#fff6e0'); L.new(c, p.inputs['Base Color']); L.new(c, p.inputs['Emission Color']); e = g.val('one', 1.0); k = 1.15
        elif nm == 'MuGill': c = g.mix(g.rng(r, .10, .46), '#fff3d0', C); L.new(C, p.inputs['Base Color']); L.new(c, p.inputs['Emission Color']); e = g.rng(r, .10, .50, .74, .60); k = 1.0
        else: nz = g.noise(O, 16.0, 4); c = g.mix(.45, C, '#efe2ff'); c = g.mix(g.rng(nz, .4, .7, 0, .5), c, '#4a3a86'); L.new(c, p.inputs['Base Color']); L.new(c, p.inputs['Emission Color']); e = g.rng(q['Z'], .1, .8, .05, .62); k = .8
        L.new(g.math('MULTIPLY', g.math('MULTIPLY', e, lv), k * T.gain()), p.inputs['Emission Strength']); T.add_haze(N, L, p); out.append(g.m)
    return out
def mush_mesh(k):
    """Giant mushroom, 1 unit tall, cap radius about .5. 4 shapes: dome, bell, wide umbrella, pointed."""
    key = f'P_mush{k % 4}'
    if key in _P: return _P[key]
    Ca, Sp, Gi, St = _mush_mats(); r = random.Random(k + 5); R, H0, sq = [(.50, .34, 1.0), (.36, .46, 1.35), (.62, .22, .8), (.44, .42, 1.1)][k % 4]; rim = 1 - H0; n = 56; o = []
    prof = [(math.sin(t * math.pi / 2) ** (1 / sq), math.cos(t * math.pi / 2)) for t in [j / 14 for j in range(15)]]
    if k % 4 == 3: prof = [(a, b + .34 * max(0, 1 - a * 1.9)) for a, b in prof]
    wob = lambda a, q: 1 + q * (.05 * math.sin(a * 3 + k) + .03 * math.sin(a * 7 + k * 2))
    bm = bmesh.new(); ring = [[bm.verts.new((math.cos(i * math.tau / n) * R * a * wob(i * math.tau / n, a), math.sin(i * math.tau / n) * R * a * wob(i * math.tau / n, a), rim + H0 * b * .96 - .02 * a * math.sin(i * math.tau / n * 5 + k))) for i in range(n)] for a, b in prof[1:]]; top = bm.verts.new((0, 0, rim + H0 * prof[0][1] * .96))
    lip = [bm.verts.new((v.co.x * .965, v.co.y * .965, v.co.z - .035)) for v in ring[-1]]; ring.append(lip)
    for i in range(n):
        bm.faces.new((top, ring[0][i], ring[0][(i + 1) % n]))
        for j in range(len(ring) - 1): bm.faces.new((ring[j][i], ring[j + 1][i], ring[j + 1][(i + 1) % n], ring[j][(i + 1) % n]))
    lipz = [(v.co.x, v.co.y, v.co.z) for v in lip]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o.append(T.mesh_obj('cap', bm, Ca, smooth=True))
    bm = bmesh.new(); m = n * 2; G = []   # gills: deep radial folds
    for j in range(5):
        t = j / 4; row = []
        for i in range(m): a = i * math.tau / m; x, y, z = lipz[(i // 2) % n]; x2, y2, z2 = lipz[(i // 2 + i % 2) % n]; q = Vector(((x + x2) / 2, (y + y2) / 2, (z + z2) / 2)); s = Vector((math.cos(a) * .07, math.sin(a) * .07, rim + .03)); v = q.lerp(s, t); v.z += (.022 if i % 2 else -.022) * math.sin(math.pi * min(1, t * 1.15 + .02)) + .05 * math.sin(t * math.pi) ; row.append(bm.verts.new(v))
        G.append(row)
    for j in range(4):
        for i in range(m): bm.faces.new((G[j][i], G[j][(i + 1) % m], G[j + 1][(i + 1) % m], G[j + 1][i]))
    o.append(T.mesh_obj('gill', bm, Gi))
    for i in range(15 if k % 4 != 1 else 12):   # spots: flat domes lying on the cap
        t = .16 + .74 * ((i + .5) / 15) ** .62; a = i * 2.4 + r.uniform(-.2, .2); u = t * 14; j = int(u); f = u - j; pa, pb = prof[j], prof[min(14, j + 1)]; ra = (pa[0] + (pb[0] - pa[0]) * f); zb = pa[1] + (pb[1] - pa[1]) * f; nrm = Vector((-(pb[1] - pa[1]) * H0 * math.cos(a), -(pb[1] - pa[1]) * H0 * math.sin(a), (pb[0] - pa[0]) * R)).normalized(); s = r.uniform(.028, .062) * (1 - .25 * t); e = T.sphere('sp', 1, (math.cos(a) * R * ra * wob(a, ra), math.sin(a) * R * ra * wob(a, ra), rim + H0 * zb * .96), Sp, (s, s, s * .30), 16, 10); e.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler(); o.append(e)
    bm = bmesh.new(); S = []; lx = r.uniform(-.05, .05)   # stem: bulb foot, slight lean, ruffled skirt
    for j in range(13):
        t = j / 12; q = .075 + .06 * (1 - t) ** 3 + .018 * t; S.append([bm.verts.new((math.cos(i * math.tau / 28) * q * (1 + .06 * math.sin(i * math.tau / 28 * 7)) + lx * math.sin(t * math.pi), math.sin(i * math.tau / 28) * q * (1 + .06 * math.sin(i * math.tau / 28 * 7)), t * (rim + .05) - .03)) for i in range(28)])
    for j in range(12):
        for i in range(28): bm.faces.new((S[j][i], S[j][(i + 1) % 28], S[j + 1][(i + 1) % 28], S[j + 1][i]))
    o.append(T.mesh_obj('stem', bm, St, smooth=True)); bm = bmesh.new(); zk = rim * .74; q = [[bm.verts.new((math.cos(i * math.tau / 40) * rr + lx * .7, math.sin(i * math.tau / 40) * rr, zk - zz + (.012 * math.sin(i * math.tau / 40 * 8) if rr > .12 else 0))) for i in range(40)] for rr, zz in ((.08, 0), (.125, .03), (.165, .085))]
    for j in range(2):
        for i in range(40): bm.faces.new((q[j][i], q[j + 1][i], q[j + 1][(i + 1) % 40], q[j][(i + 1) % 40]))
    o.append(T.mesh_obj('skirt', bm, St, smooth=True)); _P[key] = join(o, key); return _P[key]
def mushroom(k, loc, h, c, lvl=.08, rz=0, tilt=(0, 0), power=0.0, squash=1.0, name=None):
    """One giant mushroom h metres tall. lvl = start brightness. power > 0 adds a real light under the cap (o['pw'])."""
    o = put(mush_mesh(k), loc, (rad(tilt[0]), rad(tilt[1]), rad(rz)), (h * squash, h * squash, h), None, name or f'mu{k}'); o.color = (*B.lin(c), lvl); L = None
    if power: L = light(o.name + 'L', (loc[0], loc[1], loc[2] + h * .40), power, c, h * .10); L['pw'] = power; L.data.energy = power * lvl
    return o, L
def light_up(mu, f, lo=.08, hi=1.0, over=1.3, n=(1.5, 4), breathe=.05, F=60):
    """Mushroom switches on at f: soft swell with an overshoot, then slow breathing."""
    o, L = mu; keys = [(1, lo), (f, lo), (f + n[0], hi * over), (f + n[0] + n[1], hi)] + [(q, hi * (1 + breathe * (1 if i % 2 else -1))) for i, q in enumerate(range(int(f) + 9, F + 8, 7))]
    for q, v in keys:
        o.color = (*o.color[:3], v); o.keyframe_insert('color', frame=q)
        if L: L.data.energy = L['pw'] * v; L.data.keyframe_insert('energy', frame=q)

STRIPE = [('#e8453c', '#fff0d0'), ('#17a398', '#ffe08a'), ('#8a4fe0', '#ffd0ea'), ('#f0932e', '#fff0d0'), ('#e84f90', '#d8fff4'), ('#3f7fe8', '#fff0d0')]
def stall(kind, k=0):
    """Market stall 3 m wide, front faces -Y (goods lean to the buyer). kinds: fruit, cloth, jars, pots, lamps, bare (no goods, for masks)."""
    key = f'P_stall_{kind}{k % 6}'
    if key in _P: return _P[key]
    r = random.Random(k * 3 + len(kind)); c, c2 = STRIPE[k % 6]; Wd, Wd2 = W.wood(), two('WoodD', '#7d4b30', '#5a3324', 2.0, .8); a, b = M(f'Str{c}', c, .7), M(f'Str{c2}', c2, .7); bx = T.box; o = []
    for x in (-1.42, 1.42): o += [bx('p', (.11, .11, 2.55), (x, -.78, 1.27), Wd), bx('p', (.11, .11, 3.05), (x, .72, 1.52), Wd)]
    n = 10
    for j in range(n):   # striped awning + scalloped edge
        x = -1.62 + (j + .5) * 3.24 / n; m = a if j % 2 else b; o += [bx('a', (3.24 / n, 2.15, .05), (x, -.12, 2.83), m, rot=(rad(17), 0, 0)), T.cyl('s', 3.24 / n / 2, 3.24 / n / 2, .045, (x, -1.165, 2.44), m, seg=16, rot=(rad(90), 0, 0)), bx('s', (3.24 / n, .045, .12), (x, -1.165, 2.50), m)]
    for j in range(7): o.append(bx('f', (.44, .06, .78), (-1.35 + j * .45, -.70, .42), Wd if j % 2 else Wd2))
    o += [bx('t', (3.1, 1.25, .08), (0, -.28, .86), Wd), bx('b', (2.9, .06, 1.3), (0, .74, 1.75), Wd2), bx('sh', (2.8, .34, .05), (0, .58, 1.62), Wd)]
    if kind == 'fruit':
        FR = [('#ff5a3c', 1), ('#ffb02e', 1), ('#8fe04a', 1), ('#c04fe0', .8), ('#ff6fa0', .9), ('#ffe04a', 1.1)]
        for i in range(4):
            x = -1.1 + i * .73; o += [bx('c', (.66, .74, .05), (x, -.42, 1.0), Wd2, rot=(rad(20), 0, 0)), bx('c', (.66, .04, .16), (x, -.77, .95), Wd, rot=(rad(20), 0, 0)), bx('c', (.66, .04, .16), (x, -.09, 1.20), Wd, rot=(rad(20), 0, 0))] + [bx('c', (.03, .74, .16), (x + q, -.42, 1.07), Wd, rot=(rad(20), 0, 0)) for q in (-.33, .33)]
            cc, sz = FR[(i + k) % 6]; m = M(f'Fr{cc}', cc, .35)
            for u in range(4):
                for v in range(4): o.append(T.sphere('fr', .088 * sz, (x - .24 + u * .16, -.67 + v * .165, 1.02 + v * .06 + r.uniform(0, .03)), m, (1, 1, .92), 10, 8))
            for u in range(3):
                for v in range(3): o.append(T.sphere('fr', .088 * sz, (x - .16 + u * .16, -.58 + v * .165, 1.14 + v * .06), m, (1, 1, .92), 10, 8))
        for i in range(6): cc, _ = FR[(i + 2 + k) % 6]; o.append(T.sphere('g', .13, (-1.05 + i * .42, .56, 1.76), M(f'Fr{cc}', cc, .35), (1, 1, 1.15), 12, 8))
    elif kind == 'cloth':
        CL = ['#ff5f8a', '#ffc13c', '#1fc0b0', '#8a5cf0', '#ff7a3c', '#4a8ff0', '#f7ead0']
        for i in range(7): cc = CL[(i + k) % 7]; m = two(f'Cl{cc}', cc, tuple(int(cc[q:q + 2], 16) / 255 * .72 for q in (1, 3, 5)), 5, .9); o += [T.cyl('r', .085, .085, 1.0, (-1.15 + i * .38, -.32, 1.0), m, seg=12, rot=(rad(76), 0, 0)), T.cyl('r', .03, .03, 1.03, (-1.15 + i * .38, -.32, 1.0), Wd, seg=8, rot=(rad(76), 0, 0)), bx('h', (.36, .03, 1.15), (-1.15 + i * .38, .50, 2.05 + r.uniform(-.08, .08)), m, rot=(rad(-5), 0, 0))]
    elif kind == 'jars':
        Gl = B.glow('JarG', '#6fd8c0', .55); Fy = B.glow('Fly', '#fff08a', 2.6)
        for i in range(9):
            x = -1.2 + (i % 5) * .6 + (.3 if i > 4 else 0); y, z = (-.55, .90) if i < 5 else (.0, .90); h = r.uniform(.30, .44); o += [T.cyl('j', .15, .15, h, (x, y, z + h / 2), Gl, seg=16), T.cyl('j', .10, .12, .07, (x, y, z + h + .02), Wd, seg=14)]
            for q in range(9): t = r.uniform(0, 6.28); o.append(T.sphere('f', .017, (x + math.cos(t) * .152, y + math.sin(t) * .152, z + r.uniform(.05, h - .04)), Fy, seg=6, ring=4))
        for i in range(5): x = -1.15 + i * .56; o += [T.cyl('j', .13, .13, .32, (x, .56, 1.81), Gl, seg=14), T.cyl('j', .09, .11, .06, (x, .56, 2.0), Wd, seg=12)] + [T.sphere('f', .017, (x + math.cos(t) * .132, .56 + math.sin(t) * .132, 1.81 + r.uniform(-.12, .12)), Fy, seg=6, ring=4) for t in [r.uniform(3.2, 6.2) for _ in range(6)]]
    elif kind == 'pots':
        PC = ['#e8743c', '#2fa8b0', '#c94f7a', '#ffc94a', '#6f5ce0']
        for i in range(10): x = -1.22 + (i % 5) * .6; y, z, s = (-.55, .90, 1.0) if i < 5 else (.56, 1.645, .75); cc = PC[(i * 2 + k) % 5]; m = two(f'Pt{cc}', cc, tuple(int(cc[q:q + 2], 16) / 255 * .75 for q in (1, 3, 5)), 6, .4); o += [T.sphere('p', .20 * s, (x, y, z + .19 * s), m, (1, 1, .95), 16, 10), T.cyl('n', .10 * s, .13 * s, .13 * s, (x, y, z + .41 * s), m, seg=16), T.cyl('n', .205 * s, .205 * s, .035 * s, (x, y, z + .22 * s), W.Wh(), seg=18)]
    elif kind == 'lamps':
        for i in range(8): x = -1.2 + (i % 4) * .8; y, z = (-.45, 1.10) if i < 4 else (-.60, 2.02); cc = ['#ffc45a', '#ff8a5a', '#ff7fa8', '#8fe8d8'][(i + k) % 4]; o += [T.sphere('l', .19, (x, y, z), B.glow(f'Lan{cc}', cc, 1.9), (1, 1, 1.15), 16, 10)] + [T.cyl('c', .09, .09, .05, (x, y, z + q), M('LanC', '#8a2f3f', .6), seg=10) for q in (-.21, .21)] + ([T.cyl('s', .01, .01, .45, (x, y, z + .42), W.Ir(), seg=5)] if i > 3 else [])
    o += [T.sphere('hl', .13, (0, -.95, 2.28), B.glow('Lan#ffc45a', '#ffc45a', 1.9), (1, 1, 1.15), 14, 10), T.cyl('hc', .06, .06, .04, (0, -.95, 2.13), M('LanC', '#8a2f3f', .6), seg=10), T.cyl('hs', .008, .008, .30, (0, -.95, 2.55), W.Ir(), seg=5)]
    _P[key] = join(o, key); return _P[key]

MASKC = [('#f4e7cf', '#d9443f'), ('#e8573c', '#ffd25a'), ('#1fa898', '#fff0d0'), ('#7a4fd0', '#ffc13c'), ('#f2b53c', '#7a2fa0'), ('#3f6fd8', '#ffd0ea')]
def mask(k, name=None, parent=None, loc=(0, 0, 0), s=1.0):
    """Carved wooden mask, .5 m tall, faces -Y, black hollow eyes. Returns its empty (turn it round Z)."""
    e = B.empty(name or f'mask{k}', loc, parent); e.scale = (s,) * 3; key = f'P_mask{k % 6}'
    if key not in _P:
        c, c2 = MASKC[k % 6]; Ma, Mb, Bk = two(f'Mk{c}', c, tuple(int(c[q:q + 2], 16) / 255 * .74 for q in (1, 3, 5)), 7, .55), M(f'Mk2{c2}', c2, .5), M('MaskHole', '#07040f', .9); o = []; w, h = [(.17, .25), (.19, .22), (.155, .28), (.20, .24), (.18, .25), (.165, .27)][k % 6]; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > .12], context='VERTS')
        for v in bm.verts: v.co = Vector((v.co.x * w * (1 - .22 * max(0, -v.co.z)), v.co.y * .13, v.co.z * h))
        f = T.mesh_obj('m', bm, Ma, smooth=True); o.append(f); ys = lambda x, z: -.13 * math.sqrt(max(.02, 1 - (x / w) ** 2 - (z / h) ** 2)); el = lambda x, z, a, b, m, d=.03, rot=0: T.sphere('e', 1, (x, ys(x, z) + .004, z), m, (a, d, b), 16, 10)
        for q in (-1, 1):
            i = el(q * w * .42, h * .16, w * .23, [.022, .035, .045, .026, .05, .03][k % 6], Bk); i.rotation_euler = (0, rad(q * [18, -14, 0, 24, 0, -20][k % 6]), 0); o.append(i); i = T.box('b', (w * .55, .03, .024), (q * w * .42, ys(q * w * .42, h * .42) - .008, h * .42), Mb, rot=(0, rad(q * [18, -14, 8, 26, -10, -18][k % 6]), 0)); o.append(i); o.append(el(q * w * .55, -h * .20, .026, .026, Mb, .016))
        o.append(T.cyl('n', .016, .032, .14, (0, ys(0, -.02) - .018, -h * .06), Ma, seg=8))
        o.append(el(0, -h * .50, w * [.42, .30, .20, .5, .16, .36][k % 6], [.022, .06, .055, .030, .05, .035][k % 6], Bk, .03))
        if k % 6 in (0, 3, 5): o += [T.box('t', (.022, .02, .026), (x * .036, ys(x * .036, -h * .50) - .020, -h * .50 + .014), W.Wh()) for x in (-1.5, -.5, .5, 1.5)]
        if k % 6 in (1, 3): o += [T.cyl('h', .045, .006, .20, (q * w * .72, -.02, h * 1.02), Mb, seg=10, rot=(0, rad(q * 26), 0)) for q in (-1, 1)]
        elif k % 6 in (0, 4): o += [T.cyl('h', .028, .012, .17, (math.sin(rad(x)) * h * .98 * .85, .0, math.cos(rad(x)) * h * 1.08), Mb, seg=8, rot=(0, rad(x), 0)) for x in (-50, -25, 0, 25, 50)]
        else: o.append(T.sphere('j', .04, (0, ys(0, h * .68) - .005, h * .68), Mb, (1, .5, 1), 12, 8))
        _P[key] = join(o, key)
    put(_P[key], (0, 0, 0), parent=e, name=e.name + '_m'); return e

def spin_top(loc, F, s=1.0, name='Top'):
    """Wooden toy top, spinning and slowly wobbling."""
    e = B.empty(name, loc); i = B.empty(name + 'i', (0, 0, 0), e); key = 'P_top'
    if key not in _P:
        pr = [(.004, 0), (.02, .035), (.07, .09), (.135, .15), (.15, .185), (.135, .215), (.05, .245), (.028, .27), (.024, .36), (.032, .375), (.0, .385)]; cs = ['#ffd25a', '#ffd25a', '#e5402f', '#17b0a4', '#fff0d0', '#e5402f', '#7a4fd0', '#ffd25a', '#ffd25a', '#ffd25a']; n = 32; bm = bmesh.new(); R = [[bm.verts.new((math.cos(q * math.tau / n) * r, math.sin(q * math.tau / n) * r, z)) for q in range(n)] for r, z in pr]
        for j in range(len(pr) - 1):
            for q in range(n): f = bm.faces.new((R[j][q], R[j][(q + 1) % n], R[j + 1][(q + 1) % n], R[j + 1][q])); f.material_index = j if not (j in (3, 5) and q % 8 < 4) else 4; f.smooth = True
        o = T.mesh_obj('tp', bm); [o.data.materials.append(M(f'Tp{c}{j}', c, .3)) for j, c in enumerate(cs)]; _P[key] = join([o], key)
    put(_P[key], (0, 0, 0), parent=i, s=s, name=name + 'm')
    for f in range(1, F + 4, 2): w = f * .55; A.key_obj(e, f, loc, (9 * math.cos(w), 9 * math.sin(w), 0)); A.key_obj(i, f, rot=(0, 0, f * 47))
    A.linear([i]); return e
def glow_worms(n, box, z, seed=3, cols=('#7ff0ff', '#8fffd0', '#c9a0ff'), thread=(.5, 2.6), s=(.05, .13), strands=.35):
    """Cave roof stars: glowing worms, some on beaded threads. box = (x0, x1, y0, y1), z = fn(x, y) roof height."""
    r = random.Random(seed); o = []
    for k in range(n):
        x, y = r.uniform(box[0], box[1]), r.uniform(box[2], box[3]); zz = z(x, y); m = B.glow(f'Worm{(c := r.choice(cols))}', c, 1.7); q = r.uniform(*s); o.append(T.sphere('w', q, (x, y, zz), m, seg=6, ring=4))
        if r.random() < strands:
            L = r.uniform(*thread); [o.append(T.sphere('w', q * .55, (x, y, zz - L * j / 6), m, seg=5, ring=4)) for j in range(1, 7)]
    w = put(join(o, 'Worms'), (0, 0, 0)); w.visible_shadow = False; w.visible_diffuse = False; return w

# ============================================================================================ SEA
def _caustic(g, P, scale, w, name='CauT', width=.16):
    """Moving light web (bright thin lines). Animate node 'CauT' (W)."""
    wn = g.N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = scale * .55; wn.inputs['Detail'].default_value = 1; g.L.new(P, wn.inputs['Vector']); wm = g.N.new('ShaderNodeVectorMath'); wm.operation = 'MULTIPLY_ADD'; g.L.new(wn.outputs['Color'], wm.inputs[0]); wm.inputs[1].default_value = (1.1 / scale,) * 3; g.L.new(P, wm.inputs[2])
    v = g.N.new('ShaderNodeTexVoronoi'); v.voronoi_dimensions = '3D'; v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = scale; sh = g.N.new('ShaderNodeVectorMath'); sh.operation = 'ADD'; cz = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('DIVIDE', g.val(name, w), scale), cz.inputs[2]); g.L.new(wm.outputs[0], sh.inputs[0]); g.L.new(cz.outputs[0], sh.inputs[1]); g.L.new(sh.outputs[0], v.inputs['Vector']); return g.rng(v.outputs['Distance'], width, .0)
def tick(m, F, speed=.075, name='CauT'):
    for f in (1, F + 4): V.key_val(m, name, f, f * speed)
    for fc in B._fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def sea(size=420, depth=-9.0, glow_at=(0, 6), c=('#14c8b8', '#0a7c92', '#03364e')):
    """Glowing turquoise sea at z 0: clear tinted skin with waves over a shining bed with a moving light web. Things between show as dark shapes. Tick materials SeaBed, SeaSkin."""
    g = mk('SeaBed'); N, L = g.N, g.L; P = g.g.outputs['Position']; d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; L.new(P, d.inputs[0]); d.inputs[1].default_value = (*glow_at, depth); col = g.ramp(g.math('DIVIDE', d.outputs['Value'], 95.0), [(0, c[0]), (.22, c[1]), (.75, c[2]), (1, '#032b40')]); big = g.noise(P, .09, 3, .6); col = g.mix(g.rng(big, .38, .62, .55, 0), col, c[2]); ca = g.math('ADD', g.math('MULTIPLY', _caustic(g, P, .46, 0, width=.15), g.rng(g.noise(P, .16, 2), .36, .62, .10, .58)), g.math('MULTIPLY', _caustic(g, P, 1.1, 0, 'CauT2', .10), .16)); col = g.mix(ca, col, '#7ffbe6', 'SCREEN'); em = N.new('ShaderNodeEmission'); L.new(col, em.inputs['Color']); em.inputs['Strength'].default_value = T.gain() * .62; T.add_haze(N, L, em); b = T.box('SeaBed', (size, size, .1), (0, size * .3, depth), g.m); b.visible_shadow = False
    g = mk('SeaSkin'); N, L, p = g.N, g.L, g.p; P = g.g.outputs['Position']; tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*B.lin('#a8f4ea'), 1); mp = N.new('ShaderNodeVectorMath'); mp.operation = 'ADD'; L.new(P, mp.inputs[0]); cx = N.new('ShaderNodeCombineXYZ'); L.new(g.val('CauT', 0), cx.inputs[0]); L.new(cx.outputs[0], mp.inputs[1]); wv = g.math('ADD', g.noise(mp.outputs[0], .9, 3, .8), g.math('MULTIPLY', g.noise(mp.outputs[0], .23, 2), 1.4)); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .22; L.new(wv, bp.inputs['Height'])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .06; gl.inputs[0].default_value = (*B.lin('#d8fff8'), 1); L.new(bp.outputs[0], gl.inputs['Normal']); fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.30; L.new(bp.outputs[0], fr.inputs['Normal']); ms = N.new('ShaderNodeMixShader'); L.new(g.math('MULTIPLY', fr.outputs[0], .92), ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(gl.outputs[0], ms.inputs[2])
    e2 = N.new('ShaderNodeEmission'); e2.inputs['Color'].default_value = (*B.lin('#5ff0dc'), 1); ad = N.new('ShaderNodeAddShader'); L.new(g.math('MULTIPLY', g.rng(g.noise(mp.outputs[0], 2.6, 3, .6), .60, .74), T.gain() * .10), e2.inputs['Strength']); L.new(ms.outputs[0], ad.inputs[0]); L.new(e2.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], N['Material Output'].inputs['Surface'])
    s = T.box('SeaSkin', (size, size, .001), (0, size * .3, 0), None); bm = bmesh.new(); [bm.faces.new([bm.verts.new((x * size / 2, y * size / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])]; bm.to_mesh(s.data); bm.free(); s.data.materials.append(g.m); s.visible_shadow = False; s.visible_diffuse = False; return s
def sea_rock(name='SeaRock', up=9.0, amt=.9, roofz=None, scale=.55, width=.13, web=.38):
    """Cave stone lit from below by the glowing water: bright moving web near z 0 (and on the roof when roofz is set)."""
    if name in B._M: return B._M[name]
    W.stone(); src = B._M['Stone'].copy(); src.name = name; B._M[name] = src; g = NT(src); N, L = g.N, g.L; p = g.p; P = g.g.outputs['Position']; z = g.xyz(P)['Z']; ca = _caustic(g, P, scale, 0, width=width); k = g.rng(z, up, 0, 0, 1)
    if roofz: k = g.math('MAXIMUM', k, g.rng(z, roofz[0], roofz[1], 0, .55))
    L.new(g.mix(ca, '#0c8a96', '#5ff0dc'), p.inputs['Emission Color']); L.new(g.math('MULTIPLY', g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', ca, web), .24), k), amt * T.gain()), p.inputs['Emission Strength']); return src
def column(x, y, r, h, seed=0, m=None):
    """Natural stone pillar from the sea bed to the roof, pinched in the middle, ringed."""
    bm = bmesh.new(); n, k = 36, 26; R = []
    for j in range(k + 1):
        t = j / k; q = r * (.62 + .75 * (2 * t - 1) ** 4 + .55 * max(0, .16 - t) * 3) * (1 + .07 * math.sin(t * 46 + seed)); R.append([bm.verts.new((x + math.cos(i * math.tau / n) * q * (1 + .28 * noise.noise(Vector((math.cos(i * math.tau / n) * 1.3, math.sin(i * math.tau / n) * 1.3, t * 5 + seed * 9)))) + math.sin(t * 5 + seed) * r * .16, y + math.sin(i * math.tau / n) * q * (1 + .28 * noise.noise(Vector((math.cos(i * math.tau / n) * 1.3, math.sin(i * math.tau / n) * 1.3, t * 5 + seed * 9)))), -4 + (h + 4) * t)) for i in range(n)])
    for j in range(k):
        for i in range(n): bm.faces.new((R[j][i], R[j][(i + 1) % n], R[j + 1][(i + 1) % n], R[j + 1][i]))
    return T.mesh_obj('col', bm, m or sea_rock(), smooth=True)

def _fade(g, sh):
    """Mix a shader with clear by value node 'Show' (0 = invisible)."""
    tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(g.val('Show', 1), ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(sh.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface'])
def cave_wall(r=126, c=(0, 12), h=46, m=None, a=(-100, 100), seed=2, z0=-2):
    """Curved rock wall behind the far houses."""
    bm = bmesh.new(); n, k = 70, 14; R = [[bm.verts.new((c[0] + math.sin(q := rad(a[0] + (a[1] - a[0]) * i / n)) * (d := r + 7 * noise.noise(Vector((i * .22, j * .5, seed))) + 2.5 * noise.noise(Vector((i * .7, j * 1.4, seed))) - .10 * j * j), c[1] + math.cos(q) * d, z0 + h * j / k)) for i in range(n + 1)] for j in range(k + 1)]
    for j in range(k):
        for i in range(n): bm.faces.new((R[j][i], R[j][i + 1], R[j + 1][i + 1], R[j + 1][i]))
    return T.mesh_obj('CaveWall', bm, m, smooth=True)
def whale(L=38.0, Wd=10.5, eye=(3.0, 6.4), er=1.75):
    """Huge dark swimmer, head at -Y, back at z 0 of its root. Dark body, rows of soft glowing spots, one eye on its back side that opens (H 'lid1', 'lid2').  Returns root; key 'Pulse' of WhaleSpot."""
    root = B.empty('Whale'); g = mk('WhaleSkin'); p = g.p; lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; P = g.tc.outputs['Object']; nz = g.noise(P, .35, 4); c = g.mix(g.rng(nz, .35, .65), '#04222f', '#0a3a48'); g.L.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .8; g.L.new(g.mix(g.rng(lw.outputs['Facing'], .35, .95), c, '#0f7f88'), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .50 * T.gain(); _fade(g, p)
    g2 = mk('WhaleSpot'); y = g2.xyz(g2.tc.outputs['Object'])['Y']; w = g2.math('SINE', g2.math('ADD', g2.math('MULTIPLY', y, .38), g2.val('Pulse', 0))); em = g2.N.new('ShaderNodeEmission'); g2.L.new(g2.mix(g2.rng(w, -.4, 1), '#4a8cff', '#b8fff4'), em.inputs['Color']); g2.L.new(g2.math('MULTIPLY', g2.rng(w, -1, 1, .30, 1.35), T.gain()), em.inputs['Strength']); _fade(g2, em)
    hw = lambda t: Wd / 2 * (math.sin(min(1, t / .30) * math.pi / 2) ** .62 if t < .30 else (1 - .93 * ((t - .30) / .70) ** 1.5)); hh = lambda t: 3.6 * (math.sin(min(1, t / .26) * math.pi / 2) ** .7 if t < .26 else (1 - .90 * ((t - .26) / .74) ** 1.25)); n, k = 40, 48; bm = bmesh.new(); R = []; surf = lambda t, a: Vector((math.sin(a) * hw(t), t * L, -3.6 + math.cos(a) * hh(t) * (1.0 if math.cos(a) > 0 else .8)))
    for j in range(k + 1): t = max(.004, j / k); R.append([bm.verts.new(surf(t, i * math.tau / n)) for i in range(n)])
    for j in range(k):
        for i in range(n): bm.faces.new((R[j][i], R[j][(i + 1) % n], R[j + 1][(i + 1) % n], R[j + 1][i]))
    bm.faces.new(R[0]); o = [T.mesh_obj('w', bm, g.m, smooth=True)]
    def fin(pts, z, th=.35):
        b = bmesh.new(); u = [b.verts.new((x, y_, z + th * (1 - abs(x) / 14))) for x, y_ in pts]; d = [b.verts.new((x, y_, z - th * .4)) for x, y_ in pts]; m = len(pts); b.faces.new(u); b.faces.new(d[::-1]); [b.faces.new((u[i], d[i], d[(i + 1) % m], u[(i + 1) % m])) for i in range(m)]; bmesh.ops.recalc_face_normals(b, faces=b.faces); return T.mesh_obj('f', b, g.m)
    for s in (-1, 1): e = fin([(s * 3.6, L * .27), (s * 6.8, L * .30), (s * 10.2, L * .38), (s * 12.2, L * .47), (s * 11.6, L * .485), (s * 8.4, L * .435), (s * 5.4, L * .40), (s * 3.4, L * .40)], -3.6); o.append(e)
    tail = B.empty('WTail', (0, L * .97, -3.4), root); tm = join([fin([(0, -1.2), (2.2, .4), (5.6, 2.2), (8.2, 4.8), (6.0, 4.4), (2.6, 3.4), (0, 2.6), (-2.6, 3.4), (-6.0, 4.4), (-8.2, 4.8), (-5.6, 2.2), (-2.2, .4)], 0)], 'WTailM'); put(tm, (0, 0, 0), parent=tail); W.H['wtail'] = tail
    put(join(o, 'WhaleM'), (0, 0, 0), parent=root, name='WhaleB'); q = []; r = random.Random(3)
    for a, m_, s0 in ((.42, 26, .20), (.78, 30, .26), (1.12, 26, .17), (0.0, 20, .13)):
        for sg in ((-1, 1) if a else (1,)):
            for i in range(m_):
                t = .10 + .80 * i / (m_ - 1); v = surf(t, sg * (a + .05 * math.sin(i * 1.3)))
                if abs(v.x - eye[0]) < er * 1.6 and abs(v.y - eye[1]) < er * 1.5: continue
                s = s0 * (1.25 - .7 * t) * r.uniform(.75, 1.3); q.append(T.sphere('sp', s, v + Vector((0, 0, .02)), g2.m, (1, 1.25, .35), 10, 7))
    for sg in (-1, 1):
        for i in range(7): q.append(T.sphere('sp', .16 - .012 * i, (sg * (5.2 + i * 1.0), L * (.335 + .021 * i), -3.15), g2.m, (1, 1, .4), 8, 6))
    put(join(q, 'WhaleS'), (0, 0, 0), parent=root, name='WhaleSp').visible_diffuse = False
    v = surf(eye[1] / L, math.asin(min(1, eye[0] / hw(eye[1] / L)))); e = B.empty('WEye', v + Vector((-.05, 0, -.42)), root, (0, rad(20), 0)); mi = lambda o_: setattr(o_, 'parent', e)
    mi(T.sphere('WE0', er, (0, 0, 0), B.glow('WEyeW', '#ffb04a', 1.15), (1.12, .92, .60), 40, 24)); mi(T.cyl('WE1', er * .56, er * .56, .05, (0, 0, er * .585), B.glow('WEyeI', '#e8552a', 1.0), seg=40)); mi(T.cyl('WE2', er * .47, er * .47, .055, (0, 0, er * .592), B.glow('WEyeI2', '#ffd45a', 1.5), seg=40)); mi(T.sphere('WE3', 1, (0, 0, er * .60), M('MaskHole', '#07040f', .9), (er * .20, er * .43, .06), 24, 12)); mi(T.sphere('WE4', er * .10, (-er * .24, er * .22, er * .66), B.glow('WEyeG', '#ffffff', 1.5), (1, 1, .4), 12, 8)); W.H['weye_parts'] = [o_ for o_ in e.children]
    for i, s in enumerate((-1, 1)):   # eyelids: half shells that roll apart round the long axis of the eye
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=er * 1.07, matrix=Matrix.Rotation(rad(90), 4, 'Y')); bmesh.ops.delete(bm, geom=[u for u in bm.verts if u.co.y * s < -.16], context='VERTS'); h0 = B.empty(f'WLidS{i}', (0, 0, 0), e); h0.scale = (1.14, .95, .66); h = B.empty(f'WLid{i}', (0, 0, 0), h0); l = T.mesh_obj(f'WLidM{i}', bm, g.m, smooth=True); l.parent = h; W.H[f'lid{i + 1}'] = h
    rim = T.tube('WErim', [(math.cos(k_ * math.tau / 40) * er * 1.22, math.sin(k_ * math.tau / 40) * er * 1.0, -.02) for k_ in range(41)], .13, g.m, e); W.H['weye'] = e; return root
def lids(f, a):
    """Key the whale's eyelids: a = 0 shut .. 1 wide open."""
    for i, s in ((1, -1), (2, 1)): A.key_obj(W.H[f'lid{i}'], f, rot=(-s * 78 * a, 0, 0))

def rowboat(name='Boat', L=4.4, Wd=1.75, D=.66, c='#e8453c', c2='#fff0d0', c3='#17a398'):
    """Open painted rowboat, bow at +Y, floor z .22, water line z .16. Returns (root, oars) - aim the oars with Q.oar."""
    root = B.empty(name); Wd1, Wd2 = W.wood(), two('WoodD', '#7d4b30', '#5a3324', 2.0, .8); Ca, Cb, Cc = two(f'Bt{c}', c, '#b8302f', 3, .5), M(f'Bt{c2}', c2, .5), two(f'Bt{c3}', c3, '#127a74', 3, .5); n = 20; bm = bmesh.new(); R = []
    for i in range(n + 1):
        t = i / n; y = -L / 2 + L * t; w = Wd / 2 * ((.74 + .26 * W.sm(0, .35, t)) if t < .5 else max(.02, 1 - ((t - .5) / .5) ** 2.4)); z = D * (1 + .10 * (1 - t) ** 3 + .55 * max(0, t - .55) ** 1.6); k = .02 + .34 * max(0, (t - .72) / .28) ** 2; ov = .22 * max(0, t - .7) / .3
        pr = [(0, k), (.62 * w, k + .04), (.88 * w, .20 + k * .5), (.96 * w, .40 + k * .3), (w, z - .07), (1.05 * w, z), (.94 * w, z + .005), (.86 * w, .42 + k * .3), (.70 * w, .22 + k * .4), (0, .22 + k * .4)]; R.append([[bm.verts.new((s * a, y + ov * (b / D) * .9, b)) for a, b in pr] for s in (1, -1)])
    mi = [0, 0, 0, 1, 2, 3, 3, 3, 3]
    for i in range(n):
        for s in (0, 1):
            for j in range(9): f = bm.faces.new((R[i][s][j], R[i + 1][s][j], R[i + 1][s][j + 1], R[i][s][j + 1])); f.material_index = mi[j]
    for s in (0, 1): bm.faces.new([R[0][s][j] for j in range(7)] + [R[0][s][9]]).material_index = 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); h = T.mesh_obj('bh', bm); [h.data.materials.append(q) for q in (Ca, Cb, Cc, Wd1)]; o = [h]
    o.append(T.box('tr', (Wd * .70, .06, .52), (0, -L / 2 + .03, .46), Cc))
    for y, w in ((.62, 1.52), (-1.25, 1.42)): o += [T.box('se', (w, .34, .05), (0, y, .44), Wd1), T.box('se', (w * .8, .05, .2), (0, y, .32), Wd2)]
    o += [T.box('fl', (.16, L * .62, .02), (x, -.15, .235), Wd2 if j % 2 else Wd1) for j, x in enumerate((-.40, -.23, -.06, .11, .28, .45))]
    for s in (-1, 1): o += [T.box('ol', (.09, .22, .10), (s * .87, .15, .70), Wd2), T.tube('ol', [(s * .87, .15 + math.cos(q) * .055, .80 + math.sin(q) * .055) for q in [rad(-60 + 30 * j) for j in range(11)]], .014, W.Br())]
    o += [T.cyl('bp', .035, .045, 1.35, (0, L / 2 - .32, 1.25), Wd2, seg=10), T.tube('ba', [(0, L / 2 - .32, 1.90), (0, L / 2 - .20, 2.02), (0, L / 2 + .02, 2.02), (0, L / 2 + .12, 1.95)], .022, W.Ir())] + [T.tube('rp', [(math.cos(j * .5) * (.17 + .02 * k), -1.72 + math.sin(j * .5) * (.17 + .02 * k), .26 + k * .035) for j in range(14)], .02, M('Rope', '#e8c890', .9)) for k in range(4)]
    put(join(o, name + 'M'), (0, 0, 0), parent=root); OA = {}
    for sd, s in (('L', 1), ('R', -1)):   # rower faces -Y, so his left is +X
        q = [T.cyl('oa', .026, .032, 2.75, (0, 0, -.98), Wd1, seg=10), T.cyl('og', .034, .034, .16, (0, 0, .33), M('Grip', '#e5402f', .8), seg=10), T.cyl('oc', .042, .042, .14, (0, 0, -.52), M('Leath', '#5a3324', .8), seg=10), T.box('ob', (.20, .03, .62), (0, 0, -2.55), Cb), T.box('ob', (.205, .034, .16), (0, 0, -2.72), Ca)]; e = B.empty(f'{name}oar{sd}', (0, 0, 0), root); put(join(q, f'{name}oar{sd}M'), (0, 0, 0), parent=e); OA[sd] = (e, Vector((s * .87, .15, .80)))
    return root, OA
def oar(OA, sd, hand, f):
    """Oar held at `hand` (boat space), resting in its lock."""
    e, lk = OA[sd]; h = Vector(hand); d = (h - lk).normalized(); e.location = h - d * .30; q = d.to_track_quat('Z', 'Y').to_euler('XYZ', e.rotation_euler); e.rotation_euler = q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f); return e.location - d * 2.55
def ripple(loc, f, r1=2.4, life=11, c='#d8fff6', a=.75, name='rip', z=.02):
    """Flat glowing ring spreading on the water."""
    if 'Ripple' not in B._M:
        g = mk('Ripple'); oi = g.N.new('ShaderNodeObjectInfo'); q = g.xyz(g.tc.outputs['Object']); rr = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Y'], q['Y']))); k = g.math('MULTIPLY', g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', rr, .90)), .10, .0), oi.outputs['Alpha']); k2 = g.math('MULTIPLY', g.math('MULTIPLY', g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', rr, .58)), .08, .0), oi.outputs['Alpha']), .5); em = g.N.new('ShaderNodeEmission'); g.L.new(oi.outputs['Color'], em.inputs[0]); em.inputs[1].default_value = T.gain() * .95; tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(g.math('ADD', k, k2), ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface'])
        bm = bmesh.new(); n = 48; R = [[bm.verts.new((math.cos(i * math.tau / n) * q_, math.sin(i * math.tau / n) * q_, 0)) for i in range(n)] for q_ in (.45, .72, 1.0)]; [bm.faces.new((R[j][i], R[j + 1][i], R[j + 1][(i + 1) % n], R[j][(i + 1) % n])) for j in range(2) for i in range(n)]; _P['P_rip'] = join([T.mesh_obj('ri', bm, g.m)], 'P_rip')
    o = put(_P['P_rip'], (loc[0], loc[1], z), s=.001, name=name); o.visible_shadow = False; o.visible_diffuse = False
    for q, s, al in ((f - .5, .001, 0), (f, .12, a), (f + life * .4, r1 * .62, a * .7), (f + life, r1, 0)): o.scale = (max(.001, s),) * 3; o.color = (*B.lin(c), al); o.keyframe_insert('scale', frame=q); o.keyframe_insert('color', frame=q)
    return o
def pool(name, loc, r, c='#ffb04a', a=.55, parent=None):
    """Soft pool of lamp light lying on the water."""
    if 'Pool' not in B._M:
        g = mk('Pool'); oi = g.N.new('ShaderNodeObjectInfo'); q = g.xyz(g.tc.outputs['Object']); rr = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Y'], q['Y']))); wv = g.noise(g.g.outputs['Position'], 2.2, 3, .8); k = g.math('MULTIPLY', g.math('POWER', g.rng(rr, 1.0, .0), 1.5), g.math('MULTIPLY', g.rng(wv, .30, .62, .45, 1.1), oi.outputs['Alpha'])); em = g.N.new('ShaderNodeEmission'); g.L.new(oi.outputs['Color'], em.inputs[0]); em.inputs[1].default_value = T.gain() * .9; tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(k, ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface'])
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1); _P['P_pool'] = join([T.mesh_obj('po', bm, g.m)], 'P_pool')
    o = put(_P['P_pool'], loc, s=r, parent=parent, name=name); o.color = (*B.lin(c), a); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; return o
def jetty(x=-2.0, y0=-14.0, y1=2.6, w=1.7, z=.62):
    """Wooden landing stage along Y, lamp at the end, ropes, crates, buoys."""
    r = random.Random(2); Wd, Wd2 = W.wood(), two('WoodD', '#7d4b30', '#5a3324', 2.0, .8); o = []; n = int((y1 - y0) / .30)
    for k in range(n): o.append(T.box('p', (w + r.uniform(-.06, .06), .27, .07), (x + r.uniform(-.02, .02), y0 + (k + .5) * .30, z - .035 + r.uniform(-.006, .006)), Wd if r.random() < .7 else Wd2, rot=(0, 0, r.uniform(-.012, .012))))
    for s in (-1, 1):
        o.append(T.box('b', (.12, y1 - y0, .16), (x + s * w * .36, (y0 + y1) / 2, z - .15), Wd2))
        for k, y in enumerate([y1 - .15 - j * 2.9 for j in range(6)]): top = z + (.75 if (k + (s > 0)) % 2 == 0 and not (s > 0 and k == 0) else .10); o += [T.cyl('q', .10, .12, top + 3.4, (x + s * (w / 2 + .02), y, (top - 3.4) / 2), Wd2, seg=12), T.cyl('qc', .115, .115, .05, (x + s * (w / 2 + .02), y, top + .02), Wd, seg=12)] + ([T.tube('qr', [(x + s * (w / 2 + .02) + math.cos(j * .7) * .125, y + math.sin(j * .7) * .125, top - .30 + j * .008) for j in range(22)], .020, M('Rope', '#e8c890', .9))] if top > 1 else [])
    lx, ly = x - w * .5 - .02, y1 - .15; o += [T.cyl('lp', .05, .06, 2.6, (lx, ly, z + 1.3), W.Ir(), seg=10), T.tube('la', [(lx, ly, z + 2.55), (lx + .12, ly, z + 2.78), (lx + .40, ly, z + 2.80), (lx + .52, ly, z + 2.66)], .03, W.Ir()), T.sphere('lg', .17, (lx + .52, ly, z + 2.38), B.glow('LampP', '#ffc45a', 1.9), (1, 1, 1.2), 16, 12), T.cyl('lc', .20, .05, .12, (lx + .52, ly, z + 2.60), W.Ir(), seg=12), T.cyl('lc', .06, .13, .05, (lx + .52, ly, z + 2.17), W.Ir(), seg=12)]
    for (a, b, s_, rz) in ((-.45, -3.4, .62, 8), (.30, -3.75, .5, -14), (-.42, -3.42, .42, 22)): zz = z + (.62 if s_ == .42 else 0); o += [B.rbox('cr', (s_, s_, s_), (x + a, b, zz + s_ / 2), W.wood('Card', '#d8a468', '#b98348'), None, .02, (0, 0, rad(rz)))] + [T.box('cb', (s_ * 1.03, s_ * 1.03, .06), (x + a, b, zz + q * s_), Wd2, rot=(0, 0, rad(rz))) for q in (.07, .93)]
    o += [T.tube('co', [(x + .42 + math.cos(j * .5) * (.24 - .015 * k), y1 - .75 + math.sin(j * .5) * (.24 - .015 * k), z + .03 + k * .045) for j in range(14)], .026, M('Rope', '#e8c890', .9)) for k in range(5)]
    o += [T.sphere('bu', .20, (x - .58, y1 - .62, z + .20), M('Bu', '#ff5a3c', .4), seg=16, ring=12), T.cyl('bu', .205, .205, .07, (x - .58, y1 - .62, z + .20), W.Wh(), seg=18)]
    put(join(o, 'Jetty'), (0, 0, 0)); return (lx + .52, ly, z + 2.38)

# ============================================================================================ FLIP
def ambient(k):
    """Scale the soft fill light of the world (camera view of the sky stays)."""
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'BACKGROUND' and not n.inputs['Color'].is_linked: n.inputs['Strength'].default_value *= k
def lit_glass(name='WinGlass2', dark='#1c2a52', warm='#ffc65a', strength=1.5):
    """House windows, dark until the wave passes: lit where local street y < value 'LitY' (keys: V.key_val). Make it BEFORE the first V.cottage()."""
    g = mk(name); p = g.p; p.inputs['Base Color'].default_value = (*B.lin(dark), 1); p.inputs['Roughness'].default_value = .12; y = g.xyz(g.g.outputs['Position'])['Y']; k = g.rng(g.math('SUBTRACT', g.val('LitY', -99), y), 0, 3); nz = g.noise(g.g.outputs['Position'], .7, 2); g.L.new(g.mix(g.rng(nz, .4, .66, 0, .5), warm, '#fff0c0'), p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', k, strength * T.gain()), p.inputs['Emission Strength']); T.add_haze(g.N, g.L, p); return g.m
def ceiling_town(Z=15.0, n=6, seed=4):
    """A cosy street hanging from the cave roof: root turned over, so everything inside is built the right way up (street z 0, along Y, house fronts at x +-5.4)."""
    r = random.Random(seed); R = B.empty('Town', (0, 0, Z), rot=(0, math.pi, 0)); st = T.box('Street', (6.4, 100, .3), (0, 34, -.15), wet_floor('StreetC', ('#d9825a', '#c76a5c', '#e09a68', '#b5607a'), 2.2, .12, '#5a2f55')); gr = T.box('Lawn', (150, 150, .3), (0, 34, -.20), V.grass_mat()); sw = [T.box('Side', (1.35, 100, .22), (x, 34, .0), two('Pave', '#f0cdb0', '#cfa0a0', 1.4, .8)) for x in (-3.8, 3.8)]
    for o in [st, gr] + sw: o.parent = R; W.camera_only(o)
    Wt = M('TrimW', '#fffdf6', .5); fk = []
    for i in range(n):
        for sd in (-1, 1):
            y = 1.6 + i * 10.6 + (3.0 if sd > 0 else 0); put(V.cottage((i * 2 + (sd > 0) * 5 + 2) % 8, 1 + (i + (sd > 0)) % 2), (sd * 5.5, y, 0), (0, 0, rad(-90 * sd)), 1, R, f'ct{i}{sd}')
            put(V.cottage((i * 3 + (sd > 0) * 4) % 8, 1 + i % 2), (sd * 19, y + 4, 0), (0, 0, rad(-90 * sd)), 1, R, f'cu{i}{sd}'); put(V.tree_mesh(i + (sd > 0) * 2), (sd * 4.7, y + 5.3, 0), (0, 0, i), .85 + .1 * (i % 3), R, f'tr{i}{sd}'); put(V.tree_mesh(i + 1), (sd * 14.5, y + 1, 0), (0, 0, i * 2), 1.3, R, f'ts{i}{sd}')
            fk += [T.box('f', (.08, .22, .72), (sd * 4.50, y - 3.9 + k * .40, .46), Wt) for k in range(8)] + [T.box('f', (.05, 3.1, .08), (sd * 4.53, y - 2.5, z), Wt) for z in (.30, .62)]
            fk += [T.sphere('b', .42, (sd * 5.05, y + q, .34), two(f'Bsh{q > 0}', '#3f9a58', '#7fcf5c', 3, .9), (1, 1.1, .9), 12, 8) for q in (-1.4, 1.5)] + [T.sphere('bf', .07, (sd * 5.05 - sd * .40 * math.cos(a), y + q + .36 * math.sin(a), .42 + .2 * math.sin(a * 2)), M('Bfl', '#ff8fc0', .7), seg=6, ring=4) for q in (-1.4, 1.5) for a in (0, .9, -.9)]
    put(join(fk, 'Fences'), (0, 0, 0), parent=R)
    for i in range(8):   # street lamps
        sd = -1 if i % 2 else 1; y = -.6 + i * 6.6; o = [T.cyl('p', .09, .06, 3.3, (0, 0, 1.65), W.Ir(), seg=10), T.cyl('p', .16, .13, .30, (0, 0, .15), W.Ir(), seg=10), T.tube('p', [(0, 0, 3.2), (-sd * .1, 0, 3.55), (-sd * .55, 0, 3.6), (-sd * .72, 0, 3.4)], .04, W.Ir()), T.sphere('l', .22, (-sd * .72, 0, 3.12), B.glow('LampP', '#ffc45a', 1.9), (1, 1, 1.15), 16, 12), T.cyl('c', .25, .06, .14, (-sd * .72, 0, 3.38), W.Ir(), seg=12)]; put(join(o, f'SLamp{i}'), (sd * 3.35, y, .1), parent=R)
    for nm, y, sd, c in (('A', 8.4, 1, '#3f8fe8'), ('B', 21.0, -1, '#ffb02e')): q = BT.car('Car' + nm, (sd * 2.3, y, .0), 0, c); q.parent = R
    q = BT.mailbox('MB', (3.75, 3.2, .1), -90, '#e8453c'); q.parent = R; f = []   # washing line and bunting over the street
    for i, y in enumerate((2.6, 9.5, 17.5, 27)):
        a, b = Vector((-5.4, y, 4.3)), Vector((5.4, y + 1.2, 4.3)); pt = lambda t: a.lerp(b, t) - Vector((0, 0, 1.0 * 4 * t * (1 - t))); f.append(T.tube('w', [pt(k / 14) for k in range(15)], .02, M('Rope', '#e8c890', .9)))
        for k in range(13): p_ = pt((k + .7) / 14); bm = bmesh.new(); bm.faces.new([bm.verts.new(p_ + Vector((-.24, 0, 0))), bm.verts.new(p_ + Vector((.24, 0, 0))), bm.verts.new(p_ + Vector((0, 0, -.5)))]); f.append(T.mesh_obj('fl', bm, M(f'Flg{k % 6}', V.PAL[k % 6], .7)))
    put(join(f, 'Bunting'), (0, 0, 0), parent=R); put(V.cottage(4, 2), (0, 68, 0), (0, 0, 0), 1.7, R, 'ctEnd'); return R
def plaza(R=15.0, seed=3):
    """Bare round stone floor over a dark drop: paving rings, worn edge, short posts with rope."""
    r = random.Random(seed); o = [T.cyl('pl', R, R - 1.2, 2.4, (0, 4, -1.2), W.stone('PlazaS', '#6a5590', '#8a6098', '#b0788a', .5), seg=72)]; put(join(o, 'Plaza'), (0, 0, 0)); o = []; cs = [('#a884b0', '#80649a'), ('#c49aa8', '#9c7690'), ('#8f7cc0', '#6a5a9c'), ('#d8a890', '#b08088')]
    for k in range(1, 15):
        q0 = k * .98; m = max(6, int(q0 * 6.28 / 1.35))
        for i in range(m):
            a0, a1 = (i + .02 + (k % 2) * .5) / m * math.tau, (i + .98 + (k % 2) * .5) / m * math.tau
            if r.random() < .03: continue
            bm = bmesh.new(); z = r.uniform(.0, .035); P = [(q, a) for q, a in ((q0 - .46, a0), (q0 + .46, a0), (q0 + .46, (a0 + a1) / 2), (q0 + .46, a1), (q0 - .46, a1), (q0 - .46, (a0 + a1) / 2))]; up = [bm.verts.new((math.cos(a) * (q - (.02 if q > q0 else -.02)), 4 + math.sin(a) * (q - (.02 if q > q0 else -.02)), z)) for q, a in P]; dn = [bm.verts.new((math.cos(a) * q, 4 + math.sin(a) * q, -.10)) for q, a in P]; bm.faces.new(up); [bm.faces.new((up[j], dn[j], dn[(j + 1) % 6], up[(j + 1) % 6])) for j in range(6)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); c = r.randrange(4) if r.random() < .5 else k % 2; o.append(T.mesh_obj('pv', bm, two(f'PlzP{c}', *cs[c], 1.3, .8)))
    o.append(T.cyl('ce', .50, .50, .10, (0, 4, -.02), two('PlzP3', *cs[3], 1.3, .8), seg=32)); n = 26
    for i in range(n): a = i * math.tau / n; o += [B.rbox('po', (.34, .34, r.uniform(.7, 1.05)), (math.cos(a) * (R - .5), 4 + math.sin(a) * (R - .5), .42), W.stone(), None, .04, (r.uniform(-.05, .05), r.uniform(-.05, .05), a))]
    o.append(T.tube('pr', [(math.cos(i * math.tau / 104) * (R - .5), 4 + math.sin(i * math.tau / 104) * (R - .5), .72 - .16 * abs(math.sin(i * math.pi / 4))) for i in range(105)], .035, M('Rope', '#e8c890', .9))); q = put(join(o, 'PlazaTop'), (0, 0, 0)); q.visible_shadow = False; bpy.data.objects['Plaza'].visible_shadow = False; return q
