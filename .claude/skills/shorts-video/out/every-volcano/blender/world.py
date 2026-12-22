"""World for 'If Every Volcano Erupted at the Same Time' (Roblox-style).   import world as W      (space shots: import space as S)
Metres, Z up, keys in 12 fps units (rendered at 24 fps). Reuses the ocean-drained kit as W.K (two, join, put, wheel, building, palm, Blocky folk...).

AXES: front of my house, street and people face -Y (rot_z 0). Cameras mostly look +Y or down; the sun comes from the south (-Y) so what they see is lit.
MODES  W.setup(mode): 'day' sunny town | 'red' same town, lava light, orange-pink sky | 'sky' golden flying city over the lava sea
       | 'ash' dark violet ash world with warm lanterns | 'above' night over the ash clouds (needs space.stars()).
GROUND W.gz(x, y): town flat z = 0 (|x| < 200, y < 60), then green hills to the horizon. Street = along X at y -18..-10, walks each side.
       my house: front wall y = 0, x -5..5, porch deck y -3.2..0 z .5 ; garden down to the walk at y -9.
VOLCANO v = W.volcano(name, loc, h, R, seed) then W.erupt(v, f0) (f0 < 0 = already erupting) ; W.lean(v, f, amount) bends the whole mountain (+X).
       W.field(which, f0s) = the standing field of 14 volcanoes behind the town (W.FIELD).
LAVA   W.lava_mat(name, scale), W.flow(mat, F, (dx, dy)) moves it; W.lava_sea(z), W.lava_river(pts, width).
FLY    root = W.my_house(loc, fly=True) hero house on its torn-out piece of garden with 3 patchwork balloons; W.float_house(i, loc) cheap copies;
       W.city(F) whole flying city (school, wheel, gardens, bridges); W.bob(o, F, phase) floating motion; W.bridge(name, a, b) -> pos(t) for walkers.
CAST   W.me() teal hoodie, yellow scarf, goggles on the head. W.kid() little sister, pink. W.folk(i), W.crowd([(x, y, z, rz)]).
END    call W.finish() (not B.finish()): cheap emission sampling + eased limbs.
"""
import bpy, bmesh, math, random, os, sys, importlib.util
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
import blocky_act as A
_sp = importlib.util.spec_from_file_location('seakit', os.path.join(HERE, '..', '..', 'ocean-drained', 'blender', 'world.py')); K = importlib.util.module_from_spec(_sp); sys.modules['seakit'] = K; _sp.loader.exec_module(K)
rad = math.radians; M = B.mat; two, join, put, sm, n2 = K.two, K.join, K.put, K.sm, K.n2
H = {}; _P = {}
PAL = ['#ff4f6d', '#ffb02e', '#18b8b0', '#7a5cf0', '#ff7f3f', '#3f8fe8', '#ffe066', '#ff8fc0', '#5fcf62', '#f7f3e8']

# ==================================================================================== SETUP
def _sky(top, mid, hor, amb, a, sun, haze, elev=50, azim=-30, low=None, angle=4.0):
    s = bpy.context.scene; w = bpy.data.worlds.new('Sky'); s.world = w; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); am = N.new('ShaderNodeBackground')
    tc = N.new('ShaderNodeTexCoord'); nr = N.new('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nr.inputs[0]); sp = N.new('ShaderNodeSeparateXYZ'); L.new(nr.outputs[0], sp.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.35; L.new(sp.outputs['Z'], mr.inputs['Value'])
    st = N.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (1.2, 1.2, 7); L.new(nr.outputs[0], st.inputs['Vector']); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 4; L.new(st.outputs[0], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = .16; L.new(mr.outputs[0], ad.inputs[2]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = .18; e[0].color = (*B.lin(low or hor), 1); e[1].position = .95; e[1].color = (*B.lin(top), 1)
    for p, c in ((.36, hor), (.58, mid)): q = e.new(p); q.color = (*B.lin(c), 1)
    L.new(ad.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = T.gain() * .88
    am.inputs[0].default_value = (*B.lin(amb), 1); am.inputs[1].default_value = a; lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(am.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    T.HAZE[:] = [B.lin(haze[0]), *haze[1:]]; H['sun'] = T.sun(elev=elev, azim=azim, energy=sun[0], color=sun[1], angle=angle)

def setup(mode='day', spp=16, pct=100):
    s = K.setup('none', spp, pct, False); H.clear(); _P.clear(); s.render.use_motion_blur = False; H['mode'] = mode
    if mode == 'day':
        H['sun'] = B.sunny(elev=42, azim=-40, energy=4.0, top='#2b78d8', mid='#69b2f0', horizon='#ffe3c4', amb=.75, sun_color=(1, .91, .76), amb_color='#93bdf2'); T.HAZE[:] = [B.lin('#cfdcf5'), 350.0, 7000.0, .60]
    elif mode == 'red': _sky('#5a4fb8', '#e8729a', '#ffb066', '#c7a0e0', .62, (3.0, (1, .80, .62)), ('#ffb27a', 200, 5200, .62), 46, -38, '#ff8a3f')
    elif mode == 'sky': _sky('#2f6fd8', '#f79bb8', '#ffc37a', '#b9b0f0', .72, (3.9, (1, .86, .66)), ('#ffab70', 160, 3600, .70), 38, -42, '#ff7a35')
    elif mode == 'ash': _sky('#1d1747', '#4a2f7d', '#b8476a', '#8478dd', .50, (1.25, (.72, .74, 1.0)), ('#5d3a82', 140, 2400, .72), 58, -28, '#ff6a34', 8.0)
    elif mode == 'above': _sky('#0b0d33', '#241a63', '#5a2f94', '#7f86f2', .46, (2.7, (.78, .84, 1.0)), ('#3a2a80', 260, 4200, .60), 48, -34, '#7a3f9e', 3.0)
    return s

def finish(lamps=()):
    """Call last. Emissive / hazed meshes are not sampled as lamps (a third faster); names in `lamps` stay real light sources."""
    for m in bpy.data.materials:
        if m.name not in lamps: m.cycles.emission_sampling = 'NONE'
    A.lean_paths(bpy.context.scene); B.finish()

def light(name, loc, power, color='#ff8a3d', r=1.0, parent=None):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = power; l.color = B.lin(color); l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); T.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def key_val(m, node, f, v):
    n = m.node_tree.nodes[node].outputs[0]; n.default_value = v; n.keyframe_insert('default_value', frame=f)

# ==================================================================================== NODE HELPERS / MATERIALS
class NT:
    """Tiny node builder: g = NT(material)"""
    def __init__(s, m): m.use_nodes = True; s.m = m; s.N, s.L = m.node_tree.nodes, m.node_tree.links; s.p = s.N.get('Principled BSDF'); s.g = s.N.new('ShaderNodeNewGeometry'); s.tc = s.N.new('ShaderNodeTexCoord')
    def math(s, op, a, b=0.0, c=0.0):
        n = s.N.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a, b, c)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: s.L.new(x, n.inputs[k])
        return n.outputs[0]
    def rng(s, v, a, b, lo=0.0, hi=1.0):
        r = s.N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'
        for k, x in (('Value', v), ('From Min', a), ('From Max', b), ('To Min', lo), ('To Max', hi)):
            if isinstance(x, (int, float)): r.inputs[k].default_value = x
            else: s.L.new(x, r.inputs[k])
        return r.outputs[0]
    def noise(s, vec, scale, det=3.0, dist=0.0):
        n = s.N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dist; s.L.new(vec, n.inputs['Vector']); return n.outputs['Fac']
    def ramp(s, v, stops, interp='EASE'):
        r = s.N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = interp; e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*B.lin(c), 1)
        s.L.new(v, r.inputs['Fac']); return r.outputs['Color']
    def mix(s, f, a, b, mode='MIX'):
        x = s.N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
        if isinstance(f, (int, float)): x.inputs['Factor'].default_value = f
        else: s.L.new(f, x.inputs['Factor'])
        for i, c in ((6, a), (7, b)):
            if isinstance(c, str): x.inputs[i].default_value = (*B.lin(c), 1)
            else: s.L.new(c, x.inputs[i])
        return x.outputs[2]
    def val(s, name, v): n = s.N.new('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
    def xyz(s, vec): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(vec, n.inputs[0]); return n.outputs

def mk(name):
    m = bpy.data.materials.new(name); B._M[name] = m; return NT(m)

LAVA = [(0.0, '#fff0a0'), (.05, '#ffc926'), (.13, '#ff7d12'), (.25, '#ee3a1c'), (.42, '#a81c33'), (.75, '#4a143e')]
def lava_mat(name='Lava', scale=.12, crust=.5, bright=1.15):
    """Cartoon lava: gold cracks between drifting dark-red plates. scale = plates per metre. Move with W.flow()."""
    if name in B._M: return B._M[name]
    g = mk(name); N, L = g.N, g.L; mp = N.new('ShaderNodeMapping'); mp.name = 'Flow'; L.new(g.g.outputs['Position'], mp.inputs['Vector']); v = mp.outputs[0]
    wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = scale * .8; wn.inputs['Detail'].default_value = 2; L.new(v, wn.inputs['Vector']); wm = N.new('ShaderNodeVectorMath'); wm.operation = 'MULTIPLY_ADD'; L.new(wn.outputs['Color'], wm.inputs[0]); wm.inputs[1].default_value = (1.5 / scale,) * 3; L.new(v, wm.inputs[2])
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = scale; L.new(wm.outputs[0], vo.inputs['Vector'])
    big = g.noise(v, scale * .16, 3, .8); fine = g.noise(wm.outputs[0], scale * 3.2, 3)
    h = g.math('ADD', g.math('MULTIPLY', vo.outputs['Distance'], 1.5), g.math('MULTIPLY', g.math('SUBTRACT', big, .5), 1.7 * crust)); h = g.math('ADD', h, g.math('MULTIPLY', g.math('SUBTRACT', fine, .5), .35))
    c = g.ramp(h, LAVA); em = N.new('ShaderNodeEmission'); em.name = 'Em'; L.new(c, em.inputs['Color']); em.inputs['Strength'].default_value = T.gain() * bright
    T.add_haze(N, L, em); return g.m

def flow(m, F, d=(0, 6), rise=0.0):
    i = m.node_tree.nodes['Flow'].inputs['Location']
    for f, k in ((1, 0), (F + 1, 1)): i.default_value = (-d[0] * k, -d[1] * k, rise * k); i.keyframe_insert('default_value', frame=f)
    ad = m.node_tree.animation_data
    if ad and ad.action:
        for fc in B._fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

def puff_mat(name='Plume', lo='#5a3a72', hi='#f1c9cf', hot=None, glow=.18):
    """Chunky ash cloud: lit peach-pink tops, violet undersides; hot = colour of the glowing underside near a crater."""
    if name in B._M: return B._M[name]
    g = mk(name); p = g.p; p.inputs['Roughness'].default_value = 1; p.inputs['Specular IOR Level'].default_value = 0; z = g.xyz(g.tc.outputs['Generated'])['Z']
    oi = g.N.new('ShaderNodeObjectInfo'); c = g.mix(g.rng(z, .05, .75), lo, hi); c = g.mix(g.rng(oi.outputs['Random'], 0, 1, 0, .35), c, lo); g.L.new(c, p.inputs['Base Color'])
    e = g.mix(g.rng(z, .50, .04), '#000000', hot) if hot else g.mix(.5, c, hi); g.L.new(e, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = (.60 if hot else glow) * T.gain()
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .15; g.L.new(g.noise(g.tc.outputs['Object'], 3.0, 4), b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal'])
    T.add_haze(g.N, g.L, p); return g.m

def puff_mesh(k, m):
    key = f'P_puff{k % 4}{m.name}'
    if key not in _P:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        for v in bm.verts:
            q = v.co * 1.9 + Vector((k % 4 * 9.0, 0, 0)); a_ = lambda t: math.sqrt(t * t + .0012); v.co *= .92 + .42 * a_(noise.noise(q)) + .20 * a_(noise.noise(q * 2.3 + Vector((3, 1, 7)))) + .07 * a_(noise.noise(q * 5.0))
        o = T.mesh_obj(key, bm, m, smooth=True); _P[key] = join([o], key); _P[key].shade_smooth()
    return _P[key]

def win_mat(): return M('WinWarm', '#ffd27a', .3, emit=1.5, haze=False) if H['mode'] in ('ash', 'above') else M('WinGlass2', '#8fd0f2', .1, .1)

# ==================================================================================== TERRAIN + TOWN
def gz(x, y):
    if y < 60 and abs(x) < 200: return 0.0
    w = max(sm(60, 220, y), sm(200, 380, abs(x))); return w * (9 + 16 * n2(x, y, 130.0, 2.0) + 6 * n2(x, y, 48.0, 5.0)) + 26 * sm(500, 2400, y) * (1 + n2(x, y, 420.0, 7.0))

def grass_mat():
    if 'Grass2' in B._M: return B._M['Grass2']
    g = mk('Grass2'); P = g.g.outputs['Position']; c = g.mix(g.rng(g.noise(P, .02, 3, .4), .42, .60), '#4fae48', '#8ed152'); c = g.mix(g.rng(g.noise(P, .008, 2), .54, .60, 0, .8), c, '#f0cf5a'); c = g.mix(g.rng(g.noise(P, .011, 2, .3), .60, .64, 0, .8), c, '#3d9a63')
    c = g.mix(g.rng(g.noise(P, .9, 4), .3, .7, 0, .30), c, '#2e8f47'); vo = g.N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.1; g.L.new(P, vo.inputs['Vector']); c = g.mix(g.rng(vo.outputs['Distance'], .10, .07), c, g.mix(.4, vo.outputs['Color'], '#fff6c8'))
    g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .9; b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .06; g.L.new(g.noise(P, 5, 4), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal'])
    T.add_haze(g.N, g.L, g.p); return g.m

def tree_mesh(k):
    key = f'P_tree{k % 4}'
    if key not in _P:
        c = [('#2f9a4c', '#74cf55'), ('#ff8fb8', '#ffd0dd'), ('#3fae5a', '#a5de5c'), ('#f39a2e', '#ffd05a')][k % 4]; g = two(f'Leaf{k % 4}', *c, 1.6, .85); r = random.Random(k % 4)
        o = [T.cyl('t', .32, .20, 2.6, (0, 0, 1.2), two('Bark2', '#94623c', '#6f452a', 3, .9), seg=8)]
        for s, p in ((1.7, (0, 0, 3.6)), (1.25, (1.1, .2, 3.0)), (1.2, (-1.0, -.3, 3.1)), (1.15, (.1, -.9, 3.2)), (1.1, (-.1, .5, 4.6))):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=s)
            for v in bm.verts: v.co *= 1 + .22 * noise.noise(v.co * 1.4 + Vector((s * 9, k, 0)))
            e = T.mesh_obj('l', bm, g); e.location = p; o.append(e)
        _P[key] = join(o, key)
    return _P[key]

def _roof(w, d, h, rise, m, over=.55, th=.22):
    """Gable roof with ridge along X, thickness and overhang."""
    bm = bmesh.new(); x0, x1, y0, y1 = -w / 2 - over, w / 2 + over, -over, d + over; k = rise / (d / 2); lo = h - over * k
    pr = [(y0, lo), (d / 2, h + rise), (y1, lo), (y1, lo + th), (d / 2, h + rise + th * 1.3), (y0, lo + th)]; a = [bm.verts.new((x0, y, z)) for y, z in pr]; b = [bm.verts.new((x1, y, z)) for y, z in pr]; n = len(pr)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for q in ((0, 1, 4, 5), (1, 2, 3, 4)): bm.faces.new([a[i] for i in q]); bm.faces.new([b[i] for i in q][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return T.mesh_obj('roof', bm, m)

HC = [('#ffd166', '#e5483f', '#2f7fe0'), ('#8fdcf0', '#f07a35', '#ffffff'), ('#ffa6bd', '#5b63c9', '#ffe58a'), ('#fff0c9', '#17a99a', '#ff5d6c'), ('#b8ec9c', '#c9487f', '#ffffff'), ('#cbb8ff', '#f2a02e', '#3f55b8'), ('#ffb98a', '#3a6fd0', '#fff2d0'), ('#f7f7f2', '#d83f5f', '#19b0a8')]
def siding(c):
    """Clean painted boards: thin shadow line every .32 m, tiny tone change per board."""
    n = f'Side{c}'
    if n in B._M: return B._M[n]
    g = mk(n); z = g.xyz(g.tc.outputs['Object'])['Z']; q = g.math('DIVIDE', z, .32); fr = g.math('FRACT', q); wn = g.N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'; g.L.new(g.math('FLOOR', q), wn.inputs['W']); d = tuple(int(c[i:i + 2], 16) / 255 * .72 for i in (1, 3, 5)); lt = '#%02x%02x%02x' % tuple(int(255 * min(1, x / .72 * .93)) for x in d); dk = '#%02x%02x%02x' % tuple(int(255 * x) for x in d)
    cc = g.mix(g.rng(wn.outputs['Value'], 0, 1), c, lt); cc = g.mix(g.rng(fr, .13, .02), cc, dk); g.L.new(cc, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .6; T.add_haze(g.N, g.L, g.p); return g.m

def cottage_objs(ci=0, floors=1, w=9.0, d=7.0):
    wc, rc, dc = HC[ci % 8]; h = 3.1 * floors + .3; Mw, Mr, Md, Wt = siding(wc), M(f'Rf{rc}', rc, .6), M(f'Dr{dc}', dc, .4), M('TrimW', '#fffdf6', .5); G = win_mat(); o = [T.box('b', (w, d, h), (0, d / 2, h / 2), Mw)]
    for x in (-w / 2, w / 2):                                                                                  # gable triangles
        bm = bmesh.new(); v = [bm.verts.new((x + s, y, z)) for s in (-.06, .06) for y, z in ((0, h), (d, h), (d / 2, h + 2.3))]; bm.faces.new(v[:3]); bm.faces.new(v[3:][::-1]); o.append(T.mesh_obj('g', bm, Mw))
    o.append(_roof(w, d, h, 2.3, Mr))
    for k in range(3): o.append(T.box('rs', (w + 1.16, .10, .10), (0, .55 + k * .95, h + (.55 + k * .95) * 2.3 / (d / 2) + .24), M(f'RfD{rc}', tuple(x * .78 for x in [int(rc[i:i + 2], 16) / 255 for i in (1, 3, 5)]), .6)))
    o += [T.box('ch', (.8, .8, 2.0), (w * .28, d * .68, h + 1.9), M('Brick', '#c9614a', .8)), T.box('cc', (1.0, 1.0, .2), (w * .28, d * .68, h + 2.95), Wt), T.box('dr', (1.15, .14, 2.2), (0, -.05, 1.25), Md), T.box('df', (1.45, .10, 2.4), (0, -.02, 1.3), Wt), T.sphere('kn', .07, (.4, -.16, 1.2), M('Gold2', '#ffd23f', .3), seg=8, ring=6), T.box('ft', (w + .3, d + .3, .3), (0, d / 2, .1), M('Found', '#b9a9b8', .8))]
    def win(x, y, z, rz=0, sh=True):
        c, s = math.cos(rz), math.sin(rz); P = lambda a, b, dz=0: (x + c * a - s * b, y + s * a + c * b, z + dz); R = (0, 0, rz)
        r = [T.box('wf', (1.5, .12, 1.5), P(0, -.02), Wt, rot=R), T.box('wg', (1.24, .12, 1.24), P(0, -.06), G, rot=R), T.box('wv', (.09, .14, 1.24), P(0, -.08), Wt, rot=R), T.box('wh', (1.24, .11, .09), P(0, -.08), Wt, rot=R), T.box('wb', (1.5, .4, .26), P(0, -.22, -.9), M('Planter', '#a86a3d', .8), rot=R)]
        if sh: r += [T.box('sh', (.42, .10, 1.45), P(a, -.04), Md, rot=R) for a in (-.98, .98)]
        r += [T.sphere('fl', .17, P(-.5 + .33 * j, -.24, -.70), M(f'Flw{j % 3}', ['#ff4f6d', '#ffe066', '#ff8fc0'][j % 3], .7), seg=7, ring=5) for j in range(4)]; return r
    for f in range(floors):
        for x in ((-w * .30, w * .30) if f == 0 else (-w * .30, 0, w * .30)): o += win(x, 0, 1.75 + 3.1 * f)
        for y in (d * .3, d * .7): o += win(w / 2, y, 1.75 + 3.1 * f, rad(90), False) + win(-w / 2, y, 1.75 + 3.1 * f, rad(-90), False)
        for x in (-w * .25, w * .25): o += win(x, d, 1.75 + 3.1 * f, rad(180), False)
    return o
def cottage(ci=0, floors=1):
    key = f'P_cot{ci % 8}{floors}'
    if key not in _P: _P[key] = join(cottage_objs(ci, floors), key)
    return _P[key]

def terrain():
    xs = K._lines(-2600, 2600, -60, 60, 6.0, 1.10, 60.0); ys = K._lines(-260, 4200, -60, 90, 6.0, 1.07, 60.0); vs = [(x, y, gz(x, y)) for y in ys for x in xs]; w = len(xs)
    me = bpy.data.meshes.new('Land'); me.from_pydata(vs, [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]); me.shade_smooth(); me.materials.append(grass_mat()); o = bpy.data.objects.new('Land', me); T.link(o); return o

def fence(x0, x1, y, gap=()):
    Wt = M('TrimW', '#fffdf6', .5); n = int((x1 - x0) / .42); o = []
    for k in range(n):
        x = x0 + k * .42
        if any(a < x < b for a, b in gap): continue
        o += [T.box('f', (.24, .07, .95), (x, y, .55), Wt), T.cyl('t', .17, 0, .18, (x, y, 1.11), Wt, seg=4, rot=(0, 0, rad(45)), smooth=False)]
    for z in (.35, .8):
        for a, b in ([(x0, gap[0][0]), (gap[0][1], x1)] if gap else [(x0, x1)]): o.append(T.box('r', (b - a, .05, .1), ((a + b) / 2, y + .05, z), Wt))
    return put(join(o, 'Fence'), (0, 0, 0))

def town(far=True, seed=3, my=True):
    """The street, both house rows, back rows, trees, cars, tiny far villages. My plot (x -9..9) stays free for W.my_house()."""
    terrain(); r = random.Random(seed); Wk = BT.tex_mat('Walk2', '#f0dcc6', '#e6cfb4', '#c9ab8a', scale=.5, msize=.015, offset=0, rough=.8); T.box('Road', (420, 8, .06), (0, -14, .02), M('Asph2', '#5b5f78', .85))
    for y in (-9.2, -18.8): B.rbox(f'Walk{y}', (420, 1.8, .18), (0, y, .06), Wk, None, .03)
    for k in range(-45, 46): T.box(f'dash{k}', (1.8, .2, .02), (k * 4.4, -14, .06), M('Dash2', '#fff3c0', .7))
    for row, (y, rz, xs) in enumerate(((0, 0, [k * 15 for k in range(-9, 10) if k]), (-28, 180, [k * 15 + 7 for k in range(-9, 9)]), (30, 0, [k * 14 + 5 for k in range(-11, 11)]), (52, 180, [k * 14 - 3 for k in range(-11, 11)]))):
        for k, x in enumerate(xs):
            fl = 2 if r.random() < .4 else 1; put(cottage(r.randrange(8), fl), (x, y + r.uniform(-.6, .6), 0), (0, 0, rad(rz)), 1.0)
            if row < 2:
                s = 1 if row == 0 else -1; T.box(f'pth{row}{k}', (1.4, 8.6, .05), (x, y - s * 4.5, .03), Wk)
                for j in range(3): put(tree_mesh(r.randrange(4)), (x + r.choice((-6.6, 6.4)) + r.uniform(-.5, .5), y + s * r.uniform(-7, 4), 0), (0, 0, r.uniform(0, 6)), r.uniform(.7, 1.2))
    for k in range(150):
        x, y = r.uniform(-190, 190), r.uniform(12, 150)
        if 26 < y < 40 or 42 < y < 55 or abs(x) < 9 and y < 11: continue
        put(tree_mesh(r.randrange(4)), (x, y, gz(x, y)), (0, 0, r.uniform(0, 6)), r.uniform(.8, 1.5))
    for k, (x, y, c) in enumerate(((-24, -12.1, '#ff4f6d'), (19, -12.1, '#ffe066'), (-6, -15.9, '#3f8fe8'), (36, -15.9, '#5fcf62'), (-48, -15.9, '#ff7f3f'), (58, -12.1, '#7a5cf0'))): BT.car(f'car{k}', (x, y, .05), 90 if y > -14 else -90, c)
    for k in range(-6, 7): lamp(f'lp{k}', (k * 15 + 7.5, -8.5, .1))
    if my: fence(-7.5, 7.5, -8.0, [(-1.1, 1.1)]); BT.mailbox('mbox', (2.0, -8.4, 0), 0, '#e5483f'); [put(tree_mesh(k), p, (0, 0, k), s) for k, p, s in ((1, (-7.8, -4.5, 0), 1.0), (0, (7.9, 3.0, 0), 1.25), (3, (-8.5, 6.5, 0), 1.2))]; flowers([(x, -7.3 + .3 * (k % 2)) for k, x in enumerate([a * .55 for a in range(-13, 14)]) if abs(x) > 1.4]); tufts(420, (-9, 9), (-7.7, -3.6)); [T.box(f'stp{k}', (1.5, .85, .06), (.04 * (-1) ** k, -4.75 - k * 1.0, .03), Wk) for k in range(4)]; [put(K.rock_mesh(k), (sx * (1.25 + .1 * k), -4.6 - .75 * k, .02), (0, 0, k), .14) for k in range(5) for sx in (-1, 1)]
    if far:
        for k in range(230):
            y = 160 + 2200 * r.random() ** 1.7; x = r.uniform(-.55, .55) * (y + 180); z = gz(x, y)
            if k % 3 == 0: put(cottage(r.randrange(8), 1), (x, y, z - .3), (0, 0, r.uniform(-.7, .7)), 1 + y / 900)
            else: put(tree_mesh(r.randrange(4)), (x, y, z), (0, 0, r.uniform(0, 6)), r.uniform(1.4, 2.4) * (1 + y / 700))

def flowers(pts, z=0.0, parent=None):
    for k, (x, y) in enumerate(pts):
        c = PAL[(k * 3) % 9]; key = f'P_flw{c}'
        if key not in _P: _P[key] = join([T.cyl('s', .03, .03, .4, (0, 0, .2), M('Stem', '#3f9a48', .8), seg=5)] + [T.sphere('p', .10, (math.cos(a) * .12, math.sin(a) * .12, .42), M(f'Ptl{c}', c, .6), (1, 1, .5), seg=7, ring=5) for a in [j * 1.2566 for j in range(5)]] + [T.sphere('m', .08, (0, 0, .45), M('Gold2', '#ffd23f', .3), seg=7, ring=5)], key)
        put(_P[key], (x, y, z), (0, 0, k), .62 + .2 * (k % 3), parent)

def tufts(n=260, x=(-7.4, 7.4), y=(-7.6, -3.7), seed=1, z=0.0, parent=None, clear=1.2, s=(.7, 1.5)):
    """Grass tufts, small daisies and clover so a near lawn is never bare. clear = half width of the free path in the middle."""
    r = random.Random(seed)
    if 'P_tuft0' not in _P:
        for j in range(3):
            bm = bmesh.new(); q = random.Random(j)
            for k in range(11):
                a = q.uniform(0, 6.28); b = Vector((math.cos(a) * q.uniform(0, .07), math.sin(a) * q.uniform(0, .07), 0)); e = Vector((math.cos(a) * .09, math.sin(a) * .09, q.uniform(.12, .24))); w = Vector((-math.sin(a), math.cos(a), 0)) * .013; bm.faces.new([bm.verts.new(b - w), bm.verts.new(b + w), bm.verts.new(b + e)])
            _P[f'P_tuft{j}'] = join([T.mesh_obj('t', bm, M(f'Tuft{j}', ['#4fae3f', '#7ccf4a', '#a5de5c'][j], .8))], f'P_tuft{j}')
    k = 0
    while k < n:
        px, py = r.uniform(*x), r.uniform(*y); k += 1
        if abs(px) < clear: continue
        put(_P[f'P_tuft{r.randrange(3)}'], (px, py, z), (0, 0, r.uniform(0, 6)), r.uniform(*s), parent)
        if k % 9 == 0: flowers([(px + .1, py)], z, parent)

def lamp(name, loc, parent=None, on=None):
    on = H['mode'] in ('ash', 'above', 'red') if on is None else on; root = B.empty(name, loc, parent); P = M('LampP2', '#33415e', .4); T.cyl(name + 'p', .09, .07, 3.6, (0, 0, 1.8), P, seg=8).parent = root; T.cyl(name + 'c', .34, .10, .25, (0, 0, 3.95), P, seg=8).parent = root
    T.sphere(name + 'b', .26, (0, 0, 3.68), B.glow('LampOn', '#ffd98a', 2.2) if on else M('LampOff', '#fff6da', .3), seg=12, ring=8).parent = root; return root

# ==================================================================================== VOLCANO
def volcano(name, loc, h=200.0, R=230.0, seed=0, look=0, cap=True, ns=132, nr=44, ground=None):
    """Ridged cone with a crater. look 0 green foot, 1 desert red, 2 violet. Returns dict: root, top (empty at the crater, follows the lean), mat, light, h, R."""
    Rc = .115 * R; root = B.empty(name, loc); rows = []
    for i in range(nr + 1):
        if i < 5: t = -1 + i / 5; r0 = Rc * (.05 + .95 * i / 5); z0 = h * (.86 + .14 * (i / 5) ** 2.2)
        else: t = (i - 5) / (nr - 5); r0 = Rc + (R - Rc) * t ** 1.12; z0 = h * (1 - t) ** 1.62
        row = []
        for k in range(ns):
            a = k * math.tau / ns; d = Vector((math.cos(a), math.sin(a), 0)); q = d * 1.7 + Vector((seed * 5.0, 0, 0)); rg = abs(noise.noise(q * 2.4 + Vector((0, 0, max(t, 0) * .8)))); tt = max(t, 0)
            r = r0 * (1 + .10 * noise.noise(q + Vector((0, 0, tt * 1.5)))); z = z0 - h * .20 * rg * math.sin(math.pi * min(1, tt * 1.15 + .05)) ** .8 * (t >= 0) + (h * .035 * noise.noise(q * 2.2) if i in (4, 5, 6) else 0)
            g_ = (ground(loc[0] + d.x * r, loc[1] + d.y * r) - loc[2]) * sm(.35, 0, z / h) if ground else 0; row.append((d.x * r, d.y * r, max(z, -.5) + g_ - (5 * sm(.86, 1.0, t) if t > 0 else 0) + (.4 if ground and i < nr else 0)))
        rows.append(row)
    vs = [(0, 0, h * .86)] + [p for row in rows for p in row]; I = lambda i, k: 1 + i * ns + k % ns; fs = [(0, I(0, k), I(0, k + 1)) for k in range(ns)] + [(I(i, k), I(i + 1, k), I(i + 1, k + 1), I(i, k + 1)) for i in range(nr) for k in range(ns)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); m = volcano_mat(f'Volc_{name}', h, Rc, look, seed, cap); me.materials.append(m); o = bpy.data.objects.new(name + '_m', me); T.link(o); o.parent = root
    o.shape_key_add(name='Basis'); sk = o.shape_key_add(name='Lean'); sk.value = 0.0
    for v, p in zip(me.vertices, sk.data):
        u = max(0, v.co.z / h); p.co = _bend(v.co, u, h)
    top = B.empty(name + '_top', (0, 0, h * .93), root); lg = light(name + '_l', (0, 0, h * .16), 0.0, '#ff7a2a', Rc * 1.2, top)
    return dict(name=name, root=root, top=top, mat=m, light=lg, mesh=o, h=h, R=R, Rc=Rc, seed=seed, puffs=[])

def _bend(co, u, h):
    """Bend toward +X: the tip turns 62 degrees at full lean."""
    a = rad(62) * u ** 1.35; n = 14; x = z = 0
    for k in range(n): b = rad(62) * (u * (k + .5) / n) ** 1.35; x += math.sin(b) * h * u / n; z += math.cos(b) * h * u / n
    return Vector((x + co.x * math.cos(a), co.y, z - co.x * math.sin(a)))

def lean(v, f, amt):
    """Key the bend (0..1) at frame f: mountain, crater light, plume and fountain all follow."""
    kb = v['mesh'].data.shape_keys.key_blocks['Lean']; kb.value = amt; kb.keyframe_insert('value', frame=f); u = .93; p = _bend(Vector((0, 0, u * v['h'])), u, v['h']); q = Vector((0, 0, u * v['h'])).lerp(p, amt)
    A.key_obj(v['top'], f, q, (0, 62 * u ** 1.35 * amt, 0))

def volcano_mat(name, h, Rc, look, seed, cap):
    g = mk(name); P = g.tc.outputs['Object']; x = g.xyz(P); z = g.math('DIVIDE', x['Z'], h); nz = g.noise(P, 9.0 / h, 5, .5); zz = g.math('ADD', z, g.math('MULTIPLY', g.math('SUBTRACT', nz, .5), .22))
    ST = [[(0, '#59b04c'), (.10, '#8cc04e'), (.20, '#c79a5a'), (.42, '#a8634f'), (.66, '#7f4a68'), (.92, '#4c3160')], [(0, '#e9b765'), (.14, '#e08a4e'), (.36, '#c95c4a'), (.62, '#96405c'), (.92, '#552a58')], [(0, '#4fa87f'), (.12, '#6f8fc0'), (.34, '#7d68b8'), (.62, '#694293'), (.92, '#3e2466')]][look % 3]
    c = g.ramp(zz, ST); c = g.mix(g.math('MULTIPLY', g.rng(g.noise(P, 38.0 / h, 5), .35, .68, 0, .42), g.rng(zz, .06, .28, .35, 1)), c, '#2e1c3c'); c = g.mix(g.math('MULTIPLY', g.rng(g.noise(P, 50.0 / h, 3), .58, .68, 0, .30), g.rng(zz, .22, .34)), c, '#ffe0b0')
    cp = g.val('Cap', 1.0 if cap else 0.0); sn = g.math('MULTIPLY', g.rng(zz, .70, .76), cp); c = g.mix(sn, c, '#fbfaff'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .85
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = h * .012; g.L.new(g.noise(P, 26.0 / h, 6), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal'])
    # lava streams: bands in angle that wander with height, reaching down to 1 - Reach
    ang = g.math('ARCTAN2', x['Y'], x['X']); cx = g.N.new('ShaderNodeCombineXYZ'); wob = g.math('MULTIPLY', g.math('SUBTRACT', g.noise(P, 7.0 / h, 3), .5), 1.1); a2 = g.math('ADD', ang, wob); g.L.new(g.math('SINE', a2), cx.inputs[0]); g.L.new(g.math('COSINE', a2), cx.inputs[1]); g.L.new(g.math('MULTIPLY', z, .35), cx.inputs[2])
    st = g.noise(cx.outputs[0], 3.1 + (seed % 3) * .5, 1.0); re = g.val('Reach', 0.0); lo = g.math('SUBTRACT', 1.0, re); wid = g.rng(z, 1.0, .1, .055, .012); core = g.math('ABSOLUTE', g.math('SUBTRACT', st, .5)); gate = g.rng(g.math('SUBTRACT', zz, lo), 0.0, .05)
    hot = g.math('MULTIPLY', g.rng(core, g.math('MULTIPLY', wid, 1.0), g.math('MULTIPLY', wid, .35)), gate); rim = g.math('MULTIPLY', g.rng(z, .90, .985), g.math('MINIMUM', g.math('MULTIPLY', re, 6), 1)); hot = g.math('MAXIMUM', hot, rim)
    lc = g.ramp(g.math('ADD', g.math('MULTIPLY', core, 9), g.math('MULTIPLY', g.noise(P, 60.0 / h, 3), .55)), [(.10, '#fff0a0'), (.34, '#ffc21f'), (.52, '#ff7a12'), (.80, '#e5301c')]); em = g.N.new('ShaderNodeEmission'); g.L.new(lc, em.inputs[0]); em.inputs[1].default_value = T.gain() * 1.25
    ms = g.N.new('ShaderNodeMixShader'); g.L.new(hot, ms.inputs[0]); g.L.new(g.p.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); T.add_haze(g.N, g.L, ms); return g.m

def _fountain(k):
    """Unit lava fountain (crater radius 1 at z 0, blobs fly ~6 up), loops every 16 frames; instanced per volcano."""
    key = f'fount{k}'; CORE = [B.glow('LvC0', '#ffb01f', 1.25), B.glow('LvC1', '#ff8416', 1.2), B.glow('LvC2', '#ff5a18', 1.1)]
    if key in _P: return _P[key]
    col = bpy.data.collections.new(key); r = random.Random(k * 7 + 1); GL = [B.glow(f'LvB{j}', c, s) for j, (c, s) in enumerate((('#fff0a0', 1.6), ('#ffc21f', 1.4), ('#ff7a12', 1.3), ('#ff3f1c', 1.2)))]
    def add(o):
        for u in list(o.users_collection): u.objects.unlink(o)
        col.objects.link(o)
    for j in range(34):
        a = r.uniform(0, 6.28); vx = r.uniform(.05, .34); vz = r.uniform(.95, 1.75); per = 16; ph = r.randrange(per); s = r.uniform(.13, .34); o = T.sphere(f'{key}b{j}', 1, (0, 0, 0), GL[min(3, int(vx * 9 + r.random() * 1.5))], seg=8, ring=6); add(o)
        for f in range(-1, 74, 2):
            t = (f + ph) % per; p = Vector((math.cos(a) * (.25 + vx * t), math.sin(a) * (.25 + vx * t), vz * t - .085 * t * t - .4)); q = s * (1 - .35 * t / per) * (0.02 if t < 1 else 1)
            o.location = p; o.scale = (q, q, q * (1.5 if t < 6 else 1.1)); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    for j in range(5):                                                                                       # solid core jet
        o = T.sphere(f'{key}c{j}', 1, (0, 0, 0), CORE[j // 2], seg=14, ring=10); add(o)
        for f in range(-1, 74, 3): w = 1 + .22 * math.sin(f * 1.3 + j * 2); o.location = (0, 0, .4 + j * 1.05 * w); o.scale = ((.95 - .15 * j) * w, (.95 - .15 * j) * w, 1.1); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    _P[key] = col; return col

def erupt(v, f0=-40, plume=1.0, reach=.85, F=70, mats=None, power=1.0, drift=(0.0, 0.0), top_z=1.9, n=30):
    """Start erupting at frame f0. plume = size of the ash column (0 = none). drift = wind shift of the column top (in h). mats = (hot, cold) puff materials."""
    h, top, r = v['h'], v['top'], random.Random(v['seed'] + 11); Mh, Mc = mats or (puff_mat('PlumeHot', '#7a3350', '#ffbd9c', '#ff6420'), puff_mat('Plume')); m = v['mat']
    for f, a, b in ((-60, 0, 1), (f0, 0, 1), (f0 + 2, .10, 0), (f0 + 10, reach * .5, 0), (f0 + 34, reach, 0)): key_val(m, 'Reach', f, a); key_val(m, 'Cap', f, b if m.node_tree.nodes['Cap'].outputs[0].default_value or f <= f0 else 0) if v.get('cap', True) else None
    lg = v['light'].data
    for f, e in ((f0 - 1, 0), (f0 + 1, 60), (f0 + 5, 34), (F + 40, 34)): lg.energy = e * h * h * power; lg.keyframe_insert('energy', frame=f)
    e = bpy.data.objects.new(v['name'] + '_f', None); T.link(e); e.parent = top; e.instance_type = 'COLLECTION'; e.instance_collection = _fountain(v['seed'] % 3); q = v['Rc'] * .85; e.location = (0, 0, h * .02); v['fount'] = e
    for f, k in ((f0 - 1, .001), (f0, .001), (f0 + 2, 1.35), (f0 + 7, 1.0), (F + 40, 1.0)): e.scale = (q * k,) * 3; e.keyframe_insert('scale', frame=f)
    for i in range(int(n * min(1, plume * 2)) if plume else 0):
        t = i / (n - 1); a = i * 2.4; big = t > .66; sp = (.55 + 1.3 * t) * v['Rc'] * (2.6 if big else .8); z = h * plume * top_z * (t ** .85 if not big else .66 ** .85 + (t - .66) * .35 + r.uniform(-.05, .05)); s = v['Rc'] * (1.0 + 1.9 * t) * r.uniform(.85, 1.2) * (1.35 if big else 1) * plume ** .5
        rr = sp * r.uniform(.3, 1.0); p = Vector((math.cos(a) * rr + drift[0] * h * t * t, math.sin(a) * rr + drift[1] * h * t * t, z + h * .06)); o = put(puff_mesh(i, Mh if t < .22 else Mc), p, (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)), s, top, f"{v['name']}_p{i}"); v['puffs'].append(o); fs = f0 + 1 + t * 15; rz = o.rotation_euler.z
        for f, k, up in ((fs - 1, .001, .15), (fs, .05, .25), (fs + 5, .75, .72), (fs + 13, 1.0, .92), (fs + 70, 1.22, 1.10)):
            o.location = (p.x * up, p.y * up, p.z * up); o.scale = (s * k,) * 3; o.rotation_euler.z = rz + up * .5
            for c in ('location', 'scale', 'rotation_euler'): o.keyframe_insert(c, frame=f)
    return v

def boom(v, f0, n=26, size=.05, seed=2, smooth=False):
    """The cork pops: snow-cap / rock chunks fly out of the crater from f0 + a white-gold flash."""
    h = v['h']; r = random.Random(seed); fl = put(_burst(), (0, 0, h * .05), (0, 0, r.uniform(0, 6)), .001, v['top'], v['name'] + '_fl')
    for f, k in ((f0 - 1, .001), (f0, .5), (f0 + 1.5, 1.5), (f0 + 3.5, .001)): fl.scale = (v['Rc'] * k * 1.3,) * 3; fl.keyframe_insert('scale', frame=f)
    for j in range(n):
        a = r.uniform(0, 6.28); vx, vz = h * r.uniform(.012, .055), h * r.uniform(.035, .10); s = h * size * r.uniform(.35, 1.1); o = put(K.rock_mesh(j % 6) if j % 2 else _snowchunk(), (0, 0, 0), (0, 0, 0), .001, v['top'])
        A.key_obj(o, f0 - 1, (0, 0, 0), (0, 0, 0), (.001,) * 3)
        for t in range(0, 34, 2): A.key_obj(o, f0 + t, (math.cos(a) * vx * t, math.sin(a) * vx * t, vz * t - h * .0026 * t * t), (30 * t * (1 if j % 2 else -1), 22 * t, 0), (s,) * 3)
def _burst():
    """Cartoon fire burst: spiky star, gold in the middle, orange tips."""
    if 'P_burst' not in _P:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.62); r = random.Random(3); bm.faces.ensure_lookup_table()
        for f in list(bm.faces):
            if r.random() < .30: c = f.calc_center_median(); t = bm.verts.new(c.normalized() * r.uniform(1.2, 2.1)); vs = list(f.verts); bm.faces.remove(f); [bm.faces.new((vs[j], vs[(j + 1) % 3], t)).__setattr__('material_index', 1) for j in range(3)]
        o = T.mesh_obj('P_burst', bm, B.glow('Flash1', '#ffd23a', 1.3)); o.data.materials.append(B.glow('Flash2', '#ff8416', 1.25)); _P['P_burst'] = join([o], 'P_burst')
    return _P['P_burst']
def _snowchunk():
    if 'P_snc' not in _P:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for v in bm.verts: v.co *= 1 + .4 * noise.noise(v.co * 1.3)
        _P['P_snc'] = join([T.mesh_obj('s', bm, M('SnowW', '#fbfaff', .6))], 'P_snc')
    return _P['P_snc']

FIELD = [(124, 352, 208, 215, 0), (-165, 540, 220, 230, 2), (330, 700, 250, 265, 1), (-10, 880, 270, 290, 0), (-330, 1050, 330, 340, 1), (330, 1180, 350, 360, 2), (90, 1500, 400, 390, 1), (-240, 1700, 440, 430, 2), (560, 1800, 470, 470, 0), (-640, 1850, 480, 480, 0), (300, 2200, 540, 520, 2), (-60, 2500, 600, 560, 0), (-560, 2700, 640, 600, 1), (780, 2800, 660, 620, 1)]
def field(which=range(14), f0s=None, F=70, **kw):
    out = []
    for i, k in enumerate(which):
        x, y, h, R, lk = FIELD[k]; v = volcano(f'V{k}', (x, y, gz(x, y)), h, R, k, lk, ns=132 if k < 3 else 84, nr=44 if k < 3 else 30, ground=gz); f0 = -40 if f0s is None else f0s[i]
        if f0 is not None: erupt(v, f0, F=F, n=30 if k < 4 else 18, **kw)
        out.append(v)
    return out

# ==================================================================================== LAVA BODIES
def lava_sea(z=-260.0, F=60, size=9000, scale=.022):
    m = lava_mat('LavaSea', scale, .34, 1.0); xs = K._lines(-size, size, -500, 500, 40, 1.15, 600); ys = K._lines(-size * .2, size, -500, 900, 40, 1.15, 600); w = len(xs)
    me = bpy.data.meshes.new('LavaSea'); me.from_pydata([(x, y, z + 3 * n2(x, y, 120.0, 1.0)) for y in ys for x in xs], [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new('LavaSea', me); T.link(o); flow(m, F, (14, 9)); return o

def underlight(z=-200.0, power=2.2, size=1600, color='#ff7a38'):
    """Warm glow from the lava below (area light facing up)."""
    l = bpy.data.lights.new('Under', 'AREA'); l.size = size; l.energy = power * size * size * math.pi * .9; l.color = B.lin(color); o = bpy.data.objects.new('Under', l); T.link(o); o.location = (0, 0, z); o.rotation_euler = (math.pi, 0, 0); o.visible_camera = False; return o

# ==================================================================================== BALLOONS + FLYING HOUSES
def balloon_mesh(k, seg=20, rings=15):
    """Patchwork hot-air balloon, mouth at z 0, radius 1, height ~2.4: sewn from bedsheets and curtains."""
    key = f'P_bal{k % 10}'
    if key in _P: return _P[key]
    r = random.Random(k * 13 + 5); bm = bmesh.new(); pal = r.sample(PAL, 4) + ['#fff4dc']; rows = []
    for i in range(rings + 1):
        t = i / rings; a = math.pi * (.93 * (1 - t) ** .92); R = math.sin(a) ** (.90 if t > .5 else 1.12) if i < rings else .0; z = 1.32 - 1.32 * math.cos(math.pi - a) if 0 else 1.25 - math.cos(math.pi * 0 + a) * -1.0
        z = 1.30 + math.cos(a) * (1.02 if a < math.pi / 2 else 1.30); R = max(R, .17 if t < .3 else 0); rows.append([bm.verts.new((math.cos(j * math.tau / seg) * R * (1 + .035 * (j % 2)), math.sin(j * math.tau / seg) * R * (1 + .035 * (j % 2)), z)) for j in range(seg)])
    for i in range(rings):
        for j in range(seg):
            f = bm.faces.new((rows[i][j], rows[i][(j + 1) % seg], rows[i + 1][(j + 1) % seg], rows[i + 1][j])); q = (j // 2 + (i // 3) * 3) ; f.material_index = random.Random(q * 31 + k + (i // 3) * 7).randrange(5)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); o = T.mesh_obj(key, bm, None, smooth=True)
    for c in pal: o.data.materials.append(two(f'Cloth{c}', c, tuple(min(1, x * .86 + .04) for x in [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]), 7.0, .75))
    zz = [v[0].co.z for v in rows if v[0].is_valid] if 0 else None; bnd = [T.tube('s', [(math.cos(j * math.tau / 24) * R_, math.sin(j * math.tau / 24) * R_, z_) for j in range(25)], .012, M('Seam', '#6b4a3a', .8)) for R_, z_ in ((.175, .02), (1.03, 1.30))]
    _P[key] = join([o] + bnd, key); _P[key].shade_smooth(); return _P[key]

def chunk_mesh(w=13.0, d=13.0, seed=0, cy=2.0):
    """Torn-out piece of garden: grass top at z 0, dirt cone below with rocks, roots and dangling pipes. Origin = under the front door."""
    key = f'P_chunk{w}{d}{seed}'
    if key in _P: return _P[key]
    r = random.Random(seed + 2); bm = bmesh.new(); n = 40; rows = []
    for i, (z, s) in enumerate(((0, .985), (-.10, 1.0), (-.55, .99), (-1.3, .93), (-2.3, .78), (-3.4, .57), (-4.6, .34), (-5.7, .12))):
        rows.append([bm.verts.new((math.copysign(abs(math.cos(a)) ** .6, math.cos(a)) * w / 2 * s * (1 + (.13 if i > 2 else .03) * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * .6 + seed)))), cy + math.copysign(abs(math.sin(a)) ** .6, math.sin(a)) * d / 2 * s * (1 + (.13 if i > 2 else .03) * noise.noise(Vector((math.cos(a) * 2 + 5, math.sin(a) * 2, z * .6 + seed)))), z + (.35 * noise.noise(Vector((a * 2, z, seed))) if i > 2 else 0))) for a in [k * math.tau / n for k in range(n)]])
    bm.faces.new(rows[0]).material_index = 0; bm.faces.new(rows[-1][::-1]).material_index = 1
    for i in range(7):
        for k in range(n): bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % n], rows[i][(k + 1) % n])).material_index = 0 if i < 2 else 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj('c', bm, two('TurfTop', '#5fb84c', '#93d455', .9, .9)); o.data.materials.append(two('Dirt', '#a8683f', '#74432e', .7, .95)); L = [o]
    for k in range(9): a = r.uniform(0, 6.28); q = r.uniform(.45, .8); e = T.sphere('rk', r.uniform(.3, .75), (math.cos(a) * w / 2 * q, cy + math.sin(a) * d / 2 * q, -r.uniform(1.4, 3.2)), two('ChRock', '#b9a0b0', '#8a7590', 1.5, .9), seg=8, ring=6); L.append(e)
    for k in range(5):
        a = r.uniform(0, 6.28); x, y = math.cos(a) * w * .26, cy + math.sin(a) * d * .26; ln = r.uniform(2.5, 5); c, R_ = [('#8fb7c9', .16), ('#e07a45', .13), ('#7a4a30', .09)][k % 3]
        L.append(T.tube('pp', [(x, y, -2.4), (x + .1, y, -3.6), (x + .3 * r.uniform(-1, 1), y + .2, -3.6 - ln * .5), (x + .8 * r.uniform(-1, 1), y + .4, -3.6 - ln)], R_, M(f'Pipe{k % 3}', c, .4)))
    _P[key] = join(L, key); return _P[key]

def ropes(pairs, r=.045, parent=None, name='ropes'):
    m = M('Rope', '#e8c890', .9); return put(join([T.cyl('r', r, r, (Vector(b) - Vector(a)).length, (Vector(a) + Vector(b)) / 2, m, seg=5, rot=(Vector(b) - Vector(a)).to_track_quat('Z', 'Y').to_euler()) for a, b in pairs], name), (0, 0, 0), parent=parent)

def float_house(i, loc, s=1.0, rz=0.0, parent=None, name=None):
    """One cheap flying cottage (8 looks): turf chunk + house + balloon + ropes in a single shared mesh."""
    k = i % 10; key = f'P_fly{k}'
    if key not in _P:
        fl = 1 + (k % 3 == 1); tz = 3.1 * fl + 3.2; R = 5.4 + .5 * fl; bz = tz + 4.2; o = [bpy.data.objects.new('a', chunk_mesh(11.5, 11.5, k % 3, 3.4)), bpy.data.objects.new('b', cottage(k, fl)), bpy.data.objects.new('c', balloon_mesh(k))]
        o[2].location = (0, 3.5, bz); o[2].scale = (R,) * 3; o[2].rotation_euler = (0, 0, k); m = M('Rope', '#e8c890', .9)
        for x, y in ((-4.4, .1), (4.4, .1), (-4.4, 6.9), (4.4, 6.9)):
            a, b = Vector((x, y, tz - 2.9)), Vector((x * .20, 3.5 + (y - 3.5) * .22, bz + .15)); o.append(T.cyl('r', .05, .05, (b - a).length, (a + b) / 2, m, seg=5, rot=(b - a).to_track_quat('Z', 'Y').to_euler()))
        o += [bpy.data.objects.new('t', tree_mesh(k))]; o[-1].location = (-4.7, -.9, 0); o[-1].scale = (.6,) * 3; _P[key] = join(o, key)
    return put(_P[key], loc, (0, 0, rad(rz)), s, parent, name or f'fly{i}')

def bob(o, F, ph=0.0, amp=.35, tilt=1.2, per=34.0, step=6):
    """Gentle floating motion around the current place (keys loc + rot)."""
    p, e = Vector(o.location), tuple(math.degrees(x) for x in o.rotation_euler)
    for f in range(1, F + step + 1, step): w = f / per * math.tau + ph; A.key_obj(o, f, (p.x + amp * .4 * math.sin(w * .5 + 1), p.y, p.z + amp * math.sin(w)), (e[0] + tilt * .6 * math.sin(w * .7), e[1] + tilt * math.sin(w * .8 + 2), e[2]))

def my_house(loc=(0, 0, 0), fly=False, balloons=None, parent=None):
    """HERO HOUSE (same in every shot): 2 floors, sunny yellow, red roof, blue door, porch with posts. Root at the front door, ground z 0.
    fly=True adds the garden chunk, fence, 3 big patchwork balloons (W.H['bal'] empties at the mouths) and ropes."""
    root = B.empty('MyHouse', loc, parent); H['house'] = root; put(join(cottage_objs(0, 2, 10.0, 8.0), 'MyHouseM'), (0, 0, 0), parent=root); Wt, Wd = M('TrimW', '#fffdf6', .5), two('Deck2', '#d99a5e', '#b97a45', 1.6, .75); o = []
    for k in range(18): o.append(T.box('d', (.53, 3.2, .12), (-4.7 + k * .553, -1.65, .44), Wd))
    o += [T.box('sk', (10, .12, .45), (0, -3.2, .24), Wt)] + [T.box('st', (1.9, .42, .15), (0, -3.45 - k * .36, .36 - k * .14), Wd) for k in range(3)]
    for x in (-4.7, -1.5, 1.5, 4.7): o += [T.box('ps', (.18, .18, 2.7), (x, -3.05, 1.8), Wt)]
    o += [T.box('bm', (10.1, .22, .24), (0, -3.05, 3.2), Wt)] + [T.box('rf', (10.6 / 9, 3.9, .12), (-5.3 + 10.6 / 9 * (k + .5), -1.5, 3.52), M('Rf#e5483f', '#e5483f', .6) if k % 2 else M('AwnW2', '#fff4e0', .6), rot=(rad(9), 0, 0)) for k in range(9)]
    for a, b in ((-4.7, -1.5), (1.5, 4.7)): o += [T.box('rl', (b - a, .09, .09), ((a + b) / 2, -3.05, z), Wt) for z in (1.32, .72)] + [T.box('bl', (.06, .06, .6), (a + (b - a) * (j + .5) / 8, -3.05, 1.02), Wt) for j in range(8)]
    put(join(o, 'Porch'), (0, 0, 0), parent=root); H['porch_fill'] = light('PorchFill', (-.5, -5.2, 2.5), 230, '#ffe9cc', 1.4, root)
    if fly:
        put(chunk_mesh(15.5, 15.5, 1, 1.4), (0, 0, 0), parent=root); tufts(150, (-6.6, 6.6), (-5.6, -3.9), 3, 0, root, 1.3); flowers([(x * .6, -4.2 - .5 * (k % 3)) for k, x in enumerate(range(-10, 11)) if abs(x) > 2], 0, root); H['bal'] = []; pr = []
        for k, (x, y, z, R, rz) in enumerate(balloons or ((-4.6, 3.4, 15.5, 6.3, .3), (5.2, 3.0, 16.8, 6.6, 1.4), (.3, 6.0, 23.5, 7.2, 2.2))):
            e = B.empty(f'bal{k}', (x, y, z), root); put(balloon_mesh([0, 3, 7, 5, 8][k % 5]), (0, 0, 0), (0, 0, rz), R, e); H['bal'].append(e); e['R'] = R; cs = ((-4.9, .1), (-4.9, 7.9), (0, 4)) if x < -1 else ((4.9, .1), (4.9, 7.9), (0, 4)) if x > 1 else ((-3, 4), (3, 4), (0, 4)); pr += [((a, b, 6.6 if (a, b) != (0, 4) and abs(a) > 4 else 8.7), (x + math.cos(j * 2.1) * R * .15, y + math.sin(j * 2.1) * R * .15, z + .1)) for j, (a, b) in enumerate(cs)]
        H['ropes'] = ropes(pr, .06, root, 'MyRopes')
    return root

def porch_set(root, breakfast=True):
    """Breakfast on the porch deck (z .5): round table at x 1.9 y -1.7, two chairs, cereal box, milk, toast plate, juice, hanging fern. Returns dict of movable props."""
    P = {}; z = .5; tb = B.empty('tbl', (1.9, -1.75, z), root); Wt = M('TrimW', '#fffdf6', .5); T.cyl('tb1', .62, .62, .07, (0, 0, .74), M('TblT', '#19b0a8', .4), seg=24).parent = tb; T.cyl('tb2', .05, .05, .72, (0, 0, .37), Wt, seg=8).parent = tb; T.cyl('tb3', .3, .3, .05, (0, 0, .03), Wt, seg=16).parent = tb; P['table'] = tb
    def grp(n, loc, objs):
        e = B.empty(n, loc, tb)
        for o in objs: o.parent = e
        P[n] = e; return e
    grp('cereal', (.25, .2, .78), [B.rbox('cr1', (.24, .10, .34), (0, 0, .17), M('Cer', '#ff4f6d', .5), None, .01), T.cyl('cr2', .08, .08, .012, (0, -.055, .2), M('CerY', '#ffe066', .5), seg=16, rot=(rad(90), 0, 0))]); grp('milk', (-.02, .3, .78), [T.cyl('mk1', .065, .065, .22, (0, 0, .11), M('Milk', '#ffffff', .2), seg=12), T.cyl('mk2', .04, .05, .08, (0, 0, .26), M('MilkC', '#3f8fe8', .3), seg=12)])
    grp('plate', (-.25, -.15, .78), [T.cyl('pl', .17, .11, .03, (0, 0, .015), Wt, seg=20), B.rbox('ts', (.16, .15, .035), (0, 0, .05), M('Toast', '#e0a050', .8), None, .012), B.rbox('bt', (.06, .06, .025), (.01, 0, .078), M('Butter', '#ffe98a', .4), None, .008)]); grp('juice', (.12, -.28, .78), [T.cyl('jc', .05, .042, .15, (0, 0, .075), M('Juice', '#ffa21f', .15), seg=14)])
    bw = grp('bowl', (.38, -.1, .78), [T.cyl('bw', .06, .13, .09, (0, 0, .045), M('Bowl', '#7a5cf0', .3), seg=20), T.cyl('bm', .115, .115, .01, (0, 0, .083), M('Milk', '#ffffff', .2), seg=20)]); r = random.Random(1)
    for k in range(9): T.sphere(f'lp{k}', .018, (r.uniform(-.08, .08), r.uniform(-.08, .08), .095), M(f'Loop{k % 3}', ['#ff4f6d', '#ffb02e', '#5fcf62'][k % 3], .5), seg=8, ring=6).parent = bw
    for x, rz in ((1.0, 90), (2.9, -90)):
        c = B.empty(f'chair{x}', (x, -1.7, z), root, (0, 0, rad(rz))); B.rbox(f'ch1{x}', (.46, .46, .06), (0, 0, .46), M('ChrY', '#ffb02e', .5), c, .02); B.rbox(f'ch2{x}', (.46, .06, .55), (0, .22, .78), M('ChrY', '#ffb02e', .5), c, .02); [T.box(f'ch3{x}{a}{b}', (.05, .05, .46), (a, b, .23), Wt).__setattr__('parent', c) for a in (-.19, .19) for b in (-.19, .19)]; P[f'chair{x}'] = c
    for x in (-3.1, 3.2): h_ = B.empty(f'fern{x}', (x, -2.7, 3.1), root); T.cyl(f'fn0{x}', .012, .012, .5, (0, 0, -.2), M('Rope', '#e8c890', .9), seg=5).parent = h_; T.cyl(f'fn1{x}', .15, .22, .24, (0, 0, -.52), M('PotO', '#ff7f3f', .6), seg=14).parent = h_; f_ = put(tree_leaf(), (0, 0, -.36), parent=h_); P[f'fern{x}'] = h_
    T.box('mat', (1.2, .6, .02), (0, -.7, .52), M('DoorMat', '#d9486a', .9)).parent = root; return P
def tree_leaf():
    if 'P_fern' not in _P:
        bm = bmesh.new()
        for k in range(16):
            a = k * 2.4; L = .30 + .10 * (k % 3); pv = None
            for i in range(6): t = i / 5; w = .035 * math.sin(math.pi * (.15 + .85 * t)); c, s = math.cos(a), math.sin(a); q = Vector((c * L * t, s * L * t, .12 * math.sin(t * 2.4) - .30 * t * t)); row = (bm.verts.new(q + Vector((-s * w, c * w, 0))), bm.verts.new(q - Vector((-s * w, c * w, 0)))); pv and bm.faces.new((pv[0], row[0], row[1], pv[1])); pv = row
        _P['P_fern'] = join([T.mesh_obj('f', bm, two('Fern', '#3aa552', '#8bd65a', 6, .6))], 'P_fern')
    return _P['P_fern']

# ==================================================================================== FLYING CITY
def island(name, loc, w=30.0, d=30.0, bals=4, R=7.5, h=16, seed=1, parent=None):
    """Big floating piece of ground with balloons on tall ropes. Returns root (top at z 0, centred)."""
    root = B.empty(name, loc, parent); s = max(w, d) / 15.5; put(chunk_mesh(15.5, 15.5 * d / w if d / w != 1 else 15.5, seed, 0.0), (0, 0, 0), parent=root, s=(w / 15.5, w / 15.5, s * .8)); pr = []
    for k in range(bals):
        a = k * math.tau / bals + .5; x, y = math.cos(a) * w * .40, math.sin(a) * d * .40; z = h + (k % 2) * 3; put(balloon_mesh(seed * 3 + k), (x * 1.12, y * 1.12, z), (0, 0, k), R, root); pr += [((x + p, y + q, 0), (x * 1.12, y * 1.12, z)) for p, q in ((-1, -1), (1, -1), (0, 1.2))]
    ropes(pr, .09, root, name + '_r'); return root

def school(parent, loc=(0, 0, 0), rz=0):
    root = B.empty('School', loc, parent, (0, 0, rad(rz))); K.building('sch', 0, 0, 16, 8, 2, '#ff9a5c', '#fff4dc', '#3f8fe8', 'flat', 0).parent = root; b = join(cottage_objs(3, 1, 4, 4), 'SchTw'); put(b, (0, 1.5, 6.3), s=1, parent=root); T.cyl('sclk', .8, .8, .1, (0, 1.4, 11.5), M('TrimW', '#fffdf6', .5), seg=24, rot=(rad(90), 0, 0)).parent = root
    bl = T.cyl('sbell', .55, .2, .7, (0, 3.5, 13.0), M('Gold2', '#ffd23f', .3), seg=16); bl.parent = root; H['bell'] = bl
    bus = B.empty('Bus', (10.5, -2, 0), root, (0, 0, rad(20))); B.rbox('bus1', (2.4, 6.5, 2.1), (0, 0, 1.6), M('BusY', '#ffc21f', .35), bus, .2); [T.box(f'busw{k}{s}', (.06, .9, .75), (s * 1.2, -2.2 + k * 1.15, 2.0), win_mat()).__setattr__('parent', bus) for k in range(5) for s in (-1, 1)]; T.box('buss', (2.45, 6.55, .14), (0, 0, 1.2), M('BusK', '#33333f', .5)).parent = bus; [setattr(T.cyl(f'busq{a}{b}', .5, .5, .35, (a, b, .5), M('Tyre', '#222222'), seg=14, rot=(0, rad(90), 0)), 'parent', bus) for a in (-1.1, 1.1) for b in (-2, 2)]
    return root

def bridge(name, a, b, sag=1.6, w=1.7, parent=None):
    """Rope bridge a -> b (planks, rope rails with flags). Returns pos(t) = Vector on the planks, t 0..1."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; n = max(6, int(L / .42)); sd = Vector((-d.y, d.x, 0)).normalized(); pos = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); o = []; Wd = two('Plank', '#d99a5e', '#a86d3c', 2.0, .8); rz = math.atan2(d.y, d.x)
    for k in range(n + 1): p = pos(k / n); q = pos(min(1, k / n + .01)) - pos(max(0, k / n - .01)); o.append(T.box('p', (.34, w, .07), p, Wd, rot=(0, -math.atan2(q.z, q.xy.length), rz)))
    for s in (-1, 1):
        for h in (.95, .5): o.append(T.tube('r', [pos(k / 24) + sd * s * w / 2 + Vector((0, 0, h)) for k in range(25)], .035, M('Rope', '#e8c890', .9)))
        for k in range(0, n + 1, 4): p = pos(k / n) + sd * s * w / 2; o.append(T.cyl('v', .025, .025, .97, p + Vector((0, 0, .48)), M('Rope', '#e8c890', .9), seg=5))
    for k in range(2, n - 1, 3):
        for s in (-1, 1):
            p = pos(k / n) + sd * s * (w / 2 + .04) + Vector((0, 0, .93)); bm = bmesh.new(); e = d.normalized() * .19; vs = [bm.verts.new(p - e), bm.verts.new(p + e), bm.verts.new(p - Vector((0, 0, .38)))]; bm.faces.new(vs); o.append(T.mesh_obj('fl', bm, M(f'Flg{(k // 3) % 6}', PAL[(k // 3) % 6], .7)))
    put(join(o, name), (0, 0, 0), parent=parent); return pos

CITY = [(-26, 22, 4, 1), (27, 26, -3, 2), (-48, 50, -8, 3), (8, 58, 9, 4), (52, 60, 6, 5), (-20, 84, 14, 6), (33, 96, -10, 7), (-66, 98, 6, 8), (72, 110, 16, 9), (-42, 128, -14, 0), (12, 134, 20, 1), (54, 150, -4, 2), (-88, 160, 20, 3), (-10, 176, -8, 4), (96, 172, -14, 5), (36, 200, 26, 6), (-58, 206, 8, 7), (-120, 220, -10, 8), (80, 232, 10, 9), (6, 246, 2, 0), (130, 250, 24, 1), (-28, 280, 24, 2), (-94, 290, 30, 3), (52, 300, -12, 4)]
def city(F=60, extra=70, seed=5, wheel=True, sch=True, near=True, keep=()):
    """The flying city around my house (origin): houses, school island (-62, 34, 3), ferris wheel island (62, 78, -2), garden, far houses to the horizon. keep = [(x, y, r)] left empty."""
    r = random.Random(seed); fr = lambda x, y: all((x - a) ** 2 + (y - b) ** 2 > c * c for a, b, c in keep)
    for k, (x, y, z, i) in enumerate(CITY if near else []):
        if not fr(x, y) or (sch and (x + 62) ** 2 + (y - 34) ** 2 < 24 ** 2) or (wheel and (x - 62) ** 2 + (y - 78) ** 2 < 24 ** 2): continue
        bob(float_house(i, (x, y, z), 1.0, r.uniform(-28, 28)), F, k * 1.7)
    if sch and fr(-62, 34): e = island('SchI', (-62, 34, 3), 32, 28, 4, 8.5, 21, 0); school(e, (0, 2, 0), 12); bob(e, F, 1, .25, .5); H['school'] = e
    if wheel and fr(62, 78): e = island('WhI', (62, 78, -2), 34, 22, 4, 9, 34, 1); K.wheel('Wheel', (0, 0, 0), 11).parent = e; bob(e, F, 2, .25, .5); H['wheel'] = K.H['wheel']; H['cabins'] = K.H['cabins']
    k = 0
    while k < extra:
        y = 150 + 1100 * r.random() ** 1.5; x = r.uniform(-.62, .62) * (y + 120); z = r.uniform(-45, 60) * (.5 + y / 700)
        if fr(x, y): float_house(k, (x, y, z), r.uniform(.9, 1.2) * (1 + y / 1500), r.uniform(-50, 50), name=f'far{k}')
        k += 1

def spin_wheel(F, deg=18):
    A.key_obj(H['wheel'], 1, rot=(0, 0, 0)); A.key_obj(H['wheel'], F, rot=(0, deg, 0)); [(A.key_obj(c, 1, rot=(0, 0, 0)), A.key_obj(c, F, rot=(0, -deg, 0))) for c in H['cabins']]; A.linear([H['wheel']] + list(H['cabins']))

def lantern(name, loc, parent=None, c='#ffc45a', s=1.0, power=0.0, string=.4):
    """Paper lantern (glowing). power > 0 adds a real light. Returns the empty; children: glow ball 'name_g', light 'name_l'."""
    e = B.empty(name, loc, parent); T.sphere(name + '_g', .20 * s, (0, 0, 0), B.glow(f'Lan{c}', c, 1.9), (1, 1, 1.18), seg=14, ring=10).parent = e
    for z in (.22, -.22): T.cyl(f'{name}_c{z}', .09 * s, .09 * s, .05 * s, (0, 0, z * s), M('LanC', '#8a2f3f', .6), seg=10).parent = e
    if string: T.cyl(name + '_s', .012, .012, string, (0, 0, .24 * s + string / 2), M('Rope', '#e8c890', .9), seg=5).parent = e
    if power: light(name + '_l', (0, 0, 0), power, c, .2 * s, e)
    return e
def garland(a, b, n=9, sag=1.0, parent=None, name='gar', s=.8):
    a, b = Vector(a), Vector(b); P = [a.lerp(b, k / 16) - Vector((0, 0, sag * 4 * (k / 16) * (1 - k / 16))) for k in range(17)]; T.tube(name + '_w', P, .015, M('Rope', '#e8c890', .9), parent); return [lantern(f'{name}{k}', a.lerp(b, (k + .5) / n) - Vector((0, 0, sag * 4 * ((k + .5) / n) * (1 - (k + .5) / n) + .28 * s)), parent, ['#ffc45a', '#ff8a5a', '#ff7fa8', '#8fe8d8'][k % 4], s, 0, 0) for k in range(n)]

# ==================================================================================== ASH
def ash_deck(z=120.0, F=60, n=150, x=(-420, 420), y=(-120, 900), size=(34, 80), seed=4, mats=None, drift=(5, 0), hole=None):
    """Rolling ash-cloud ceiling / floor made of chunky puffs. hole = (x, y, r) kept open."""
    r = random.Random(seed); m = mats or puff_mat('AshDeck', '#2f2258', '#8a5aa8', None, .10); e = B.empty('Deck'); A.key_obj(e, 1, (0, 0, 0)); A.key_obj(e, F, (*drift, 0)); A.linear([e])
    for k in range(n):
        px, py = r.uniform(*x), r.uniform(*y)
        if hole and (px - hole[0]) ** 2 + (py - hole[1]) ** 2 < hole[2] ** 2: continue
        s = r.uniform(*size); put(puff_mesh(k, m), (px, py, z + r.uniform(-.25, .25) * s), (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 6)), (s, s, s * .62), e, f'ad{k}')
    return e

def black_snow(F=60, area=(-9, 9, -10, 14), z=(-3, 12), n=900, size=(.03, .075), fall=.10, seed=1, c='#17101f', wind=(.03, 0), parent=None):
    """Falling black ash flakes (thin crumbs). fall = metres per frame. Six layers with their own drift; flakes tumble by layer."""
    r = random.Random(seed); m = M('BlackSnow', c, .9, haze=False); H0 = z[1] - z[0]
    for g in range(6):
        bm = bmesh.new()
        for k in range(n // 6):
            p = Vector((r.uniform(area[0], area[1]), r.uniform(area[2], area[3]), r.uniform(z[0], z[1] + fall * F))); s = r.uniform(*size); q = Euler((r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))).to_matrix(); k_ = r.choice((5, 6)); a = [bm.verts.new(p + q @ Vector((math.cos(j * math.tau / k_) * s * r.uniform(.6, 1.2), math.sin(j * math.tau / k_) * s * r.uniform(.6, 1.2), 0))) for j in range(k_)]; bm.faces.new(a)
        o = T.mesh_obj(f'bs{g}', bm, m); v = fall * r.uniform(.8, 1.2)
        if parent: o.parent = parent
        for f in range(1, F + 7, 6): o.location = (wind[0] * f + .25 * math.sin(f * .13 + g), wind[1] * f + .2 * math.cos(f * .11 + g * 2), -v * f); o.keyframe_insert('location', frame=f)
        A.linear([o])

# ==================================================================================== CAST
def goggles(c, up=True):
    U = c.U; g = B.empty(f'{c.name}.gog', (0, 0, (1.04 if up else .74) * U), c.head, (rad(-22 if up else 0), 0, 0)); F = M('GogF', '#8a4a2a', .5); L_ = M('GogL', '#ffb84a', .08, .2)
    for s in (-1, 1): T.cyl(f'{c.name}gf{s}', .27 * U, .27 * U, .2 * U, (s * .30 * U, -.74 * U, 0), M('Gold2', '#ffd23f', .3), seg=18, rot=(rad(90), 0, 0)).parent = g; T.cyl(f'{c.name}gl{s}', .20 * U, .20 * U, .06 * U, (s * .30 * U, -.84 * U, 0), L_, seg=18, rot=(rad(90), 0, 0)).parent = g
    P = []; sq = lambda v, n: math.copysign(abs(v) ** n, v)   # strap hugs the SQUARE back hair (a round one sank in and showed as a brown "mouth" from behind)
    for x in range(28, 333, 8): a = rad(x); b = max(0, min(1, (x - 28) / 40, (332 - x) / 40)); P.append((sq(math.sin(a), 1 - .55 * b) * (.70 + .02 * b) * U, -sq(math.cos(a), 1 - .55 * b) * (.735 + (.02 if 90 < x < 270 else 0) * b) * U, -.24 * math.cos(a) * U * b))
    T.tube(f'{c.name}gs', P, .075 * U, F, g); c.gog = g; return g

def scarf(c, col='#ffd23f'):
    U = c.U; m = two(f'Scarf{col}', col, '#ffb02e', 8, .9); T.tube(f'{c.name}sc', [(math.cos(k * math.tau / 20) * .60 * U, math.sin(k * math.tau / 20) * .58 * U, 2.02 * U) for k in range(21)], .17 * U, m, c.pelvis); e = B.empty(f'{c.name}.tail', (.42 * U, .45 * U, 2.0 * U), c.pelvis, (rad(-20), 0, 0)); c.tail = e
    for k in range(4): B.rbox(f'{c.name}st{k}', (.34 * U, .10 * U, .40 * U), (0, .06 * U * k, -.22 * U - .38 * U * k), m, e, .03 * U)
    return e

def me(name='me'):
    """NARRATOR: teen 1.62 m, teal hoodie, dark-blue pants, white shoes, messy dark hair, brass goggles on the forehead, yellow scarf (c.tail flutters)."""
    c = B.Blocky(name, 1.62, shirt='#12b8aa', pants='#34408f', skin='#e8b98a', shoes='#ffffff', sleeves='#12b8aa', hair='#2f1c12', hair_style='messy'); U = c.U; O = M('HoodT', '#0c8f88', .7); B.rbox(name + 'pk', (1.2 * U, .1 * U, .55 * U), (0, -.53 * U, .45 * U), O, c.pelvis, .05 * U)
    goggles(c); scarf(c); return c
def kid(name='kid'):
    """Little sister, 1.12 m: pink overalls look, orange hair bun, own small goggles."""
    c = B.Blocky(name, 1.12, shirt='#ff5da2', pants='#7a3fd0', skin='#f2c9a0', shoes='#ffe066', sleeves='#fff4dc', hair='#d8622a', hair_style='bun'); goggles(c); return c
FOLK = [dict(shirt='#3f8fe8', pants='#6b4a3a', skin='#f2c9a0', shoes='#4a3a34', hair='#e8b84a', hair_style='quiff'), dict(shirt='#ff8a3d', pants='#2f7f86', skin='#8d5a3a', shoes='#ffffff', hair='#1e1410', hair_style='long'), dict(shirt='#5fcf62', pants='#3f55b8', skin='#f5d3b0', shoes='#ff4f6d', hair='#7a3a1d', hair_style='short'),
        dict(shirt='#ffe066', pants='#c9487f', skin='#c98d5e', shoes='#ffffff', hair='#2b1a10', hair_style='bun'), dict(shirt='#b48cff', pants='#ffffff', skin='#f2c9a0', shoes='#ff5d8f', hair='#c4512a', hair_style='long'), dict(shirt='#ff4f6d', pants='#2b3a67', skin='#b9794c', shoes='#ffffff', hair='#1b1512', hair_style='short'),
        dict(shirt='#f7f3e8', pants='#8a5a3a', skin='#f5d3b0', shoes='#6b4a3a', hair='#e2e2e2', hair_style='short', glasses='round'), dict(shirt='#18b8b0', pants='#ff7f3f', skin='#8d5a3a', shoes='#ffffff', hair='#241812', hair_style='messy')]
def folk(i, name=None, h=None):
    d = dict(FOLK[i % 8]); g = d.pop('glasses', None); return B.Blocky(name or f'folk{i}', h or [1.82, 1.70, 1.20, 1.72, 1.66, 1.86, 1.68, 1.28][i % 8], **d)
K.beach_folk = lambda i, name=None, h=None: folk(i, name, h)
def crowd(spots, seed=1, name='cr'): return K.crowd(spots, seed, name)
