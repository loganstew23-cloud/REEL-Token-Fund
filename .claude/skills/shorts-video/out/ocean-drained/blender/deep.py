"""Deep-sea half of the world (shots 6-15).   import deep as D   (uses world.py as W)
DEEP SPACE has its own origin: canyon floor z = 0, town centre (0, 0), walls at x = -/+ 290 rising 1300 m to a strip of far sky (runs along Y).
  D.setup('deep' | 'storm' | 'under')  light + haze   | D.ground() mud floor with FOOTPRINTS + the trench edge | D.walls() | D.trench()
  D.town() lit new town (r < 52), lighthouse H['light'], small wheel, string lights | D.flora(n) glowing plants
  D.gz(x, y) ground height. PRINTS = [(x, y, rot_deg)]: each 120 m long (town is 104 m wide), toes point AWAY from the trench (they come out of it).
  Trench edge: y = D.TR_Y (-330), falls 900 m. D.everest() snowy mountain 700 m tall (still under the rim when it stands on the trench floor).
  D.giant() the sea giant (Blocky, h 1500): D.G(c) helpers cheeks/mouth; D.car/truck/house_truck vehicles for the convoy.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
import world as W, blocky_act as A
from world import T, B, BT, M, H, sm, n2, two, put, join, rad, _wall, _terr
TR_Y, TR_D, WX, WH = -330.0, 900.0, 290.0, 1300.0
PRINTS = [(94, -262, 6), (170, -150, 2), (96, -36, 4), (172, 78, 0), (98, 192, 3)]
PL = 120.0

def setup(mode='deep', spp=16, pct=100, blur=True):
    s = W.setup('none', spp, pct, blur); P = {
        'deep':  dict(z='#d5f2ff', m='#7fa4f2', h='#6a63cc', amb='#99a0f5', a=.80, sun=(4.2, (1.0, .86, .74)), haze=('#6a68cf', 220, 3200, .55)),
        'storm': dict(z='#7c8fb8', m='#4f5aa0', h='#37357f', amb='#6d76cf', a=.62, sun=(2.0, (.75, .85, 1.0)), haze=('#4d55a8', 180, 3000, .60)),
        'under': dict(z='#5fe0f5', m='#1c8fd0', h='#0f4f9c', amb='#4fb4ee', a=.70, sun=(2.0, (.62, .95, 1.0)), haze=('#1a6fb8', 14, 420, .90))}[mode]
    w = bpy.data.worlds.new('Deep'); s.world = w; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); am = N.new('ShaderNodeBackground')
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = (*B.lin(P['h']), 1); e[1].position = .9; e[1].color = (*B.lin(P['z']), 1); q = e.new(.4); q.color = (*B.lin(P['m']), 1); L.new(sp.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = T.gain() * .9
    am.inputs[0].default_value = (*B.lin(P['amb']), 1); am.inputs[1].default_value = P['a']; lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(am.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    T.HAZE[:] = [B.lin(P['haze'][0]), *P['haze'][1:]]; H['sun'] = T.sun(elev=66, azim=-28, energy=P['sun'][0], color=P['sun'][1], angle=6.0); H['mode'] = mode; return s

# ------------------------------------------------------------------------------------ GROUND
def _foot(x, y):
    """Signed distance to the giant's print (local, toes +Y, length PL)."""
    k = PL / 120.0; x, y = x / k, y / k; qx, qy = abs(x) - 24 + 5 * sm(10, -50, y), abs(y + 12) - 38; d = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - 10
    for i, (tx, ty, r) in enumerate(((-27, 44, 9.5), (-9, 50, 10.5), (10, 50, 10.5), (28, 43, 9.5))): d = min(d, math.hypot(x - tx, (y - ty) * .8) - r)
    return d * k

def edge(x): return TR_Y + 24 * n2(x, 3, 80.0, 1.0) + 7 * n2(x, 3, 19.0, 2.0)

def gz(x, y):
    r = math.hypot(x, y); w = sm(56, 120, r); z = w * (2.4 * n2(x, y, 46.0, 1.0) + .8 * n2(x, y, 13.0, 2.0))
    for px, py, a in PRINTS:
        if abs(x - px) < 85 and abs(y - py) < 95:
            c, s = math.cos(rad(-a)), math.sin(rad(-a)); dx, dy = x - px, y - py; d = _foot(dx * c - dy * s, dx * s + dy * c)
            t = sm(2.0, -4.5, d); z = z * (1 - t) - 17.0 * t + 4.5 * sm(-1.0, 3.0, d) * (1 - sm(4.0, 17.0, d))
    return z + sm(0, 90, abs(x) - 210) * 26

def pt(x, y):
    """Print mask: +1 deep inside a footprint, -1 on its pushed-up rim, 0 elsewhere (drives the mud colour)."""
    for px, py, a in PRINTS:
        if abs(x - px) < 85 and abs(y - py) < 95:
            c, s = math.cos(rad(-a)), math.sin(rad(-a)); dx, dy = x - px, y - py; d = _foot(dx * c - dy * s, dx * s + dy * c)
            if d < 17: return sm(1.0, -3.0, d) - sm(-.5, 2.5, d) * (1 - sm(5.0, 16.0, d))
    return 0.0

def mud_mat():
    if 'Mud' in B._M: return B._M['Mud']
    m = bpy.data.materials.new('Mud'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry')
    def nz(s, d=4, dist=0.):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Distortion'].default_value = dist; L.new(g.outputs['Position'], n.inputs['Vector']); return n.outputs['Fac']
    def ramp(v, st):
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (a, c) in zip(e, st): q.position = a; q.color = (*B.lin(c), 1)
        L.new(v, r.inputs[0]); return r.outputs[0]
    c = ramp(nz(.011, 3, .3), [(.30, '#5a86d6'), (.45, '#8f7fdc'), (.58, '#b98ad6'), (.74, '#e79fb0')])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'SOFT_LIGHT'; x.inputs[0].default_value = .5; L.new(c, x.inputs[6]); L.new(ramp(nz(.55, 6), [(.3, '#303030'), (.7, '#f0f0f0')]), x.inputs[7])
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = .8; L.new(g.outputs['Position'], v.inputs['Vector']); q = N.new('ShaderNodeMapRange'); L.new(v.outputs['Distance'], q.inputs['Value']); q.inputs['From Min'].default_value = .16; q.inputs['From Max'].default_value = .11
    y = N.new('ShaderNodeMix'); y.data_type = 'RGBA'; L.new(q.outputs[0], y.inputs[0]); L.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (*B.lin('#ffd9b8'), 1)
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'pt'; last = y.outputs[2]
    for a0, a1, col, fac in ((.05, .8, '#2c2378', .93), (-.05, -.8, '#ffcf9e', .85)):
        mr = N.new('ShaderNodeMapRange'); L.new(at.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = a0; mr.inputs['From Max'].default_value = a1; mr.inputs['To Max'].default_value = fac
        k = N.new('ShaderNodeMix'); k.data_type = 'RGBA'; L.new(mr.outputs[0], k.inputs[0]); L.new(last, k.inputs[6]); k.inputs[7].default_value = (*B.lin(col), 1); last = k.outputs[2]
    L.new(last, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .5
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .5; L.new(nz(.4, 6), b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p); B._M['Mud'] = m; return m

def ground(y=(-560, 900), fine=2.4):
    xs = W._lines(-330, 330, -60, 225, fine, 1.06, 10); ys = W._lines(TR_Y - 40, y[1], TR_Y, 255, fine, 1.06, 14); w = len(xs)
    vs = [(a, max(b, edge(a)), gz(a, max(b, edge(a)))) for b in ys for a in xs]; fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]
    me = bpy.data.meshes.new('Mud'); me.from_pydata(vs, [], fs); me.shade_smooth(); me.attributes.new('pt', 'FLOAT', 'POINT').data.foreach_set('value', [pt(v[0], v[1]) for v in vs]); me.materials.append(mud_mat()); o = bpy.data.objects.new('Mud', me); T.link(o); return o

def rock_mat(name='DeepRock', z0=0.0, zt=WH):
    """Canyon rock: indigo + magenta + teal layers at the bottom -> orange / gold sunlit bands near the top."""
    if name in B._M: return B._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = .8; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0])
    def nz(sc, d=4):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = d; L.new(g.outputs['Position'], n.inputs['Vector']); return n.outputs['Fac']
    def mth(op, a, b=0.):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L.new(x, n.inputs[k])
        return n.outputs[0]
    def ramp(v, st, it='CONSTANT'):
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = it; e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (a, c) in zip(e, st): q.position = a; q.color = (*B.lin(c), 1)
        L.new(v, r.inputs[0]); return r.outputs[0]
    fr = mth('FRACT', mth('DIVIDE', mth('ADD', s.outputs['Z'], mth('MULTIPLY', nz(.016), 42.)), 88.))
    lo = ramp(fr, [(0, '#5a5fc4'), (.16, '#7f57b8'), (.34, '#b55aa8'), (.46, '#4a86c4'), (.62, '#8a63c8'), (.80, '#e08a8f'), (.88, '#5a55b0')]); hi = ramp(fr, [(0, '#e0815a'), (.16, '#ffc67a'), (.34, '#d9606a'), (.46, '#f6d99a'), (.62, '#c96a90'), (.80, '#ffb066'), (.88, '#a85c98')])
    f = N.new('ShaderNodeMapRange'); f.interpolation_type = 'SMOOTHSTEP'; L.new(s.outputs['Z'], f.inputs['Value']); f.inputs['From Min'].default_value = z0 + (zt - z0) * .22; f.inputs['From Max'].default_value = z0 + (zt - z0) * .75
    a = N.new('ShaderNodeMix'); a.data_type = 'RGBA'; L.new(f.outputs[0], a.inputs[0]); L.new(lo, a.inputs[6]); L.new(hi, a.inputs[7]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'SOFT_LIGHT'; x.inputs[0].default_value = .65; L.new(a.outputs[2], x.inputs[6]); L.new(ramp(nz(.3, 6), [(.32, '#383838'), (.68, '#e6e6e6')], 'LINEAR'), x.inputs[7]); L.new(x.outputs[2], p.inputs['Base Color'])
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .7; b.inputs['Distance'].default_value = 1.5; L.new(nz(.2, 6), b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p); B._M[name] = m; return m

def walls(y=(-900, 1100)):
    for s in (-1, 1):
        def f(u, h, s=s):
            o = .16 * h + 1.2 * _terr(h + 9 * n2(u, s, 60., 3.), 130, 18) + sm(0, 40, h) * (46 * abs(n2(u, h * .2, 95., s)) + 14 * n2(u, h, 30., s + 2) + 4 * n2(u, h, 11., s + 5)); return (s * (WX + o * .55 - 10), u, 18 + h if h else -8)
        us = [y[0] + 9 * k for k in range(int((y[1] - y[0]) / 9) + 1)]; o = _wall(f'Wall{s}', f, us if s > 0 else us[::-1], [0] + [2 + 9 * k for k in range(146)], rock_mat())

def trench():
    """The hole: rim along y = TR_Y, far side 520 m away, 900 m deep, dark with glowing dots."""
    m = rock_mat('TrenchRock', -TR_D, 60)
    def f(u, h): e = edge(u); return (u, e - (.10 * h + _terr(h + 5 * n2(u, 7, 50., 1.), 110, 13) + sm(0, 40, h) * (24 * abs(n2(u, h * .25, 60., 4.)) + 8 * n2(u, h, 22., 6.))), gz(u, e) - h)
    def g(u, h): return (u, TR_Y - 560 + (.10 * h + _terr(h, 110, 13) + sm(0, 40, h) * (24 * abs(n2(u, h * .25, 60., 14.)) + 8 * n2(u, h, 22., 16.))) - 20 * n2(u, 0, 90., 9.), 6 - h)
    us = [-330 + 6 * k for k in range(111)]; hs = [0, 2, 5] + [9 + 6 * k for k in range(150)]; _wall('TrN', f, us, hs, m); _wall('TrS', g, us[::-1], hs, m)
    for s in (-1, 1):
        def e(u, h, s=s): return (s * (WX + 34 - .10 * h - .6 * _terr(h, 110, 13) - 16 * abs(n2(u, h * .25, 60., s + 20)) - 6 * n2(u, h, 20., s)), u, 12 - h)
        vs_ = [TR_Y - 640 + 9 * k for k in range(76)]; _wall(f'TrE{s}', e, vs_[::-1] if s > 0 else vs_, hs, m)
    T.box('TrFloor', (900, 900, 2), (0, TR_Y - 280, -TR_D), mud_mat()); T.box('FarFloor', (900, 700, 2), (0, TR_Y - 910, 5), mud_mat()); r = random.Random(3)
    for k in range(260):
        c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]; q = (f if k % 2 else g)(r.uniform(-260, 260), 60 + 830 * r.random()); T.sphere(f'tg{k}', r.uniform(.6, 2.4), (q[0], q[1] + (-.6 if k % 2 else .6), q[2]), B.glow(f'Bio{c}', c, 2.4), seg=8, ring=6)

def flora(n=260, x=(-200, 210), y=(-320, 260), seed=2, clear_r=56, s=(1.2, 4.0), glow=.4, clear=()):
    """Coral + glowing bulbs + rocks on the deep floor (never inside prints or the town)."""
    r = random.Random(seed); k = t = 0
    while k < n and t < n * 20:
        t += 1; a, b = r.uniform(*x), r.uniform(*y)
        if math.hypot(a, b) < clear_r or b < edge(a) + 4 or any(math.hypot(a - px, b - py) < 74 for px, py, _ in PRINTS) or any(math.hypot(a - p, b - q) < c for p, q, c in clear): continue
        q = r.random(); sc = r.uniform(*s); z = gz(a, b)
        if q < glow:
            c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][r.randrange(4)]; key = f'P_bulb{c}'
            if key not in W._P:
                o = []
                for j in range(5): an = j * 1.26; h = .7 + .28 * j; p0 = Vector((math.cos(an) * .22, math.sin(an) * .22, 0)); p1 = Vector((math.cos(an) * .42, math.sin(an) * .42, h)); e = T.cyl('s', .045, .03, (p1 - p0).length, (p0 + p1) / 2, two('BulbStem', '#3f7fb0', '#6a5fc0'), seg=6); e.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler(); o += [e, T.sphere('b', .15, p1, B.glow(f'Bulb{c}', c, 1.5), seg=10, ring=8)]
                W._P[key] = join(o, key)
            put(W._P[key], (a, b, z), (0, 0, r.uniform(0, 6)), sc)
        elif q < glow + .15: put(W.rock_mesh(r.randrange(6)), (a, b, z), (0, 0, r.uniform(0, 6)), sc)
        else: put(W.coral_mesh(r.choice(W.KINDS), r.randrange(8)), (a, b, z), (0, 0, r.uniform(0, 6)), sc)
        k += 1

# ------------------------------------------------------------------------------------ TOWN
def lighthouse(name, loc, s=1.0):
    root = B.empty(name, loc); root.scale = (s,) * 3; R, Wh = M('LgRed', '#ef3b35', .5), M('LgWhite', '#fdfdfb', .5)
    for k in range(6): r0, r1 = 3.4 - .27 * k, 3.4 - .27 * (k + 1); T.cyl(f'{name}{k}', r0, r1, 3.2, (0, 0, 1.6 + 3.2 * k), R if k % 2 else Wh, seg=24).parent = root
    T.cyl(name + 'g', 2.6, 2.6, .35, (0, 0, 19.4), M('LhDark', '#2b3a5a', .5), seg=24).parent = root; T.cyl(name + 'l', 1.3, 1.3, 2.0, (0, 0, 20.6), B.glow('LhGlow', '#ffe9a0', 2.6), seg=16).parent = root; T.cyl(name + 'r', 2.0, .1, 1.7, (0, 0, 22.4), R, seg=20).parent = root
    for k in range(16): a = k * math.tau / 16; T.cyl(f'{name}p{k}', .05, .05, 1.1, (math.cos(a) * 2.45, math.sin(a) * 2.45, 20.1), Wh, seg=6).parent = root
    B.rbox(name + 'd', (1.3, .3, 2.2), (0, -3.35, 1.1), M('LhDoor', '#2f7fe0', .5), root, .08); d = bpy.data.lights.new(name + 'L', 'POINT'); d.energy = 60000; d.color = (1, .82, .5); d.shadow_soft_size = 1.5; o = bpy.data.objects.new(name + 'L', d); T.link(o); o.parent = root; o.location = (0, 0, 24.5); H['light'] = root; return root

def container_home(name, loc, rz, cs, seed=0):
    """Stacked container house: warm windows, striped awning, roof garden, satellite dish."""
    r = random.Random(seed); root = B.empty(name, loc, rot=(0, 0, rad(rz))); Y = M('WinWarm', '#ffd98a', .5, emit=1.1); Wh = M('LgWhite', '#fdfdfb', .5)
    for k, c in enumerate(cs):
        dx, z = (.0 if k == 0 else r.uniform(-1.2, 1.2)), k * 2.75; g = B.empty(f'{name}g{k}', (dx, 0, z), root); B.rbox(f'{name}b{k}', (7.4, 3.2, 2.7), (0, 0, 1.35), M(f'Cont{c}', c, .5), g, .05)
        for j in range(13): T.box(f'{name}r{k}{j}', (.12, 3.3, 2.4), (-3.4 + j * .567, 0, 1.35), M(f'ContD{c}', tuple(v * .78 for v in [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]), .6)).parent = g
        for x in ((-2.2, 2.2) if k == 0 else (-2.3, 0, 2.3)): T.box(f'{name}wf{k}{x}', (1.4, .12, 1.4), (x, -1.68, 1.5), Wh).parent = g; T.box(f'{name}w{k}{x}', (1.15, .12, 1.15), (x, -1.72, 1.5), Y).parent = g; T.box(f'{name}wm{k}{x}', (.07, .14, 1.15), (x, -1.74, 1.5), Wh).parent = g
    B.rbox(name + 'd', (1.05, .14, 2.0), (0, -1.7, 1.0), M('LhDoor', '#2f7fe0', .5), root, .04); c = cs[-1]
    for j in range(8): T.box(f'{name}a{j}', (.5, 1.3, .06), (-1.75 + j * .5, -2.2, 2.45), M('AwnW', '#ffffff', .6) if j % 2 else M('LgRed', '#ef3b35', .5), rot=(rad(18), 0, 0)).parent = root
    zt = len(cs) * 2.75; put(W.coral_mesh(['tubes', 'fan', 'anemone', 'branch'][seed % 4], seed), (1.8, 0, zt), s=.8, parent=root); put(W.coral_mesh('brain', seed + 3), (-2.2, .3, zt), s=.6, parent=root); T.cyl(name + 'an', .04, .04, 2, (-.2, .6, zt + 1), Wh, seg=6).parent = root; return root

def strings(pts, name, sag=1.4, step=1.3):
    cols = ['#ff5d6d', '#ffd23f', '#5fe08a', '#5fc8ff', '#ff8ad6']; k = 0
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = Vector(a), Vector(b); n = max(4, int((b - a).length / step)); p = [a.lerp(b, j / n) - Vector((0, 0, sag * 4 * (j / n) * (1 - j / n))) for j in range(n + 1)]; T.tube(f'{name}{i}', p, .03, M('Wire', '#2b2f3a', .7))
        for q in p[1:-1]: c = cols[k % 5]; T.sphere(f'{name}b{k}', .15, q - Vector((0, 0, .16)), B.glow(f'Str{c}', c, 2.2), seg=8, ring=6); k += 1

def town():
    """New town, r < 52: ring street, square with the lighthouse, container homes, the old wheel (small), boats as houses, palms in pots."""
    T.cyl('Square', 16, 16, .12, (0, 0, .06), BT.tex_mat('SqT', '#f2dcc0', '#e2bf96', '#c39a78', scale=.6, msize=.03, offset=0, rough=.8), seg=48)
    bm = bmesh.new(); n = 72; ri = [bm.verts.new((math.cos(k * math.tau / n) * 24.5, math.sin(k * math.tau / n) * 24.5, .09)) for k in range(n)]; ro = [bm.verts.new((math.cos(k * math.tau / n) * 30, math.sin(k * math.tau / n) * 30, .09)) for k in range(n)]
    for k in range(n): bm.faces.new((ri[k], ro[k], ro[(k + 1) % n], ri[(k + 1) % n]))
    T.mesh_obj('RingRd', bm, M('RoadD', '#4d5380', .8)); T.cyl('TownPad', 54, 54, .06, (0, 0, .02), two('PadSand', '#e8b98a', '#c98a86', .12, .9), seg=64)
    for a in (0, 90, 180, 270): T.box(f'Spoke{a}', (12, 5, .06), (math.cos(rad(a)) * 20, math.sin(rad(a)) * 20, .08), M('RoadD', '#4d5380', .8), rot=(0, 0, rad(a)))
    lighthouse('LH', (0, 0, .1)); P = ['#ff5a4a', '#ffc53d', '#2fb5a8', '#3f7fe0', '#ff8a3d', '#f28fb8', '#8f5fd0', '#46b85a']; r = random.Random(6); H['homes'] = []
    for k in range(9):
        a = 20 + k * 40; R = 19.6 if 0 else 20.3; H['homes'].append(container_home(f'hm{k}', (math.cos(rad(a)) * R, math.sin(rad(a)) * R, .05), a + 90, [P[(k * 3 + j) % 8] for j in range(r.choice((1, 2, 2, 3)))], k))
    for k in range(13):
        a = 14 + k * 360 / 13; R = 37 + 3 * (k % 2)
        if k in (3, 9): b = W.fishing_boat(f'tb{k}', P[k % 8], roof=P[(k + 3) % 8], s=1.15); b.location = (math.cos(rad(a)) * R, math.sin(rad(a)) * R, .0); b.rotation_euler = (0, 0, rad(a + 60)); [B.rbox(f'tb{k}s{x}', (.5, .5, 1.5), (math.cos(rad(a)) * R + x, math.sin(rad(a)) * R, .7), M('BenchW', '#e08a3c', .6), None, .05) for x in (-2, 2)]; continue
        if k == 6: wh = W.wheel('TWheel', (math.cos(rad(a)) * 40, math.sin(rad(a)) * 40, 0), 8.5, 12); wh.rotation_euler = (0, 0, rad(a + 90)); continue
        H['homes'].append(container_home(f'ho{k}', (math.cos(rad(a)) * R, math.sin(rad(a)) * R, .05), a + 90, [P[(k * 5 + j * 2) % 8] for j in range(r.choice((1, 2, 3, 3)))], k + 20))
    pol = []
    for k in range(12):
        a = rad(k * 30 + 5); p = (math.cos(a) * 31.6, math.sin(a) * 31.6); T.cyl(f'lp{k}', .1, .07, 5.4, (*p, 2.7), M('LampPost', '#3b4a5a', .4), seg=8); T.sphere(f'lpb{k}', .36, (*p, 5.6), B.glow('LampWarm', '#ffe2a0', 2.4), seg=12, ring=8); pol.append((*p, 5.2))
        if k % 2 == 0: d = bpy.data.lights.new(f'lpl{k}', 'POINT'); d.energy = 3200; d.color = (1, .74, .42); d.shadow_soft_size = .5; o = bpy.data.objects.new(f'lpl{k}', d); T.link(o); o.location = (*p, 6.4)
    strings(pol + [pol[0]], 'ss'); strings([pol[1], (0, 0, 17.5), pol[7]], 'st', 3); strings([pol[4], (0, 0, 17.5), pol[10]], 'su', 3)
    for k in range(10): a = rad(k * 36 + 18); q = (math.cos(a) * 13.6, math.sin(a) * 13.6, 0); T.cyl(f'pt{k}', .8, 1.0, .9, (*q[:2], .5), M(f'Pot{k % 3}', ['#ff8a3d', '#2fb5a8', '#f28fb8'][k % 3], .6), seg=14); W.palm(f'tp{k}', (*q[:2], .8), 4.6, k)
    for k in range(7): a = rad(k * 51 + 12); BT.car(f'tc{k}', (math.cos(a) * 27.2, math.sin(a) * 27.2, .1), math.degrees(a), P[(k * 3 + 1) % 8])
    for k, a in enumerate((60, 150, 240, 330)): W.umbrella(f'tu{k}', (math.cos(rad(a)) * 9, math.sin(rad(a)) * 9, .1), W.CORAL[k * 2]); T.cyl(f'tt{k}', .7, .7, .08, (math.cos(rad(a)) * 9, math.sin(rad(a)) * 9, .85), M('LgWhite', '#fdfdfb', .5), seg=16)

# ------------------------------------------------------------------------------------ EVEREST, GIANT
def everest(name='Everest', h=700.0, R=250.0):
    """Snowy blocky-smooth mountain, base z 0, peak z h, origin at the base centre."""
    bm = bmesh.new(); rows = []; nr, na = 60, 96
    for i in range(nr + 1):
        t = i / nr; row = []
        for k in range(na):
            a = k * math.tau / na; c, s = math.cos(a), math.sin(a); rg = 1 - abs(math.sin(a * 2.5 + .6 + .5 * math.sin(3 * t))); rr = R * t * (.82 + .30 * rg); z = h * (1 - t) ** 1.22 + h * .09 * rg * math.sin(math.pi * t) + h * .05 * noise.noise(Vector((c * t * 5, s * t * 5, 1))) * sm(0, .15, t)
            row.append(bm.verts.new((c * rr, s * rr, z if t < 1 else 0)))
        rows.append(row)
    for i in range(nr):
        for k in range(na): bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % na], rows[i][(k + 1) % na]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.01); m = bpy.data.materials.new('EvMat'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); tc = N.new('ShaderNodeTexCoord'); s1, s2 = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], s1.inputs[0]); L.new(tc.outputs['Object'], s2.inputs[0])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .03; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n.inputs['Vector']); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; L.new(s2.outputs['Z'], q.inputs[0]); q.inputs[1].default_value = 1 / h; L.new(n.outputs['Fac'], q.inputs[2]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .86; r.color_ramp.elements[1].position = .92; r.color_ramp.elements[0].color = (*B.lin('#3f6fb8'), 1); r.color_ramp.elements[1].color = (*B.lin('#ffffff'), 1); L.new(q.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .7; T.add_haze(N, L, p)
    o = T.mesh_obj(name, bm, m); H['everest'] = o; return o

def giant(name='giant', h=1500.0):
    """THE SEA GIANT: teal blocky body, coral crown + shoulders, kelp beard, barnacles, glowing yellow eyes. Cheeks H['cheeks'] scale = how full."""
    sk = '#35c4b0'; c = B.Blocky(name, h, shirt='#1f8a86', sleeves='#1f8a86', pants='#1a5f78', skin=sk, shoes=sk); U = c.U; r = random.Random(4); H['giant'] = c
    m = two('GSkin', '#25b8a4', '#5fe6bc', .012, .45)
    for o in c.parts:
        if o.type == 'MESH' and not o.name.endswith(('ulegL', 'ulegR')): o.data.materials.clear(); o.data.materials.append(m)
    H['cheeks'] = []
    for s in (-1, 1): e = B.empty(f'{name}ck{s}', (s * .42 * U, -.42 * U, .40 * U), c.head); T.sphere(f'{name}cks{s}', .36 * U, (0, 0, 0), m, seg=28, ring=18).parent = e; H['cheeks'].append(e)
    for g in ('eyes', 'eyes_wide'):
        for o in list(c.faces[g].children):
            o.data.materials.clear(); o.data.materials.append(B.glow('GEye', '#ffe04a', 1.5)); 
            if '_e' in o.name or '_p' in o.name:
                q = T.sphere(o.name + 'pu', .075 * U, o.location + Vector((0, -.05 * U, -.01 * U)), M('FaceInk', '#111111', .35), (1, .5, 1.5), seg=14, ring=10); q.parent = c.faces[g]
    for k in range(26):
        a = r.uniform(0, 6.28); d = .62 * U * math.sqrt(r.random()); put(W.coral_mesh(r.choice(['branch', 'tubes', 'fan', 'table', 'brain']), r.randrange(8)), (math.cos(a) * d, math.sin(a) * d, 1.18 * U), (r.uniform(-.3, .3), r.uniform(-.3, .3), a), U * r.uniform(.16, .34), c.head)
    for sx in (-1, 1):
        for k in range(9): put(W.coral_mesh(r.choice(['branch', 'tubes', 'table', 'brain', 'anemone']), r.randrange(8)), (sx * r.uniform(.6, 1.45) * U, r.uniform(-.4, .4) * U, 1.98 * U), (0, 0, r.uniform(0, 6)), U * r.uniform(.12, .26), c.pelvis)
    for k in range(9): x = (k - 4) * .12 * U; T.tube(f'{name}bd{k}', [(x, -.60 * U, .12 * U), (x * 1.1, -.72 * U, -.15 * U), (x * 1.2 + .05 * U * math.sin(k), -.70 * U, -.5 * U - .12 * U * (k % 3))], .055 * U, two(f'Kelp{k % 3}', *[('#2f9e54', '#7cc242'), ('#1f8f7a', '#4fc48c'), ('#8aa82e', '#c9d24a')][k % 3], 2.0, .45), c.head)
    for k in range(40): o = r.choice([c.torso, c.torso, c.sh['L'], c.sh['R']]); T.cyl(f'{name}bn{k}', .06 * U, .03 * U, .05 * U, (r.uniform(-.9, .9) * U, -.51 * U, r.uniform(-.9, .9) * U) if o is c.torso else (r.uniform(-.35, .35) * U, -.50 * U, r.uniform(-.8, 0) * U), two('PierBarn', '#e8dcc4', '#b7b09a', 9., .9), seg=9, rot=(rad(90), 0, 0)).parent = o
    return c

# ------------------------------------------------------------------------------------ CONVOY
def truck(name, c='#3f7fe0', bed=8.0):
    """Flatbed truck facing -Y (origin on the road, centre); load goes on z 1.25 between y -1 and y bed-1."""
    root = B.empty(name); Mc = M(f'Car{c}', c, .3); B.rbox(name + 'cb', (2.4, 2.2, 2.3), (0, -2.6, 1.75), Mc, root, .15); T.box(name + 'ws', (2.0, .08, .95), (0, -3.72, 2.2), M('CarGlass', '#9fd3ee', .1)).parent = root; B.rbox(name + 'bp', (2.5, .3, .4), (0, -3.75, .7), M('LgWhite', '#fdfdfb', .5), root, .05); B.rbox(name + 'bd', (2.6, bed, .3), (0, bed / 2 - 1.4, 1.08), M('LhDark', '#2b3a5a', .5), root, .04)
    for x in (-1, 1):
        T.box(f'{name}hl{x}', (.4, .06, .3), (x * .8, -3.92, 1.15), B.glow('HeadL', '#fff3c4', 2.5)).parent = root
        for y in (-2.6, bed * .45, bed * .45 + 1.2): T.cyl(f'{name}w{x}{y}', .5, .5, .35, (x * 1.15, y, .5), M('Tyre', '#26262b', .8), seg=16, rot=(0, rad(90), 0)).parent = root
    return root

# ------------------------------------------------------------------------------------ WRECKS (shot 4; stand on W.gz seabed or D.gz)
def galleon_mesh(ci=0):
    """Broken wooden galleon prototype, 24 m, bow -Y: ribs showing, 2 masts, torn sails, coral growing on it. put(galleon_mesh(k), loc, rot, s)."""
    key = f'P_gal{ci % 4}'
    if key in W._P: return W._P[key]
    r = random.Random(ci); wd, dk = two('WreckWood', '#b0683a', '#7f4a3c', 1.2, .8), two('WreckDeck', '#dba066', '#a8704a', 1.5, .8); sail = two(f'Sail{ci % 4}', ['#fff0cf', '#ffd0b0', '#ffe28a', '#f6b8c4'][ci % 4], '#d9b48a', .6, .9); o = []
    P = lambda t: (3.2 * math.sin(math.pi * min(1, .012 + t * .80)) ** .62, -12 + 24 * t)
    for k in range(9):
        z = .2 + k * .45
        for sx in (-1, 1):
            pts = []
            for j in range(15):
                t = j / 14; w, y = P(t); f = .35 + .65 * min(1, (z + .4) / 2.8) ** .5; pts.append((sx * w * f, y, z + 1.4 * (2 * t - 1) ** 2 * (k / 9)))
            if sx == 1 and k in (3, 4, 5): pts = pts[:5] if k != 4 else pts[:4]
            o.append(T.tube('pl', pts, .27, [wd, wd, wd, wd, wd, wd, two('WreckRed', '#d8483f', '#8f3a4c', 1.4, .8), wd, two('WreckTeal', '#2f9fa0', '#2f6f86', 1.4, .8)][k]))
    for j in range(12):
        t = .08 + j * .075; w, y = P(t); f = lambda z: .35 + .65 * min(1, (z + .4) / 2.8) ** .5
        o += [T.tube('rb', [(sx * w * f(z) * 1.03, y, z) for z in (.0, .8, 1.7, 2.8, 4.3)], .13, dk) for sx in (-1, 1)]
    o += [T.box('dk', (5.4, 15, .16), (0, -1, 3.0), dk), T.box('st', (5.0, 5.0, .16), (0, 9.2, 5.2), dk), T.box('sw', (5.0, .2, 2.2), (0, 6.8, 4.1), wd)]
    for x in (-1.5, 0, 1.5): o.append(T.box('wn', (.8, .16, .8), (x, 6.66, 4.2), M('WinWarm2', '#ffc25a', .5)))
    for (y, h, tl) in ((-4.5, 13, 5), (3.0, 15, -8)):
        m0 = Vector((0, y, 3)); m1 = m0 + Vector((h * math.sin(rad(tl)), 0, h * math.cos(rad(tl)))); c = T.cyl('ms', .26, .16, h, (m0 + m1) / 2, wd, seg=10); c.rotation_euler = (m1 - m0).to_track_quat('Z', 'Y').to_euler(); o.append(c)
        for q, w in ((.45, 4.2), (.78, 3.0)):
            p = m0.lerp(m1, q); o.append(T.cyl('yd', .12, .12, w * 2, p, wd, seg=8, rot=(0, rad(90 + tl), 0))); bm = bmesh.new(); n = 8; g = [[bm.verts.new((p.x + (i / n - .5) * 2 * w * .95, p.y - .25 - .7 * math.sin(math.pi * j / 4), p.z - j * .8 - (.5 * r.random() if j == 4 else 0))) for i in range(n + 1)] for j in range(5)]
            for j in range(4):
                for i in range(n):
                    if not (j > 0 and r.random() < .16): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
            o.append(T.mesh_obj('sl', bm, sail))
    for sx in (-1, 1): o.append(T.sphere('fig', .3, (sx * .25, -12.4, 4.9), M('Gold', '#ffbf1f', .3, emit=.28), seg=12, ring=8))
    for j in range(7): t = .30 + j * .085; w, y = P(t); o += [T.box('gp', (.14, .75, .7), (sx * (w * .97 + .24), y, 2.25), M('GunP', '#2b2f3a', .7)) for sx in (-1, 1)]
    o.append(T.tube('bs', [(0, -11.5, 3.8), (0, -16.5, 6.2)], .2, wd)); W._P[key] = join(o, key); return W._P[key]

def galleon(loc, rz=0, lean=14, s=1.0, ci=0, coral=9):
    e = put(galleon_mesh(ci), loc, (rad(4), rad(lean), rad(rz)), s); r = random.Random(ci + 5)
    for k in range(coral): put(W.coral_mesh(r.choice(['branch', 'tubes', 'fan', 'anemone', 'table']), r.randrange(8)), (r.uniform(-2.2, 2.2), r.uniform(-7, 5.5), 3.1), (0, 0, r.uniform(0, 6)), r.uniform(.5, 1.1), e)
    return e

def chest(name, loc, rz=0, s=1.0):
    """Open treasure chest full of gold + gems, front -Y. Lid empty H[name+'_lid'] (rx -110 = open, 0 = shut)."""
    root = B.empty(name, loc, rot=(0, 0, rad(rz))); root.scale = (s,) * 3; wd, go = M('ChestW', '#b5622e', .6), M('Gold', '#ffbf1f', .3, emit=.28); B.rbox(name + 'b', (1.5, .9, .75), (0, 0, .38), wd, root, .04)
    for x in (-.62, 0, .62): T.box(f'{name}h{x}', (.13, .95, .79), (x, 0, .39), go).parent = root
    r = random.Random(3)
    for k in range(120): a, q = r.uniform(-.66, .66), r.uniform(-.36, .36); T.cyl(f'{name}c{k}', .085, .085, .03, (a, q, .74 + .24 * (1 - (a / .7) ** 2) * (1 - (q / .5) ** 2) * r.uniform(.6, 1.1)), go, seg=12, rot=(r.uniform(-.7, .7), r.uniform(-.7, .7), 0)).parent = root
    for k in range(10): T.sphere(f'{name}g{k}', .09, (r.uniform(-.55, .55), r.uniform(-.32, .2), r.uniform(.92, 1.0)), M(f'Gem{k % 4}', ['#ff3d5a', '#2fd9ff', '#5dff8a', '#c46bff'][k % 4], .1, emit=.25), seg=6, ring=4).parent = root
    for k in range(26): a = r.uniform(0, 6.28); d = r.uniform(.8, 1.8); T.cyl(f'{name}s{k}', .085, .085, .03, (math.cos(a) * d, math.sin(a) * d * .8, .02), go, seg=12, rot=(r.uniform(-.2, .2), r.uniform(-.2, .2), 0)).parent = root
    L = B.empty(name + '_lid', (0, .45, .75), root, rot=(rad(-100), 0, 0)); c = T.cyl(name + 'l', .45, .45, 1.5, (0, -.45, 0), wd, seg=20, rot=(0, rad(90), 0)); c.scale = (.6, 1, 1); c.parent = L; H[name + '_lid'] = L; return root

# ------------------------------------------------------------------------------------ ROAD DOWN (shot 6) + RIDGE (shot 7). Own scenes: do not mix with ground()/walls()
def slope(grade=.32, length=900):
    """A road down the giant wall. Wall on the +X side rising to the bright sky, bottomless drop on -X. Road centre x = 0, runs along -Y going DOWN: z = D.road_z(y). Width 13."""
    H['grade'] = grade; m = rock_mat('SlopeRock', -520, 420); us = [-length + 5 * k for k in range(int((length + 260) / 5) + 1)]; rz = road_z
    def up(u, h): return (8 + .16 * h + _terr(h + 6 * n2(u, 0, 50., 3.), 70, 9) + sm(0, 14, h) * (15 * abs(n2(u, h * .3, 52., 1.)) + 5 * n2(u, h, 15., 2.) + 2 * n2(u, h, 6., 5.)), u, rz(u) + h)
    def dn(u, h): return (-7.5 + 1.2 * n2(u, 0, 14., 8.) - .13 * h - _terr(h + 5 * n2(u, 4, 40., 1.), 80, 11) - sm(0, 14, h) * (13 * abs(n2(u, h * .3, 48., 11.)) + 4 * n2(u, h, 14., 12.)), u, rz(u) - h)
    _wall('SlUp', up, us, [0, .6, 1.6, 3] + [5 + 4 * k for k in range(110)], m); _wall('SlDn', dn, us[::-1], [0, .6, 1.6, 3] + [5 + 5 * k for k in range(130)], m)
    vs = [(x, u, rz(u) + .02 * abs(x)) for u in us for x in (-9, -6.2, 6.2, 9.5)]; fs = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(len(us) - 1) for j in range(3)]; me = bpy.data.meshes.new('SlRoad'); me.from_pydata(vs, [], fs); me.materials.append(two('SlSand', '#f0b98a', '#d98f86', .25, .9)); T.link(bpy.data.objects.new('SlRoad', me))
    def rib(name, x0, x1, dz, mt): v = [(x, u, rz(u) + dz) for u in us for x in (x0, x1)]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(len(us) - 1)]); me.materials.append(mt); T.link(bpy.data.objects.new(name, me))
    rib('Asph', -5.2, 5.2, .16, M('RoadD', '#4d5380', .8)); y = 200.0
    while y > -length + 10: T.box('dash', (.28, 3, .03), (0, y, rz(y) + .2), M('LgWhite', '#fdfdfb', .5), rot=(math.atan(grade), 0, 0)); y -= 8
    r = random.Random(4); y = 200
    while y > -length + 10:
        T.cyl('gp', .13, .13, 1.3, (-6.0, y, rz(y) + .6), M('PostR', '#ff8a3d', .5), seg=8)
        if r.random() < .6: put(W.coral_mesh(r.choice(W.KINDS), r.randrange(8)), (6.6 + r.random(), y, rz(y)), (0, 0, r.uniform(0, 6)), r.uniform(.8, 2.0))
        y -= 5
    T.box('SlAbyss', (6000, 6000, 1), (-2500, 0, -900), rock_mat('SlopeRock'))
def road_z(y): return H.get('grade', .32) * y

def ridge(n=30):
    """The longest mountains: a chain of huge glowing-crack peaks along Y on the +X side of a road (x = 0, flat, z = 0). Peaks 260-520 m, nearest slopes start at x ~ 60."""
    b = bpy.data.materials.new('Ridge'); b.use_nodes = True; nt = b.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = .8; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0])
    def nz(sc, d=5):
        q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = d; L.new(g.outputs['Position'], q.inputs['Vector']); return q.outputs['Fac']
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(s.outputs['Z'], a.inputs[0]); a.inputs[1].default_value = 1 / 620; q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L.new(nz(.02), q.inputs[0]); q.inputs[1].default_value = .75; q.use_clamp = False; q2 = N.new('ShaderNodeMath'); q2.operation = 'SUBTRACT'; L.new(q.outputs[0], q2.inputs[0]); q2.inputs[1].default_value = .17; L.new(q2.outputs[0], a.inputs[2]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    for _ in range(4): e.new(.5)
    for el, (t, c) in zip(e, [(.10, '#4f58c8'), (.28, '#8a5fd0'), (.44, '#d0629f'), (.62, '#f08a6a'), (.80, '#ffc77a'), (.95, '#fff0c0')]): el.position = t; el.color = (*B.lin(c), 1)
    L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = 2.; L.new(nz(.12, 6), bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p)
    def z(x, y):
        c = 250 + 70 * n2(y, 0, 210., 3.); t = abs(x - c); pk = 330 + 190 * n2(y, 0, 130., 5.); h = pk * max(0, 1 - t / 235) ** 1.25; rg = 1 - abs(n2(x, y, 52., 2.)) * 1.5; r2 = 1 - abs(n2(x, y, 21., 6.)) * 1.6; return (h * (.62 + .36 * rg + .14 * r2) + 16 * (1 - abs(n2(x, y, 13., 3.)) * 2) * sm(50, 110, x)) * sm(16, 95, x) + .5 * n2(x, y, 9., 1.)
    H['ridge_z'] = z
    for sx, nm in ((1, 'RidgeR'), (-1, 'RidgeL')):
        xs = [0] + [14 + 7 * k for k in range(76)]; ys = [-500 + 9 * k for k in range(330)]; off = 0 if sx > 0 else 150
        vs = [(sx * (x + (off if x > 14 else 0)), y, z(x, y + (0 if sx > 0 else 900)) * (1 if sx > 0 else .8)) for y in ys for x in xs]; w = len(xs); fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) if sx > 0 else (j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(len(ys) - 1) for i in range(w - 1)]
        me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.materials.append(b); me.shade_flat(); T.link(bpy.data.objects.new(nm, me))
    T.box('RRoad', (10.4, 2900, .1), (0, 900, .75), M('RoadD', '#4d5380', .8)); rr = random.Random(5)
    for k in range(180): T.box('rd', (.28, 3, .03), (0, -120 + k * 8, .83), M('LgWhite', '#fdfdfb', .5))
    k = 0
    while k < 420:
        x, y = rr.choice((-1, 1)) * (7 + 62 * rr.random() ** 1.7), -60 + 700 * rr.random() ** 1.3; c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]; k += 1
        put(W.coral_mesh(rr.choice(W.KINDS), rr.randrange(8)) if k % 3 else W.rock_mesh(rr.randrange(6)), (x, y, z(abs(x), y) if x > 0 else .4), (0, 0, rr.uniform(0, 6)), (.5 + .06 * abs(x)) * rr.uniform(.8, 1.7))
    for k in range(9):      # black smokers: rock chimneys with a glowing throat
        x, y = rr.uniform(26, 58), 30 + k * 55; h = rr.uniform(8, 15); T.cyl(f'sm{k}', 2.6, 1.2, h, (x, y, h / 2), b, seg=12); T.sphere(f'smg{k}', 1.15, (x, y, h), B.glow('Vent', '#ff8a2f', 3.0), seg=12, ring=8)

# ------------------------------------------------------------------------------------ WATER (shots 12-15)
def rain(area=(-40, 40, -70, 30), top=60, n=900, f0=1, f1=40, speed=26, r0=.03, length=1.7, seed=1, start=0):
    """Rain streaks as 6 moving groups that loop. speed m per key frame/10... Each group falls `top` m and wraps with a cut while out of view (z above top). start = frame rain begins."""
    rr = random.Random(seed); m = M('RainW', '#cfeaff', .2, alpha=.65, emit=.35); G = 6; gs = []
    for g in range(G):
        o = [T.cyl('rn', r0, r0, length * rr.uniform(.7, 1.3), (rr.uniform(area[0], area[1]), rr.uniform(area[2], area[3]), rr.uniform(0, top)), m, seg=4) for _ in range(n // G)]; e = B.empty(f'rain{g}'); q = bpy.data.objects.new(f'rainm{g}', join(o, f'rainp{seed}{g}')); T.link(q); q.parent = e; gs.append(e)
        per = 2 * G; f = f0 + g * 2 - per
        while f < f1 + per:
            for fr, z in ((f, top), (f + per - .02, -top)):
                e.location = (0, 0, z if fr >= start or z > 0 else top * 3); e.keyframe_insert('location', frame=max(fr, f0 - 40))
            f += per
        return gs

def downpour(name='ocean', r0=60, r1=330, h=1300, loc=(0, 0, 0)):
    """THE OCEAN COMING BACK: a huge turquoise column with white foam streaks, wide at the bottom, plus a churning foam ring at its foot. Scale the returned empty in z (1 -> full) to pour it."""
    e = B.empty(name, loc); m = bpy.data.materials.new('SeaFall'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.05, .05, .0035); H['fall_map'] = mp; L.new(tc.outputs['Object'], mp.inputs[0]); q = N.new('ShaderNodeTexNoise'); q.inputs['Detail'].default_value = 5; q.inputs['Scale'].default_value = 1; L.new(mp.outputs[0], q.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); el = r.color_ramp.elements; el.new(.5)
    for x, (t, c) in zip(el, [(.38, '#1277c9'), (.53, '#2fc4e0'), (.64, '#ffffff')]): x.position = t; x.color = (*B.lin(c), 1)
    L.new(q.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .25; T.add_haze(N, L, p)
    us = [k * math.tau / 90 for k in range(91)]; f = lambda u, k: ((r0 + (r1 - r0) * (1 - k / h) ** 2.6) * (1 + .10 * math.sin(u * 7 + k / 90) + .05 * math.sin(u * 17)) * math.cos(u), (r0 + (r1 - r0) * (1 - k / h) ** 2.6) * (1 + .10 * math.sin(u * 7 + k / 90) + .05 * math.sin(u * 17)) * math.sin(u), k); o = _wall(name + 'c', f, us, [h * k / 60 for k in range(61)], m); o.data.shade_smooth(); o.parent = e
    rr = random.Random(2); fm = M('FoamW', '#ffffff', .8); fb = M('FoamB', '#bff1fb', .8); em = B.empty(name + 'foam', (0, 0, 0), e); H['foam'] = em
    for k in range(120): a = rr.uniform(0, 6.28); d = r1 * rr.uniform(.9, 1.12); T.sphere(f'{name}f{k}', rr.uniform(.05, .13) * r1, (math.cos(a) * d, math.sin(a) * d, rr.uniform(0, .10) * r1), fm if k % 3 else fb, seg=14, ring=10).parent = em
    return e

def flood(y0=0, w=700, h=70, foam=70):
    """Wall of water, front face toward -Y at local y 0 (move the empty in y). Curling lip with foam."""
    e = B.empty('flood', (0, y0, 0)); m = two('FloodW', '#1596d6', '#39d0e2', .03, .15); f = lambda u, k: (u, 6 * n2(u, 0, 40., 2.) - 10 * (k / h) ** 2 + 6 * math.sin(k / h * 3.1), k * (1 + .12 * n2(u, 0, 60., 8.))); o = _wall('fw', f, [-w / 2 + 5 * k for k in range(int(w / 5) + 1)], [h * k / 14 for k in range(15)], m); o.data.shade_smooth(); o.parent = e; T.box('fwb', (w, 600, 1), (0, 292, h * .97), m).parent = e; r = random.Random(1); fm = M('FoamW', '#ffffff', .8)
    for k in range(foam * 2): top = k % 2; T.sphere(f'ff{k}', r.uniform(3, 8), (r.uniform(-w / 2, w / 2), (-10 if top else -3) + r.uniform(-3, 5), h * r.uniform(.92, 1.08) if top else r.uniform(0, 7)), fm, seg=12, ring=8).parent = e
    return e

def fish(name, c='#ff8a2f', c2='#ffffff', s=1.0):
    """Chunky toy fish, swims toward -Y. Tail empty H[name+'_t'] (rotate z to wag)."""
    e = B.empty(name); e.scale = (s,) * 3; a, b = M(f'Fi{c}', c, .4), M(f'Fi{c2}', c2, .4); T.sphere(name + 'b', .5, (0, 0, 0), a, (.45, 1, .7), seg=20, ring=14).parent = e; T.sphere(name + 's', .36, (0, -.05, 0), b, (.65, .28, .98), seg=16, ring=10).parent = e; t = B.empty(name + '_t', (0, .45, 0), e); H[name + '_t'] = t
    for z in (-1, 1): q = T.box(f'{name}t{z}', (.07, .36, .22), (0, .17, z * .13), a, rot=(rad(35 * z), 0, 0)); q.parent = t
    B.rbox(name + 'f', (.07, .42, .24), (0, .05, .40), a, e, .03)
    for x in (-1, 1): T.sphere(f'{name}e{x}', .085, (x * .17, -.33, .08), M('FaceInk', '#111111', .35), seg=10, ring=8).parent = e; T.sphere(f'{name}w{x}', .03, (x * .235, -.38, .12), M('LgWhite', '#fdfdfb', .5), seg=8, ring=6).parent = e
    return e

def surface(z=70, size=900):
    """Water surface seen from below (shot 15): bright rippled ceiling."""
    m = two('SurfUp', '#7ff0ff', '#1fa6e0', .05, .1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*B.lin('#5fe6ff'), 1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = T.gain() * .5; return T.box('Surface', (size, size, .2), (0, 0, z), m)
