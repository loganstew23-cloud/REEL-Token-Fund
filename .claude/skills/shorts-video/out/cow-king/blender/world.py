"""World for 'If a Cow Was Elected King of the Sky' (Roblox-style: pastel seaside town, sky full of hanging meadows, one colossal cow).   import world as W
Metres, Z up, keys in 12 fps units (rendered at 24 fps). W.Q = sky-fishing kit, W.P = shadow kit, W.S = stolen-sun kit, W.V = volcano kit, W.K = ocean kit: reuse their CODE, never their places.

START  s = W.setup(look, spp, pct) -> sets -> cast -> T.anim_setup(F) -> keys -> camera -> W.finish() -> A.render_block(...)
LOOK   'day' (1, 2, 3, 4, 5, 6, 15) | 'air' (7-11 and the plane high up) | 'gold' (12, 13, 14: late, warm). W.state(f, night=0..1) fades every look to the gold palette. W.sun(f, elev, azim) turns the sun (azim -34 = light goes to +Y).
AXES   A Blocky faces -Y at rot_z 0; to +X = 90; to +Y = 180.
SETS   W.town(F) street along Y (x = 0 middle, road |x| < 3.4 z 0, pavement to 5.2 z .14), pastel houses both sides from y = 3, beach at y 62, turquoise bay, green hills with little houses. MY house = coral, left, y 3..10: door at W.DOOR (faces +X), step in front. Camera belongs at y < 0 looking +Y.
       W.shopfront(F) supermarket wall along X at y = 2.6 facing -Y, fruit crates, awning, sliding door, pavement (3)
       W.granny_yard(F) hilltop lawn z 0, sea all round: porch house front at y = 5 facing -Y, table W.TABLE with dinner, empty chair W.CHAIR, white fence along x = 7.5 (goat stands behind it), free lawn y -8..-60 for the plane
       W.cabin(F) inside of the plane, aisle along Y (x = 0), seats face -Y: W.seat(row, col) = seat top (x, y, z) with row 0..7 (y grows), col 0..3 = window, aisle | aisle, window (x -2.65, -1.45, 1.45, 2.65); W.window_c(row, side) centre of a window (side -1 / 1)
       W.meadows(...) the sky full of hanging meadows; W.king_seat(loc, h) the king on his meadow
PARTS  m = W.meadow(loc, s, k, grass=1) white cloud below, lawn on top (s = half width); W.grass(m, f, v) 0 = plain cloud, 1 = meadow (green pours over it) | W.milk(F, box, dry=) milk rain + white rings | W.tufts(pts, F) real grass near the lens
KING   k = W.cow(h, loc, rz) colossal, sits facing -Y. k.root | k.head_to(f, nod, turn, tilt) | k.jaw_to(f, 0..1) moo | k.lids(f, 0..1) 1 = open, .72 = calm, 0 = shut | k.look(f, x, z) eyes -1..1 | k.ear(f, sd, a) | k.arm(f, sd, target=(x, y, z) world point of the hoof underside) or k.rest(f, sd) | k.eye['L'] eye object (its 'R' is at -X, screen left when he faces the camera) | k.live(F) slow breath, blinks, ear flicks
CAST   W.me() yellow shirt, navy trousers, high-top hair, white shoes with long green UNTIED LACES (c.shoes[sd] list of shoe objects) | W.shoe() free empty shoe | W.granny() W.neighbour() W.pilot() W.old_lady() W.baby()
       W.goat() W.chicken() = full Blocky rigs in animal shape (walk, act, at, plant, face, gaze all work; faces: smile / open / flat / sleep, mouth opens on open, grin, scream)
       W.folk(i) townsperson | W.crowd(spots, poses, faces) cheap copies [(x, y, z, rz)] | W.bow(c, f, loc, rz, deep=1) kneel and bow, soles on the ground
PROPS  W.plane(s) small fat jet, 22 m, nose at -Y (p.root, p.light green lamp mat key W.lamp(p, f, v)), W.clipboard() W.pen() W.cone() ice cream, W.cake() W.bowl() W.handbag() W.newspaper() W.dinner() W.fork(): every prop has its origin where the hand holds it; use BT.hold(c, prop, 'R', (0, 0, -1.1))
       W.face_light(loc, power) soft warm lamp near faces
"""
import bpy, bmesh, math, random, os, sys, importlib.util, types
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
import blocky_act as A
_sp = importlib.util.spec_from_file_location('skykit', os.path.join(HERE, '..', '..', 'sky-fishing', 'blender', 'world.py')); Q = importlib.util.module_from_spec(_sp); sys.modules['skykit'] = Q; _sp.loader.exec_module(Q)
P, S, V, K = Q.P, Q.S, Q.V, Q.K; rad = math.radians; M = B.mat; two, join, put, sm, n2 = K.two, K.join, K.put, K.sm, K.n2; NT, mk, light, st, state = V.NT, V.mk, V.light, S.st, S.state
sweep, fkey, _grid, _swayers, inst, lerp, sun, H, _P = Q.sweep, Q.fkey, Q._grid, Q._swayers, Q.inst, Q.lerp, Q.sun, V.H, V._P
face_light, finish, crowd = P.face_light, P.finish, P.crowd
SKINS = ['#7a4a2c', '#5a3420', '#9a6238', '#6b3f26', '#b57d4c', '#4a2c1c', '#8a5632', '#d9a878', '#70452a', '#a06a40']
_person0 = B.person
def _person(i, name=None, h=None, **kw):
    """Town people: many warm skin tones. Nobody but me wears yellow."""
    if (i * 4 + i // 7) % 9 == 2 and 'shirt' not in kw: kw = dict(kw, shirt='#ff7a5a', **({} if i % 7 in (0, 2, 4) else dict(sleeves='#ff7a5a')))
    return _person0(i, name, h, **dict(dict(skin=SKINS[(i * 3 + i // 5) % 10], hair=('#1c1310', '#2a1a14', '#140e0c')[i % 3]), **kw))
B.person = _person
def folk(i, name=None, h=None, **kw): return B.person(i, name, h, **kw)

# ==================================================================================== SKY
_GOLD = ('#3f7fd8', '#9cc0e8', '#ffdc9a', '#ffc890', '#c4c0e8', .80, (5.4, (1.0, .80, .52)), 26, -34, ('#ffdcb0', 200, 3600, .48), 0, '#fff0d0', .9)
P.PAL.update(cday=('#1f86e4', '#62c0f6', '#d6f2fb', '#c4ecf6', '#a8d0f4', .84, (5.8, (1.0, .93, .78)), 46, -34, ('#cdeffa', 220, 4200, .46), 0, '#ffffff', .7),
             cair=('#2a8cec', '#74c8f8', '#dcf4fc', '#a8e2f0', '#b4d4f6', .86, (5.6, (1.0, .92, .78)), 40, -34, ('#d4f0fb', 300, 5200, .46), 0, '#ffffff', .8), cgold=_GOLD)
P.LOOKS.update(day=('cday', 'cgold'), air=('cair', 'cgold'), gold=('cgold', 'cgold'))
def setup(look='day', spp=16, pct=100): s = P.setup(look, spp, pct); H['F'] = 60; return s

# ==================================================================================== MATERIALS
def ocol(g, ch='X'):
    n = g.N.new('ShaderNodeAttribute'); n.attribute_type = 'OBJECT'; n.attribute_name = 'color'; return g.xyz(n.outputs['Color'])[ch]
def lawn_cols(g, Q_, s): return g.mix(g.rng(g.noise(Q_, 1.1 * s, 4), .35, .65), g.mix(g.rng(g.noise(Q_, 9 * s, 3), .35, .65), '#46b83c', '#62cf44'), '#93e04e')
def flowers(g, c, Q_, s, amt=.16):
    v = g.N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 2.6 * s; g.L.new(Q_, v.inputs['Vector']); r = g.xyz(v.outputs['Color']); k = g.math('MULTIPLY', g.rng(v.outputs['Distance'], .20, .15), g.rng(r['Y'], 1 - amt, 1 - amt + .02)); return g.mix(k, c, g.ramp(r['X'], [(0, '#ffffff'), (.3, '#ff8ac0'), (.55, '#ffd83a'), (.8, '#ff6a5a')], 'CONSTANT'))
def cloud_mat():
    """White cloud; object colour R = how far the grass has poured over it from the top (0..1)."""
    if 'MeadowCloud' in B._M: return B._M['MeadowCloud']
    g = mk('MeadowCloud'); Q_ = g.tc.outputs['Object']; nz = g.xyz(g.g.outputs['Normal'])['Z']; v = ocol(g); e = g.math('MULTIPLY', g.math('SUBTRACT', g.noise(Q_, 3.2, 4), .5), .9)
    th = g.rng(v, 0, 1, 1.6, .02); k = g.rng(g.math('SUBTRACT', g.math('ADD', nz, e), th), 0, .07); c = g.mix(k, g.mix(g.rng(nz, -.9, .3), '#dfe8fb', '#ffffff'), flowers(g, lawn_cols(g, Q_, 2.2), Q_, 6.0, .10))
    g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .95; b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .04; g.L.new(g.math('MULTIPLY', g.noise(Q_, 14, 4), k), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def lawn_mat(name='LawnCap', s=.5):
    if name in B._M: return B._M[name]
    g = mk(name); Q_ = g.tc.outputs['Object']; g.L.new(flowers(g, lawn_cols(g, Q_, s * .3), Q_, s, .12), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .92; b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = .12 / s; g.L.new(g.noise(Q_, 7 * s, 5), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def sea_mat():
    if 'BaySea' in B._M: return B._M['BaySea']
    g = mk('BaySea'); p = g.p; Q_ = g.g.outputs['Position']; q = g.xyz(Q_); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .30; tm = g.val('SeaT', 0.0); d = ocol(g, 'X')
    c = g.mix(g.rng(g.noise(Q_, .007, 3, .4), .35, .65), '#0f9fc8', '#22c4d2'); y = g.math('ADD', q['Y'], g.math('MULTIPLY', g.math('SUBTRACT', g.noise(Q_, .03, 2), .5), 70)); near = g.math('MULTIPLY', d, g.rng(y, 230, 70)); c = g.mix(near, c, '#7df0dc'); foam = g.math('MULTIPLY', d, g.rng(g.math('ADD', q['Y'], g.math('MULTIPLY', g.math('SINE', g.math('ADD', g.math('MULTIPLY', q['X'], .22), g.math('MULTIPLY', tm, .5))), 1.6)), 81, 78)); c = g.mix(foam, c, '#ffffff'); c = g.mix(g.math('MULTIPLY', lw.outputs['Facing'], .35), c, '#c4fbf4')
    cb = g.N.new('ShaderNodeCombineXYZ'); g.L.new(q['X'], cb.inputs[0]); g.L.new(q['Y'], cb.inputs[1]); g.L.new(tm, cb.inputs[2]); h = g.math('ADD', g.noise(cb.outputs[0], .22, 3), g.math('MULTIPLY', g.noise(cb.outputs[0], 1.1, 3), .25)); b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = 1.0; b.inputs['Strength'].default_value = .45; g.L.new(h, b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal'])
    g.L.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .14; T.add_haze(g.N, g.L, p); return g.m
def sea(F=60, z=-2.2, bay=True):
    bm = bmesh.new(); L_ = 12000; bm.faces.new([bm.verts.new((x, y, z)) for x, y in ((-L_, -L_), (L_, -L_), (L_, L_), (-L_, L_))]); m = sea_mat(); o = T.mesh_obj('Sea', bm, m); o.color = (1.0 if bay else 0.0, 0, 0, 1)
    for f in (-1, F + 4): V.key_val(m, 'SeaT', f, f * .16)
    return o
def land_mat(name='Land', near=True):
    """Green hills, sand by the water, darker woods."""
    if name in B._M: return B._M[name]
    g = mk(name); Q_ = g.g.outputs['Position']; q = g.xyz(Q_); c = g.mix(g.rng(g.noise(Q_, .05, 4), .38, .62), '#4db848', '#86d450'); c = g.mix(g.rng(g.noise(Q_, .021, 4), .52, .60), c, '#2f9a52'); c = g.mix(g.rng(g.noise(Q_, 1.6, 4), .35, .7, 0, .3), c, '#b4e860')
    c = g.mix(g.rng(g.math('ADD', q['Z'], g.math('MULTIPLY', g.math('SUBTRACT', g.noise(Q_, .16, 3), .5), .9)), .02, -.28), c, g.mix(g.rng(g.noise(Q_, .9, 4), .35, .65), '#ffe9bc', '#f8d59a')); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .92; b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .25; g.L.new(g.noise(Q_, 2.0, 5), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m

# ==================================================================================== MEADOWS IN THE SKY
def meadow(loc, s=40.0, k=0, grass_=1.0, cap=True, n=9, F=None):
    """Hanging meadow, s = half width. Origin = middle of the lawn (z = lawn height)."""
    r = random.Random(k * 13 + 5); e = B.empty(f'Mdw{k}_{len(bpy.data.objects)}', loc); m = cloud_mat(); e['pf'] = 1; pf = []
    for j in range(n):
        a = j * 2.399 + k; q = .86 * math.sqrt((j + .3) / n); z = -.27 - .16 * (1 - q) - r.uniform(0, .08); o = put(S.puff(r.randrange(5), m), (math.cos(a) * q * s, math.sin(a) * q * s * .72, z * s), (0, 0, r.uniform(0, 6)), 1, e); o.scale = Vector((1.2, 1.1, .74)) * s * r.uniform(.33, .46) * (1.12 - .35 * q); o.color = (grass_, 0, 0, 1); pf.append(o)
    e_ = types.SimpleNamespace(root=e, puffs=pf, cap=None, s=s)
    if cap:
        key = f'P_cap{k % 3}'
        if key not in _P:
            bm = bmesh.new(); nr, na = 18, 220; c0 = bm.verts.new((0, 0, .05)); rg = []
            for i in range(1, nr + 1):
                t = i / nr; row = []
                for a_ in range(na):
                    a = a_ * math.tau / na; R = t * (1 + .10 * math.sin(3 * a + k) + .05 * math.sin(7 * a + 2 * k)); z = .05 * (1 - t * t) + .035 * n2(math.cos(a) * R, math.sin(a) * R, .35, k) - .13 * (max(0, t - .80) / .20) ** 1.5 * (1 + .55 * math.sin(a * 13 + k) + .30 * math.sin(a * 29 + 2 * k)); row.append(bm.verts.new((math.cos(a) * R, math.sin(a) * R * .76, z)))
                rg.append(row)
            [bm.faces.new((c0, rg[0][i], rg[0][(i + 1) % na])) for i in range(na)]; [bm.faces.new((p[i], q[i], q[(i + 1) % na], p[(i + 1) % na])) for p, q in zip(rg, rg[1:]) for i in range(na)]; _P[key] = join([T.mesh_obj(key, bm, lawn_mat('LawnCap', 9.0), smooth=True)], key); _P[key].shade_smooth()
        e_.cap = put(_P[key], (0, 0, -.02 * s), (0, 0, 0), 1, e); e_.cap.scale = (s, s, s) if grass_ > .5 else (.001,) * 3
    return e_
def grass(m, f, v):
    for o in m.puffs: o.color = (v, 0, 0, 1); o.keyframe_insert('color', frame=f)
    if m.cap: c = m.s * max(.001, sm(.25, 1, v)); m.cap.scale = (c, c, c); m.cap.keyframe_insert('scale', frame=f)
MEADOWS = [(-150, 420, 150, 46), (175, 520, 185, 60), (-330, 760, 235, 90), (300, 900, 290, 100), (-60, 1150, 330, 110), (520, 1300, 250, 120), (-620, 1300, 270, 130), (90, 1700, 330, 120), (-260, 2000, 280, 130), (640, 2100, 300, 150)]
def meadows(pts=MEADOWS, grass_=1.0, cows=0): return [meadow((x, y, z), s, k, grass_) for k, (x, y, z, s) in enumerate(pts)]
def king_seat(loc=(0, 235, 88), h=120.0, s=None, grass_=1.0): s = s or h * .60; return cow(h, loc), meadow((loc[0], loc[1] + h * .06, loc[2] + h * .02), s, 1, grass_, n=13)
def _tuft(k):
    r = random.Random(k + 40); bm = bmesh.new(); ms = [M('Tuft0', '#4fbf3e', .85), M('Tuft1', '#79d648', .85), M('Tuft2', '#a5e85c', .85)] + [M(f'TuftF{i}', c, .6) for i, c in enumerate(('#ffffff', '#ff7ab8', '#ffd22e'))]
    for i in range(46):
        x, y = r.gauss(0, .24), r.gauss(0, .24); a = r.uniform(0, 6.28); h = r.uniform(.12, .30); l = r.uniform(.02, .13); w = Vector((-math.sin(a), math.cos(a), 0)) * .014; b0 = Vector((x, y, 0)); mid = b0 + Vector((math.cos(a) * l * .35, math.sin(a) * l * .35, h * .6)); t = b0 + Vector((math.cos(a) * l, math.sin(a) * l, h)); v = [bm.verts.new(q) for q in (b0 - w, b0 + w, mid + w * .8, mid - w * .8, t)]; [setattr(f, 'material_index', i % 3) for f in (bm.faces.new((v[0], v[1], v[2], v[3])), bm.faces.new((v[3], v[2], v[4])))]
    if k:
        for i in range(3):
            x, y, h = r.gauss(0, .2), r.gauss(0, .2), r.uniform(.24, .34); c = Vector((x, y, h)); w = Vector((.006, 0, 0)); bm.faces.new([bm.verts.new(q) for q in (Vector((x, y, 0)) - w, Vector((x, y, 0)) + w, c + w, c - w)])
            for j in range(6): a = j * 1.0472; d, u = Vector((math.cos(a), math.sin(a), .25)), Vector((-math.sin(a), math.cos(a), 0)); bm.faces.new([bm.verts.new(q) for q in (c, c + d * .03 - u * .02, c + d * .065, c + d * .03 + u * .02)]).material_index = 2 + k
    me = bpy.data.meshes.new(f'tuft{k}'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; return me
def tufts(pts, F=60, s=1.0, seed=1):
    """Real swaying grass + flowers at pts [(x, y, z)]."""
    if 'tuftC' not in H: H['tuftC'] = _swayers('tuft', [_tuft(k) for k in range(4)], F, .06, 26)
    r = random.Random(seed); [inst(H['tuftC'][r.choice((0, 0, 1, 2, 3))], p, r.uniform(0, 6.28), s * r.uniform(.8, 1.4)) for p in pts]

# ==================================================================================== THE KING
FUR, FUR2, CREAM = '#8a4a22', '#74391a', '#f6e4c6'
def fur_mat(name='CowFur', a=FUR, b=FUR2, belly=False):
    if name in B._M: return B._M[name]
    g = mk(name); Q_ = g.tc.outputs['Object']; q = g.xyz(Q_); mp = g.N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .22); g.L.new(Q_, mp.inputs['Vector']); st_ = g.noise(mp.outputs[0], 26, 4); c = g.mix(g.rng(g.noise(Q_, .9, 3), .35, .65), a, b); c = g.mix(g.rng(st_, .35, .7, 0, .35), c, B.LK.mixc(a, '#ffb070', .35))
    if belly:
        w = g.math('MULTIPLY', g.math('SUBTRACT', g.noise(Q_, 1.3, 3), .5), .55); e = g.math('ADD', g.math('ADD', g.math('POWER', g.math('ABSOLUTE', g.math('DIVIDE', q['X'], 1.55)), 2), g.math('POWER', g.math('ABSOLUTE', g.math('DIVIDE', g.math('SUBTRACT', q['Z'], 2.9), 2.5)), 2)), w); k = g.math('MULTIPLY', g.rng(e, 1.03, .97), g.rng(q['Y'], .1, -.1)); c = g.mix(k, c, g.mix(g.rng(st_, .35, .7), CREAM, '#ead2aa'))
    g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .85; b_ = g.N.new('ShaderNodeBump'); b_.inputs['Strength'].default_value = .35; b_.inputs['Distance'].default_value = .03; g.L.new(st_, b_.inputs['Height']); g.L.new(b_.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def eye_mat(name='CowEye', c=('#f0a24a', '#a35a22', '#4a2210'), pup=(1.45, .27), ir=.80):
    """Eye on a unit sphere looking to -Y (object space): fibres, dark rim, sideways pupil."""
    if name in B._M: return B._M[name]
    g = mk(name); q = g.xyz(g.tc.outputs['Object']); R = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Z'], q['Z']))); an = g.math('ARCTAN2', q['Z'], q['X']); cb = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('MULTIPLY', g.math('COSINE', an), 9), cb.inputs[0]); g.L.new(g.math('MULTIPLY', g.math('SINE', an), 9), cb.inputs[1]); g.L.new(g.math('MULTIPLY', R, 1.6), cb.inputs[2]); fi = g.noise(cb.outputs[0], 1.3, 4)
    x = g.ramp(g.math('ADD', R, g.math('MULTIPLY', g.math('SUBTRACT', fi, .5), .34)), [(.24, c[0]), (.50, c[1]), (.74, c[2])], 'EASE'); pr = g.math('SQRT', g.math('ADD', g.math('POWER', g.math('ABSOLUTE', g.math('DIVIDE', q['X'], pup[0])), 2), g.math('MULTIPLY', q['Z'], q['Z']))); x = g.mix(g.rng(pr, pup[1] + .02, pup[1] - .02), x, '#0a0506'); x = g.mix(g.rng(R, ir - .06, ir), x, '#24100a'); w = g.math('MAXIMUM', g.rng(R, ir + .01, ir + .05), g.rng(q['Y'], -.05, .05)); x = g.mix(w, x, '#fbf3ea')
    g.L.new(x, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .06; g.p.inputs['Coat Weight'].default_value = .8; T.add_haze(g.N, g.L, g.p); return g.m
def _half(name, r, m, up=1, seg=36, ring=14, cut=0.0):
    bm = bmesh.new(); rg = [[bm.verts.new((math.cos(a) * math.cos(b) * r, math.sin(a) * math.cos(b) * r, up * math.sin(b) * r)) for a in [i * math.tau / seg for i in range(seg)]] for b in [cut + (math.pi / 2 - .001 - cut) * j / ring for j in range(ring + 1)]]
    [bm.faces.new((p[i], p[(i + 1) % seg], q[(i + 1) % seg], q[i])) for p, q in zip(rg, rg[1:]) for i in range(seg)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj(name, bm, m, smooth=True); return o
def crown(R=.95, h=.95, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    G = M('CrownG', '#ffb41c', .28, .8); e = B.empty('Crown', loc, parent, rot); bm = bmesh.new(); n = 80; lo, hi = [], []
    for sgn, rr in ((0, R), (1, R - .09)):
        for z0 in (0, 1): (lo if z0 == 0 else hi).append([bm.verts.new((math.cos(a) * rr * (1 + .10 * z0), math.sin(a) * rr * (1 + .10 * z0), 0 if z0 == 0 else h * (.45 + .55 * abs(1 - 2 * ((i / n * 8) % 1))))) for i, a in [(i, i * math.tau / n) for i in range(n)]])
    for i in range(n): j = (i + 1) % n; bm.faces.new((lo[0][i], lo[0][j], hi[0][j], hi[0][i])); bm.faces.new((lo[1][j], lo[1][i], hi[1][i], hi[1][j])); bm.faces.new((hi[0][i], hi[0][j], hi[1][j], hi[1][i])); bm.faces.new((lo[0][j], lo[0][i], lo[1][i], lo[1][j]))
    T.mesh_obj('crn', bm, G).parent = e
    for z in (.05, .30): bpy.ops.mesh.primitive_torus_add(major_radius=R * (1.0 + .10 * z), minor_radius=.055, major_segments=64, minor_segments=10, location=(0, 0, z * h)); o = bpy.context.object; o.data.materials.append(G); o.data.shade_smooth(); o.parent = e
    for k in range(8): a = (k + .0) * math.tau / 8; o = T.sphere('jw', .10, (math.cos(a) * R * 1.10, math.sin(a) * R * 1.10, h * 1.04), G, seg=16, ring=10); o.parent = e; o = T.sphere('jw', .105, (math.cos(a + .39) * R * 1.03, math.sin(a + .39) * R * 1.03, h * .19), M(f'Jewel{k % 3}', ('#e8264a', '#18b8c8', '#3fbf4a')[k % 3], .1), (1, 1, 1.25), 16, 10); o.parent = e
    T.sphere('vel', R * .92, (0, 0, h * .15), M('Velvet', '#c8203c', .8), (1, 1, .62), 32, 16).parent = e; return e
def cow(h=120.0, loc=(0, 0, 0), rz=0.0, name='King'):
    """10 units tall sitting (crown top about 10), scaled to h metres."""
    c = types.SimpleNamespace(name=name, h=h, eye={}, gl=[], lid={}, ears={}, sh={}, el={}); s = h / 10; c.s = s; c.root = B.empty(name, loc, None, (0, 0, rad(rz))); c.root.scale = (s,) * 3; F_, Fb, Cr = fur_mat(), fur_mat('CowBody', belly=True), fur_mat('CowCream', CREAM, '#ecd4ac'); Pk = two('CowPink', '#f2b8a4', '#e8a08e', 2.0, .6); Hf = two('CowHoof', '#4a3a36', '#33282a', 2.0, .4); In = M('CowIn', '#e88a86', .7); Dk = M('CowDark', '#3a1a18', .7)
    body = B.empty(name + '.body', (0, 0, 0), c.root); c.body = body
    def ell(nm, p, r, m, par=body, sg=(48, 28)): o = T.sphere(name + nm, 1.0, p, m, r, *sg); o.parent = par; return o
    o = T.sphere(name + 'bd', 1.0, (0, 0, 0), Fb, seg=72, ring=44)                       # pear body in world units so the belly patch lines up
    for v in o.data.vertices: z = v.co.z; w = 1.0 + .16 * max(0, -z) - .30 * max(0, z) ** 1.4; v.co = Vector((v.co.x * 2.75 * w, v.co.y * 2.35 * w + .55 - .45 * z, 2.95 + z * 2.95))
    o.parent = body
    for sx in (1, -1):
        ell('th', (sx * 2.35, -.25, 1.25), (1.15, 1.75, 1.28), F_); sweep(name + 'hl', [(sx * 2.45, -1.1, .72), (sx * 2.55, -2.2, .66), (sx * 2.6, -2.9, .66)], [.72, .60, .56], F_, 24, body); sweep(name + 'hs', [(sx * 2.59, -2.72, .66), (sx * 2.62, -3.15, .67)], [.60, .60], Cr, 24, body)
        for d in (-.27, .27): B.rbox(name + 'hh', (.52, .55, 1.12), (sx * 2.62 + d, -3.35, .72), Hf, body, .20, seg=5)
        sd = 'L' if sx > 0 else 'R'; sh = B.empty(f'{name}.sh{sd}', (sx * 1.62, -1.25, 4.25), body); el = B.empty(f'{name}.el{sd}', (0, 0, -1.75), sh); c.sh[sd], c.el[sd] = sh, el
        sweep(name + 'ua', [(0, .25, .35), (0, .05, -.4), (0, 0, -1.1), (0, 0, -1.8)], [.62, .80, .66, .52], F_, 28, sh); ell('es', (0, 0, 0), (.53, .53, .53), F_, el, (28, 18)); ell('sc', (0, .10, .05), (.80, .86, .95), F_, sh); sweep(name + 'la', [(0, 0, 0), (0, 0, -.75)], [.52, .46], F_, 28, el); sweep(name + 'ls', [(0, 0, -.70), (0, 0, -1.30)], [.47, .52], Cr, 28, el)
        for d in (-.25, .25): B.rbox(name + 'hf', (.50, 1.02, .46), (d, -.10, -1.45), Hf, el, .18, seg=5)
    sweep(name + 'tl', [(1.2, 2.2, .7), (2.6, 2.5, .5), (3.7, 1.9, .45), (4.2, .9, .42), (4.05, .2, .42)], [.24, .20, .17, .15, .14], F_, 14, body); ell('tt', (3.95, -.25, .45), (.42, .72, .40), fur_mat('CowTuft', '#54290f', '#431f0b'))
    N_ = B.empty(name + '.neck', (0, -.55, 5.15), body); c.neck = N_; sweep(name + 'nk', [(0, .35, -.5), (0, .10, .3), (0, -.20, 1.1)], [1.50, 1.25, 1.10], F_, 36, N_); G = B.empty(name + '.head', (0, -.45, .55), N_); c.head = G
    B.rbox(name + 'sk', (2.55, 2.25, 2.50), (0, -.25, 1.25), F_, G, .72, seg=10); B.rbox(name + 'bl', (.78, 2.32, 2.0), (0, -.27, 1.42), Cr, G, .36, seg=8); B.rbox(name + 'mz', (2.30, 1.45, 1.18), (0, -1.55, .62), Pk, G, .50, seg=10); ell('br', (0, -1.05, 1.02), (1.0, .85, .62), Cr, G)
    J = B.empty(name + '.jaw', (0, -.75, .22), G); c.jaw = J; B.rbox(name + 'jw', (1.90, 1.55, .52), (0, -.68, -.14), Pk, J, .24, seg=7); B.rbox(name + 'mi', (1.62, 1.36, .12), (0, -.66, .11), Dk, J, .05); B.rbox(name + 'tg', (.95, 1.15, .18), (0, -.70, .17), In, J, .08, seg=4); B.rbox(name + 'mu', (1.45, 1.1, .06), (0, -1.40, .055), Dk, G, .02)
    [T.box(name + 'tt', (.20, .10, .17), (-.36 + k * .24, -1.30, .24), M('CowTooth', '#fff8ea', .3), .03).__setattr__('parent', J) for k in range(4)]
    E = eye_mat(); Ld = fur_mat('CowLid', '#7c4220', '#6b3518'); Ls = M('CowLash', '#24110a', .6)
    for sx in (1, -1):
        sd = 'L' if sx > 0 else 'R'; [ell('ns', (sx * .56, -2.23, .78), (.20, .11, .14), Dk, G, (20, 12))]; er = B.empty(f'{name}.e{sd}', (sx * .80, -1.16, 1.62), G, (0, 0, rad(sx * 14))); er.scale = (.47,) * 3; e = T.sphere(f'{name}.eye{sd}', 1.0, (0, 0, 0), E, (1, 1, 1), 64, 40); e.parent = er; c.eye[sd] = e
        g1, g2 = T.sphere(name + 'g1', .15, (-.26, -.93, .34), M('CowGlint', '#ffffff', .2, emit=1.2, haze=False), (1.15, .4, 1), 20, 12), T.sphere(name + 'g2', .07, (.30, -.955, -.24), M('CowGlint', '#ffffff', .2, emit=1.2, haze=False), (1, .4, 1), 14, 8); g1.parent = er; g2.parent = er; c.gl += [(g1, tuple(g1.scale)), (g2, tuple(g2.scale))]
        up, lo = _half(name + 'lu', 1.10, Ld), _half(name + 'll', 1.08, Ld, -1); up.parent = er; lo.parent = er; lo.rotation_euler = (rad(47), 0, 0); c.lid[sd] = up; er['x'] = 1
        for k in range(9): a = rad(-90 + (k - 4) * 15); d = Vector((math.cos(a), math.sin(a), 0)); L_ = .34 - .012 * abs(k - 4); sweep(name + 'ls', [d * 1.08, d * (1.10 + L_ * .6) + Vector((0, 0, .06)), d * (1.10 + L_ * .9) + Vector((0, 0, .24))], [.050, .036, .008], Ls, 7, up)
        ea = B.empty(f'{name}.ear{sd}', (sx * 1.15, .05, 1.75), G, (0, rad(sx * 16), 0)); c.ears[sd] = ea; ell('er', (sx * .72, 0, 0), (.88, .24, .42), F_, ea, (32, 18)); ell('ei', (sx * .74, -.13, 0), (.66, .16, .28), In, ea, (28, 14))
        sweep(name + 'hn', [(sx * .95, 0, 2.15), (sx * 1.35, -.02, 2.45), (sx * 1.62, -.10, 2.85), (sx * 1.60, -.18, 3.25)], [.24, .21, .14, .03], two('CowHorn', '#fff0d4', '#e2c398', 2, .5), 20, G)
    for k in range(9): x = -.62 + .155 * k; ell('tf', (x, -.98 - .10 * math.cos(x * 2), 2.34 - .10 * abs(x)), (.20, .30, .34), fur_mat('CowTuft', '#54290f', '#431f0b'), G, (16, 10))
    c.crown = crown(.98, .98, G, (0, -.05, 2.38), (rad(4), 0, 0))
    def lids(f=None, v=.72):
        for u in c.lid.values(): fk(u, f, (rad(lerp(51, -50, v)), 0, 0))
        for g_, sc in c.gl:
            k_ = max(.001, sm(.40, .60, v)); g_.scale = [q * k_ for q in sc]
            if f is not None: g_.keyframe_insert('scale', frame=f)
    def fk(o, f, r):
        o.rotation_euler = r
        if f is not None: o.keyframe_insert('rotation_euler', frame=f)
    def arm(f, sd, target, side=.35):
        bpy.context.view_layer.update(); sh, el = c.sh[sd], c.el[sd]; t = sh.parent.matrix_world.inverted() @ Vector(target) - sh.location; a, b = 1.75, 1.62; D = min(t.length, (a + b) * .999); d = t.normalized(); sx = 1 if sd == 'L' else -1; pole = Vector((sx * side, .9, -.5)); pole = (pole - d * pole.dot(d)).normalized(); ca = (a * a + D * D - b * b) / (2 * a * D); d1 = d * ca + pole * math.sqrt(max(0, 1 - ca * ca)); d2 = (d * D - d1 * a).normalized(); X = d1.cross(d2).normalized() if d1.cross(d2).length > 1e-4 else Vector((1, 0, 0)); Z = -d1; Y = Z.cross(X)
        sh.rotation_euler = Matrix((X, Y, Z)).transposed().to_euler('XYZ', sh.rotation_euler); b_ = math.atan2(d2.dot(Y), -d2.dot(Z)); el.rotation_euler = (b_, 0, 0); [f is not None and o.keyframe_insert('rotation_euler', frame=f) for o in (sh, el)]
    def rest(f=None, sd='L'): bpy.context.view_layer.update(); arm(f, sd, c.root.matrix_world @ Vector(((1 if sd == 'L' else -1) * 1.15, -2.95, .25)))
    c.lids, c.arm, c.rest = lids, arm, rest; c.jaw_to = lambda f, v: fk(J, f, (rad(26 * v), 0, 0)); c.head_to = lambda f, nod=0, turn=0, tilt=0: fk(N_, f, (rad(nod), rad(tilt), rad(turn))); c.look = lambda f, x=0, z=0: [fk(e, f, (rad(-24 * z), 0, rad(26 * x))) for e in c.eye.values()]; c.ear = lambda f, sd, a: fk(c.ears[sd], f, (0, rad((1 if sd == 'L' else -1) * (16 + a)), 0))
    def live(F, blinks=(), v=.72, breath=.012):
        for f in range(-2, F + 8, 6): w = math.sin(f / 34 * math.tau); fkey(body, f, scale=(1 + breath * .5 * w, 1 + breath * w, 1 + breath * .6 * w))
        lids(-2, v)
        for b in blinks: lids(b - 2, v); lids(b, 0); lids(b + 1, 0); lids(b + 4, v)
        for sd, f0 in (('L', 14), ('R', 37)):
            for f in range(f0, F + 4, 46): [c.ear(f + d, sd, a) for d, a in ((0, 0), (2, -14), (4, 6), (6, 0))]
    c.live = live; lids(); rest(None, 'L'); rest(None, 'R'); return c

# ==================================================================================== TOWN
PAST = ['#ff8f7a', '#5fd0c0', '#ffc4d4', '#8fd8f4', '#fff0c4', '#b8e88a', '#ffb27a', '#c8b4f4']; ROOFS = ['#d8483c', '#2f9aa8', '#e8743a', '#3f7fc8']
def box(n, sz, p, m, rot=(0, 0, 0)): return T.box(n, sz, p, m, rot=rot)
def _win(o, x, y, z, sh, w=1.0, h=1.25):
    Wh = M('TrimW', '#fffaf0', .55); G = M('HGlass', '#6fc4ea', .10, .1); o += [box('wf', (w + .24, .12, h + .24), (x, y, z), Wh), box('wg', (w, .14, h), (x, y - .012, z), G), box('wm', (.06, .16, h), (x, y - .015, z), Wh), box('wm', (w, .16, .06), (x, y - .015, z), Wh), box('ws', (w + .4, .24, .09), (x, y - .07, z - h / 2 - .14), Wh)]
    for s in (-1, 1): o += [box('sh', (.46, .08, h + .16), (x + s * (w / 2 + .36), y - .03, z), sh)] + [box('sl', (.36, .05, .06), (x + s * (w / 2 + .36), y - .085, z - h / 2 + .14 + j * .16), sh, (rad(24), 0, 0)) for j in range(int((h - .1) / .16))]
def casa(k=0, wide=7.0, deep=7.5, fl=None, wall=None, roof=None, shut=None, veranda=True):
    """Seaside house mesh, front wall y = 0 facing -Y, verandah in front to y = -2, base z 0."""
    fl = fl or (2 if k % 3 else 1); wall = wall or PAST[k % 8]; roof = roof or ROOFS[(k * 3 + k // 4) % 4]; shut = shut or ('#2f8fa0', '#e8574a', '#3f9a5a', '#ff9a3c', '#4a6fd0')[k % 5]; key = f'P_casa{wall}{roof}{shut}{fl}{wide}{veranda}'
    if key in _P: return _P[key]
    Wm, Wh, Rf, Sh, Fl = two('Wall' + wall, wall, B.LK.mixc(wall, '#ffffff', .16), .9, .8), M('TrimW', '#fffaf0', .55), M('Rf' + roof, roof, .6), M('Shut' + shut, shut, .6), two('Porch', '#d8b48a', '#c49c70', 2, .7); H_ = 3.1; o = [box('b', (wide, deep, fl * H_ + .3), (0, deep / 2, (fl * H_ + .3) / 2), Wm), box('bs', (wide + .16, deep + .16, .34), (0, deep / 2, .17), Fl)]
    o += [box('cn', (.26, .26, fl * H_ + .3), (s * wide / 2, .0, (fl * H_ + .3) / 2), Wh) for s in (-1, 1)] + [box('bd', (wide + .1, .1, .18), (0, -.02, H_ * f + .3), Wh) for f in range(1, fl + 1)]
    nx = 3 if wide >= 6.5 else 2
    for f in range(fl):
        for i in range(nx):
            x = -wide / 2 + wide / nx * (i + .5)
            if f == 0 and i == nx // 2: o += [box('df', (1.36, .14, 2.45), (x, 0, 1.5), Wh), box('d', (1.12, .18, 2.3), (x, 0, 1.45), Sh), box('dk', (.8, .2, .8), (x, -.005, 2.0), M('HGlass', '#6fc4ea', .1, .1)), T.sphere('kn', .06, (x + .42, -.12, 1.35), M('CrownG', '#ffb41c', .28, .8), seg=10, ring=8)]
            else: _win(o, x, -.03, f * H_ + 1.85, Sh)
        for yy in (2.2, 5.2):
            for s in (-1, 1): o += [box('sw', (.12, 1.2, 1.4), (s * wide / 2, yy, f * H_ + 1.85), Wh), box('swg', (.15, .96, 1.16), (s * wide / 2, yy, f * H_ + 1.85), M('HGlass', '#6fc4ea', .1, .1)), box('sws', (.17, .4, 1.4), (s * wide / 2, yy - .8, f * H_ + 1.85), Sh), box('sws', (.17, .4, 1.4), (s * wide / 2, yy + .8, f * H_ + 1.85), Sh)]
    zt = fl * H_ + .3; ov = .55; bm = bmesh.new(); rid = 1.9 if k % 2 else 2.3; a = [bm.verts.new(p) for p in ((-wide / 2 - ov, -ov, zt - .05), (wide / 2 + ov, -ov, zt - .05), (wide / 2 + ov, deep + ov, zt - .05), (-wide / 2 - ov, deep + ov, zt - .05))]; q = min(wide, deep) / 2 - .4; r1, r2 = [bm.verts.new(p) for p in ((-max(.05, wide / 2 - q), deep / 2, zt + rid), (max(.05, wide / 2 - q), deep / 2, zt + rid))]; [bm.faces.new(f) for f in ((a[0], a[1], r2, r1), (a[1], a[2], r2), (a[2], a[3], r1, r2), (a[3], a[0], r1), a[::-1])]; o.append(T.mesh_obj('rf', bm, Rf)); o += [box('fa', (wide + 2 * ov + .08, .10, .22), (0, -ov, zt - .08), Wh), box('fa', (.10, deep + 2 * ov, .22), (wide / 2 + ov, deep / 2, zt - .08), Wh), box('fa', (.10, deep + 2 * ov, .22), (-wide / 2 - ov, deep / 2, zt - .08), Wh)]
    for j in range(1, 7): t = j / 7; o.append(box('rl', (wide + 2 * ov - 2 * t * (q + ov), .05, .05), (0, -ov + t * (deep / 2 + ov), zt - .05 + t * (rid + .05) + .02), M('RfL' + roof, B.LK.mixc(roof, '#400a10', .25), .6)))
    if veranda:
        dv = 2.0; o += [box('vf', (wide + .1, dv, .34), (0, -dv / 2, .17), Fl), box('vr', (wide + .5, dv + .35, .12), (0, -dv / 2 - .1, H_ - .06), Rf, (rad(9), 0, 0)), box('st', (1.7, .4, .17), (0, -dv - .2, .085), Fl)]; n = 5
        for i in range(n):
            x = -wide / 2 + .15 + (wide - .3) * i / (n - 1); o.append(box('ps', (.15, .15, H_ - .6), (x, -dv + .12, .3 + (H_ - .6) / 2), Wh)); [o.append(box('br', (.42, .07, .09), (x + s * .19, -dv + .12, H_ - .62), Wh, (0, rad(s * 45), 0))) for s in (-1, 1) if 0 <= i + s < n]
        o.append(box('tb', (wide, .12, .16), (0, -dv + .12, H_ - .36), Wh)); [o.append(T.cyl('dr', .10, .02, .16, (-wide / 2 + .3 + j * .32, -dv - .22, H_ - .36), Wh, seg=6)) for j in range(int((wide - .5) / .32) + 1)]
        for i in (0, 1, n - 3, n - 2):
            x0, x1 = [-wide / 2 + .15 + (wide - .3) * j / (n - 1) for j in (i, i + 1)]; o += [box('ra', (x1 - x0, .09, .08), ((x0 + x1) / 2, -dv + .12, 1.18), Wh)] + [box('rb', (.055, .055, .8), (x0 + (x1 - x0) * (j + .5) / 5, -dv + .12, .76), Wh) for j in range(5)]
    _P[key] = join(o, key); return _P[key]
def palm(loc, h=8.0, seed=0, lean=8): return K.palm('Palm', loc, h, seed, lean)
def bush(loc, s=1.0, k=0):
    """Flowering bush: pink, red or orange blossoms."""
    key = f'P_bush{k % 4}'
    if key not in _P:
        r = random.Random(k % 4 + 9); G = two(f'BushG{k % 2}', ('#2f9a48', '#3fae3c')[k % 2], ('#5cc850', '#7ad84a')[k % 2], 5, .85); C = M(f'BushF{k % 4}', ('#ff4f8f', '#ff3f3a', '#ff8a2a', '#ffffff')[k % 4], .6); Y = M('BushY', '#ffd83a', .6); o = []
        for j in range(7): p = Vector((r.uniform(-.55, .55), r.uniform(-.35, .35), r.uniform(.28, .62))); o.append(put(S.puff(j % 5, G), p, (0, 0, j), r.uniform(.30, .44)))
        for j in range(34):
            d = Vector((r.gauss(0, 1), r.gauss(-.3, 1), abs(r.gauss(0, .8)) + .1)).normalized(); p = Vector((d.x * .92, d.y * .70, .42 + d.z * .58)); q = [T.sphere('pt', .06, p + (d.orthogonal() * math.cos(a) + d.cross(d.orthogonal()) * math.sin(a)) * .055, C, (1, 1, .6), 6, 5) for a in (0, 1.257, 2.513, 3.77, 5.03)]; o += q + [T.sphere('py', .035, p + d * .03, Y, seg=6, ring=5)]
        _P[key] = join(o, key); _P[key].shade_smooth()
    return put(_P[key], loc, (0, 0, k * 1.3), s)
def car(loc, rz=0, c='#ff5a6a', s=1.0):
    key = f'P_car{c}'
    if key not in _P:
        Mc, W_, G, Ty, Cr = M('CarP' + c, c, .22), M('CarW', '#fff6e8', .3), M('CarG', '#8fd8f4', .06, .2), M('Tyre', '#2a2a30', .8), M('Chrome', '#e8eef4', .15, .9); o = [B.rbox('b', (1.86, 4.1, .62), (0, 0, .70), Mc, None, .24, seg=6), B.rbox('b2', (1.9, 3.9, .16), (0, 0, .62), W_, None, .06), B.rbox('c', (1.60, 2.0, .72), (0, .25, 1.28), G, None, .24, seg=5), B.rbox('r', (1.56, 1.75, .14), (0, .28, 1.62), W_, None, .06, seg=4), B.rbox('bp', (1.9, .16, .2), (0, -2.05, .48), Cr, None, .07), B.rbox('bp', (1.9, .16, .2), (0, 2.05, .48), Cr, None, .07)] + [T.sphere('hl', .17, (x, -2.0, .80), M('HLamp', '#fffbe0', .1), (1, .5, 1), 16, 10) for x in (-.62, .62)] + [T.cyl('w', .36, .36, .26, (x, y, .36), Ty, seg=24, rot=(0, rad(90), 0)) for x in (-.86, .86) for y in (-1.25, 1.25)] + [T.cyl('wc', .19, .19, .28, (x, y, .36), Cr, seg=18, rot=(0, rad(90), 0)) for x in (-.86, .86) for y in (-1.25, 1.25)]; _P[key] = join(o, key)
    return put(_P[key], loc, (0, 0, rad(rz)), s)
def tz(x, y):
    """Ground of the bay: town strip flat, beach at y 62..85, green arms of hills left and right."""
    shore = sm(60, 90, y) * (1 - sm(26, 60, abs(x) - .12 * max(0, y - 60) * -1)); hill = (6 + 60 * n2(x, y, 120.0, 3.0) ** 2 + 46 * sm(40, 190, abs(x))) * sm(17, 95, abs(x) + .25 * max(0, -y)); arm = 1 - sm(150, 420 + 120 * n2(x, 0, 160.0, 5.0), y); z = hill * arm - 5.5 * shore - 9 * (1 - arm); return z - .02
def land(h=tz, x=(-520, 520), y=(-160, 620), name='LandO', fine=1.0, keep=lambda x, y: True):
    def ax(a, b, lo, hi):
        v = [a]
        while v[-1] < b: q = v[-1]; d = 0 if lo <= q <= hi else min(abs(q - lo), abs(q - hi)); v.append(q + fine * (2.0 + d * .035))
        return v
    return _grid(name, ax(*x, -60, 60), ax(*y, -30, 130), h, land_mat())
def hill_trees(h, n=260, x=(-330, 330), y=(-60, 420), seed=3, clear=lambda x, y: abs(x) < 26 and y < 95, zmin=1.0):
    r = random.Random(seed); G = [two(f'Crown{i}', a, b, 1.2, .9) for i, (a, b) in enumerate((('#2f9a48', '#55c24a'), ('#3fae48', '#86d650'), ('#23884a', '#43b450')))]; Tr = M('TrunkH', '#8a5c3a', .9); k = 0
    if 'P_htree0' not in _P:
        for i in range(3): _P[f'P_htree{i}'] = join([T.cyl('t', .32, .22, 3.4, (0, 0, 1.6), Tr, seg=8)] + [put(S.puff(i + j, G[i]), (math.cos(j * 2.1) * 1.1, math.sin(j * 2.1) * 1.1, 4.0 + j * .55), (0, 0, j), 1.75 - .15 * j) for j in range(4)], f'P_htree{i}'); _P[f'P_htree{i}'].shade_smooth()
    while k < n:
        a, b = r.uniform(*x), r.uniform(*y); z = h(a, b); k += 1
        if z < zmin or clear(a, b): continue
        if r.random() < .28: palm((a, b, z - .3), r.uniform(8, 12), r.randrange(99), r.uniform(2, 14))
        else: s = r.uniform(.9, 1.9); put(_P[f'P_htree{r.randrange(3)}'], (a, b, z - .3), (0, 0, r.uniform(0, 6)), s)
def hill_houses(h, n=46, x=(-260, 260), y=(20, 330), seed=8, clear=lambda x, y: abs(x) < 34, zr=(2, 48)):
    r = random.Random(seed); k = t = 0
    while k < n and t < 900:
        t += 1; a, b = r.uniform(*x), r.uniform(*y); z = h(a, b)
        if not zr[0] < z < zr[1] or clear(a, b): continue
        put(casa(r.randrange(8), veranda=False), (a, b, z - 1.0), (0, 0, rad(-90 if a < 0 else 90) * r.uniform(.4, 1.0)), 1.25); k += 1
def isles():
    for k, (x, y, w, h) in enumerate(((-900, 2300, 700, 230), (700, 2700, 900, 300), (-100, 3600, 1300, 380), (1700, 2000, 500, 170), (-2100, 2600, 800, 260))): o = T.sphere('Isle', 1.0, (x, y, -30), two('IsleG', '#4fae62', '#3a9a68', .004, .95), (w, w * .5, h), 48, 24); [setattr(v, 'co', v.co * (1 + .22 * n2(v.co.x * 9, v.co.y * 9, 2.0, k))) for v in o.data.vertices]
def street_mat(): return BT.tex_mat('BayStreet', '#efd0a4', '#e6c294', '#d0a678', scale=1.9, bw=1.3, rh=.7, msize=.03, rough=.88)
def pave_mat(): return BT.tex_mat('BayPave', '#fbeedb', '#f6e2ca', '#dcc4a6', scale=1.0, bw=1.0, rh=1.0, msize=.018, offset=0, rough=.85)
def kerb(x, y0, y1):
    a, b = [T.box('kb', (.22, 1.0, .18), (0, 0, 0), m, .03) for m in (M('KerbW', '#fffaf0', .6), M('KerbT', '#28b4b4', .6))]; o = []
    for m in (a, b): m.data.use_fake_user = True
    for k in range(int(y1 - y0)): o.append(put((a, b)[k % 2].data, (x, y0 + k + .5, .09)))
    [bpy.data.objects.remove(q) for q in (a, b)]; return put(join(o, 'Kerb'), (0, 0, 0))
def bunting(a, b, n=16, sag=.7, z=0):
    a, b = Vector(a), Vector(b); pt = lambda t: a.lerp(b, t) - Vector((0, 0, 4 * sag * t * (1 - t))); o = [T.tube('bl', [pt(i / 14) for i in range(15)], .015, M('BuntL', '#fffaf0', .7))]
    for k in range(n):
        p = pt((k + .5) / n); d = (b - a).normalized() * .17; bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in (p - d, p + d, p + Vector((0, .04, -.36)))]); o.append(T.mesh_obj('bf', bm, M(f'Bunt{k % 5}', ('#ff5a7a', '#28b8c0', '#fffaf0', '#ff9a3c', '#5cc850')[k % 5], .8)))
    return put(join(o, 'Bunt'), (0, 0, 0))
DOOR = Vector((-4.2, 5.2, .34)); MYX = -4.2
def town(F=60, my_house=True, trees=True, cars=True, y1=58, hills=True):
    """Street to the sea. My coral house: left, front wall at x = -4.2, y 1.7..8.7, door middle y 5.2, step top z .34."""
    box('St', (6.8, y1 + 34, .1), (0, (y1 - 34) / 2, -.05), street_mat()); r = random.Random(4)
    for s in (-1, 1): box('Pv', (2.6, y1 + 34, .16), (s * 4.7, (y1 - 34) / 2, .06), pave_mat()); kerb(s * 3.45, -34, y1); box('Yd', (15, y1 + 34, .1), (s * 13.4, (y1 - 34) / 2, .02), lawn_mat('YardLawn', 1.0))
    if hills: land(); sea(F); isles(); hill_trees(tz, 330 if trees else 60); hill_houses(tz)
    for s in (-1, 1):
        y = 13.5 if s < 0 else 4.0; k = 1 if s < 0 else 4
        while y < y1 - 5:
            w = (7.0, 6.0, 8.0)[k % 3]; put(casa(k, w), (s * 8.0, y + w / 2, .05), (0, 0, rad(90 if s < 0 else -90))); y += w + 1.9; palm((s * 7.2, y - .95, 0), r.uniform(7, 10), k, 8) if k % 2 else [bush((s * (6.4 + .9 * j), y - 1, .05), r.uniform(.9, 1.3), k + j) for j in range(2)]; k += 1
    if my_house:
        put(casa(0, 7.0, 7.5, 2, '#ff8f7a', '#2f9aa8', '#1fa8a0', veranda=False), (MYX, 5.2, .05), (0, 0, rad(90))); B.rbox('Step', (1.0, 1.9, .30), (MYX + .5, 5.2, .19), two('Porch', '#d8b48a', '#c49c70', 2, .7), None, .04); box('Hood', (1.1, 1.9, .10), (MYX + .5, 5.2, 3.0), M('Rf#2f9aa8', '#2f9aa8', .6), (0, rad(14), 0))
        for y in (3.9, 6.5): T.cyl('pot', .24, .32, .48, (MYX + .45, y, .38), M('PotC', '#e86a4a', .8), seg=18); bush((MYX + .45, y, .52), .62, 0 if y < 5 else 1)
    for k in range(9): y = 6 + k * 6; bush((3.95 if k % 2 else -3.95, y + 5, .13), .62, k)
    for k in range(4): bunting((-6.0, 14 + 11 * k, 5.6), (6.0, 15 + 11 * k, 5.9))
    if cars: car((2.35, 19, 0), 180, '#2fb8c8'); car((-2.35, 33, 0), 0, '#ff8a5a'); car((2.35, 41, 0), 180, '#fff0dc')
    for k in range(5): palm((-22 + 11 * k + (3 if k == 2 else 0), 61 + (k % 2) * 3, -.3), 9 + k % 3, k * 3, 12)
    for k, (x, y, c) in enumerate(((-7, 74, '#ff5a6a'), (3, 78, '#28b4b4'), (12, 73, '#ffffff'))): put(_dory(c), (x, y, tz(x, y) + .1), (rad(-4), rad(6), rad(20 * k - 25)), 1.2)
def _dory(c):
    key = 'P_dory' + c
    if key not in _P: _P[key] = join([K.hull('Dory', 5.4, 1.9, .95, c, '#fffaf0', '#ff9a3c')], key)
    return _P[key]

# ==================================================================================== SHOP
def fruit(kind, p, s=1.0, r=random):
    if kind == 'mango': return [T.sphere('f', .11 * s, p, two('Mango', '#ffb52a', '#ff6a3a', 5, .35), (1, .85, 1.25), 14, 10)]
    if kind == 'orange': return [T.sphere('f', .10 * s, p, M('Orange', '#ff8a1e', .4), seg=14, ring=10)]
    if kind == 'lime': return [T.sphere('f', .08 * s, p, M('Lime', '#6fd03a', .35), seg=12, ring=8)]
    if kind == 'coco': return [T.sphere('f', .16 * s, p, two('CocoG', '#5cb83c', '#3f9a3a', 4, .5), (1, 1, 1.12), 16, 12)]
    if kind == 'pine': return [T.sphere('f', .14 * s, p, two('Pine', '#f0a82a', '#c8782a', 16, .7), (1, 1, 1.4), 14, 12)] + [T.cyl('l', .035, .002, .26, Vector(p) + Vector((math.cos(a) * .05, math.sin(a) * .05, .28)), M('PineL', '#3fae48', .6), seg=5, rot=(math.sin(a) * .5, -math.cos(a) * -.5, 0)) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]
    if kind == 'banana': return [sweep('f', [Vector(p) + Vector((-.13, .03 * j, .06)), Vector(p) + Vector((0, .03 * j, 0)), Vector(p) + Vector((.13, .03 * j, .07))], [.018, .035, .014], M('Bana', '#ffdc3a', .45), 8) for j in range(-2, 3)]
def crate(kind, loc, rz=0, tilt=22):
    key = 'P_crate' + kind
    if key not in _P:
        r = random.Random(len(kind)); Wd = two('CrateW', '#d8a468', '#c08a50', 4, .8); o = [box('c', (1.0, .7, .05), (0, 0, .03), Wd)] + [box('c', (1.0, .04, .11), (0, y, .10 + .13 * j), Wd) for y in (-.35, .35) for j in range(2)] + [box('c', (.04, .7, .11), (x, 0, .10 + .13 * j), Wd) for x in (-.5, .5) for j in range(2)]; n = dict(mango=(5, 4), orange=(5, 4), lime=(6, 5), coco=(3, 2), pine=(4, 2), banana=(3, 3))[kind]
        for lay_ in range(2):
            for i in range(n[0] - lay_):
                for j in range(n[1] - lay_): o += fruit(kind, (-.42 + (.84 * (i + .5 + .5 * lay_)) / n[0] + r.uniform(-.01, .01), -.28 + .56 * (j + .5 + .5 * lay_) / n[1], .20 + .13 * lay_), 1.0, r)
        _P[key] = join(o, key); _P[key].shade_smooth(); _P[key].set_sharp_from_angle(angle=rad(40))
    return put(_P[key], loc, (rad(tilt), 0, rad(rz)))
def shopfront(F=60, W_=16.0, y=2.6):
    """Supermarket front along X. Doorway at x -1.3..1.3 (glass doors H['doors'] slide). Free pavement y -6..1.4."""
    box('Gr', (60, 9.6, .16), (0, -2.0, -.08), pave_mat()); box('Rd', (60, 10, .1), (0, -11.8, -.15), street_mat()); Wh, Wl, Gl, Tq = M('TrimW', '#fffaf0', .55), two('ShopW', '#ff9f8a', '#ffae9a', .8, .8), M('ShopGl', '#a8e4f4', .04, .15), M('ShopT', '#1fa8a0', .5)
    for x0, x1 in ((-W_ / 2, -7.2), (-1.75, -1.35), (1.35, 1.75), (7.2, W_ / 2)): box('w', (x1 - x0, .4, 3.4), ((x0 + x1) / 2, y + .2, 1.7), Wl)
    box('wt', (W_, .4, 2.4), (0, y + .2, 4.55), Wl); box('ct', (W_ + .3, .7, .3), (0, y + .15, 5.85), Wh); box('ct', (W_ + .1, .5, .14), (0, y + .15, 3.42), Wh); [box('wb', (5.45, .4, .55), (s * 4.475, y + .2, .275), Tq) for s in (-1, 1)]
    r = random.Random(3); back = y + 3.2; box('fl', (W_, 3.4, .1), (0, y + 1.9, .0), M('ShopF', '#fff2dc', .3)); box('bk', (W_, .2, 3.4), (0, back, 1.7), M('ShopB', '#fff4d8', .8)); box('cl', (W_, 3.4, .1), (0, y + 1.9, 3.4), Wh); light('ShopL', (-3.6, y + 1.3, 3.0), 120, '#fff0d0', .5); light('ShopL', (3.6, y + 1.3, 3.0), 120, '#fff0d0', .5)
    o = []
    for lv in range(4):
        z = .5 + lv * .72; o.append(box('sh', (W_ - 1, .55, .06), (0, back - .4, z), Wh)); x = -W_ / 2 + .8
        while x < W_ / 2 - .8: k = r.randrange(9); c = M(f'Good{k}', ('#ff4f5e', '#ff9a2a', '#ffd23a', '#3fbf5a', '#28b4c8', '#4a6fe0', '#c85ad8', '#fffaf0', '#ff7ab8')[k], .4); w = r.uniform(.16, .30); h = r.uniform(.26, .55); o.append(T.cyl('g', w / 2, w / 2, h, (x, back - .45, z + h / 2 + .03), c, seg=14) if k % 2 else box('g', (w, .3, h), (x, back - .45, z + h / 2 + .03), c)); o.append(box('gl', (w * .7, .31, h * .3), (x, back - .46, z + h * .5), Wh)); x += w + .05
    put(join(o, 'Shelves'), (0, 0, 0))
    for s in (-1, 1):
        box('gw', (5.4, .05, 2.85), (s * 4.475, y + .1, 1.98), Gl).visible_shadow = False; [box('gm', (.08, .14, 2.85), (s * 4.475 + x, y + .08, 1.98), Wh) for x in (-2.7, -.9, .9, 2.7)]
    d = []
    for s in (-1, 1): e = B.empty('SDoor', (s * .67, y + .1, 0)); d.append(e); [setattr(q, 'parent', e) for q in (box('dg', (1.26, .05, 2.9), (0, 0, 1.55), Gl), box('df', (.09, .1, 3.0), (-.62, 0, 1.55), Tq), box('df', (.09, .1, 3.0), (.62, 0, 1.55), Tq), box('df', (1.3, .1, .12), (0, 0, .12), Tq), box('df', (1.3, .1, .12), (0, 0, 3.05), Tq))]
    Gl.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .22; H['doors'] = d; n = 26; o = [box('aw', (W_ / n, 1.9, .06), (-W_ / 2 + W_ / n * (k + .5), y - .85, 3.55), (Tq, Wh)[k % 2], (rad(20), 0, 0)) for k in range(n)] + [T.cyl('as', W_ / n / 2, W_ / n / 2, .05, (-W_ / 2 + W_ / n * (k + .5), y - 1.74, 3.22), (Tq, Wh)[k % 2], seg=16, rot=(rad(90), 0, 0)) for k in range(n)]; put(join(o, 'Awn'), (0, 0, 0))
    sg = B.empty('Sign', (0, y - .05, 4.75)); [setattr(q, 'parent', sg) for q in (T.cyl('sb', .85, .85, .14, (0, 0, 0), Wh, seg=40, rot=(rad(90), 0, 0)), T.sphere('sm', .50, (0, -.10, -.05), two('Mango', '#ffb52a', '#ff6a3a', 5, .35), (1, .35, 1.2), 28, 20), T.sphere('sl', .22, (.28, -.12, .55), M('PineL', '#3fae48', .6), (1.5, .3, .6), 16, 10))]
    for k, kd in enumerate(('mango', 'banana', 'pine', 'orange', 'coco', 'lime')): x = (-6.4, -5.2, -4.0, 3.4, 4.6, 5.8)[k]; box('cs', (1.1, .8, .55), (x, y - .75, .27), two('CrateW', '#d8a468', '#c08a50', 4, .8)); crate(kd, (x, y - .85, .66)); crate(('orange', 'lime', 'mango', 'coco', 'banana', 'pine')[k], (x, y - .22, 1.08), tilt=30); box('cs', (1.1, .5, .95), (x, y - .2, .47), two('CrateW', '#d8a468', '#c08a50', 4, .8))
    for s in (-1, 1): palm((s * 9.4, .6, 0), 9.5, s + 2, 8); [bush((s * (8.8 + 1.1 * j), y - .2, 0), 1.1, j) for j in range(3)]; put(casa(2 + s, 7), (s * 14.0, y + 1.8, 0))
    return d

# ==================================================================================== GRANNY'S YARD
TABLE, CHAIR = Vector((0, .6, 0)), Vector((-1.25, .1, 0))
def gz(x, y): d = math.hypot(x * .95, (y + 22) * .8); return -.03 + (-14 * sm(62, 130, d + 10 * n2(x, y, 40.0, 2.0)) + 60 * sm(150, 330, d) * max(0, n2(x, y, 190.0, 9.0) + .35) * 1.4)
def dinner(parent=None, loc=(0, 0, 0)):
    """Sunday table: roast chicken, rice and peas, plantain, jug, plates. Origin = floor under the table (top z .80)."""
    e = B.empty('Dinner', loc, parent); Wd, Cl, Wh = two('TabW', '#b87a48', '#a0683a', 3, .6), M('Cloth', '#fffaf0', .85), M('Plate', '#ffffff', .15); a = [B.rbox('cl', (2.5, 1.35, .07), (0, 0, .78), Cl, None, .03)] + [box('lg', (.10, .10, .76), (sx * 1.08, sy * .52, .38), Wd) for sx in (-1, 1) for sy in (-1, 1)] + [box('ck', (.10, 1.36, .30), (x, 0, .66), M('ClothR', '#ff5a5a', .85)) for x in (-1.2, 1.2)] + [box('cv', (2.46, .012, .26), (0, s * .678, .68), Cl) for s in (-1, 1)] + [box('cs', (.10, .016, .26), (-1.05 + k * .3, s * .68, .68), M('ClothR', '#ff5a5a', .85)) for k in range(8) for s in (-1, 1)]
    Sk = two('Roast', '#c8752a', '#a8541a', 7, .32); a += [T.cyl('pl', .40, .46, .045, (0, .10, .84), M('PlateB', '#28b4b4', .2), seg=36), T.sphere('ch', .23, (0, .10, 1.00), Sk, (1.0, 1.25, .80), 26, 18)] + [q for s in (-1, 1) for q in (T.sphere('tg', .105, (s * .17, -.04, 1.00), Sk, (.8, 1.5, .9), 16, 12), T.cyl('bn', .028, .03, .16, (s * .13, -.26, 1.05), Wh, seg=10, rot=(rad(70), 0, 0)), T.sphere('bk', .042, (s * .13, -.34, 1.08), Wh, seg=10, ring=8), T.sphere('wn', .08, (s * .23, .18, 1.03), Sk, (.6, 1.4, .8), 12, 8))] + [T.sphere('lf', .07, (math.cos(t) * .34, .10 + math.sin(t) * .34, .875), M('Leaf', '#4fbf3e', .7), (1.2, .8, .3), 10, 6) for t in [i * .63 for i in range(10)]]
    r = random.Random(5); a += [T.cyl('bw', .25, .16, .15, (.72, .22, .88), M('BowlO', '#ff9a3c', .25), seg=30), T.sphere('rc', .235, (.72, .22, .95), two('Rice', '#fff2d4', '#e8d0a4', 30, .9), (1, 1, .42), 24, 12)] + [T.sphere('pe', .020, (.72 + r.uniform(-.17, .17), .22 + r.uniform(-.17, .17), 1.03), M('Peas', '#8a2f2a', .5), seg=8, ring=6) for _ in range(26)] + [T.cyl('pw', .25, .28, .03, (-.70, .24, .835), Wh, seg=30)] + [T.sphere('pt', .085, (-.70 + math.cos(t) * .13 * (j % 3), .24 + math.sin(t) * .13 * (j % 3), .87 + .022 * (j // 4)), two('Plant', '#f0a02a', '#c8701a', 9, .4), (1.35, .8, .30), 12, 8) for j, t in enumerate([i * 2.4 for i in range(11)])] + [T.cyl('jg', .11, .13, .30, (.36, .42, .97), M('Sorrel', '#d01f48', .08), seg=22), sweep('jh', [(.47, .42, 1.06), (.56, .42, 1.02), (.56, .42, .92), (.48, .42, .88)], .016, Wh, 8)]
    for x, y in ((-.62, -.36), (.62, -.36)): a += [T.cyl('dp', .19, .22, .025, (x, y, .83), Wh, seg=30), T.cyl('dq', .13, .13, .012, (x, y, .845), M('PlateP', '#ffc4d4', .2), seg=26), T.cyl('gl', .055, .045, .14, (x + .32, y + .08, .885), M('Sorrel', '#d01f48', .08), seg=16)]
    q = put(join(a, 'DinnerM'), (0, 0, 0)); q.parent = e; q.data.set_sharp_from_angle(angle=rad(40)); return e
def chair(loc, rz=0, c='#28b4b4', parent=None):
    """Wooden chair, seat top z .50, back at +Y (you sit facing -Y)."""
    key = 'P_chair' + c
    if key not in _P: m = two('Chr' + c, c, B.LK.mixc(c, '#ffffff', .2), 3, .6); o = [B.rbox('s', (.86, .72, .09), (0, 0, .455), m, None, .03)] + [box('l', (.08, .08, .45), (x, y, .22), m) for x in (-.36, .36) for y in (-.29, .29)] + [box('p', (.08, .08, .80), (x, .32, .85), m) for x in (-.38, .38)] + [box('r', (.72, .05, .14), (0, .32, z), m) for z in (.78, .98, 1.18)]; _P[key] = join(o, key)
    return put(_P[key], loc, (0, 0, rad(rz)), 1, parent)
def granny_yard(F=60, dinner_=True, trees=True):
    land(gz, (-420, 420), (-430, 330), 'YardLand'); sea(F, -3.2, False); isles(); hill_trees(gz, 330, (-330, 330), (-330, 300), 5, lambda x, y: abs(x) < 34 and -74 < y < 24, .2)
    for k in range(5): o = T.sphere('IsleB', 1.0, (-1500 + 800 * k, -2300 - 300 * (k % 2), -30), two('IsleG', '#4fae62', '#3a9a68', .004, .95), (460, 240, 150 + 60 * (k % 3)), 40, 20)
    put(casa(5, 9.0, 7.5, 1, '#7ed8cc', '#e8574a', '#ff7a5a'), (0, 7.0, 0)); chair((-3.1, 5.9, .34), 12, '#ff9a3c'); [bush((x, 4.55, 0), .85, k) for k, x in enumerate((-4.6, -3.4, -2.2, 2.2, 3.4, 4.6))]
    for a, b in (((7.5, -10), (7.5, 9)), ((-9.5, -10), (-9.5, 9))): fence(a, b)
    tr = B.empty('Mango', (-6.2, 3.2, 0)); sweep('tr', [(0, 0, 0), (.1, 0, 1.5), (-.1, .1, 3.2)], [.42, .30, .24], M('TrunkH', '#8a5c3a', .9), 14, tr); r = random.Random(2)
    for j in range(9): a = j * 2.4; put(S.puff(j, two('Crown0', '#2f9a48', '#55c24a', 1.2, .9)), (math.cos(a) * 1.5 * (j % 3) * .55, math.sin(a) * 1.5 * (j % 3) * .55, 4.0 + .35 * (j % 4)), (0, 0, j), 1.35, tr)
    for j in range(22): a, q = r.uniform(0, 6.28), r.uniform(1.3, 2.3); o = fruit('mango', (math.cos(a) * q, math.sin(a) * q, r.uniform(3.1, 4.6)), 1.3)[0]; o.parent = tr
    tufts([(x, y, 0) for x, y in [(r.uniform(-9, 7.3), r.uniform(-9, 4.2)) for _ in range(420)] if abs(x) > 2.1 or y < -1.6], F)
    if dinner_: dinner(None, TABLE); chair(CHAIR + Vector((0, -.95 + .5, 0)), 180); chair((.0 + 1.25, -.35, 0), 180, '#ff7a5a')
    palm((9.6, 8, 0), 9, 3); palm((-11, -3, 0), 10, 5); [put(casa(k, veranda=False), (x, y, gz(x, y) - .5), (0, 0, rad(a))) for k, (x, y, a) in enumerate(((26, 14, -40), (-27, 16, 40), (38, -4, -70), (-40, -6, 70)))]
def fence(a, b, h=1.05, c='#fffaf0'):
    a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b - a).length; m = M('Fence' + c, c, .6); o = []
    for k in range(int(L / .34) + 1): o += [B.rbox('p', (.20, .06, h), (k * .34, 0, h / 2), m, None, .03), T.cyl('t', .14, .0, .16, (k * .34, 0, h + .06), m, seg=4, rot=(0, 0, rad(45)))]
    o += [box('r', (L, .05, .10), (L / 2, .05, z), m) for z in (.30, h - .25)]; d = b - a; return put(join(o, 'Fence'), a, (0, 0, math.atan2(d.y, d.x)))

# ==================================================================================== PLANE
def plane(s=1.0, name='Plane'):
    """Fat friendly jet, 22 m long, nose at -Y, belly z about -2.1, wheels touch z = -3.1. Origin = middle of the body."""
    e = B.empty(name); e.scale = (s,) * 3; W_, C_, T_, Gl, Me = M('PlW', '#fffdf6', .28), M('PlC', '#ff5f6e', .3), M('PlT', '#19b4b8', .3), M('PlG', '#2a5a8a', .08, .3), M('PlM', '#dfe6ee', .25, .7); pr = [(-11, .05), (-10.7, .75), (-10.0, 1.35), (-9.0, 1.80), (-7.5, 2.08), (-6, 2.15), (5, 2.15), (7.4, 1.75), (9.4, 1.05), (10.6, .45), (10.9, .10)]; o = [sweep('fu', [(0, y, max(0, y - 5) * .16) for y, _ in pr], [q for _, q in pr], W_, 48)]
    for z0, z1, m in ((-.62, -.30, T_), (-1.02, -.70, C_)):                 # stripes along the sides
        for sd in (-1, 1):
            bm = bmesh.new(); row = []
            for i in range(27): y = -8.6 + 16.2 * i / 26; R = next(a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(pr, pr[1:]) if a[0] <= y <= b[0]) + .025; up = max(0, y - 5) * .16; k = R / 2.175; row.append([bm.verts.new((sd * math.sqrt(max(.001, R * R - (z * k) ** 2)), y, z * k + up)) for z in (z0, (z0 + z1) / 2, z1)])
            [bm.faces.new((p[j], q[j], q[j + 1], p[j + 1])) for p, q in zip(row, row[1:]) for j in (0, 1)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o.append(T.mesh_obj('sp', bm, m, smooth=True))
    for sd in (-1, 1):
        for k in range(9): o += [T.sphere('wf', .42, (sd * 2.02, -5.6 + 1.32 * k, .55), W_, (.35, 1, 1.18), 20, 14), T.sphere('wg', .33, (sd * 2.10, -5.6 + 1.32 * k, .55), Gl, (.35, 1, 1.18), 20, 14)]
        bm = bmesh.new(); p = [(sd * 1.6, -2.6), (sd * 10.6, 1.9), (sd * 10.6, 3.5), (sd * 1.6, 2.4)]; a, b = [bm.verts.new((x, y, -.95 + abs(x) * .10 + .16 * (1 if abs(x) < 3 else .4))) for x, y in p], [bm.verts.new((x, y, -.95 + abs(x) * .10 - .16 * (1 if abs(x) < 3 else .4))) for x, y in p]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i], b[i], b[(i + 1) % 4], a[(i + 1) % 4])) for i in range(4)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o.append(T.mesh_obj('wi', bm, W_)); o += [B.rbox('wt', (.18, 1.7, 1.0), (sd * 10.6, 2.8, .55), C_, None, .08), sweep('en', [(sd * 4.6, -2.9, -1.35), (sd * 4.6, -2.4, -1.35), (sd * 4.6, .3, -1.35), (sd * 4.6, 1.2, -1.35)], [.78, .92, .80, .45], T_, 28), T.cyl('eh', .68, .68, .1, (sd * 4.6, -2.92, -1.35), M('PlD', '#2a3444', .5), seg=28, rot=(rad(90), 0, 0)), T.sphere('ec', .26, (sd * 4.6, -2.95, -1.35), Me, (1, 1.2, 1), 16, 10)]
        o.append(B.rbox('ht', (3.4, 1.3, .16), (sd * 2.2, 9.6, 1.1), W_, None, .06, (0, rad(-sd * 5), rad(sd * 14)))); o += [T.cyl('wh', .42, .42, .34, (sd * 1.25, 1.4, -2.68), M('Tyre', '#2a2a30', .8), seg=22, rot=(0, rad(90), 0)), T.cyl('ax', .10, .10, .9, (sd * 1.25, 1.4, -2.2), Me, seg=10)]
    o += [T.cyl('wh', .36, .36, .3, (0, -7.4, -2.74), M('Tyre', '#2a2a30', .8), seg=22, rot=(0, rad(90), 0)), T.cyl('ax', .09, .09, 1.0, (0, -7.4, -2.2), Me, seg=10)]; bm = bmesh.new(); p = [(6.6, 1.3), (9.4, 5.6), (11.1, 5.6), (10.6, 1.0)]; a, b = [bm.verts.new((.14, y, z)) for y, z in p], [bm.verts.new((-.14, y, z)) for y, z in p]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i], b[i], b[(i + 1) % 4], a[(i + 1) % 4])) for i in range(4)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o.append(T.mesh_obj('tl', bm, C_))
    for sd in (-1, 1): o += [T.sphere('pt', .40, (sd * .17, 9.75 + math.sin(a) * .5, 3.8 + math.cos(a) * .5), W_, (.12, .8, .8), 14, 8) for a in [i * 1.2566 for i in range(5)]] + [T.sphere('pc', .26, (sd * .20, 9.75, 3.8), M('PlY', '#ffb52e', .4), (.3, 1, 1), 14, 8)]
    for x in (-.62, .62): o.append(B.rbox('ck', (1.10, .9, .55), (x, -9.35, .98), Gl, None, .18, (rad(-38), 0, rad(-14 if x > 0 else 14)), 5))
    o += [sweep('sm', [(-.75, -10.25, -.42), (-.38, -10.62, -.66), (0, -10.72, -.74), (.38, -10.62, -.66), (.75, -10.25, -.42)], .055, M('PlD', '#2a3444', .5), 8)]
    b_ = put(join(o, 'PlaneM'), (0, 0, 0), (0, 0, 0), 1, e); b_.data.set_sharp_from_angle(angle=rad(38)); g = mk(name + 'Lamp'); v = g.val('On', 0.0); em = g.N.new('ShaderNodeEmission'); g.L.new(g.mix(v, '#5a2a2a', '#3dff6a'), em.inputs['Color']); g.L.new(g.rng(v, 0, 1, T.gain() * .4, T.gain() * 2.2), em.inputs['Strength']); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); l = T.sphere(name + 'li', .62, (0, -1.0, 2.55), g.m, (1, 1, .9), 24, 16); l.parent = e; T.cyl(name + 'lb', .70, .78, .3, (0, -1.0, 2.14), Me, seg=24).parent = e
    return types.SimpleNamespace(root=e, lampmat=g.m, light=l, s=s)
def lamp(p, f, v): V.key_val(p.lampmat, 'On', f, v)
ROW0, PITCH = 1.2, 1.75
SX = (-2.65, -1.38, 1.38, 2.65)
def seat(row, col): return Vector((SX[col], ROW0 + PITCH * row, .56))
def window_c(row, side): return Vector((side * 3.45, ROW0 + PITCH * row - .55, 1.62))
def cabin(F=60, rows=8, front=-4.2, open_front=True):
    """Inside of the plane, floor z 0, aisle |x| < .72 wide enough for one person. Real window holes: the sky, meadows and king outside are the real ones."""
    y1 = ROW0 + PITCH * rows + .8; L = y1 - front; W_, Cr, Tq, Co, Fr = two('CabW', '#fff6e4', '#fdeed4', .5, .6), M('CabC', '#ffe3c4', .7), M('CabT', '#19a8b0', .7), two('SeatC', '#ff7468', '#ff8478', 6, .85), M('TrimW', '#fffaf0', .55); T.box('fl', (6.9, L, .1), (0, (front + y1) / 2, -.05), two('CabF', '#2f8fae', '#2a84a4', 30, .95)); box('ai', (1.05, L, .012), (0, (front + y1) / 2, .007), two('CabA', '#ffb05a', '#ffa44a', 30, .95)); o = []; w, hh = .92, 1.16; ys = [ROW0 + PITCH * r_ - .55 for r_ in range(-3, rows)]; ys = [y for y in ys if y - w / 2 > front]
    for s in (-1, 1):
        X = s * 3.45; o += [box('w', (.12, L, 1.62 - hh / 2), (X, (front + y1) / 2, (1.62 - hh / 2) / 2), W_), box('w', (.12, L, 2.50 - 1.62 - hh / 2), (X, (front + y1) / 2, (2.50 + 1.62 + hh / 2) / 2), W_)]; e = [front] + [q for y in ys for q in (y - w / 2, y + w / 2)] + [y1]; o += [box('w', (.12, e[i + 1] - e[i], hh), (X, (e[i] + e[i + 1]) / 2, 1.62), W_) for i in range(0, len(e), 2)] + [box('st', (.02, L, .20), (X - s * .065, (front + y1) / 2, .72), Tq), box('st', (.02, L, .07), (X - s * .065, (front + y1) / 2, .55), M('SeatS', '#ffb05a', .8))]
        for y in ys:                                                       # rounded frame: a super-ellipse ring that also covers the hole corners
            bm = bmesh.new(); n = 44; se = lambda a, r1, r2, p=3.4: (math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)) * r1, math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a)) * r2); rings = [[bm.verts.new((X - s * d, y + se(i * math.tau / n, r1, r2)[0], 1.62 + se(i * math.tau / n, r1, r2)[1])) for i in range(n)] for r1, r2, d in ((.60, .74, .06), (.57, .71, .13), (.45, .58, .13), (.415, .54, .05), (.415, .54, -.08), (.62, .76, -.08))]; [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for p, q in zip(rings, rings[1:]) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o.append(T.mesh_obj('wr', bm, Fr, smooth=True)); o.append(B.rbox('bl', (.05, .84, .16), (X - s * .03, y, 2.10), Cr, None, .02))
        bm = bmesh.new(); pts = [(3.45, 2.45), (3.42, 2.75), (3.25, 3.05), (2.9, 3.30), (2.2, 3.46), (1.2, 3.54), (0, 3.56)]; rw = [[bm.verts.new((s * x, y, z)) for x, z in pts] for y in (front, y1)]; [bm.faces.new((rw[0][i], rw[1][i], rw[1][i + 1], rw[0][i + 1])) for i in range(6)]; o.append(T.mesh_obj('ce', bm, W_, smooth=True)); n = int(L / 1.75)
        o += [B.rbox('bn', (.95, L / n - .05, .62), (s * 2.62, front + L / n * (k + .5), 2.86), Fr, None, .16, seg=5) for k in range(n)] + [B.rbox('bh', (.04, .36, .07), (s * 2.13, front + L / n * (k + .5), 2.72), Tq, None, .02) for k in range(n)] + [box('ls', (.10, L, .04), (s * 1.95, (front + y1) / 2, 3.40), M('CabGlow', '#fff2d0', .5, emit=1.0, haze=False))]
    o += [box('bk', (6.9, .12, 3.6), (0, y1, 1.8), Cr), box('bd', (1.2, .06, 2.5), (0, y1 - .08, 1.25), Tq), box('bdw', (.5, .05, .5), (0, y1 - .12, 1.8), Fr)]; put(join(o, 'CabinM'), (0, 0, 0)); key = 'P_seat'
    if key not in _P: _P[key] = join([B.rbox('s', (1.18, .92, .26), (0, 0, .43), Co, None, .10, seg=5), B.rbox('b', (1.18, .26, 1.05), (0, .52, 1.02), Co, None, .11, (rad(-7), 0, 0), 5), B.rbox('h', (.86, .25, .34), (0, .60, 1.64), Tq, None, .11, (rad(-7), 0, 0), 5), box('l', (.9, .5, .3), (0, .05, .15), M('SeatL', '#5a7088', .5)), B.rbox('pk', (.86, .04, .40), (0, .70, .86), Tq, None, .02, (rad(-7), 0, 0))] + [B.rbox('ar', (.10, .78, .08), (x, -.02, .82), M('SeatL', '#5a7088', .5), None, .035) for x in (-.62, .62)], key)
    for m_, c_, e_ in ((W_, '#fff0d8', .30), (Cr, '#ffe3c4', .26), (Tq, '#19a8b0', .22), (Fr, '#fff8ea', .26), (Co, '#ff7468', .16), (B._M['CabF'], '#2f8fae', .22), (B._M['CabA'], '#ffb05a', .16)): p_ = m_.node_tree.nodes['Principled BSDF']; p_.inputs['Emission Color'].default_value = (*B.lin(c_), 1); p_.inputs['Emission Strength'].default_value = e_ * T.gain()      # soft fill: a closed cabin gets no sky light
    for r_ in range(rows):
        for c in range(4): put(_P[key], (SX[c], ROW0 + PITCH * r_, 0))
    for k in range(3): light(f'CabL{k}', (0, front + L * (.2 + .3 * k), 2.3), 130, '#fff0d8', .9)

# ==================================================================================== MILK
def milk(F, box_=(-9, 9, -8, 24), dry=lambda x, y: False, n=900, h=13.0, speed=.9, seed=2, rings=90, z=.015):
    """White milk rain: fat drops with tails, rings and small crowns where they land."""
    r = random.Random(seed); bm = bmesh.new(); Z = h + speed * (F + 8); m = M('Milk', '#ffffff', .25, emit=.25)
    for _ in range(int(n * Z / h)):
        x, y = r.uniform(*box_[:2]), r.uniform(*box_[2:])
        if dry(x, y): continue
        zz = r.uniform(0, Z); l = r.uniform(.24, .46); q = r.uniform(.022, .038); rg = [[bm.verts.new((x + math.cos(a) * w * q, y + math.sin(a) * w * q, zz + t * l)) for a in (0, 1.57, 3.14, 4.71)] for w, t in ((.5, 0), (1, .12), (.55, .45), (.08, 1))]; [bm.faces.new((p[i], p[(i + 1) % 4], q_[(i + 1) % 4], q_[i])) for p, q_ in zip(rg, rg[1:]) for i in range(4)]; bm.faces.new(rg[0][::-1])
    o = T.mesh_obj('MilkRain', bm, m, smooth=True); o.visible_shadow = False
    for f in (-1, F + 4): o.location = (0, 0, -speed * f); o.keyframe_insert('location', frame=f)
    H.setdefault('linear', []).append(o); bm = bmesh.new(); rg = [[bm.verts.new((math.cos(a) * R, math.sin(a) * R, zz)) for a in [i * math.tau / 20 for i in range(20)]] for R, zz in ((.86, 0), (.95, .10), (1.05, .0))]; [bm.faces.new((p[i], p[(i + 1) % 20], q[(i + 1) % 20], q[i])) for p, q in zip(rg, rg[1:]) for i in range(20)]; me = join([T.mesh_obj('mr', bm, m, smooth=True)], 'P_mring')
    for k in range(rings):
        x, y = r.uniform(max(box_[0], -5), min(box_[1], 5)), box_[2] + (box_[3] - box_[2]) * r.random() ** 1.5
        if dry(x, y): continue
        q = put(me, (x, y, z)); t = r.uniform(-7, 5)
        while t < F + 4:
            for f, v in ((t, .001), (t + .05, .04), (t + 3, .24), (t + 3.1, .001)): q.scale = (v, v, max(.001, .6 * (.24 - v)) if v > .01 else .001); q.keyframe_insert('scale', frame=f)
            t += r.uniform(5, 9)
    return o
def puddle(loc, r=1.0, seed=0):
    bm = bmesh.new(); n = 60; c = bm.verts.new((0, 0, .022)); a = [i * math.tau / n for i in range(n)]; f = lambda t: r * (1 + .16 * math.sin(3 * t + seed) + .09 * math.sin(5 * t + 2 * seed)); i_, o_ = [bm.verts.new((math.cos(t) * f(t) * .96, math.sin(t) * f(t) * .8 * .96, .020)) for t in a], [bm.verts.new((math.cos(t) * f(t), math.sin(t) * f(t) * .8, .001)) for t in a]; [(bm.faces.new((c, i_[k], i_[(k + 1) % n])), bm.faces.new((i_[k], o_[k], o_[(k + 1) % n], i_[(k + 1) % n]))) for k in range(n)]; o = T.mesh_obj('Puddle', bm, M('MilkP', '#fffdf6', .10), smooth=True); o.location = loc; return o

# ==================================================================================== CAST
def _kids(o): return [q for q in o.children_recursive]
def lace(c, sd, U, m):
    """Two long loose ends + a loop that lie on the floor beside the shoe."""
    k = c.kn[sd]; s = 1 if sd == 'L' else -1; z = -.985 * U; o = []
    for pts in ([(s * .10, -.42, -.70), (s * .30, -.66, -.80), (s * .62, -.72, None), (s * .92, -.52, None), (s * 1.10, -.86, None)], [(-s * .08, -.42, -.70), (-s * .16, -.74, -.82), (-s * .04, -1.02, None), (s * .26, -1.26, None), (s * .10, -1.52, None)]):
        q = T.tube(f'{c.name}lace', [(x * U, y * U, z + .02 * U if w is None else w * U) for x, y, w in pts], .034 * U, m, k); o.append(q)
    for j in range(3): q = B.rbox(f'{c.name}lx', (.50 * U, .07 * U, .045 * U), (0, (-.36 - .10 * j) * U, (-.735 - .022 * j) * U), m, k, .02 * U, (rad(-14), 0, rad(9 * (-1) ** j))); o.append(q)
    return o
def me(name='me'):
    """NARRATOR: 1.64 m, warm brown skin, high-top hair, bright yellow shirt with a white collar, navy trousers, white shoes with LONG GREEN UNTIED LACES."""
    c = B.Blocky(name, 1.64, shirt='#ffd21a', accent='#ffffff', pants='#27407f', skin='#8a5230', shoes='#ffffff', hair='#1a110e', hair_style='short', eyes='#4a2a18', outfit='polo'); U = c.U; hm = two('HairTop', '#1c120f', '#2c1c16', 30, .95)
    for o in list(c.head.children):
        if '.hair' in o.name: bpy.data.objects.remove(o)
    B.rbox(name + 'fade', (1.36 * U, 1.36 * U, .52 * U), (0, .03 * U, c.hh - .10 * U), hm, c.head, .20 * U, seg=5); B.rbox(name + 'top', (1.30 * U, 1.30 * U, .62 * U), (0, .03 * U, c.hh + .26 * U), hm, c.head, .17 * U, (rad(-3), 0, 0), 5); B.rbox(name + 'bk', (1.30 * U, .70 * U, .80 * U), (0, .36 * U, c.hh - .46 * U), hm, c.head, .16 * U)
    g = M('LaceG', '#22d65a', .5); c.shoes = {}
    for sd in 'LR':
        k = c.kn[sd]; so = B.rbox(name + 'sole', (1.02 * U, 1.18 * U, .09 * U), (0, -.06 * U, -.96 * U), M('SoleR', '#ff5a5a', .6), k, .03 * U); L_ = lace(c, sd, U, g); sh = [o for o in k.children if '.shoe' in o.name]; ex = [o for o in k.children if o not in sh and o not in L_ and o is not so and o.name.startswith(name) and o.location.z < -.7 * U]; c.shoes[sd] = [so] + L_ + sh + ex
    return c
def shoe(name='Shoe', U=1.64 / 5.15):
    """One free empty shoe of mine; origin on the floor under the ankle, toe to -Y. Opening on top is dark."""
    e = B.empty(name); W_ = M('ShoeW', '#ffffff', .5); [B.rbox(name + 'b', a, b, m, e, r) for a, b, m, r in (((.98 * U, 1.12 * U, .26 * U), (0, -.06 * U, .15 * U), W_, .08 * U), ((1.02 * U, 1.18 * U, .09 * U), (0, -.06 * U, .045 * U), M('SoleR', '#ff5a5a', .6), .03 * U), ((.98 * U, .62 * U, .16 * U), (0, .19 * U, .33 * U), W_, .06 * U), ((.72 * U, .44 * U, .03 * U), (0, .20 * U, .405 * U), M('ShoeIn', '#3a3038', .9), .01 * U))]
    f = types.SimpleNamespace(name=name, kn=dict(L=B.empty(name + 'k', (0, 0, 1.0 * U), e))); lace(f, 'L', U, M('LaceG', '#22d65a', .5)); return e
def skirt(c, m, L=1.35, r0=.98, r1=1.35, hem=None):
    """Bell skirt from the waist (parented to the pelvis): L long in U."""
    U = c.U; bm = bmesh.new(); n = 56; rg = []
    for t in [i / 8 for i in range(9)]: R = lerp(r0, r1, t ** .8); rg.append([bm.verts.new((math.copysign(abs(math.cos(a)) ** .62, math.cos(a)) * R * U * (1 + .03 * t * math.sin(a * 12)), math.copysign(abs(math.sin(a)) ** .62, math.sin(a)) * R * .66 * U * (1 + .03 * t * math.sin(a * 12)), (.22 - L * t) * U)) for a in [i * math.tau / n for i in range(n)]])
    [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for p, q in zip(rg, rg[1:]) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj(c.name + 'skirt', bm, m, smooth=True); o.modifiers.new('s', 'SOLIDIFY').thickness = .05 * U; o.parent = c.pelvis; return o
def glasses(c, m):
    U = c.U
    for s in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.20 * U, minor_radius=.025 * U, major_segments=32, minor_segments=8, location=(s * B.LK.EX * U, -c.hr - .07 * U, B.LK.EZ * U - .02 * U), rotation=(rad(90), 0, rad(s * 18))); o = bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); o.parent = c.head
    B.rbox(c.name + 'gb', (.14 * U, .03 * U, .03 * U), (0, -c.hr - .10 * U, B.LK.EZ * U), m, c.head, .01 * U)
def granny(name='granny'):
    """1.52 m, silver bun, gold glasses, flowery blue dress, white apron. Calm, sharp, loving."""
    c = B.Blocky(name, 1.52, shirt='#2f6fd0', sleeves='#2f6fd0', accent='#ffffff', pants='#6b4028', skin='#6b4028', shoes='#c8324a', hair='#d8d4dc', hair_style='bun', eyes='#3a2014'); U = c.U; m = B._M.get('GranDress')
    if not m: g = mk('GranDress'); g.L.new(flowers(g, g.mix(.0, '#2f6fd0', '#2f6fd0'), g.tc.outputs['Object'], 5.5, .55), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .85; T.add_haze(g.N, g.L, g.p); m = g.m
    skirt(c, m, 1.45); c.torso.data.materials[0] = m; Ap = M('Apron', '#fffaf0', .85); B.rbox(name + 'ap', (1.15 * U, .06 * U, 1.05 * U), (0, -.535 * U, 1.05 * U), Ap, c.pelvis, .03 * U); q = B.rbox(name + 'as', (1.25 * U, .05 * U, 1.25 * U), (0, -.83 * U, -.42 * U), Ap, c.pelvis, .02 * U, (rad(-13), 0, 0)); B.rbox(name + 'aw', (2.08 * U, 1.10 * U, .14 * U), (0, 0, .28 * U), Ap, c.pelvis, .03 * U); glasses(c, M('CrownG', '#ffb41c', .28, .8)); return c
def neighbour(name='neigh'):
    """1.78 m, teal bathrobe with a white trim over orange pyjamas, slippers, moustache, bed hair."""
    c = B.Blocky(name, 1.78, shirt='#1f9aa8', sleeves='#1f9aa8', pants='#ff9a4a', skin='#9a6238', shoes='#ff6a9a', hair='#2a1a14', hair_style='messy', eyes='#4a2a18'); U = c.U; m = c.torso.data.materials[0]; Wh = M('RobeT', '#fff6e8', .9); skirt(c, m, 1.25, 1.04, 1.16)
    [B.rbox(name + 'cl', (.20 * U, .08 * U, 1.75 * U), (s * .22 * U, -.53 * U, 1.12 * U), Wh, c.pelvis, .04 * U, (0, rad(s * 11), 0)) for s in (-1, 1)]; B.rbox(name + 'be', (2.12 * U, 1.12 * U, .17 * U), (0, 0, .18 * U), Wh, c.pelvis, .05 * U); [B.rbox(name + 'bk', (.12 * U, .06 * U, .62 * U), (x * U, -.72 * U, -.16 * U), Wh, c.pelvis, .03 * U, (rad(-8), rad(x * 40), 0)) for x in (-.12, .14)]
    T.tube(name + 'mu', [(-.26 * U, -c.hr - .02 * U, .36 * U), (0, -c.hr - .07 * U, .44 * U), (.26 * U, -c.hr - .02 * U, .36 * U)], .07 * U, M('Must', '#2a1a14', .8), c.head); return c
def pilot(name='pilot'): return B.Blocky(name, 1.80, shirt='#ffffff', sleeves='#ffffff', accent='#27407f', pants='#1f2f5a', skin='#70452a', shoes='#22242c', hair='#1a110e', hair_style='short', hat=('cap', '#1f2f5a'), tie='#1f2f5a', eyes='#4a2a18', outfit='shirt')
def old_lady(name='olady'):
    """1.50 m, coral coat, white hair, small hat with a pink flower. Handbag: W.handbag()."""
    c = B.Blocky(name, 1.50, shirt='#ff6a5a', sleeves='#ff6a5a', accent='#fff0dc', pants='#8a5632', skin='#8a5632', shoes='#7a2f8a', hair='#f0ece8', hair_style='bun', eyes='#4a2a18', outfit='jacket'); U = c.U; Ht = M('LadyHat', '#7a2f8a', .7); skirt(c, two('LadySk', '#7a2f8a', '#8a3f9a', 8, .85), 1.35); z = c.hh + .16 * U
    for a in ((.92, .92, .07, z), (.56, .50, .36, z + .17 * U)): T.cyl(name + 'h', a[0] * U, a[1] * U, a[2] * U, (0, 0, a[3]), Ht, seg=36).parent = c.head
    [T.sphere(name + 'hf', .13 * U, ((.42 + .11 * math.cos(a)) * U, -.48 * U, z + (.20 + .11 * math.sin(a)) * U), M('HatF', '#ff8ac0', .6), (1, .5, 1), 12, 8).__setattr__('parent', c.head) for a in [i * 1.2566 for i in range(5)]]; T.sphere(name + 'hc', .08 * U, (.42 * U, -.56 * U, z + .20 * U), M('BushY', '#ffd83a', .6), seg=12, ring=8).parent = c.head; return c
def baby(name='baby'):
    """Baby, .78 m with a big head, mint onesie, one curl."""
    c = B.Blocky(name, .78, shirt='#8ff0d0', sleeves='#8ff0d0', pants='#8ff0d0', skin='#8a5632', shoes='#8ff0d0', hair=None, eyes='#3a2014'); U = c.U; c.neck.scale = (1.45,) * 3; T.tube(name + 'cu', [(0, 0, c.hh), (0, -.10 * U, c.hh + .22 * U), (.12 * U, -.16 * U, c.hh + .30 * U), (.16 * U, -.04 * U, c.hh + .24 * U)], .05 * U, M('BabyH', '#1a110e', .8), c.head); B.rbox(name + 'bib', (1.1 * U, .06 * U, .85 * U), (0, -.53 * U, 1.42 * U), M('Bib', '#fffaf0', .9), c.pelvis, .10 * U); return c
# ---------------------------------------------------------------- animals on a Blocky rig
def _strip(c):
    """Take every mesh off the rig, keep the empties (so walk, act, faces and gaze still work)."""
    for o in _kids(c.root):
        if o.type in ('MESH', 'CURVE') and o is not c.head: bpy.data.objects.remove(o)
    c.parts = [c.head]; c.head.modifiers.clear()
def _animal_face(c, eyes, Fur, jaw, closed, r=.17, iris='#f0a22a', bar=True):
    """eyes = [(x, y, z, turn deg)] in U; jaw(open) -> list of objects for the closed / open mouth."""
    U = c.U; E = eye_mat('Eye' + iris + str(bar), (B.LK.mixc(iris, '#ffffff', .3), iris, B.LK.mixc(iris, '#2a1006', .55)), (1.7, .26) if bar else (1.0, .36), .84); G = M('CowGlint', '#ffffff', .2, emit=1.2, haze=False); c.irises = []; sq = dict(eyes=1.0, eyes_wide=1.18, eyes_chill=1.0)
    for k, g in c.faces.items():
        if k.startswith('eyes'):
            for x, y, z, tn in eyes:
                e = B.empty(f'{g.name}.er', (x * U, y * U, z * U), g, (0, 0, rad(tn))); q = r * U * sq.get(k, 1)
                if k in ('eyes_shut', 'eyes_happy'): T.sphere('ld', q * 1.06, (0, 0, 0), Fur, seg=24, ring=16).parent = e; T.tube('ll', [(math.sin(a) * q * 1.0, -math.cos(a) * q * 1.04, (-.25 if k == 'eyes_shut' else .15) * q + (.18 if k == 'eyes_shut' else -.18) * q * (a / .9) ** 2) for a in [i * .15 - .9 for i in range(13)]], .022 * U, M('CowLash', '#24110a', .6), e); continue
                b = T.sphere('ey', 1.0, (0, 0, 0), E, (q,) * 3, 36, 24); b.parent = e; T.sphere('gl', q * .20, (-.30 * q, -.90 * q, .36 * q), G, (1, .4, 1), 12, 8).parent = e; c.irises.append(b)
                up = _half('lu', q * 1.08, Fur); up.parent = e; up.rotation_euler = (rad(dict(eyes=-46, eyes_wide=-66).get(k, 4)), 0, 0)
        elif k == 'brow_neutral': continue
        elif k.startswith('brow'):
            for x, y, z, tn in eyes: s = 1 if x > 0 else -1; t = dict(brow_worried=-16, brow_angry=18, brow_high=0).get(k, 0); q = B.rbox('br', (r * 1.5 * U, .07 * U, .06 * U), (x * U, (y - r * .78) * U, (z + r * (1.75 if k == 'brow_high' else 1.45)) * U), M('AnBrow', '#5a3a24', .8), g, .03 * U, (0, rad(s * t), rad(tn)))
        else: [setattr(o, 'parent', g) for o in jaw(k in ('open', 'grin', 'scream'), k)]
    c.gaze = types.MethodType(lambda s, f, x=0.0, z=0.0: [fkey(b, f, rotation_euler=(rad(-22 * z), 0, rad(24 * x))) for b in s.irises] and s, c); c.set_face('smile', 'eyes', None, key=False)
def goat(name='goat', tie='#e8264a'):
    """1.72 m on two legs: cream fur, curled horns, beard, white collar + red tie."""
    c = B.Blocky(name, 1.72, shirt='#f6ead2', skin='#f6ead2'); _strip(c); U = c.U; Fu, Fd, Hf, Pk = fur_mat('GoatFur', '#f8ecd4', '#e8d4b0'), fur_mat('GoatTan', '#c89a68', '#b08050'), M('GoatHoof', '#4a3a36', .4), M('GoatPk', '#f0a8a0', .7); rb = lambda n, s, p, m, par, b, rot=(0, 0, 0): B.rbox(name + n, tuple(q * U for q in s), tuple(q * U for q in p), m, par, b * U, rot, 6)
    rb('t', (1.95, 1.25, 2.1), (0, .02, 1.0), Fu, c.pelvis, .42); rb('b', (1.3, .5, 1.5), (0, -.46, .95), fur_mat('GoatWh', '#fffaf0', '#f4e8d4'), c.pelvis, .22); sweep(name + 'tl', [(0, .6 * U, .3 * U), (0, .95 * U, .62 * U), (0, 1.0 * U, 1.0 * U)], [.20 * U, .16 * U, .05 * U], Fu, 12, c.pelvis); Wh = M('Collar', '#ffffff', .7); Ti = M('Tie' + tie, tie, .6); rb('co', (1.30, 1.14, .20), (0, -.02, 2.0), Wh, c.pelvis, .08); [rb('cp', (.46, .08, .26), (s * .26, -.62, 1.92), Wh, c.pelvis, .03, (0, rad(s * 24), 0)) for s in (-1, 1)]; rb('tk', (.30, .14, .24), (0, -.70, 1.80), Ti, c.pelvis, .06); rb('ti', (.40, .07, 1.05), (0, -.755, 1.18), Ti, c.pelvis, .04); rb('tj', (.28, .07, .28), (0, -.755, .64), Ti, c.pelvis, .03, (0, rad(45), 0))
    for sd in 'LR':
        s = 1 if sd == 'L' else -1; rb('sp', (.95, .80, .70), (-s * .34, 0, -.02), Fu, c.sh[sd], .33); rb('ua', (.70, .72, 1.10), (-s * .10, 0, -.32), Fu, c.sh[sd], .28); rb('la', (.58, .60, 1.0), (-s * .05, 0, -.30), Fu, c.el[sd], .22); [rb('ha', (.24, .52, .34), (x, 0, -.86), Hf, c.el[sd], .08) for x in (-.14, .14)]; rb('ul', (.80, .90, 1.10), (0, 0, -.46), Fu, c.hip[sd], .32); rb('ll', (.56, .60, .86), (0, 0, -.36), Fd, c.kn[sd], .22); [rb('hf', (.30, .72, .28), (x, -.08, -.86), Hf, c.kn[sd], .08) for x in (-.17, .17)]
    o = [B.rbox('n', (.80 * U, .80 * U, .9 * U), (0, .06 * U, .05 * U), Fu, None, .30 * U, (rad(8), 0, 0), 6), B.rbox('s', (1.02 * U, 1.05 * U, 1.05 * U), (0, .02 * U, .82 * U), Fu, None, .34 * U, seg=7), B.rbox('m', (.70 * U, .85 * U, .50 * U), (0, -.64 * U, .66 * U), Fu, None, .20 * U, (rad(10), 0, 0), 6), B.rbox('nz', (.46 * U, .16 * U, .24 * U), (0, -1.06 * U, .74 * U), Pk, None, .08 * U, (rad(10), 0, 0), 5), B.rbox('bz', (.30 * U, .80 * U, .22 * U), (0, -.52 * U, .90 * U), Fd, None, .10 * U, (rad(22), 0, 0), 5)] + [T.sphere('ns', .045 * U, (s * .13 * U, -1.14 * U, .76 * U), M('CowDark', '#3a1a18', .7), (1, .6, 1.2), 10, 8) for s in (-1, 1)]
    for s in (-1, 1):
        q = T.sphere('e', 1.0, (s * .86 * U, .08 * U, .92 * U), Fd, (.42 * U, .10 * U, .19 * U), 20, 12); q.rotation_euler = (0, rad(s * 22), 0); o.append(q); q = T.sphere('e', 1.0, (s * .86 * U, .035 * U, .92 * U), Pk, (.31 * U, .08 * U, .12 * U), 20, 12); q.rotation_euler = (0, rad(s * 22), 0); o.append(q)
        o.append(sweep('h', [(s * .26 * U, .0, 1.24 * U), (s * .34 * U, .08 * U, 1.60 * U), (s * .46 * U, .34 * U, 1.86 * U), (s * .60 * U, .68 * U, 1.80 * U), (s * .66 * U, .84 * U, 1.52 * U)], [.17 * U, .155 * U, .13 * U, .09 * U, .02 * U], two('GoatHorn', '#a8845a', '#7a5a3a', 9, .6), 16))
    for k in range(5): o.append(T.sphere('q', .15 * U, ((-.24 + .12 * k) * U, -.30 * U, (1.33 - .03 * abs(k - 2)) * U), Fd, (1, 1.1, 1.0), 12, 8))
    c.head.data = join(o, name + 'headM'); c.head.data.set_sharp_from_angle(angle=rad(60))
    def jaw(op, k):
        a = rad(20 if op else 2) * (1.3 if k == 'scream' else 1); e = [B.rbox('jw', (.56 * U, .72 * U, .20 * U), (0, -.58 * U, (.40 - (.14 if op else 0)) * U), Fu, None, .09 * U, (a, 0, 0), 5), sweep('bd', [(0, -.74 * U, (.34 - (.20 if op else 0)) * U), (0, -.80 * U, (.10 - (.20 if op else 0)) * U), (0, -.74 * U, (-.20 - (.18 if op else 0)) * U)], [.15 * U, .12 * U, .015 * U], Fd, 12)]
        if op: e += [B.rbox('mi', (.50 * U, .56 * U, .20 * U), (0, -.58 * U, .43 * U), M('MouthIn', '#4a1216', .6), None, .04 * U), B.rbox('tg', (.28 * U, .5 * U, .07 * U), (0, -.66 * U, .375 * U), M('CowIn', '#e88a86', .7), None, .03 * U, (a, 0, 0))]
        elif k in ('smile', 'smirk'): e += [T.tube('sm', [(s * .30 * U, -.62 * U, .56 * U), (s * .355 * U, -.52 * U, .58 * U), (s * .37 * U, -.42 * U, .66 * U)], .022 * U, M('CowLash', '#24110a', .6)) for s in (-1, 1)]
        return e
    _animal_face(c, [(.33, -.47, 1.06, 16), (-.33, -.47, 1.06, -16)], Fu, jaw, None, .19, '#f2a92c', True); return c
def chicken(name='chick', tie='#2f6fe0'):
    """1.55 m white hen on orange legs, red comb, blue tie. Wings are the arms (hand = wing tip at -.86 U)."""
    c = B.Blocky(name, 1.55, shirt='#fffaf0', skin='#fffaf0'); _strip(c); U = c.U; Fu, F2, Or, Rd = two('HenW', '#fffdf6', '#f2e6d2', 7, .9), two('HenC', '#e8a05a', '#c87a3a', 6, .9), M('HenO', '#ff9a1e', .45), M('HenR', '#f02a3a', .5)
    def feather(p, L_, w, rot, m, par): q = T.sphere(name + 'fe', 1.0, tuple(v * U for v in p), m, (w * U, .07 * U, L_ * U), 14, 10); q.rotation_euler = tuple(rad(v) for v in rot); q.parent = par; return q
    bd = T.sphere(name + 'bd', 1.0, (0, 0, 0), Fu, seg=48, ring=32)
    for v in bd.data.vertices: z = v.co.z; w = 1 + .10 * max(0, -z) - .34 * max(0, z) ** 1.6; v.co = Vector((v.co.x * 1.18 * w, v.co.y * 1.20 * w + .12 - .12 * z, .92 + z * 1.32)) * U
    bd.parent = c.pelvis
    for k in range(7): a = (k - 3) * 15; feather((math.sin(rad(a)) * .5, 1.28 + .05 * abs(k - 3), 1.35 + math.cos(rad(a)) * .5), .62, .20, (-28, a, 0), (Fu, F2)[k % 2], c.pelvis)
    for k in range(9): a = (k - 4) * 21; feather((math.sin(rad(a)) * .72, -math.cos(rad(a)) * .72 + .02, 1.78), .34, .19, (-24, 0, a), (F2, Fu)[k % 2], c.pelvis)
    Wh, Ti = M('Collar', '#ffffff', .7), M('Tie' + tie, tie, .6); T.cyl(name + 'co', .66 * U, .60 * U, .20 * U, (0, .02 * U, 2.02 * U), Wh, seg=32).parent = c.pelvis; [B.rbox(name + 'cp', (.40 * U, .07 * U, .24 * U), (s * .22 * U, -.66 * U, 1.95 * U), Wh, c.pelvis, .03 * U, (rad(-10), rad(s * 24), 0)) for s in (-1, 1)]; [B.rbox(name + 'ti', tuple(q * U for q in s), tuple(q * U for q in p), Ti, c.pelvis, b * U, r) for s, p, b, r in (((.28, .14, .22), (0, -.74, 1.82), .06, (0, 0, 0)), ((.36, .07, .95), (0, -1.06, 1.26), .04, (rad(-19), 0, 0)))]
    for sd in 'LR':
        s = 1 if sd == 'L' else -1; q = T.sphere(name + 'ua', 1.0, (-s * .20 * U, 0, -.30 * U), Fu, (.26 * U, .52 * U, .68 * U), 24, 16); q.parent = c.sh[sd]; q = T.sphere(name + 'la', 1.0, (-s * .10 * U, 0, -.32 * U), Fu, (.21 * U, .44 * U, .58 * U), 24, 16); q.parent = c.el[sd]
        for k in range(4): q = feather((-s * .06, -.24 + .17 * k, -.72 - .06 * (1.5 - abs(k - 1.5))), .28, .13, (0, 0, 90), (Fu, F2)[k % 2], c.el[sd])
        T.sphere(name + 'th', 1.0, (0, .02 * U, -.42 * U), Fu, (.42 * U, .46 * U, .56 * U), 22, 14).parent = c.hip[sd]; T.cyl(name + 'l1', .12 * U, .12 * U, .5 * U, (0, 0, -.84 * U), Or, seg=12).parent = c.hip[sd]; T.cyl(name + 'l2', .12 * U, .12 * U, .95 * U, (0, 0, -.44 * U), Or, seg=12).parent = c.kn[sd]
        [sweep(name + 'to', [(0, 0, -.90 * U), (math.sin(rad(a)) * .28 * U, -math.cos(rad(a)) * .28 * U, -.88 * U), (math.sin(rad(a)) * .60 * U, -math.cos(rad(a)) * .60 * U, -.95 * U)], [.12 * U, .10 * U, .045 * U], Or, 10, c.kn[sd]) for a in (-32, 0, 32, 180)]
    o = [T.cyl('n', .60 * U, .50 * U, .7 * U, (0, 0, .15 * U), Fu, seg=32), T.sphere('h', .62 * U, (0, 0, .72 * U), Fu, (1, 1, 1.08), 36, 24)] + [T.sphere('c', .22 * U, (0, (-.34 + .24 * k) * U, (1.36 + (.06, .16, .10, -.06)[k]) * U), Rd, (.42, .9, 1.15), 16, 12) for k in range(4)]; c.head.data = join(o, name + 'headM'); c.head.data.shade_smooth()
    def beak(op, k): d = .17 if k == 'scream' else .11; u = sweep('b1', [(0, -.52 * U, .70 * U), (0, -.80 * U, .68 * U), (0, -1.02 * U, .58 * U)], [.21 * U, .14 * U, .02 * U], Or, 14); l = sweep('b2', [(0, -.50 * U, (.55 - (d if op else 0)) * U), (0, -.72 * U, (.54 - (d * 1.5 if op else 0)) * U), (0, -.88 * U, (.54 - (d * 1.8 if op else 0)) * U)], [.15 * U, .10 * U, .02 * U], Or, 14); return [u, l, T.sphere('wt', .13 * U, (0, -.62 * U, (.28 - (d if op else 0)) * U), Rd, (.75, .6, 1.35), 14, 10)] + ([T.sphere('mi', .13 * U, (0, -.58 * U, .56 * U), M('MouthIn', '#4a1216', .6), seg=14, ring=10)] if op else [])
    _animal_face(c, [(.33, -.44, .86, 30), (-.33, -.44, .86, -30)], Fu, beak, None, .17, '#e8782a', False); return c
FOLD = dict(la=(34, 0, -76), ra=(22, 0, -76), le=94, re=94)     # arms crossed: A.plant(m, f, p, rz, 'stand', 'flat', **W.FOLD)
def bow(c, f, loc, rz, deep=1.0, expr=None):
    """Both knees on the ground, body folded forward, hands on the ground in front. deep 0 = kneels upright. Key at f (use the same rz while it moves)."""
    U = c.U; d = deep; c.root.rotation_euler = (0, 0, rad(rz)); c.P('stand', ll=(119 * d, 5), rl=(119 * d, 5), lk=lerp(90, 125, d), rk=lerp(90, 125, d), body=(84 * d, 0, 0), head=(4 * d, 0, 0), la=(lerp(10, 136, d), 4), ra=(lerp(10, 136, d), 4), le=lerp(20, 10, d), re=lerp(20, 10, d)); c.root.location = (loc[0], loc[1], loc[2] - lerp(.52, .70, d) * U); c.key(f)
    if expr: c.face(f, expr)
    return c

# ==================================================================================== PROPS (origin = where the hand holds)
def _hold(o, name): return put(join(o, name + 'M'), (0, 0, 0), name=name)
def clipboard(filled=0, name='Clip'):
    """Brown board with a paper: grey line blocks, two tick boxes, a signature line. Paper faces -Y, held at its lower edge. filled = 1: signed. child .ink = the signature squiggle (scale it in)."""
    o = [B.rbox('b', (.36, .025, .48), (0, 0, .16), two('ClipW', '#b5713a', '#9a5c2c', 6, .7), None, .012), box('p', (.31, .008, .40), (0, -.016, .14), M('Paper', '#fffef8', .9)), B.rbox('c', (.16, .035, .06), (0, -.02, .385), M('PlM', '#dfe6ee', .25, .7), None, .012)] + [box('l', (w, .004, .014), (-.13 + w / 2, -.022, .30 - .035 * k), M('InkL', '#a8b4c4', .9)) for k, w in enumerate((.24, .20, .26, .17))] + [box('q', (.045, .004, .045), (x, -.022, .115), M('InkB', '#28407a', .8)) for x in (-.09, .05)] + [box('q', (.031, .005, .031), (x, -.0225, .115), M('Paper', '#fffef8', .9)) for x in (-.09, .05)] + [box('s', (.24, .004, .006), (0, -.022, .0), M('InkB', '#28407a', .8))]
    e = _hold(o, name); k = T.tube(name + 'ink', [(-.10 + .022 * i, -.024, .025 + .022 * math.sin(i * 2.1) * (1 - i * .07)) for i in range(10)], .005, M('InkB', '#28407a', .8), e); k.scale = (1, 1, 1) if filled else (.001, 1, 1); H[name + 'ink'] = k; return e
def pen(name='Pen'): return _hold([T.cyl('p', .018, .018, .20, (0, 0, .03), M('PenB', '#e8264a', .3), seg=14), T.cyl('t', .003, .017, .04, (0, 0, -.09), M('PlM', '#dfe6ee', .25, .7), seg=12), T.cyl('c', .019, .019, .05, (0, 0, .13), M('PenC', '#27407f', .3), seg=14)], name)
def cone(name='Ice', cols=('#ff8ab8', '#fff2d4', '#8fe0c8'), s=1.0):
    """BIG ice cream: waffle cone + three scoops, sauce, cherry. Held at the cone; stands up along +Z."""
    o = [T.cyl('c', .02, .125, .34, (0, 0, .10), two('Waffle', '#e8a85a', '#c8803a', 26, .8), seg=24)]
    for k, c in enumerate(cols): z = .33 + k * .155; o += [put(S.puff(k, two('Ice' + c, c, B.LK.mixc(c, '#ffffff', .25), 14, .5)), (.02 * (-1) ** k, 0, z), (0, 0, k), .130 - .008 * k)]
    o += [T.sphere('sc', .098, (.02, 0, .70), M('Choc', '#5a2c18', .2), (1, 1, .55), 20, 12)] + [T.sphere('dr', .022, (.02 + math.cos(a) * .088, math.sin(a) * .088, .675), M('Choc', '#5a2c18', .2), (1, 1, 2.0), 10, 8) for a in (0, 1.1, 2.3, 3.6, 5.0)] + [T.sphere('ch', .038, (.02, 0, .775), M('Cherry', '#e8142a', .1), seg=14, ring=10), T.tube('cs', [(.02, 0, .80), (.04, 0, .85), (.075, 0, .88)], .005, M('PineL', '#3fae48', .6))]
    e = _hold(o, name); e.data.shade_smooth(); e.scale = (s,) * 3; return e
def cake(name='Cake', s=1.0):
    """Three-layer chocolate cake on a gold-rimmed plate, cream blobs, cherries. Origin under the plate."""
    Ch, Cr, Sp = two('CakeC', '#6a3218', '#54260f', 9, .35), M('Cream', '#fff4e4', .5), two('CakeS', '#8a4a26', '#74381a', 20, .9); o = [T.cyl('p', .24, .36, .03, (0, 0, .015), M('Plate', '#ffffff', .15), seg=40), T.cyl('pr', .365, .365, .012, (0, 0, .032), M('CrownG', '#ffb41c', .28, .8), seg=40)] + [T.cyl('l', .275, .275, .105, (0, 0, .095 + .125 * k), Sp, seg=40) for k in range(3)] + [T.cyl('c', .282, .282, .026, (0, 0, .158 + .125 * k), Cr, seg=40) for k in range(2)] + [T.cyl('t', .295, .290, .055, (0, 0, .415), Ch, seg=40)] + [T.sphere('d', .030, (math.cos(a) * .282, math.sin(a) * .282, .375 - .02 * (k % 3)), Ch, (1, 1, 1.5 + (k % 3) * .5), 12, 8) for k, a in enumerate([i * .349 for i in range(18)])]
    for k in range(8): a = k * .785; o += [T.sphere('b', .050, (math.cos(a) * .215, math.sin(a) * .215, .455), Cr, (1, 1, .8), 14, 10), T.sphere('ch', .034, (math.cos(a) * .215, math.sin(a) * .215, .505), M('Cherry', '#e8142a', .1), seg=12, ring=8)]
    e = _hold(o, name); e.scale = (s,) * 3; e.data.set_sharp_from_angle(angle=rad(40)); return e
def bowl(name='Bowl', s=1.0):
    """Cereal bowl, origin under it; H[name + 'milk'] = milk surface (key location z .05 .. .13)."""
    bm = bmesh.new(); n = 40; rg = [[bm.verts.new((math.cos(a) * R, math.sin(a) * R, z)) for a in [i * math.tau / n for i in range(n)]] for R, z in ((.09, 0), (.10, .015), (.19, .09), (.215, .16), (.200, .16), (.175, .09), (.08, .03))]; [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for p, q in zip(rg, rg[1:]) for i in range(n)]; bm.faces.new(rg[0][::-1]); bm.faces.new(rg[-1]); e = put(join([T.mesh_obj('bw', bm, M('BowlO', '#ff9a3c', .25), smooth=True)], name + 'M'), (0, 0, 0), name=name); r = random.Random(4); Mi = M('Milk', '#ffffff', .25, emit=.25); o = [T.cyl('m', .188, .180, .02, (0, 0, 0), Mi, seg=36)]
    for k in range(34): a, q = r.uniform(0, 6.28), .165 * math.sqrt(r.random()); c = ('#ffb52e', '#e8574a', '#6fd03a', '#28b4c8')[k % 4]; t = T.cyl('lo', .026, .026, .018, (math.cos(a) * q, math.sin(a) * q, .012 + r.uniform(0, .012)), M('Loop' + c, c, .7), seg=12, rot=(r.uniform(-.4, .4), r.uniform(-.4, .4), 0)); o.append(t)
    m = put(join(o, name + 'mm'), (0, 0, .125)); m.parent = e; H[name + 'milk'] = m; sp = _hold([sweep('s', [(.10, 0, .10), (.26, 0, .24), (.36, 0, .30)], .010, M('PlM', '#dfe6ee', .25, .7), 8)], name + 'sp'); sp.parent = e; e.scale = (s,) * 3; return e
def handbag(name='Bag'):
    """Purple handbag hanging from its handle; origin = top of the handle, bag body .42 below."""
    L_, G_ = two('BagP', '#7a2f8a', '#8e3f9e', 6, .45), M('CrownG', '#ffb41c', .28, .8); return _hold([B.rbox('b', (.46, .20, .34), (0, 0, -.44), L_, None, .08, seg=6), B.rbox('f', (.47, .21, .16), (0, -.005, -.36), M('BagP2', '#5a1f6a', .45), None, .07, seg=5), T.sphere('c', .038, (0, -.115, -.42), G_, seg=14, ring=10), sweep('h', [(-.16, 0, -.28), (-.15, 0, -.10), (-.07, 0, -.01), (.07, 0, -.01), (.15, 0, -.10), (.16, 0, -.28)], .018, L_, 10)], name)
def newspaper(name='News', w=.62, h=.80):
    """Front page: big photo of the cow in his crown, 501 under him, 500 beside a small empty circle. Faces -Y, origin = bottom middle."""
    e = B.empty(name); P_ = M('NewsP', '#f8f2e2', .95); I_ = M('NewsI', '#2a2a34', .9); q = lambda n, s, p, m: setattr(box(n, s, p, m), 'parent', e); q('p', (w, .008, h), (0, 0, h / 2), P_); q('p2', (w * .98, .008, h * .985), (.012, .010, h / 2 + .008), M('NewsQ', '#e8dfc8', .95)); y = -.0065; q('h', (w * .88, .003, .05), (0, y, h * .93), I_); q('ph', (w * .88, .003, h * .46), (0, y, h * .635), M('NewsS', '#8fd8f4', .8)); q('pg', (w * .88, .0036, h * .10), (0, y, h * .455), M('NewsG', '#62cf44', .8)); C = lambda n, r, p, m, sc: setattr(T.sphere(n, r, p, m, sc, 24, 16), 'parent', e); Br, Cr, Dk = M('NewsB', FUR, .9), M('NewsC', CREAM, .9), M('CowDark', '#3a1a18', .7); z = h * .60
    C('b', .12, (0, y, z - .07), Br, (1.15, .02, .9)); C('hd', .085, (0, y - .003, z + .055), Br, (1, .02, 1)); [C('er', .04, (s * .11, y - .002, z + .075), Br, (1.3, .02, .6)) for s in (-1, 1)]; C('mz', .06, (0, y - .006, z + .015), M('NewsPk', '#f2b8a4', .9), (1.1, .02, .7)); [C('ey', .014, (s * .036, y - .007, z + .075), Dk, (1, .05, 1.2)) for s in (-1, 1)]; [C('ns', .009, (s * .024, y - .009, z + .018), Dk, (1, .05, 1.2)) for s in (-1, 1)]
    bm = bmesh.new(); pts = [(-.06, 0), (-.07, .07), (-.035, .035), (0, .085), (.035, .035), (.07, .07), (.06, 0)]; bm.faces.new([bm.verts.new((x, y - .008, z + .135 + zz)) for x, zz in pts][::-1]); T.mesh_obj('cr', bm, M('NewsY', '#ffc21e', .6)).parent = e
    BT.text(name + 'n1', '501', (-w * .20, y - .002, h * .235), (90, 0, 0), .17, M('NewsR', '#d8203a', .8), e); BT.text(name + 'n2', '500', (w * .24, y - .002, h * .245), (90, 0, 0), .11, I_, e); [q('ln', (w * (.40 if k % 2 else .36), .003, .012), (s * w * .23, y, h * (.17 - .03 * k)), M('InkL', '#a8b4c4', .9)) for k in range(5) for s in (-1, 1)]; return e
def fork(name='Fork', bite=True):
    Me = M('PlM', '#dfe6ee', .25, .7); return _hold([box('h', (.022, .012, .20), (0, 0, .0), Me), box('n', (.055, .012, .03), (0, 0, .11), Me)] + [box('t', (.009, .010, .06), (x, 0, .15), Me) for x in (-.022, -.0075, .0075, .022)] + ([T.sphere('b', .045, (0, 0, .175), two('Roast', '#c8752a', '#a8541a', 7, .32), (1, .8, .8), 14, 10)] if bite else []), name)
