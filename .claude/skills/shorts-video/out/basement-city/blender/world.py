"""World for 'If You Broke Your Basement Wall and Found a Whole City' (Roblox-style, a little scary, never muddy).   import world as W
Metres, Z up, keys in 12 fps units (rendered at 24 fps). Reuses the volcano kit as W.V and the ocean kit as W.K.

AXES   The BRICK WALL is the plane y = 0 (hole centre W.HOLE = (.4, 1.3)). BASEMENT = y < 0 (x -4.5..3.7, floor z 0, ceiling 3.1). CITY SIDE = y > 0.
       A Blocky faces -Y at rot_z 0, so me looking INTO the city has rot_z 180.
MODES  W.setup(mode): 'shaft' the giant round city (teal dark, gold windows) | 'gold' kitchens | 'market' violet + neon | 'sea' turquoise | 'flip' dusk pink-blue
       | 'doors' cold blue with red doors | 'stair' blue stair with amber lamps | 'deep' indigo with crystals | 'old' the true story, sandstone amber.
       H['sun'] = soft coloured key from above (cave ceilings are camera-only: they never block it).
SETS   W.basement() my basement | w = W.brick_wall() then W.burst(w, f0) bricks fly to +Y | W.ledge() stone balcony outside the hole
       W.shaft() the giant round city (centre W.C, radius W.RO, floors every W.LV m) | W.statue() 70 m stone figure with a lantern (it is ME: never explain it)
       pos = W.stair(...) curved stone stair with a rock wall | W.front_door() MY red front door (round window, brass 7), returns hinge
PROPS  W.lantern(c) brass hand lantern with real light | W.hammer(c) sledge hammer | V.lantern, V.garland, V.bridge from the volcano kit
CAST   W.me() red hoodie, yellow boots, teal backpack.
END    W.finish(), then A.render_block(...).
"""
import bpy, bmesh, math, random, os, sys, importlib.util
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
import blocky_act as A
_sp = importlib.util.spec_from_file_location('volckit', os.path.join(HERE, '..', '..', 'every-volcano', 'blender', 'world.py')); V = importlib.util.module_from_spec(_sp); sys.modules['volckit'] = V; _sp.loader.exec_module(V)
K = V.K; rad = math.radians; M = B.mat; two, join, put, sm, n2 = K.two, K.join, K.put, K.sm, K.n2; NT, mk, light = V.NT, V.mk, V.light
H = V.H; _P = V._P
HOLE = (.4, 1.3); RO = 60.0; RI = 55.0; LV = 12.0; C = Vector((0, 60.25, 0))
LEVEL_C = ['#ffc04a', '#ff9a3c', '#3fe0c8', '#ff6fa8', '#8fe86a', '#ffb84a', '#5fb8ff', '#c58bff', '#ff7a4a', '#4fe0e8', '#ffd25a', '#ff5f8a']

# ==================================================================================== SETUP
MODES = dict(   # top, mid, horizon, ambient colour, ambient, (key energy, colour), haze (colour, start, full, max), elev, azim, low
    shaft=('#06142b', '#0c2c4c', '#155a72', '#6f9ae6', .50, (2.0, (.58, .78, 1.0)), ('#0f4a70', 50, 330, .86), 60, -30, '#04101f'),
    gold=('#1d0f1c', '#4a2430', '#a8542c', '#c79a8a', .55, (1.8, (1.0, .78, .55)), ('#6a3428', 14, 120, .60), 60, -35, '#1a0c18'),
    market=('#0c0a2c', '#2b1658', '#6a2a80', '#9a86f0', .55, (1.8, (.70, .70, 1.0)), ('#3a1c6e', 18, 170, .66), 62, -35, '#0a0824'),
    sea=('#031a2c', '#06495c', '#12a0a0', '#6fd0e0', .55, (2.0, (.60, 1.0, .95)), ('#0a5e70', 25, 320, .72), 58, -30, '#02222e'),
    flip=('#1a1440', '#5a2f7a', '#e0708a', '#b096e8', .42, (1.7, (1.0, .80, .82)), ('#6a3a86', 30, 300, .62), 52, -35, '#141036'),
    doors=('#050c22', '#0c2348', '#1f4f86', '#86a6f0', .58, (2.2, (.68, .82, 1.0)), ('#123a70', 12, 130, .82), 60, -35, '#040a1c'),
    stair=('#071030', '#123066', '#2a5cb0', '#86a4f4', 1.0, (3.4, (.62, .78, 1.0)), ('#1c4c98', 12, 120, .78), 62, -35, '#050c24'),
    deep=('#0a0724', '#22124e', '#4a2a8a', '#9484ee', .62, (2.0, (.74, .72, 1.0)), ('#241660', 14, 120, .70), 62, -35, '#07051c'),
    old=('#2a160e', '#6a3a20', '#d88a48', '#e0b090', .45, (2.4, (1.0, .84, .62)), ('#a0603a', 30, 260, .62), 55, -40, '#1c0e0a'))
def setup(mode='shaft', spp=16, pct=100):
    s = K.setup('none', spp, pct, False); H.clear(); _P.clear(); s.render.use_motion_blur = False; H['mode'] = mode
    t, m, h, amb, a, sun, haze, el, az, low = MODES[mode]; V._sky(t, m, h, amb, a, sun, haze, el, az, low, 9.0); return s
finish = V.finish
def camera_only(o):
    """Cave ceilings: seen by the camera, never block the key light."""
    o.visible_shadow = False; o.visible_diffuse = False; return o

# ==================================================================================== MATERIALS
def tint_glow(name='WinGlow', strength=1.35, core='#fff2c8'):
    """Window light in the OBJECT colour (o.color), hot in the middle of the pane height."""
    if name in B._M: return B._M[name]
    g = mk(name); N, L = g.N, g.L; oi = N.new('ShaderNodeObjectInfo'); em = N.new('ShaderNodeEmission'); nz = g.noise(g.g.outputs['Position'], .45, 2); c = g.mix(g.rng(nz, .40, .66, 0, .45), oi.outputs['Color'], core); L.new(c, em.inputs['Color'])
    zl = g.val('LitZ', -9999.0); lit = g.rng(g.math('SUBTRACT', g.xyz(g.g.outputs['Position'])['Z'], zl), 0, 5, .05, 1); L.new(g.math('MULTIPLY', g.math('MULTIPLY', g.rng(nz, .30, .62, .55, 1.15), lit), strength * T.gain()), em.inputs['Strength']); T.add_haze(N, L, em); return g.m
def light_down(keys, lamps=True):
    """City lights switch on floor by floor: keys = [(frame, z)]: everything above z is lit. Big lanterns follow."""
    m = tint_glow(); [V.key_val(m, 'LitZ', f, z) for f, z in keys]
    for e in H.get('big', []) if lamps else []:
        z = e.location.z; f0 = next((a[0] + (b[0] - a[0]) * (a[1] - z) / max(.01, a[1] - b[1]) for a, b in zip(keys, keys[1:]) if a[1] >= z >= b[1]), keys[0][0])
        for l in [o for o in e.children if o.type == 'LIGHT']:
            v = l.data.energy
            for f, k in ((f0 - 1, .02), (f0 + 1, 1.3), (f0 + 4, 1.0)): l.data.energy = v * k; l.data.keyframe_insert('energy', frame=f)
def stone(name='Stone', a='#4a5c88', b='#7a5f8e', c='#a8748a', band=.42, tint=.0):
    """Carved cave rock: warm / cool bands, chisel bump. tint > 0 mixes in the object colour."""
    if name in B._M: return B._M[name]
    g = mk(name); N, L, p = g.N, g.L, g.p; P = g.g.outputs['Position']; z = g.xyz(P)['Z']; w = g.noise(P, .22, 4, .6); q = g.math('FRACT', g.math('ADD', g.math('MULTIPLY', z, band), g.math('MULTIPLY', w, 1.9))); col = g.ramp(g.math('PINGPONG', q, .5), [(0, a), (.24, b), (.5, c)])
    f = g.noise(P, 2.6, 5); col = g.mix(g.rng(f, .35, .70, .50, 0), col, '#1e1d3c')
    if tint: oi = N.new('ShaderNodeObjectInfo'); col = g.mix(tint, col, oi.outputs['Color'], 'OVERLAY')
    L.new(col, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .88; b_ = N.new('ShaderNodeBump'); b_.inputs['Strength'].default_value = .55; b_.inputs['Distance'].default_value = .12; L.new(f, b_.inputs['Height']); L.new(b_.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p); return g.m
def wood(name='WoodW', a='#a8683c', b='#7a4527'): return two(name, a, b, 1.7, .8)
Wh = lambda: M('TrimC', '#ffe9c4', .6)
Br = lambda: M('Brass', '#f2b53c', .28, .55)
Ir = lambda: M('Iron', '#3a4256', .45, .4)

# ==================================================================================== SMALL MESH PARTS (objects for join)
def arch(w, h, d, m, loc=(0, 0, 0), n=10):
    """Solid arch (door / window shape), bottom centre at loc, front face at y = loc.y - d."""
    r = w / 2; pts = [(-r, 0), (r, 0)] + [(math.cos(k * math.pi / n) * r, h - r + math.sin(k * math.pi / n) * r) for k in range(n + 1)]; bm = bmesh.new(); a = [bm.verts.new((x, -d, z)) for x, z in pts]; b = [bm.verts.new((x, 0, z)) for x, z in pts]; k = len(pts); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(k): bm.faces.new((a[i], b[i], b[(i + 1) % k], a[(i + 1) % k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj('ar', bm, m); o.location = loc; return o
def slab(w, h, m, seed=0, amp=.55, nx=12, nz=14, y=.0):
    """Bumpy rock back wall (front at y ~ 0)."""
    bm = bmesh.new(); g = [[bm.verts.new((-w / 2 + w * i / nx, y + (amp * noise.noise(Vector((i * .55, j * .5, seed * 3.7))) * (0 if i in (0, nx) else 1)), h * j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz):
        for i in range(nx): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    return T.mesh_obj('sl', bm, m, smooth=True)
def win(x, z, w=.95, h=1.5, y=-.25, trim=None, bars=True):
    G = tint_glow(); t = trim or Wh(); o = [arch(w + .34, h + .22, .30, t, (x, y + .12, z - .1)), arch(w, h, .36, G, (x, y + .12, z)), T.box('si', (w + .6, .5, .14), (x, y - .22, z - .14), t)]
    if bars: o += [T.box('mu', (.07, .05, h * .96), (x, y - .27, z + h * .48), t), T.box('mu', (w, .05, .07), (x, y - .27, z + h * .52), t)]
    return o
def rail(a, b, z, m, n=8, h=1.0):
    a, b = Vector((*a, z)), Vector((*b, z)); d = b - a; rz = math.atan2(d.y, d.x); o = [T.box('rl', (d.length, .10, .10), (a + b) / 2 + Vector((0, 0, h)), m, rot=(0, 0, rz))]
    return o + [T.box('bl', (.08, .08, h), a.lerp(b, k / n) + Vector((0, 0, h / 2)), m) for k in range(n + 1)]

PAINT = [('#d9443f', '#fff0d0'), ('#1f9e96', '#ffe08a'), ('#e8932e', '#fff0d0'), ('#7a4fd0', '#ffd0e4'), ('#3f7fe0', '#ffe9c4'), ('#d94f8a', '#c8fff0')]
def facade(k):
    """One carved house front, 9 m wide, 12 m high, front faces -Y, floor z 0 (6 kinds x 2 paints). Window colour = object colour."""
    key = f'P_fac{k % 12}'
    if key in _P: return _P[key]
    r = random.Random(k * 7 + 1); kd = k % 6; c, c2 = PAINT[(k * 5 + k // 6) % 6]; S = stone(); Pn = two(f'Pnt{c}', c, tuple(int(c[i:i + 2], 16) / 255 * .78 for i in (1, 3, 5)), 1.3, .7); Tr = M(f'Trm{c2}', c2, .6); Wd = wood(); G = tint_glow(); o = [slab(9.3, 12.2, S, k)]; aw = lambda x, z, w: [T.box('aw', (w / 6, 1.5, .08), (x - w / 2 + w / 6 * (j + .5), -.95, z), Pn if j % 2 else Tr, rot=(rad(24), 0, 0)) for j in range(6)]
    if kd == 0:
        o += [arch(3.6, 4.6, .7, Pn, (0, 0, 0)), arch(2.7, 3.9, .80, G, (0, 0, 0)), T.box('st', (4.4, 1.0, .3), (0, -.7, .15), S)] + aw(0, 5.2, 4.4); [o.extend(win(x, z, trim=Tr)) for x in (-3.2, 3.2) for z in (1.6, 6.4)]; o += win(0, 7.6, 1.5, 2.2, trim=Tr) + [T.box('ba', (4.2, 1.5, .2), (0, -.8, 7.2), Wd)] + rail((-2, -1.5), (2, -1.5), 7.3, Tr)
    elif kd == 1:
        for x in (-3, 0, 3): o += [arch(2.5, 4.6, .5, Tr, (x, 0, 0)), arch(1.9, 4.0, .60, G, (x, 0, 0))]
        for x in (-4.4, -1.5, 1.5, 4.4): o += [T.cyl('co', .34, .30, 5.0, (x, -.9, 2.5), Tr, seg=12), T.box('cp', (.95, .95, .35), (x, -.9, 5.1), Pn)]
        o += [B.rbox('en', (9.2, 1.6, .7), (0, -.7, 5.6), Pn, None, .08)] + rail((-4.4, -1.4), (4.4, -1.4), 5.95, Tr, 14); [o.extend([T.cyl('rd', .85, .85, .5, (x, -.1, 8.3), Tr, seg=18, rot=(rad(90), 0, 0)), T.cyl('rd', .62, .62, .56, (x, -.12, 8.3), G, seg=18, rot=(rad(90), 0, 0))]) for x in (-3, 0, 3)]
    elif kd == 2:
        o += [B.rbox('hb', (6.6, 2.6, 6.4), (0, -.9, 3.2), Pn, None, .10), arch(1.9, 2.9, .3, Tr, (-1.6, -2.15, 0)), arch(1.4, 2.45, .36, G, (-1.6, -2.15, 0))]; o += win(1.4, 1.3, 1.3, 1.5, -2.2, Tr) + win(-1.6, 4.1, 1.1, 1.5, -2.2, Tr) + win(1.4, 4.1, 1.1, 1.5, -2.2, Tr)
        for s in (-1, 1): o.append(T.box('rf', (4.5, 3.4, .28), (s * 1.75, -1.1, 7.6), wood('Shng', '#4a4f8a', '#33366b'), rot=(0, s * rad(35), 0)))
        o += [T.box('gb', (3.4, .3, 3.4), (0, -2.0, 6.5), Pn, rot=(0, rad(45), 0)), T.box('ch', (.8, .8, 2.4), (2.2, -.6, 8.4), S)] + win(0, 6.4, .7, .9, -2.25, Tr, False)
    elif kd == 3:
        o += [T.cyl('tw', 2.3, 2.1, 9.0, (-1.8, -.4, 4.5), Tr, seg=18), T.sphere('dm', 2.35, (-1.8, -.4, 9.0), Pn, (1, 1, .95), 20, 12), T.cyl('sp', .02, .16, 1.6, (-1.8, -.4, 11.6), Br(), seg=8, rot=(rad(180), 0, 0))]; [o.extend(win(-1.8, z, .9, 1.4, -2.55, Pn)) for z in (3.8, 6.4)]; o += [arch(1.7, 2.7, .5, Pn, (-1.8, -2.3, 0)), arch(1.25, 2.3, .56, G, (-1.8, -2.3, 0))]
        for j in range(16): o.append(T.box('sp', (.36, 1.2, .22), (1.2 + j * .22, -.6, .3 + j * .36), S))
        o += win(3.1, 7.0, trim=Tr) + win(1.6, 9.0, .8, 1.2, trim=Tr)
    elif kd == 4:
        for j, z in enumerate((0, 3.9, 7.8)):
            o += [T.box('dk', (8.4, 1.9, .22), (0, -.9, z + .02), Wd)] + (rail((-4.1, -1.8), (4.1, -1.8), z, Wd, 12) if j else []); x0 = (-2.6, 0, 2.6)
            for q, x in enumerate(x0): o += win(x, z + .7, 1.1, 1.9, trim=Tr) if (q + j) % 3 else [arch(1.7, 2.9, .3, Pn, (x, -.1, z)), arch(1.25, 2.4, .36, G, (x, -.1, z))]
        o += [T.box('ps', (.2, .2, 11.6), (x, -1.75, 5.8), Wd) for x in (-4.1, 4.1)] + [T.box('fl', (.9, .05, 2.0), (x, -1.9, 6.4), Pn if j % 2 else Tr) for j, x in enumerate((-2.8, -.9, 1.0, 2.9))]
    else:
        o += [arch(6.4, 8.6, .5, S, (0, -.2, 0)), arch(5.2, 7.6, .62, Pn, (0, -.2, 0)), arch(4.0, 6.4, .74, G, (0, -.2, 0))] + [T.cyl('co', .42, .42, 6.0, (x, -1.5, 3.0), Tr, seg=12) for x in (-2.9, 2.9)] + [T.sphere('or', .6, (x, -1.5, 6.4), G, seg=14, ring=10) for x in (-2.9, 2.9)] + [T.box('br', (.12, .1, 6.2), (x, -1.0, 3.1), Ir()) for x in (-1.2, -.4, .4, 1.2)] + win(0, 9.4, 1.0, 1.4, -.2, Tr)
    for x in (r.uniform(-4, -2), r.uniform(2, 4)):   # hanging glow plants
        for j in range(3): o.append(T.sphere('vn', .16, (x + j * .22, -.5, 11.6 - j * .55), M('Vine', '#3fbf7a', .7), (1, 1, 2.2), 8, 6))
    _P[key] = join(o, key); return _P[key]

def ring_mesh(seed=0):
    """Terrace ring (top z 0, radius RI..RO + 1.5): stone floor, painted edge, posts, ropes, bulbs in the object colour, pots."""
    key = f'P_ring{seed}'
    if key in _P: return _P[key]
    r = random.Random(seed); n = 120; bm = bmesh.new(); pr = [(RO + .15, 0), (RI + .5, 0), (RI, -.05), (RI - .15, -.35), (RI, -1.1), (RI + 2.5, -1.7), (RO + .15, -2.2)]; R = [[bm.verts.new((math.cos(k * math.tau / n) * q, math.sin(k * math.tau / n) * q, z)) for q, z in pr] for k in range(n)]
    for k in range(n):
        for j in range(len(pr) - 1): bm.faces.new((R[k][j], R[k][j + 1], R[(k + 1) % n][j + 1], R[(k + 1) % n][j])).material_index = 1 if j in (1, 2, 3) else 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); q = T.mesh_obj('rg', bm, stone()); q.data.materials.append(two('Edge', '#d9a05c', '#a86a48', .8, .8)); o = [q]; N = 104; G = tint_glow(); Wd = wood()
    for k in range(N):
        a = k * math.tau / N; p = Vector((math.cos(a), math.sin(a), 0)) * (RI + .45); o.append(T.box('ps', (.16, .16, 1.15), p + Vector((0, 0, .57)), Wd, rot=(0, 0, a)))
        if k % 2 == 0: o.append(T.sphere('bb', .26, p + Vector((0, 0, 1.45)), G, seg=8, ring=6))
        if r.random() < .5: b = a + r.uniform(0, .05); d = r.uniform(RO - 1.7, RO - 1.2); t = r.randrange(3); w = Vector((math.cos(b) * d, math.sin(b) * d, 0)); o += [T.cyl('pt', .32, .46, .8, w + Vector((0, 0, .4)), M(f'Pot{t}', ['#e8743c', '#2fa8b0', '#c94f7a'][t], .6), seg=10), T.sphere('pl', .62, w + Vector((0, 0, 1.25)), M(f'Lf{t}', ['#3fbf6a', '#8fd84a', '#2fa88a'][t], .7), (1, 1, 1.1), 8, 6)]
    for z in (.6, 1.08): o.append(T.tube('rp', [(math.cos(k * math.tau / 72) * (RI + .45), math.sin(k * math.tau / 72) * (RI + .45), z) for k in range(73)], .05, M('Rope', '#e8c890', .9)))
    _P[key] = join(o, key); return _P[key]

def flight_mesh(span=44, steps=34):
    """Curved stone stair along the inner edge: from z 0 (angle 0) down one level (angle +span)."""
    if 'P_flight' in _P: return _P['P_flight']
    o = []; S = two('Step', '#c9a07a', '#96705e', .9, .85); R = RI - 1.6
    for k in range(steps): a = rad(span) * (k + .5) / steps; z = -LV * (k + 1) / steps; o += [T.box('s', (3.0, R * rad(span) / steps * 1.25, .5), (math.cos(a) * R, math.sin(a) * R, z - .2), S, rot=(0, 0, a))] + ([T.box('p', (.14, .14, 1.2), (math.cos(a) * (R - 1.4), math.sin(a) * (R - 1.4), z + .6), wood())] if k % 3 == 0 else [])
    o.append(T.tube('r', [(math.cos(rad(span) * t / 12) * (R - 1.4), math.sin(rad(span) * t / 12) * (R - 1.4), -LV * t / 12 + 1.05) for t in range(13)], .07, M('Rope', '#e8c890', .9))); _P['P_flight'] = join(o, 'P_flight'); return _P['P_flight']

def big_lantern(name, loc, r=2.4, c='#ffb84a', chain=60.0, power=0.0):
    """Huge caged lantern on a chain (glow + optional light)."""
    key = f'P_bl{c}'
    if key not in _P:
        o = [T.sphere('g', 1.0, (0, 0, 0), B.glow(f'BL{c}', c, 1.7), (1, 1, 1.15), 18, 12)] + [T.tube('b', [(math.cos(a) * math.sin(t) * 1.12, math.sin(a) * math.sin(t) * 1.12, math.cos(t) * 1.28) for t in [math.pi * j / 10 for j in range(11)]], .045, Ir()) for a in [k * math.tau / 8 for k in range(8)]] + [T.cyl('cp', .5, .12, .5, (0, 0, 1.4), Ir(), seg=12), T.cyl('cp', .15, .45, .35, (0, 0, -1.35), Ir(), seg=12)] + [T.tube('b', [(math.cos(k * math.tau / 24) * 1.12, math.sin(k * math.tau / 24) * 1.12, 0) for k in range(25)], .05, Br())]
        _P[key] = join(o, key)
    e = B.empty(name, loc); put(_P[key], (0, 0, 0), s=r, parent=e); T.cyl(name + 'c', .09 * r / 2, .09 * r / 2, chain, (0, 0, chain / 2 + 1.5 * r), Ir(), seg=6).parent = e
    if power: light(name + '_l', (0, 0, 0), power * 2.2, c, r * .9, e)
    return e

# ==================================================================================== THE GIANT ROUND CITY
def shaft(levels=20, top=2, skip=((0, -90, 5),), bridges=True, lamps=True, seed=3, bottom=True):
    """Round city around W.C: `top` floors above ours (level 0 floor = z 0), the rest below. skip = (level, angle deg, half width deg) without a house front."""
    r = random.Random(seed); n = 40; root = B.empty('Shaft', C)
    for k in range(-top, levels):
        z = -k * LV; q = put(ring_mesh(k % 2), (0, 0, z), (0, 0, k * .37), 1, root, f'ring{k}'); q.color = (*B.lin(LEVEL_C[k % 12]), 1)
        for j in range(n):
            a = -90 + j * 360 / n
            if any(k == L and abs((a - b + 180) % 360 - 180) < w for L, b, w in skip): continue
            o = put(facade(r.randrange(12)), (math.cos(rad(a)) * RO, math.sin(rad(a)) * RO, z), (0, 0, rad(a - 90)), 1, root, f'fc{k}_{j}'); c = LEVEL_C[k % 12] if r.random() < .72 else LEVEL_C[r.randrange(12)]; f = r.choice((1, 1, 1, .8, .55, .12)); o.color = (*[x * f for x in B.lin(c)], 1)
        if k < levels - 1: put(flight_mesh(), (0, 0, z), (0, 0, rad(-62 + (k * 58) % 360 if k >= 0 else 60)), 1, root, f'fl{k}')
    if bridges:
        for i, (k, a, b) in enumerate(((1, 200, 330), (2, 60, 190), (3, 140, 350), (5, 30, 215), (7, 100, 300), (9, 10, 170))):
            p, q = [C + Vector((math.cos(rad(x)) * (RI + .3), math.sin(rad(x)) * (RI + .3), -k * LV + .1)) for x in (a, b)]; V.bridge(f'brg{i}', p, q, 6.0, 3.0)
    if lamps:
        for i, (x, y, z, R, c, pw) in enumerate(((-24, 40, -4, 2.6, '#ffb84a', 16000), (27, 58, -22, 3.0, '#ff8a5a', 20000), (-14, 84, -40, 3.2, '#ffc45a', 26000), (22, 34, -62, 3.2, '#ff7fa8', 24000), (-26, 52, -88, 3.4, '#5fe8d8', 30000), (8, 74, -124, 3.6, '#ffb84a', 34000))): e = big_lantern(f'BLn{i}', (x, y, z), R, c, 90 + z * -1, pw); H.setdefault('big', []).append(e)
    if bottom:
        zb = -(levels - .2) * LV; g = mk('Abyss'); d = g.N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; g.L.new(g.g.outputs['Position'], d.inputs[0]); d.inputs[1].default_value = (*C.xy, zb); em = g.N.new('ShaderNodeEmission'); g.L.new(g.ramp(g.math('DIVIDE', d.outputs['Value'], 62.0), [(0, '#0e6a86'), (.35, '#0a3c5e'), (1, '#041222')]), em.inputs['Color']); em.inputs['Strength'].default_value = T.gain() * .8; g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); T.cyl('Abyss', 64, 64, .5, (*C.xy, zb), g.m, seg=48)
    return root

def roof(z=30.0, r=75.0, n=46, seed=2, centre=None):
    """Cave ceiling with stalactites (camera only)."""
    c = centre or C; q = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context='VERTS')
    for v in bm.verts: v.co *= 1 + .10 * noise.noise(v.co * 4)
    bmesh.ops.reverse_faces(bm, faces=bm.faces); o = T.mesh_obj('Dome', bm, stone(), smooth=True); o.location = (c.x, c.y, z - 14); o.scale = (r, r, 24); camera_only(o); L = []
    for k in range(n): a, d = q.uniform(0, 6.28), r * .85 * q.random() ** .5; h = q.uniform(3, 12); L.append(T.cyl('sk', .02, h * .16, h, (math.cos(a) * d, math.sin(a) * d, 9 * (1 - (d / r) ** 2) - h * .4), stone(), seg=9))
    return o, camera_only(put(join(L, 'Stal'), (c.x, c.y, z)))

def statue(loc=(17, 108.5, -84), h=78.0, rz=6, pose=None, eyes=True):
    """Giant stone figure at the far side, holding up a lantern. Same clothes, hair and boots as me: a silent clue."""
    a, b = '#6d7aa6', '#8f7fa8'; c = B.Blocky('Statue', h, shirt=a, pants=b, skin=a, shoes=b, sleeves=a, hair='#5b6694', hair_style='messy'); S = stone('StatueSt', '#5a6a9c', '#8878a8', '#b08a9c', .05); U = c.U
    for o in [c.root] + list(c.root.children_recursive):
        if o.type == 'MESH' and not any(k in o.name for k in ('.f_',)): o.data.materials.clear(); o.data.materials.append(S)
    c.at(1, loc, rz, 'stand', None, **(pose or dict(ra=(62, 34), re=34, la=(4, 6), head=(16, 0, 0)))); c.set_face('flat', 'eyes', None, key=False)
    e = B.empty('StLan', (0, -.05 * U, -1.15 * U), c.el['R']); T.sphere('StG', .42 * U, (0, 0, -.85 * U), B.glow('StGlow', '#ffd06a', 1.8), (1, 1, 1.2), 20, 14).parent = e; [setattr(T.cyl(f'StC{z}', .2 * U, .3 * U, .16 * U, (0, 0, z * U), S, seg=14), 'parent', e) for z in (-.30, -1.40)]; bpy.context.view_layer.update(); e.rotation_euler = c.el['R'].matrix_world.to_3x3().normalized().inverted().to_euler(); light('StL', (0, -.6 * U, -.85 * U), 300000, '#ffc060', 5, e); light('StF', (loc[0] - 16, loc[1] - 34, loc[2] + h * .62), 120000, '#6fa4ff', 6)
    if eyes: G = B.glow('StEye', '#ffcf5a', 1.6); [o.data.materials.clear() or o.data.materials.append(G) for o in c.root.children_recursive if '.f_eyes_e' in o.name]
    H['statue'] = c; return c
def statue_eyes(f0, f1):
    """Eyes go from black stone to lamp gold between f0 and f1."""
    n = B._M['StEye'].node_tree.nodes['Emission'].inputs['Strength']; v = n.default_value
    for f, k in ((1, .0), (f0, .0), (f1, 1.0)): n.default_value = v * k; n.keyframe_insert('default_value', frame=f)

# ==================================================================================== THE BRICK WALL
BRK = [('#c8553c', '#a43f34'), ('#d86a44', '#b04a38'), ('#b8483f', '#8f3440'), ('#e08050', '#c05a40')]
def brick(k):
    key = f'P_brk{k % 4}'
    if key not in _P: _P[key] = join([B.rbox('b', (.47, .24, .215), (0, 0, 0), two(f'Brk{k % 4}', *BRK[k % 4], 5, .85), None, .025)], key); o = put(_P[key], (0, 0, 0)); m = o.modifiers.new('b', 'BEVEL'); m.width = .022; m.segments = 2; _P[key] = join([_bake(o)], key)
    return _P[key]
def _bake(o):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new('bk', me); T.link(q); bpy.data.objects.remove(o); return q
def in_hole(x, z, g=1.0): return ((x - HOLE[0]) / (1.42 * g)) ** 2 + ((z - HOLE[1]) / (1.38 * g)) ** 2 < 1
def brick_wall(x0=-4.5, x1=3.7, h=3.1, seed=1):
    """Real bricks (0.5 x 0.25 m) at y -.12...12. w['loose'] = [(object, rest position)] inside the hole, everything else is one mesh with a jagged edge."""
    r = random.Random(seed); L, st = [], []
    for j in range(int(h / .25) + 1):
        for i in range(int((x1 - x0) / .5) + 2):
            x = x0 + i * .5 - (.25 if j % 2 else 0); z = .125 + j * .25
            if x < x0 - .1 or x > x1 + .1 or z > h + .1: continue
            p = Vector((x, r.uniform(-.018, .018), z)); k = r.randrange(4)
            if in_hole(x, z): L.append((put(brick(k), p, name=f'brk{len(L)}'), p))
            else: q = bpy.data.objects.new('b', brick(k)); T.link(q); q.location = p; st.append(q)
    w = dict(static=put(join(st, 'BrickSt'), (0, 0, 0)), loose=L); mo = M('Mortar', '#c9b7a6', .95); bm = bmesh.new(); s = .125; vs = {}
    def v(a, b): return vs.setdefault((a, b), bm.verts.new((a, 0, b))) if (a, b) not in vs else vs[(a, b)]
    for i in range(int((x1 - x0) / s)):
        for j in range(int(h / s)):
            a, b = x0 + i * s, j * s
            if not in_hole(a + s / 2, b + s / 2, 1.04): bm.faces.new((v(a, b), v(a + s, b), v(a + s, b + s), v(a, b + s)))
    o = T.mesh_obj('Mortar', bm, mo); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .19; m.offset = 0; w['mortar'] = o; bm = bmesh.new(); [bm.faces.new([bm.verts.new((HOLE[0] + math.cos(k * math.tau / 32) * 1.52, 0, max(.0, HOLE[1] + math.sin(k * math.tau / 32) * 1.48))) for k in range(32)])]; pl = T.mesh_obj('MortarPlug', bm, mo); m = pl.modifiers.new('s', 'SOLIDIFY'); m.thickness = .16; m.offset = 0; w['plug'] = pl; H['wall'] = w; return w
def burst(w, f0, F=60, power=1.0, seed=2, floor=0.055, edge=5.0, hit=None, spread=1.0, crumbs=46):
    """The hole bursts at f0: loose bricks fly to +Y from the hit point, bounce on `floor`, and fall into the deep past y = edge. crumbs = small chips. A past f0 (hole already open) still keys the closed pose at frame 1: use kit_q1.burst_done(w) for that."""
    r = random.Random(seed); hx, hz = hit or HOLE; B.show(w['plug'], 1, True); B.show(w['plug'], f0, False)
    if crumbs and not w.get('cr'):
        w['cr'] = 1
        for k in range(crumbs): a = r.uniform(0, 6.28); q = r.random() ** .5; o = put(brick(k), (0, 0, 0), s=r.uniform(.10, .30), name=f'crm{k}'); w['loose'].append((o, Vector((hx + math.cos(a) * q * 1.0, .02, hz + math.sin(a) * q * 1.0))))
    for i, (o, p) in enumerate(w['loose']):
        d = Vector((p.x - hx, 0, p.z - hz)); q = 1 / (1 + .8 * d.length); v = Vector((d.x * .85 * spread + r.uniform(-.5, .5), (2.8 + 4.6 * q) * r.uniform(.75, 1.2), d.z * 1.1 + 1.6 + r.uniform(-.4, 1.4))) * power; w_ = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 520; f1 = f0 + d.length * 1.0; A.key_obj(o, 1, p, (0, 0, 0)); A.key_obj(o, f1, p, (0, 0, 0)); pos, vel, rot = p.copy(), v.copy(), Vector(); f = f1; hh = .125 * o.scale.x
        while f < min(F + 2, f1 + 34):
            for _ in range(4):
                h_ = 1 / 48; vel.z -= 9.8 * h_; pos += vel * h_; rot += w_ * h_
                if pos.z < floor + hh and pos.y < edge and vel.z < 0: pos.z = floor + hh; vel = Vector((vel.x * .5, vel.y * .55, -vel.z * .28)); w_ *= .45; w_ = w_ if vel.length > .5 else w_ * 0; g1 = .45 if w_.length else 1.0; rot.x += (round(rot.x / 90) * 90 - rot.x) * g1; rot.y += (round(rot.y / 180) * 180 - rot.y) * g1   # lands flat, never sunk in
            f += 1; A.key_obj(o, f, pos, rot)
    A.linear([o for o, _ in w['loose']])
def dust(f0, F=60, loc=None, n=16, c='#d9a47c', reach=2.6, size=.3, seed=4, up=.5):
    """Soft cartoon dust puffs rolling out of the hole."""
    r = random.Random(seed); m = V.puff_mat(f'Dust{c}', '#8a5c50', c, None, .16); hx, hz = HOLE if loc is None else (loc[0], loc[2]); y0 = 0 if loc is None else loc[1]
    for k in range(n):
        a = r.uniform(0, 6.28); q = r.uniform(.5, 1.3); p = Vector((hx + math.cos(a) * q, y0 + r.uniform(-.2, .4), hz + math.sin(a) * q * .9)); d = Vector((math.cos(a) * .8, r.uniform(-.5, 1.2), math.sin(a) * .5 + up)) * reach * r.uniform(.4, 1); o = put(V.puff_mesh(k, m), p, (r.uniform(0, 6),) * 3, .001, None, f'du{k}'); s = size * r.uniform(.5, 1.1); g = r.uniform(0, 2)
        for f, t, kk in ((f0 + g - .5, 0, .001), (f0 + g + 1, .22, .7), (f0 + g + 3, .60, 1.0), (f0 + g + 6, .85, .6), (f0 + g + 10, 1, .001)): A.key_obj(o, f, p + d * t, None, max(.001, s * kk))

# ==================================================================================== BASEMENT
def front_door(loc=(0, 0, 0), rz=0, parent=None, name='Door', frame=True, m=None):
    """MY red front door, 1.15 x 2.3 m, faces -Y at rz 0: round window, brass 7, brass knob, white frame. Returns the hinge empty (rotate z to open; hinge on the left as you face it)."""
    R = B.empty(name, loc, parent, (0, 0, rad(rz)))
    if 'P_door' not in _P:
        Rd = m or two('DoorR', '#e2342f', '#c42430', 1.2, .45); o = [B.rbox('d', (1.1, .09, 2.25), (.55, 0, 1.13), Rd, None, .02), T.cyl('rw', .27, .27, .12, (.55, 0, 1.72), Wh(), seg=28, rot=(rad(90), 0, 0)), T.cyl('rg', .21, .21, .14, (.55, 0, 1.72), B.glow('DoorWin', '#ffcf6a', 1.25), seg=28, rot=(rad(90), 0, 0)), T.box('m1', (.03, .16, .42), (.55, 0, 1.72), Wh()), T.box('m2', (.42, .16, .03), (.55, 0, 1.72), Wh())]
        for s in (-1, 1): o += [B.rbox('p', (.36, .03, .62), (x, s * .05, .50), two('DoorR2', '#b81f2b', '#a01826', 1.2, .5), None, .01) for x in (.32, .78)] + [T.sphere('k', .055, (.98, s * .10, 1.05), Br(), seg=14, ring=10), T.box('7a', (.165, .024, .04), (.55, s * .056, 1.315), Br()), T.box('7b', (.042, .020, .25), (.55 - s * .028, s * .056, 1.205), Br(), rot=(0, rad(-20 * s), 0))]
        _P['P_door'] = join(o, 'P_door'); f = [T.box('f', (.14, .24, 2.45), (x, 0, 1.22), Wh()) for x in (-.65, .65)] + [T.box('f', (1.6, .28, .18), (0, 0, 2.42), Wh()), T.box('f', (1.35, .34, .08), (0, 0, .02), two('Step', '#c9a07a', '#96705e', .9, .85))]; _P['P_doorf'] = join(f, 'P_doorf')
    h = B.empty(name + '_h', (-.55, 0, .04), R); put(_P['P_door'], (0, 0, 0), parent=h, name=name + '_m')
    if frame: put(_P['P_doorf'], (0, 0, 0), parent=R, name=name + '_f')
    return h

def basement(bulb=190.0, detail=True):
    """My basement, y -6.6..0: blue-painted walls, three steps up to MY red front door (back wall, x .95), washer, furnace with a red eye, shelves, bulb. The brick wall is separate."""
    X0, X1, Y0, Z = -4.5, 3.7, -6.6, 3.1; Pa = two('BasePaint', '#4f7f9c', '#3a6484', .8, .85); Wd = wood(); Fl = two('BaseFloor', '#8a7f8c', '#6c6478', .7, .75); bx = T.box; o = [bx('f', (X1 - X0, -Y0, .1), ((X0 + X1) / 2, Y0 / 2, -.05), Fl), bx('w', (.15, -Y0, Z), (X0 - .07, Y0 / 2, Z / 2), Pa), bx('w', (.15, -Y0, Z), (X1 + .07, Y0 / 2, Z / 2), Pa), bx('w', (X1 - X0, .15, Z), ((X0 + X1) / 2, Y0, Z / 2), Pa)]
    o += [bx('sk', (.05, -Y0, .22), (x, Y0 / 2, .11), Wd) for x in (X0 + .03, X1 - .03)]; put(join(o, 'BaseRoom'), (0, 0, 0)); c = [bx('c', (X1 - X0, -Y0, .1), ((X0 + X1) / 2, Y0 / 2, Z + .22), wood('Ceil', '#7a5138', '#5c3a2c'))] + [bx('j', (.14, -Y0, .24), (X0 + .5 + k * 1.02, Y0 / 2, Z + .06), Wd) for k in range(8)] + [T.tube('pp', [(X0, y, Z - .15), (X1, y, Z - .15)], .06, M(f'PipB{y}', cc, .35, .3)) for y, cc in ((-1.1, '#d8824a'), (-1.35, '#5fa8b8'), (-4.6, '#d8824a'))]; camera_only(put(join(c, 'BaseCeil'), (0, 0, 0)))
    s = [bx('s', (1.7 - .0 * k, .42 * (3 - k), .21), (.95, Y0 + .21 * (3 - k) + .10, .105 + .21 * k), Wd) for k in range(3)] + [T.tube('hr', [(.95 + q, Y0 + 1.3, .95), (.95 + q, Y0 + .12, 1.62)], .035, Br()) for q in (-.95, .95)] + [T.cyl('hp', .03, .03, .95, (.95 + q, Y0 + 1.3, .47), Br(), seg=8) for q in (-.95, .95)]   # three steps up to MY red door in the back wall (seen through the hole)
    if detail:
        p = [B.rbox('wm', (.95, .85, 1.1), (3.15, -4.2, .55), M('Washer', '#f2f4f8', .35), None, .06), T.cyl('wd', .32, .32, .08, (2.66, -4.2, .55), M('WashRim', '#8fa0b8', .3, .3), seg=24, rot=(0, rad(90), 0)), T.cyl('wg', .25, .25, .10, (2.65, -4.2, .55), M('WashGl', '#2f6f9c', .1), seg=24, rot=(0, rad(90), 0)), B.rbox('bk', (.6, .5, .4), (3.15, -4.25, 1.3), M('Bask', '#ffd25a', .7), None, .05), T.sphere('cl', .28, (3.15, -4.25, 1.5), M('Cloth1', '#ff6f91', .9), (1, .8, .6), 10, 8)]
        p += [T.cyl('fu', .55, .55, 2.0, (3.0, -2.7, 1.0), two('Furn', '#c26a3a', '#96452f', 1.5, .5), seg=20), T.cyl('fp', .16, .16, 1.4, (3.0, -2.7, 2.6), Ir(), seg=12), bx('fg', (.06, .5, .30), (2.45, -2.7, .55), B.glow('FurnG', '#ff5a24', 1.9))] + [bx('fb', (.05, .03, .34), (2.41, -2.9 + k * .1, .55), Ir()) for k in range(5)] + [T.cyl('fd', .13, .13, .05, (2.45, -2.7, 1.3), Wh(), seg=16, rot=(0, rad(90), 0))]
        for z in (.35, 1.05, 1.75): p.append(bx('sh', (.45, 1.9, .06), (3.42, -1.2, z), Wd))
        p += [bx('sp', (.45, .07, 2.0), (3.42, -1.2 + q, 1.0), Wd) for q in (-.95, .95)]; r = random.Random(4); cs = ['#ff4f6d', '#ffb02e', '#18b8b0', '#7a5cf0', '#5fcf62', '#3f8fe8', '#ffe066']
        for z in (.38, 1.08, 1.78):
            for k in range(5): q = r.choice(cs); p += [T.cyl('cn', .13, .13, .30, (3.38, -1.95 + k * .37, z + .15), M(f'Can{q}', q, .4), seg=14)] if r.random() < .7 else [B.rbox('bx', (.3, .3, .3), (3.38, -1.95 + k * .37, z + .15), wood('Card', '#d8a468', '#b98348'), None, .02)]
        for x, y, z, s_ in ((-1.9, -5.9, 0, .8), (-1.0, -6.0, 0, .7), (-1.5, -5.95, .75, .6), (2.0, -6.0, 0, .75)): p += [B.rbox('bo', (s_, s_ * .8, s_ * .85), (x, y, z + s_ * .43), wood('Card', '#d8a468', '#b98348'), None, .02), bx('tp', (.09, s_ * .82, s_ * .87), (x, y, z + s_ * .435), M('Tape', '#f3e2b8', .5))]
        p += [T.cyl('ru', 1.25, 1.25, .03, (.3, -3.4, .02), M('Rug0', '#e8485a', .95), seg=36), T.cyl('ru', .95, .95, .035, (.3, -3.4, .022), M('Rug1', '#ffd25a', .95), seg=36), T.cyl('ru', .62, .62, .04, (.3, -3.4, .024), M('Rug2', '#18b8b0', .95), seg=36)]; put(join(p, 'BaseProps'), (0, 0, 0)); light('FurnL', (2.1, -2.7, .6), 14, '#ff5a24', .3)
    e = B.empty('Bulb', (-.6, -2.1, 3.05)); T.cyl('bw', .012, .012, .5, (0, 0, -.25), Ir(), seg=6).parent = e; T.cyl('bs', .05, .05, .1, (0, 0, -.52), Br(), seg=10).parent = e; T.sphere('bb', .10, (0, 0, -.64), B.glow('BulbG', '#ffe2a0', 3.0), seg=14, ring=10).parent = e; H['bulb'] = light('BulbL', (0, 0, -.72), bulb, '#ffd9a0', .10, e); H['bulb_e'] = e; T.cyl('bsh', .34, .08, .2, (0, 0, -.5), M('Shade', '#1f9e8a', .4), seg=20).parent = e
    H['basedoor'] = front_door((.95, Y0 + .12, .63), 180, name='BaseDoor'); light('DoorL', (.95, Y0 + 1.1, 2.6), 26, '#ffcf8a', .15)

def ledge(w=9.0, d=4.6):
    """Stone balcony outside the hole (z 0, y 0..d), broken rock arch round the brick patch, two lamp posts. Sits on the level 0 ring."""
    S = stone(); r = random.Random(3); o = [B.rbox('lg', (w, d, .5), (.4, d / 2 + .1, -.26), two('Edge', '#d9a05c', '#a86a48', .8, .8), None, .1)]; o.append(B.rbox('th', (3.6, .52, .10), (HOLE[0], .02, .0), two('Edge', '#d9a05c', '#a86a48', .8, .8), None, .02)); pc = [('#c98a5a', '#9c6248'), ('#d9a868', '#b07c50'), ('#a86a58', '#7f4c50'), ('#3f9c9a', '#2c7480')]
    for j in range(int(d / .62)):
        for i in range(int(w / .8)): o.append(B.rbox('pv', (.76, .58, .10), (.4 - w / 2 + .4 + i * .8 + (.2 if j % 2 else -.2), .42 + j * .62, .0 + r.uniform(-.006, .012)), two(f'Pav{(q := 3 if (i + j * 2) % 7 == 0 else r.randrange(3))}', *pc[q], 2.2, .8), None, .02))
    for x in (-3.6, 4.4): o += [T.cyl('lp', .09, .12, 3.0, (x, d - .5, 1.5), Ir(), seg=10), T.sphere('lb', .30, (x, d - .5, 3.2), B.glow('LampP', '#ffc45a', 1.9), seg=16, ring=12), T.cyl('lc', .34, .05, .22, (x, d - .5, 3.55), Ir(), seg=12)]
    put(join(o, 'Ledge'), (0, 0, 0)); r = random.Random(7); L = []
    for k in range(70):   # rock face around the brick patch
        a = r.uniform(0, 6.28); q = r.uniform(1.0, 2.6); x, z = .0 + math.cos(a) * 4.6 * q, 1.4 + math.sin(a) * 3.0 * q
        if z < -1 or (abs(x + .4) < 4.0 and z < 3.0): continue
        s = r.uniform(.8, 1.7); e = T.sphere('rk', s, (x, .15 + r.uniform(-.2, .3), z), S, (1, .55, .9), 10, 7); L.append(e)
    put(join(L, 'LedgeRock'), (0, 0, 0)); [light(f'LampL{x}', (x, d - .5, 3.2), 260, '#ffb858', .3) for x in (-3.6, 4.4)]; light('LedgeF', (1.5, .8, 3.4), 160, '#ffcf8a', .8)

# ==================================================================================== STAIR
def stair(n=60, R=9.0, w=3.0, rise=.20, step=.42, z0=0.0, a0=-90.0, centre=(0, 9.0), wall=True, seed=1, down=True, wall_h=9.0, mats=None):
    """Curved stone stair around `centre`. Returns pos(i, off=0) -> (Vector on step i, off metres outward, rot_z facing DOWNWARD travel). Walls: rock outside + low broken parapet inside."""
    S = mats or two('Step', '#c9a07a', '#96705e', .9, .85); da = step / R; sg = -1 if down else 1; o = []; cx, cy = centre
    ang = lambda i: rad(a0) + i * da
    def pos(i, off=0.0): a = ang(i); q = Vector((cx + math.cos(a) * (R + off), cy + math.sin(a) * (R + off), z0 + sg * rise * math.floor(i + .5))); d = Vector((-math.sin(a), math.cos(a))); return q, math.degrees(math.atan2(d.x, -d.y))
    for i in range(n): p, _ = pos(i); o.append(B.rbox('s', (w, step * 1.32 * (R + w / 2) / R, rise * 2.4), (p.x, p.y, p.z - rise * 1.2), S, None, .03, rot=(0, 0, ang(i))))
    put(join(o, 'Stair'), (0, 0, 0))
    if wall:
        bm = bmesh.new(); g = []
        for i in range(-2, n + 3):
            a = ang(i); z = z0 + sg * rise * i; col = []
            for j in range(13): h = -1.2 + (wall_h + 1.2) * j / 12; q = R + w / 2 + .1 + .7 * noise.noise(Vector((i * .16, h * .5, seed))) + .25 * noise.noise(Vector((i * .5, h * 1.6, seed + 4))) - .06 * max(0, h - 4) ** 1.6; col.append(bm.verts.new((cx + math.cos(a) * q, cy + math.sin(a) * q, z + h)))
            g.append(col)
        for i in range(len(g) - 1):
            for j in range(12): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        T.mesh_obj('StairWall', bm, stone(), smooth=True); r = random.Random(seed); L = []
        for i in range(0, n, 2):
            a = ang(i); q = R - w / 2 - .05; z = z0 + sg * rise * i; h = r.uniform(.5, .95); L.append(B.rbox('pr', (.42, step * 2.05, h + .6), (cx + math.cos(a) * q, cy + math.sin(a) * q, z + h / 2 - .3), stone(), None, .05, rot=(r.uniform(-.04, .04), 0, a)))
        put(join(L, 'Parapet'), (0, 0, 0))
    return pos

def crystal(k=0):
    """Cluster of glowing crystals, 1 unit high (use object colour)."""
    key = f'P_cry{k % 4}'
    if key in _P: return _P[key]
    if 'Cryst' not in B._M:
        g = mk('Cryst'); oi = g.N.new('ShaderNodeObjectInfo'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4; z = g.xyz(g.tc.outputs['Object'])['Z']; c = g.mix(lw.outputs['Facing'], oi.outputs['Color'], '#ffffff', 'SCREEN'); p = g.p; g.L.new(oi.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .12; g.L.new(g.mix(g.rng(lw.outputs['Facing'], .2, .9, 0, .55), oi.outputs['Color'], '#ffffff'), p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.rng(z, 0, .9, .85, .30), T.gain()), p.inputs['Emission Strength']); T.add_haze(g.N, g.L, p)
    r = random.Random(k + 9); o = []
    for j in range(7): a = r.uniform(0, 6.28); t = r.uniform(.05, .55) if j else 0; h = r.uniform(.4, .8) if j else 1.0; w = h * .15; q = T.cyl('c', w, w * .85, h * .8, (0, 0, h * .4), B._M['Cryst'], seg=6, smooth=False); t2 = T.cyl('c', w * .85, .0, h * .25, (0, 0, h * .925), B._M['Cryst'], seg=6, smooth=False); me = join([q, t2], 'cc'); e = bpy.data.objects.new('ce', me); T.link(e); e.location = (math.cos(a) * t * .35, math.sin(a) * t * .35, -.05); e.rotation_euler = (-math.sin(a) * t, math.cos(a) * t, 0) if 0 else (math.sin(-a) * t, math.cos(a) * t, 0); o.append(e)
    _P[key] = join(o, key); return _P[key]

# ==================================================================================== CAST + HAND PROPS
def me(name='me', pack=True):
    """NARRATOR: teen 1.62 m, red hoodie, navy jeans, YELLOW BOOTS (clue), messy brown hair, teal backpack with a rope."""
    c = B.Blocky(name, 1.62, shirt='#e5402f', pants='#2f4a8f', skin='#e8b98a', shoes='#ffc81f', sleeves='#e5402f', hair='#4a2a18', hair_style='messy'); U = c.U; O = M('HoodR', '#b52a26', .75); B.rbox(name + 'pk', (1.2 * U, .1 * U, .55 * U), (0, -.53 * U, .45 * U), O, c.pelvis, .05 * U); T.tube(name + 'hd', [(math.cos(k * math.tau / 20) * .62 * U, math.sin(k * math.tau / 20) * .58 * U + .06 * U, 2.0 * U) for k in range(21)], .16 * U, O, c.pelvis)
    for s in (-1, 1): T.box(f'{name}dr{s}', (.05 * U, .05 * U, .5 * U), (s * .22 * U, -.62 * U, 1.62 * U), Wh()).parent = c.pelvis; B.rbox(f'{name}bt{s}', (1.02 * U, 1.02 * U, .34 * U), (0, 0, -.66 * U), M('BootT', '#ffc81f', .5), c.kn['L' if s > 0 else 'R'], .07 * U); T.box(f'{name}bs{s}', (1.0 * U, 1.15 * U, .07 * U), (0, -.06 * U, -.98 * U), M('BootS', '#5a3a24', .8)).parent = c.kn['L' if s > 0 else 'R']
    if pack:
        Tq = two('Pack', '#1fb0a4', '#158a86', 6, .8); B.rbox(name + 'bp', (1.45 * U, .62 * U, 1.5 * U), (0, .84 * U, 1.12 * U), Tq, c.pelvis, .16 * U); B.rbox(name + 'bq', (1.05 * U, .22 * U, .62 * U), (0, 1.2 * U, .78 * U), M('PackP', '#ffd25a', .7), c.pelvis, .08 * U); [setattr(T.tube(f'{name}rp{k}', [(math.cos(j * math.tau / 16) * .34 * U, 1.22 * U + k * .05 * U, 1.55 * U + math.sin(j * math.tau / 16) * .26 * U) for j in range(17)], .05 * U, M('Rope', '#e8c890', .9)), 'parent', c.pelvis) for k in range(3)]
        for s in (-1, 1): B.rbox(f'{name}st{s}', (.24 * U, 1.08 * U, 1.7 * U), (s * .62 * U, .03 * U, 1.17 * U), M('PackS', '#137a78', .8), c.pelvis, .04 * U)
    return c

def lantern(c=None, side='L', power=420.0, name='HandLan'):
    """Brass storm lantern hanging from the fist (keeps itself upright only if you key its rotation: e = returned empty, hangs along its -Z)."""
    e = B.empty(name); o = [T.cyl('a', .085, .10, .05, (0, 0, -.40), Br(), seg=16), T.cyl('g', .070, .070, .17, (0, 0, -.285), B.glow('LanG', '#ffd070', 2.6), seg=16), T.cyl('t', .10, .04, .07, (0, 0, -.165), Br(), seg=16), T.cyl('r', .03, .03, .05, (0, 0, -.115), Br(), seg=10)] + [T.box('b', (.012, .012, .20), (math.cos(k * math.tau / 4) * .088, math.sin(k * math.tau / 4) * .088, -.285), Br()) for k in range(4)] + [T.tube('h', [(math.sin(t) * .09, 0, -.095 + .10 * (1 - math.cos(t)) / 2) for t in [math.pi * (-1 + j / 5) for j in range(11)]], .010, Br())]; put(join(o, name + 'M'), (0, 0, 0), parent=e)
    H['lan'] = light(name + 'L', (0, 0, -.29), power, '#ffbe62', .09, e)
    if c: BT.hold(c, e, side, (0, 0, -1.02)); 
    return e
def upright(e, frames, extra=lambda f: (0, 0, 0)):
    """Keep a hand-held lantern hanging straight down at the given frames (call after all acting keys)."""
    s = bpy.context.scene
    for f in frames:
        s.frame_set(int(f)); bpy.context.view_layer.update(); R = e.parent.matrix_world.to_3x3().normalized(); x, y, z = extra(f); q = (R.inverted() @ Euler((rad(x), rad(y), rad(z))).to_matrix()).to_euler('XYZ', e.rotation_euler); e.rotation_euler = q; e.keyframe_insert('rotation_euler', frame=f)
def hammer(c=None, side='R', name='Hammer', L=.95, tilt=45):
    """Big sledge hammer: handle runs along the forearm's -Z... head at the far end (local -Y forward)."""
    e = B.empty(name); o = [T.cyl('h', .024, .028, L, (0, -L / 2 + .18, 0), wood('Handle', '#e0a45c', '#b9783c'), seg=12, rot=(rad(90), 0, 0)), B.rbox('hd', (.17, .15, .36), (0, -L + .18, 0), M('HamS', '#5d6a86', .3, .6), None, .02)] + [B.rbox('hf', (.19, .17, .05), (0, -L + .18, s * .18), M('HamF', '#aab6cc', .25, .7), None, .015) for s in (-1, 1)] + [T.cyl('gr', .033, .033, .22, (0, .08, 0), M('Grip', '#e5402f', .8), seg=12, rot=(rad(90), 0, 0))]; put(join(o, name + 'M'), (0, 0, 0), parent=e)
    if c: BT.hold(c, e, side, (0, -.05, -.86), (rad(tilt), 0, 0))
    return e
