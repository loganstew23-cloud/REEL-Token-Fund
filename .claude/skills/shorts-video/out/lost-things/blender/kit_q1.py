"""Kit q1 for Lost Things (shots 02, 03, 04).   import kit_q1 as Q
Q.block(s, mode, KEYF, file)  like A.render_block, but also takes half frames ('10.5') and lists ('1,8.5,20'): one process, pictures go to $OUT (default renders/tmp).
Q.k(o, f, loc, rot, s)        key any object (rot in degrees)
Q.sit_solve(...)              see shot 02 | Q.wink(c) adds a face 'wink' (one eye open) to a Blocky
Q.bedroom() | Q.sea(...)      shot 03 | Q.bathroom() | Q.kidbike()  shot 04
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler, noise
import world as W
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
M, mk, sm, rad, two, join, put, light = W.M, W.mk, W.sm, math.radians, W.two, W.join, W.put, W.light
lerp = lambda a, b, t: a + (b - a) * t

def block(s, mode, KEYF, file):
    if ',' not in mode and '.' not in mode: return A.render_block(s, mode, KEYF, file)
    out = os.environ.get('OUT', os.path.join(W.HERE, '..', 'renders', 'tmp')); os.makedirs(out, exist_ok=True); nn = os.path.basename(file)[4:6]
    c = s.cycles; c.max_bounces = min(c.max_bounces, 4); c.diffuse_bounces = min(c.diffuse_bounces, 2); c.glossy_bounces = min(c.glossy_bounces, 2); c.transmission_bounces = min(c.transmission_bounces, 2); c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False; c.use_adaptive_sampling = True; c.adaptive_threshold = max(c.adaptive_threshold, .04); c.adaptive_min_samples = 4
    for q in mode.split(','):
        f = float(KEYF.get(q, q)); s.frame_set(int(f), subframe=f - int(f)); T.render(os.path.join(out, f's{nn}_{f:05.1f}.jpg'))
def k(o, f, loc=None, rot=None, s=None): A.key_obj(o, f, loc, rot, s)

def ik(c, side, hand, pole=(0, 0, -1), up=.86):
    """Two-bone arm: hand centre exactly on the world point `hand` (or as near as the arm reaches), elbow bent toward the world direction `pole`. Call after the pose, before key(). Returns the miss in metres."""
    bpy.context.view_layer.update(); sh, el = c.sh[side], c.el[side]; mw = sh.parent.matrix_world; S = mw @ sh.location; U = c.U * mw.to_scale().x; L1, L2 = .75 * U, up * U
    d = Vector(hand) - S; D = max(abs(L1 - L2) + 1e-4, min(L1 + L2 - 1e-4, d.length)); miss = d.length - D; n = d.normalized(); p = Vector(pole); p = (p - n * p.dot(n)); p = p.normalized() if p.length > 1e-5 else n.orthogonal().normalized()
    ca = (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D); u = n * ca + p * math.sqrt(max(0, 1 - ca * ca)); E = S + u * L1; f = (S + n * D - E).normalized(); cl = max(-1, min(1, u.dot(f))); le = math.acos(cl); Rz = -u; Ry = (u * cl - f); Ry = Ry.normalized(); Rx = Ry.cross(Rz)
    R = mw.to_3x3().normalized().inverted() @ Matrix((Rx, Ry, Rz)).transposed(); sh.rotation_euler = R.to_euler('XYZ', sh.rotation_euler); el.rotation_euler = (-le, 0, 0); return miss

# ==================================================================================== SHOT 02
def keyring(loc=(0, 0, 0), s=1.0):
    """Big bunch: steel ring, three keys fanned out, a fat orange fob. Lies flat, about .3 m wide."""
    e = B.empty('KeyBunch', loc); e.scale = (s,) * 3; St = M('KeySteel', '#e4ecf6', .22, .7)
    T.tube('kr', [(.05 * math.cos(q), .05 * math.sin(q), .012) for q in [j * math.tau / 20 for j in range(21)]], .006, St).parent = e
    for j, a in enumerate((150, 195, 240)):
        q = lambda r_, w=0: (r_ * math.cos(rad(a)) - w * math.sin(rad(a)), r_ * math.sin(rad(a)) + w * math.cos(rad(a)), .008 + .013 * j); St2 = M('KeySt%d' % j, ('#f2f6ff', '#ffd860', '#c8d4e6')[j], .22, .5)
        T.cyl('kh', .034, .034, .013, q(.075), St2, seg=18).parent = e
        for r_, w, sz in ((.145, 0, (.13, .018, .013)), (.185, .014, (.018, .024, .013)), (.205, .012, (.012, .020, .013))): B.rbox('ks', sz, q(r_, w), St2, e, .003, (0, 0, rad(a)))
    B.rbox('kf', (.13, .075, .03), (.12, .02, .016), M('KeyFob', '#ff5a2e', .4), e, .012, (0, 0, rad(10))); B.rbox('kf2', (.075, .035, .034), (.125, .021, .017), M('KeyFob2', '#ffe04a', .4), e, .008, (0, 0, rad(10))); return e
def pizza(loc, rz=0):
    """Open pizza box with two slices left."""
    e = B.empty('Pizza', loc, None, (0, 0, rad(rz))); C = M('PzBox', '#f0d8b0', .9); Rd = M('PzRed', '#e8403a', .8)
    P = [T.box('p', (.40, .40, .015), (0, 0, .01), C)] + [T.box('p', (.40, .012, .05), (0, y, .03), C) for y in (-.2, .2)] + [T.box('p', (.012, .40, .05), (x, 0, .03), C) for x in (-.2, .2)] + [T.box('l', (.40, .40, .012), (0, .245, .235), C, rot=(rad(75), 0, 0)), T.box('l2', (.26, .26, .008), (0, .233, .235), Rd, rot=(rad(75), 0, 0))]
    for a in (20, 80):
        bm = bmesh.new(); v = [bm.verts.new(p) for p in [(0, 0, 0)] + [(.17 * math.cos(rad(a + t)), .17 * math.sin(rad(a + t)), 0) for t in (0, 15, 30, 45)]]; f = bm.faces.new(v); r = bmesh.ops.extrude_face_region(bm, geom=[f]); [setattr(x.co, 'z', .022) for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj('sl', bm, M('PzCheese', '#ffc23a', .6)); o.location = (-.03, -.05, .02); P.append(o)
        P += [T.cyl('pe', .022, .022, .008, (-.03 + r_ * math.cos(rad(a + t)), -.05 + r_ * math.sin(rad(a + t)), .044), Rd, seg=12) for r_, t in ((.07, 22), (.125, 12), (.125, 34))]
    o = put(join(P, 'PizzaM'), (0, 0, 0)); o.parent = e; return e

# ==================================================================================== SHOT 03: MY BEDROOM
WX, WZ0, WZ1, WW = .45, 1.50, 2.90, 1.60                                     # window: middle x, sill, top, width
BY, RW, RH = 2.3, 2.7, 3.9                                                   # back wall y, half width, height
def stripes(name, a, b, per=.5, axis='X', rough=.85):
    if name in B._M: return B._M[name]
    g = mk(name); q = g.xyz(g.g.outputs['Position'])[axis]; f = g.math('FRACT', g.math('DIVIDE', q, per)); g.L.new(g.mix(g.math('GREATER_THAN', f, .5), a, b), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = rough; T.add_haze(g.N, g.L, g.p); return g.m
def glass(name='PaneGlass', tint='#cfe8ff', streak=.05):
    """See-through pane with soft white streaks."""
    if name in B._M: return B._M[name]
    g = mk(name); tr = g.N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*B.lin(tint), 1); em = g.N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.8, .9, 1, 1); q = g.xyz(g.tc.outputs['Object']); u = g.math('ADD', q['X'], g.math('MULTIPLY', q['Z'], .6))
    g.L.new(g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', g.rng(u, .05, .06), g.rng(u, .20, .19)), g.math('MULTIPLY', g.rng(u, .25, .26), g.rng(u, .30, .29))), streak * T.gain()), em.inputs[1]); ad = g.N.new('ShaderNodeAddShader'); g.L.new(tr.outputs[0], ad.inputs[0]); g.L.new(em.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def digits(txt, w, h, m, parent, loc, gap=.35):
    """Seven-segment number made of blocks, front to -Y, centred on loc. ':' = two dots."""
    SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}; t = w * .20; W_ = [w * .45 if c == ':' else w for c in txt]; x = -(sum(W_) + gap * w * (len(txt) - 1)) / 2; o = []
    for c, ww in zip(txt, W_):
        cx = x + ww / 2
        if c == ':': o += [T.box('dt', (t * 1.2, .012, t * 1.2), (cx, 0, z), m) for z in (-h * .2, h * .2)]
        else:
            P = dict(a=(0, h / 2, 1), g=(0, 0, 1), d=(0, -h / 2, 1), f=(-w / 2, h / 4, 0), b=(w / 2, h / 4, 0), e=(-w / 2, -h / 4, 0), c=(w / 2, -h / 4, 0))
            for s_ in SEG[c]: px, pz, hz = P[s_]; o.append(T.box('sg', (w * .92, .012, t) if hz else (t, .012, h / 2 * .92), (cx + px, 0, pz), m))
        x += ww + gap * w
    j = put(join(o, 'Digits' + txt.replace(':', '_')), loc); j.parent = parent; return j
def bedroom():
    """Night bedroom, back wall y 2.3, x +-2.7, ceiling 3.9, open to -Y (walls run to y -8). Returns dict(panes=[(hinge empty, side)], curtains=[..], lamp=ceiling lamp empty)."""
    Wl = stripes('BedWall', '#6278ee', '#7a90ff', .46); Wt = M('RowTrim', '#fffaf0', .5); a0, a1 = WX - WW / 2, WX + WW / 2; y = BY + .08
    for x0, x1, z0, z1 in ((-RW - .2, a0, 0, RH), (a1, RW + .2, 0, RH), (a0, a1, 0, WZ0), (a0, a1, WZ1, RH)): T.box('bw', (x1 - x0, .16, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), Wl)
    Ws = stripes('BedWallS', '#6278ee', '#7a90ff', .46, 'Y'); [T.box('sw', (.1, 10.5, RH), (s_ * (RW + .05), BY - 5.2, RH / 2), Ws) for s_ in (-1, 1)]; T.box('fl', (2 * RW, 10.5, .1), (0, BY - 5.2, -.05), BT.wood_floor()); T.box('ce', (2 * RW + .3, 10.5, .1), (0, BY - 5.2, RH + .05), M('BedCeil', '#e8dcff', .85))
    T.box('cr', (2 * RW, .08, .16), (0, BY - .04, RH - .08), Wt); T.box('sk', (2 * RW, .05, .18), (0, BY - .02, .09), Wt); [T.box('crs', (.08, 10.4, .16), (s_ * (RW - .04), BY - 5.2, RH - .08), Wt) for s_ in (-1, 1)]
    for x in (a0 - .06, a1 + .06): T.box('wf', (.14, .26, WZ1 - WZ0 + .28), (x, BY, (WZ0 + WZ1) / 2), Wt)
    T.box('wf', (WW + .26, .25, .15), (WX, BY, WZ1 + .07), Wt); T.box('ws', (WW + .5, .40, .10), (WX, BY - .06, WZ0 - .05), Wt); G = glass(); panes, cur = [], []
    for s_ in (-1, 1):
        e = B.empty(f'Pane{s_}', (WX + s_ * WW / 2, BY - .06, WZ0)); w, h = WW / 2 - .01, WZ1 - WZ0; c = -s_ * w / 2; P = [T.box('p', (.08, .06, h), (x, 0, h / 2), Wt) for x in (-s_ * .04, -s_ * (w - .04))] + [T.box('p', (w, .052, .08), (c, 0, z), Wt) for z in (.04, h - .04)] + [T.box('p', (w, .04, .045), (c, 0, h / 2), Wt)]
        put(join(P, f'PaneF{s_}'), (0, 0, 0), parent=e); g_ = T.box('pg', (w - .1, .012, h - .1), (0, 0, 0), G); g_.location = (c, 0, h / 2); g_.parent = e; g_.visible_shadow = False; T.sphere('kn', .03, (-s_ * (w - .05), -.05, h * .42), M('Brass', '#ffc24a', .25, .7), seg=10, ring=7).parent = e; panes.append((e, s_))
        q = B.empty(f'Curt{s_}', (WX + s_ * (WW / 2 + .22), BY - .16, WZ1 + .22)); Cu = two('BedCurt', '#ffc83a', '#ffd860', 3, .9); [B.rbox('cu', (.13, .10, 1.85), (s_ * (j - 1) * .115, -.02 * (j % 2), -.92), Cu, q, .045) for j in range(4)]; cur.append((q, s_))
    T.cyl('rod', .022, .022, WW + 1.3, (WX, BY - .16, WZ1 + .25), M('Brass', '#ffc24a', .25, .7), seg=10, rot=(0, rad(90), 0))
    # walls: pictures, shelf, plant
    for x, z, w, h, c in ((-1.25, 2.75, .62, .46, 7), (-2.05, 2.35, .44, .56, 3), (-1.32, 2.12, .38, .30, 2)): T.box('pf', (w, .05, h), (x, BY - .03, z), M('Brass', '#ffc24a', .25, .7)); T.box('pi', (w - .08, .06, h - .08), (x, BY - .035, z), W._c(c, 'Pic'))
    T.sphere('psun', .09, (-1.38, BY - .06, 2.80), M('PicSun', '#ffe04a', .7), (1, .2, 1), 16, 10); T.box('phil', (.54, .065, .12), (-1.25, BY - .036, 2.62), M('PicHill', '#3fa860', .8))
    T.box('sh', (.05, 2.0, .05), (0, 0, -9), Wt)
    Wd = N_wood(); T.box('shr', (.30, 1.9, .05), (RW - .16, .9, 2.55), Wd); r = random.Random(4); [T.box('bo', (.2, r.uniform(.05, .08), r.uniform(.24, .36)), (RW - .15, .15 + j * .085, 2.72), W._c(j * 4 + 1, 'Book')) for j in range(11)]; W.item('ball', (RW - .17, 1.35, 2.58), (0, 0, 0), 1.3, 1); W.item('duck', (RW - .17, 1.66, 2.58), (0, 0, -60), 1.4)
    T.cyl('rug', 1.5, 1.5, .02, (-.2, -.9, .01), M('RugP', '#ff7a5a', .95), seg=48); T.cyl('rug2', 1.2, 1.2, .026, (-.2, -.9, .012), M('RugC', '#fff0d0', .95), seg=48); T.cyl('rug3', .8, .8, .032, (-.2, -.9, .014), M('RugP', '#ff7a5a', .95), seg=48)
    e = B.empty('BedLamp', (1.12, .1, RH)); T.cyl('lw', .012, .012, .40, (0, 0, -.2), M('LostBlack', '#2c2838', .4), seg=6).parent = e; T.sphere('ls', .30, (0, 0, -.62), M('PaperLamp', '#fff0d8', .8, emit=.12), (1, 1, .86), 28, 18).parent = e
    for q in range(5): z = -.62 + (q - 2) * .10; r_ = .302 * math.sqrt(max(.01, 1 - ((z + .62) / .258) ** 2)); T.tube('lr', [(r_ * math.cos(t), r_ * math.sin(t), z) for t in [j * math.tau / 24 for j in range(25)]], .006, M('PaperRib', '#e0b080', .8)).parent = e
    return dict(panes=panes, curtains=cur, lamp=e)
def N_wood(): return W.N.wood('BedWood', '#b0683a', '#cc8450')
def night_outside(z=-6.2):
    """What the window shows: moon and the roofs across the lane."""
    T.sphere('Moon', 1.3, (4.6, 24, 11.5), B.glow('MoonDisc', '#fff4d0', 1.5), seg=32, ring=20)
    for k_, x, y, zz in ((2, -6.5, 14, z), (3, 1.2, 15, z - .8), (6, 9.0, 14, z), (4, 17, 16, z)): put(W.house_mesh(k_), (x, y, zz), (0, 0, 0))
def clock(loc=(0, 0, 0), rz=0, txt='3:00'):
    """Fat red bedside clock, glowing digits, two bells."""
    e = B.empty('Clock', loc, None, (0, 0, rad(rz))); R = M('ClkRed', '#ff4a4a', .35); B.rbox('ck', (.46, .20, .28), (0, 0, .17), R, e, .06); B.rbox('cf', (.39, .03, .20), (0, -.095, .175), M('ClkFace', '#14102a', .25), e, .01); digits(txt, .075, .13, B.glow('ClkDig', '#6affd8', 1.9), e, (0, -.114, .175))
    for s_ in (-1, 1): T.sphere('cb', .065, (s_ * .13, 0, .33), M('Brass', '#ffc24a', .25, .7), (1, 1, .75), 16, 10).parent = e; T.cyl('cl', .02, .03, .05, (s_ * .15, 0, .02), M('Brass', '#ffc24a', .25, .7), seg=10).parent = e
    return e
def bedlamp(loc):
    e = B.empty('NightLamp', loc); T.cyl('nb', .09, .06, .05, (0, 0, .025), M('Brass', '#ffc24a', .25, .7), seg=18).parent = e; T.sphere('nm', .075, (0, 0, .12), M('LampTeal', '#2fb8a8', .3), seg=18, ring=12).parent = e; T.cyl('ns', .02, .02, .12, (0, 0, .22), M('Brass', '#ffc24a', .25, .7), seg=8).parent = e; T.cyl('nh', .17, .10, .20, (0, 0, .36), M('NShade', '#ffd890', .7, emit=1.1), seg=24).parent = e; return e
def bed():
    """Double bed 2.35 x 1.7 (head at -X), all under one empty in the middle of its floor. Mattress top z .58."""
    e = B.empty('Bed', (0, 0, 0)); Wd = N_wood(); Wh = M('Sheet', '#fff6ea', .9)
    for n, sz, l, m, b in (('fr', (2.35, 1.66, .20), (0, 0, .27), Wd, .03), ('mt', (2.24, 1.60, .26), (0, 0, .45), Wh, .08), ('hb', (.10, 1.78, 1.15), (-1.19, 0, .60), Wd, .05), ('fb', (.10, 1.74, .62), (1.19, 0, .36), Wd, .04)): B.rbox('bd' + n, sz, l, m, e, b)
    [T.sphere('bk', .075, (x, y, z), M('Brass', '#ffc24a', .25, .7), seg=16, ring=10).__setattr__('parent', e) for x, z in ((-1.19, 1.22), (1.19, .72)) for y in (-.82, .82)]; [T.box('bl', (.10, .10, .30), (x, y, .12), Wd).__setattr__('parent', e) for x in (-1.16, 1.16) for y in (-.78, .78)]
    B.rbox('pw', (.46, .92, .17), (-.88, 0, .60), M('Pillow', '#bfe6ff', .9), e, .075); return e
def quilt(parent, px, th=.395):
    """Patchwork quilt over a lying body (pelvis at x = px, body top th over the mattress). Shape key 'sit' pulls the chest part down to the lap. Returns the object."""
    X0, X1, Y = px - .50, 1.13, .90; nx, ny = 48, 44; cols = [M(f'Qu{i}', c, .92) for i, c in enumerate(('#ffd23f', '#ff6a5a', '#fff2dc', '#38b88a', '#ff9ac0', '#3f8fe0'))]; bm = bmesh.new(); L = bm.verts.layers.float_vector.new('sit'); g_ = []
    def z(x, y):
        ay = abs(y); w = .75 if x < px + .16 else lerp(.75, .42, sm(px + .16, px + .42, x)); h = th * (sm(w + .07, w - .02, ay)) * sm(1.02, .86, x); h = max(h, .045) + .012 * noise.noise(Vector((x * 5, y * 5, 2))); return .58 + h if ay < .80 else .58 + h - .30 * sm(.80, .90, ay)
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            x = X0 + (X1 - X0) * i / nx; y = -Y + 2 * Y * j / ny; v = bm.verts.new((x, min(.86, max(-.86, y)), z(x, y))); t = sm(px + .52, px - .50, x); xs = lerp(x, px + .27 + .10 * (x - X0), t) if x < px + .52 else x; zs = z(px + .45, y) + .05 * math.sin(t * 9) * t + .05 * t * (abs(y) < .6); v[L] = (xs, v.co.y, lerp(v.co.z, zs, min(1, 2 * t))); row.append(v)
        g_.append(row)
    for i in range(nx):
        for j in range(ny): f = bm.faces.new((g_[i][j], g_[i + 1][j], g_[i + 1][j + 1], g_[i][j + 1])); a, b = i * 8 // nx, j * 8 // ny; f.material_index = 2 if i < 3 else (a * 5 + b * 3 + (a * b) % 2) % 6; f.smooth = True
    me = bpy.data.meshes.new('Quilt'); bm.to_mesh(me); bm.free(); [me.materials.append(c) for c in cols]; o = bpy.data.objects.new('Quilt', me); T.link(o); o.parent = parent; at = [tuple(d.vector) for d in me.attributes['sit'].data]
    o.shape_key_add(name='Basis'); sk = o.shape_key_add(name='sit'); [setattr(sk.data[n], 'co', p) for n, p in enumerate(at)]; sk.value = 0; md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .035; md.offset = 1; return o
def wink(c, open_side=-1):
    """New face 'wink': one eye open (open_side +1 = its left, -1 = its right), the other shut."""
    g = B.empty(f'{c.name}.f_eyes_wink', (0, 0, 0), c.head); B.FACE.add(g.name); c.faces['eyes_wink'] = g
    for src, sd in (('eyes', open_side), ('eyes_shut', -open_side)):
        for o in list(c.faces[src].children):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x * sd < 0], context='VERTS'); me = o.data.copy(); bm.to_mesh(me); bm.free(); q = o.copy(); q.data = me; q.name = o.name + '_w'; q.animation_data_clear(); T.link(q); q.parent = g
            if o in c.irises: c.irises.append(q)
    g.scale = (.001,) * 3; c.EXPR = dict(c.EXPR, wink=('flat', 'eyes_wink', 'brow_smirk'))

def sock_fill():
    if 'SockFill' in B._M: return B._M['SockFill']
    g = mk('SockFill'); vo = g.N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 3.2; g.L.new(g.tc.outputs['Object'], vo.inputs['Vector']); r = g.xyz(vo.outputs['Color']); P = g.xyz(g.tc.outputs['Object']); a = g.math('MULTIPLY', r['Y'], 6.28)
    st_ = g.math('GREATER_THAN', g.math('FRACT', g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', P['X'], g.math('COSINE', a)), g.math('MULTIPLY', P['Y'], g.math('SINE', a))), 7.0)), .5); c1 = g.ramp(r['X'], [(i / 9, x) for i, x in enumerate(W.COL)], 'CONSTANT'); c2 = g.ramp(r['Z'], [(i / 9, x) for i, x in enumerate(W.COL[::-1])], 'CONSTANT')
    g.L.new(g.mix(.45, g.mix(st_, c1, c2), '#3a2060'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .95; T.add_haze(g.N, g.L, g.p); return g.m
class Sea:
    """Flood of socks through the window. h(x, y, f) = its height; level(f) = the flat part."""
    def __init__(s, F, f0=27.5, top=1.42, f1=44.0): s.F, s.f0, s.f1, s.top = F, f0, f1, top
    def level(s, f): return s.top * sm(s.f0 + .3, s.f1 + 3, f) if f > s.f0 else 0
    def h(s, x, y, f, lag=0):
        d = math.hypot(x - WX, y - 1.9); fr = .62 * (f - s.f0 - 1.0); m = sm(fr + .5, fr - .9, d + lag)
        if m <= 0: return -.12
        return (s.level(f) + .16 * m + (.42 * math.exp(-d * d / .9) + .10 * math.exp(-(d - fr) ** 2 / .5)) * sm(s.f0 + 1, s.f0 + 6, f)) * m - .12 * (1 - m) + .05 * m * (noise.noise(Vector((x * 1.3, y * 1.3, f * .09))) + .7 * math.sin(x * 1.7 + y * 1.1 + f * .35) * .5)
    def build(s, n=1000, seed=2, y0=-4.4):
        nx, ny = 34, 44; bm = bmesh.new(); P = [(-RW + 2 * RW * i / nx, y0 + (BY - y0) * j / ny) for i in range(nx + 1) for j in range(ny + 1)]; vs = [bm.verts.new((x, y, -.2)) for x, y in P]; [bm.faces.new((vs[i * (ny + 1) + j], vs[(i + 1) * (ny + 1) + j], vs[(i + 1) * (ny + 1) + j + 1], vs[i * (ny + 1) + j + 1])) for i in range(nx) for j in range(ny)]
        o = T.mesh_obj('SockSea', bm, sock_fill(), True); o.shape_key_add(name='Basis'); fs = [s.f0] + [f for f in range(28, s.F + 6, 2)]
        for q, f in enumerate(fs):
            sk = o.shape_key_add(name=f'k{q}'); sk.value = 0; [setattr(sk.data[i], 'co', (x, y, s.h(x, y, f, 2.2 * sm(40, 34, f)) - .07)) for i, (x, y) in enumerate(P)]
            for g, v in ((q - 1, 0), (q, 1), (q + 1, 0)):
                if 0 <= g < len(fs): sk.value = v; sk.keyframe_insert('value', frame=fs[g])
        s.lin = o.data.shape_keys; r = random.Random(seed); s.socks = []
        for i in range(n):
            late = i >= n - 90; tx, ty = r.uniform(-RW + .12, RW - .12), r.uniform(-3.1, BY - .15); d = math.hypot(tx - WX, ty - 1.9)
            if late: tx, ty = WX + r.uniform(-1, 1), 1.9 - r.uniform(0, 1.3); d = math.hypot(tx - WX, ty - 1.9); te = r.uniform(38, s.F + 2)
            else: te = s.f0 + .1 + max(0, (5.9 - d) / 5.9) ** 1.0 * 11 * r.uniform(.55, 1) + r.uniform(0, 2.0)
            q = W.item('sock', (0, 0, 0), (0, 0, 0), r.uniform(1.3, 1.9) * (1 if ty > -1.2 else .74), r.randrange(9)); q.rotation_mode = 'XYZ'; ux, uz = r.uniform(-.62, .62), r.uniform(.15, 1.15); a = Vector((WX + ux + r.uniform(-.8, .8), 5.2, 3.6 + r.random())); b = Vector((WX + ux * .9, BY + .1, WZ0 + uz)); lx, ly = WX + ux * 1.3, 1.9 - r.uniform(.1, 1.5); ld = 2.6; yaw, tl = r.uniform(0, 6.28), (r.uniform(-.35, .35), r.uniform(-.35, .35)); sp = [r.uniform(-1, 1) for _ in range(3)]; dur = max(2.0, math.hypot(tx - lx, ty - ly) / .60); up = r.uniform(-.01, .07)
            def at(f):
                if f <= te: t = f - te; p = b + (b - a) * (t / 2.5); return p, 1.0, t
                if f < te + ld: t = (f - te) / ld; z1 = max(0, s.h(lx, ly, te + ld)); p = Vector((lerp(b.x, lx, t), lerp(b.y, ly, t), b.z + .25 * t - (b.z + .25 - z1) * t * t)); return p, 1 - .4 * t, f - te
                t = min(1, (f - te - ld) / dur); t = 1 - (1 - t) ** 1.6; x, y = lerp(lx, tx, t), lerp(ly, ty, t); dk = .30 * sm(1.42, 1.22, abs(x + .02)) * sm(-.16, .06, y) * sm(1.86, 1.66, y) * sm(36, 33, f); return Vector((x, y, max(.0, s.h(x, y, f)) + up - dk)), .6 * (1 - t), f - te   # dk: nothing pokes through the bed rails before it floats
            ks = [te - 2.5, te, te + 1.3, te + ld]; f = te + ld
            while f < s.F + 5: f += 2 if f < te + ld + dur else 3; ks.append(f)
            for f in ks: p, w, t = at(f); q.location = p; q.rotation_euler = (tl[0] + sp[0] * w * 1.6 * math.cos(t * .5), tl[1] + sp[1] * w * 1.6 * math.sin(t * .6), yaw + sp[2] * min(t, 14) * .12); q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
            if ks[0] > 1: q.hide_render = True; q.keyframe_insert('hide_render', frame=0); q.hide_render = False; q.keyframe_insert('hide_render', frame=ks[0])
            s.socks.append(q)
        return s

# ==================================================================================== SHOT 04: MY BATHROOM
DX, DW, DH = 1.42, 1.22, 2.25                                                # glass door in the back wall: middle x, width, height
BBY = 1.75                                                                   # back wall y
SINK = (-.62, -1.02, .88)                                                    # middle of the bowl, z of the counter top
def tiles(name, a, b, grout, size=.2, axes='XZ'):
    if name in B._M: return B._M[name]
    g = mk(name); P = g.xyz(g.g.outputs['Position']); u, v = (g.math('DIVIDE', P[k_], size) for k_ in axes); e = lambda q: g.math('GREATER_THAN', g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', q), .5)), .465); c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('FLOOR', u), c.inputs[0]); g.L.new(g.math('FLOOR', v), c.inputs[1]); w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector'])
    gr = g.math('MAXIMUM', e(u), e(v)); g.L.new(g.mix(gr, g.mix(w.outputs['Value'], a, b), grout), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .22; T.add_haze(g.N, g.L, g.p); return g.m
def tooth(k=0):
    """Cute blocky milk tooth, crown up (+Z), two pointed roots down, origin in the middle. About .13 m tall."""
    def mk_():
        m = M('Tooth%d' % (k % 2), ('#ffffff', '#fbfdff')[k % 2], .16, emit=.10); w = (.092, .080, .086)[k % 3]; o = [B.rbox('a', (w, w * .74, .058), (0, 0, .028), m, None, .022)]; [o.append(T.cyl('b', .006, w * .20, .075, (s_ * w * .29, 0, -.030), m, seg=12, rot=(0, rad(9 * s_), 0))) for s_ in (-1, 1)]
        return o + [B.rbox('c', (w * .44, w * .70, .034), (s_ * w * .24, 0, .054), m, None, .015) for s_ in (-1, 1)]
    return W._once(f'P_tooth{k % 6}', mk_)
def sink():
    """Wooden vanity with a square white basin sunk in it (inside about .56 x .40, .15 deep), brass tap at the camera side."""
    x, y, z = SINK; Wh = M('SinkW', '#ffffff', .15); Wd = N_wood(); Br = M('Brass', '#ffc24a', .25, .7); a, b, t = .34, .25, .07
    B.rbox('vb', (1.36, .58, z - .22), (x, y, (z - .22) / 2), Wd, None, .03); [B.rbox('vd', (.60, .03, .52), (x + s_ * .33, y + .295, .36), M('VanDoor', '#ff9a5a', .6), None, .02) for s_ in (-1, 1)]
    for sz, l in (((.40, .74, .06), (x - a - .24, y, z - .03)), ((.40, .74, .06), (x + a + .24, y, z - .03)), ((2 * a + .12, .16, .06), (x, y - b - .13, z - .03)), ((2 * a + .12, .10, .06), (x, y + b + .09, z - .03))): B.rbox('vt', sz, l, M('CounterT', '#ffe9c8', .35), None, .012)
    for sz, l in (((2 * a + t, t, .20), (x, y - b, z - .06)), ((2 * a + t, t, .20), (x, y + b, z - .06)), ((t, 2 * b - t + .03, .192), (x - a + .003, y, z - .06)), ((t, 2 * b - t + .03, .192), (x + a - .003, y, z - .06)), ((2 * a, 2 * b, .03), (x, y, z - .15))): B.rbox('vs', sz, l, Wh, None, .025)
    T.cyl('dr', .035, .035, .012, (x, y, z - .132), Br, seg=18)
    cx, cy = x + .54, y - .02; T.cyl('cu', .052, .062, .13, (cx, cy, z + .065), M('CupP', '#ff6a9a', .3), seg=20); T.cyl('cui', .055, .055, .004, (cx, cy, z + .130), M('CupIn', '#8a2a50', .8), seg=20)
    for j, (dx, dy, c) in enumerate(((.05, .02, '#3fd06a'), (-.04, .03, '#ffd23f'))): a = Vector((cx, cy, z + .02)); b = Vector((cx + dx * 1.7, cy + dy * 1.7, z + .27)); T.tube('tb', [a, b], .011, M('Brush' + c, c, .3)); T.box('tbh', (.026, .034, .05), b, M('BrushH', '#ffffff', .6), rot=(0, dx * 3, 0))
    B.rbox('sd', (.20, .10, .02), (x + .02, y - .325, z + .008), M('SoapD', '#2fb8b0', .3), None, .008); B.rbox('so', (.13, .07, .045), (x + .02, y - .325, z + .038), M('Soap', '#ffa8c8', .4), None, .02)
    B.rbox('tp', (.20, .06, .035), (x - .36, y - .325, z + .018), M('Paste', '#ffffff', .3), None, .014, (0, 0, rad(14))); B.rbox('tps', (.10, .062, .037), (x - .37, y - .327, z + .018), M('PasteS', '#ff4a4a', .3), None, .012, (0, 0, rad(14))); T.cyl('tpc', .018, .018, .04, (x - .245, y - .296, z + .02), M('PasteC', '#3f8fe0', .3), seg=12, rot=(0, rad(90), rad(14)))
def bathroom():
    """Teal tiled bathroom at night. Camera side y < -1.6 (where the mirror hangs), back wall y 1.75, x -2.2..2.35, ceiling 3.0. Returns dict(door=hinge empty)."""
    x0, x1, h = -2.2, 2.35, 3.0; Wt = M('RowTrim', '#fffaf0', .5); Ti = tiles('BathT', '#24a6cc', '#45c2e0', '#d8fff4'); Ts = tiles('BathTS', '#24a6cc', '#45c2e0', '#d8fff4', .2, 'YZ'); Up = M('BathUp', '#ffd9a8', .8); d0, d1 = DX - DW / 2 - .08, DX + DW / 2 + .08; y = BBY + .08; zt = 1.6
    for a, b, z0, z1 in ((x0, d0, 0, h), (d1, x1, 0, h), (d0, d1, DH + .08, h)):
        if z0 < zt: T.box('w', (b - a, .16, zt - z0), ((a + b) / 2, y, (zt + z0) / 2), Ti)
        lo = max(z0, zt); T.box('w', (b - a, .15, h - lo), ((a + b) / 2, y, (h + lo) / 2), Up)
        if z0 < zt: T.box('bd', (b - a, .20, .07), ((a + b) / 2, y, zt), M('BathBand', '#ff7a5a', .3))
    for s_, x in ((-1, x0), (1, x1)): T.box('sw', (.1, 6, zt), (x + s_ * .05, -1.2, zt / 2), Ts); T.box('sw2', (.1, 6, h - zt), (x + s_ * .05, -1.2, (h + zt) / 2), Up); T.box('bd', (.12, 6, .07), (x + s_ * .05, -1.2, zt), M('BathBand', '#ff7a5a', .3))
    T.box('ce', (x1 - x0 + .2, 6.2, .1), ((x0 + x1) / 2, -1.2, h + .05), M('BathCeil', '#fff4e0', .85)); T.box('fl', (x1 - x0, 6, .1), ((x0 + x1) / 2, -1.2, -.05), tiles('BathF', '#fff4e4', '#ffe4d0', '#e8b8a0', .33, 'XY')); T.box('cr', (x1 - x0, .06, .12), ((x0 + x1) / 2, BBY - .02, h - .06), Wt)
    # door: white frame, hinged leaf with one big pane
    [T.box('df', (.12, .24, DH + .10), (DX + s_ * (DW / 2 + .05), BBY + .03, DH / 2 + .05), Wt) for s_ in (-1, 1)]; T.box('df', (DW + .22, .25, .12), (DX, BBY + .03, DH + .07), Wt); e = B.empty('BathDoor', (DX + DW / 2, BBY + .06, 0)); w = DW - .02
    P = [T.box('p', (.09, .07, DH), (-q, 0, DH / 2), Wt) for q in (.045, w - .045)] + [T.box('p', (w, .064, q), (-w / 2, 0, z), Wt) for z, q in ((.10, .18), (DH - .05, .09))]; put(join(P, 'BathDoorF'), (0, 0, .01), parent=e); g_ = T.box('pg', (w - .1, .012, DH - .2), (0, 0, 0), glass('DoorGlass', '#d8f0ff', .06)); g_.location = (-w / 2, 0, DH / 2 + .04); g_.parent = e; g_.visible_shadow = False
    T.sphere('kn', .045, (-w + .045, -.085, 1.05), M('Brass', '#ffc24a', .25, .7), seg=14, ring=10).parent = e
    # bath tub behind me, shower curtain, towel, shelf, plant, mat, picture
    Wh = M('TubW', '#ffffff', .2); B.rbox('tb', (1.75, .74, .56), (-1.25, 1.33, .30), Wh, None, .12); B.rbox('tb2', (1.55, .56, .05), (-1.25, 1.33, .565), M('TubWater', '#8fe4ff', .08), None, .02); r = random.Random(5); [T.sphere('fo', r.uniform(.05, .12), (-1.25 + r.uniform(-.68, .68), 1.33 + r.uniform(-.18, .18), .60), M('Foam', '#ffffff', .6), seg=12, ring=8) for _ in range(26)]; W.item('duck', (-.75, 1.22, .66), (0, 0, 30), 1.7)
    Sc = [two('ShowA', '#ffd23f', '#ffdc60', 3, .85), two('ShowB', '#fff6e4', '#ffffff', 3, .85)]; [B.rbox('sc', (.11, .09, 1.95), (-1.62 + j * .095, .95 + .03 * (j % 2), 1.42), Sc[j % 2], None, .04) for j in range(6)]; T.cyl('rod', .018, .018, 1.8, (-1.3, .95, 2.42), M('Brass', '#ffc24a', .25, .7), seg=10, rot=(0, rad(90), 0))
    T.cyl('tr', .014, .014, .60, (.40, BBY - .08, 1.38), M('Brass', '#ffc24a', .25, .7), seg=10, rot=(0, rad(90), 0)); B.rbox('tw', (.42, .05, .72), (.40, BBY - .08, 1.04), M('Towel', '#ff5a7a', .95), None, .02); [T.box('tws', (.424, .054, .05), (.40, BBY - .08, z), M('TowelS', '#fff6e4', .95)) for z in (.82, .90)]
    T.box('sh', (.80, .22, .05), (-.55, BBY - .10, 1.95), Wt); [T.cyl('bt', .045, .045, q, (-.85 + j * .14, BBY - .11, 1.975 + q / 2), W._c(j * 2 + 1, 'Bottle'), seg=14) for j, q in enumerate((.22, .15, .26, .18))]; W.N.potplant(-.28, BBY - .12, 1.97, .5, 2)
    B.rbox('mat', (1.0, .80, .014), (-.35, .20, .007), M('BathMat', '#ffb02e', .95), None, .02); B.rbox('dmat', (.95, .50, .04), (DX, BBY - .38, .02), M('DoorMat', '#8a5ae0', .95), None, .02)
    bx, by = 1.18, .18; Wk = N_wood(); T.cyl('lb', .24, .29, .46, (bx, by, .23), W.N.wood('Wicker', '#e0a860', '#f0c080'), seg=20); [T.cyl('lbr', .30 - .012 * q, .30 - .012 * q, .035, (bx, by, .45 - .13 * q), Wk, seg=20) for q in range(3)]; [B.rbox('lt', (.24, .20, .12), (bx + x_, by + y_, .50), W._c(c_, 'Laundry'), None, .05, (.3, .2 * c_, c_)) for x_, y_, c_ in ((-.10, .04, 2), (.09, -.08, 7), (.08, .10, 5))]; W.item('sock', (bx - .14, by - .20, .50), (60, 0, 20), 1.3, 0)
    e2 = B.empty('BathLamp', (.35, .35, h)); T.cyl('lw', .012, .012, .28, (0, 0, -.14), M('LostBlack', '#2c2838', .4), seg=6).parent = e2; T.sphere('lb', .15, (0, 0, -.40), B.glow('BathGlobe', '#ffe4b0', 1.25), seg=24, ring=16).parent = e2
    return dict(door=e, lamp=e2)
def yard():
    """Blue moonlit garden behind the door."""
    y0 = BBY + .2; Gr = two('YardGrass', '#2f9a5a', '#58c070', .9, .9); T.box('yg', (30, 40, .1), (0, y0 + 20, -.07), Gr); T.box('yp', (1.7, 2.4, .1), (DX, y0 + 1.2, -.05), BT.tex_mat('YardPave', '#a8a0d0', '#b8b0dc', '#7068a0', scale=1.1, msize=.02, rough=.8)); Wt = M('RowTrim', '#fffaf0', .5)
    [T.box('fe', (.16, .04, 1.05), (DX - 2.6 + j * .26, y0 + 4.4, .5), Wt) for j in range(30)]; [T.box('fr', (8, .05, .10), (DX + 1, y0 + 4.45, z), Wt) for z in (.35, .80)]
    [put(V_tree(k_), (x, y, 0), (0, 0, k_), s) for k_, x, y, s in ((1, DX - .9, y0 + 8.5, .75), (2, DX + 4.2, y0 + 8, .9))]; put(W.house_mesh(1), (DX + 1.8, y0 + 15, -.2), (0, 0, 0)); put(W.house_mesh(3), (DX + 10, y0 + 15, -.2), (0, 0, 0)); r = random.Random(2); [T.sphere('fl', .06, (DX + r.uniform(-1.6, 2.4), y0 + r.uniform(2.7, 4.2), r.uniform(.12, .3)), W._c(r.randrange(9), 'YFl'), seg=8, ring=6) for _ in range(22)]
def V_tree(k): return W.V.tree_mesh(k)
class KidBike:
    """Small old red kid's bike, front to -Y at rz 0: training wheels, white basket, ribbon streamers, a round lamp, big brass bell with a lever. root; front (steering); lever; bell; streamers[]."""
    def __init__(b, loc=(0, 0, 0), rz=0, s=1.0):
        b.root = B.empty('Bike', loc, None, (0, 0, rad(rz))); b.root.scale = (s,) * 3; Bk, Mt, Rd, Cr, Br = M('BkTyre', '#3a3448', .7), M('LostSteel', '#d8e0ea', .25, .8), M('BkRed', '#ff3040', .28), M('BkCream', '#fff4dc', .5), M('Brass', '#ffc24a', .25, .7); Y90 = (0, rad(90), 0); R_ = .25; O = lambda n, r, z=R_: [(0, r * math.cos(q), z + r * math.sin(q)) for q in [j * math.tau / n for j in range(n + 1)]]
        def wheel(nm, y, par):
            e = B.empty(nm, (0, y, R_), par); P = [T.tube('w', O(28, R_ - .035, 0), .036, Bk), T.tube('r', O(28, R_ - .075, 0), .014, Cr), T.cyl('h', .035, .035, .09, (0, 0, 0), Mt, seg=12, rot=Y90)] + [T.tube('s', [(0, (R_ - .07) * math.cos(q), (R_ - .07) * math.sin(q)), (0, -(R_ - .07) * math.cos(q), -(R_ - .07) * math.sin(q))], .006, Mt) for q in [j * math.pi / 5 for j in range(5)]]; put(join(P, nm + 'M'), (0, 0, 0), parent=e); return e
        b.wb = wheel('BkWb', .40, b.root); b.front = B.empty('BkFront', (0, -.24, .66), b.root); fr = B.empty('BkF0', (0, .24, -.66), b.front); b.wf = wheel('BkWf', -.38, fr)
        P = [T.tube('f', p, .030, Rd) for p in ([(0, .40, .25), (0, .06, .28)], [(0, .06, .28), (0, -.24, .60)], [(0, .14, .56), (0, -.24, .64)], [(0, .40, .25), (0, .14, .58)], [(0, .06, .28), (0, .16, .66)])] + [B.rbox('st', (.17, .26, .07), (0, .20, .70), M('BkSeat', '#fff4dc', .6), None, .03), B.rbox('mg', (.09, .34, .03), (0, .43, .53), Rd, None, .012, (rad(-12), 0, 0)), T.cyl('cg', .07, .07, .03, (.02, .06, .28), Mt, seg=14, rot=Y90)] + [B.rbox('pd', (.09, .10, .03), (s_ * .13, .06 + s_ * .09, .28 + s_ * .06), Bk, None, .01) for s_ in (-1, 1)]
        for s_ in (-1, 1): P += [T.tube('sw', O(18, .075, .085), .022, Bk), T.cyl('sh', .05, .05, .02, (0, 0, .085), Cr, seg=12, rot=Y90), T.tube('sa', [(s_ * .02, .40, .25), (s_ * .16, .42, .20), (s_ * .20, .42, .09)], .012, Mt)]; [setattr(o, 'location', o.location + Vector((s_ * .22, .42, 0))) for o in P[-3:-1]]
        put(join(P, 'BkFrame'), (0, 0, 0), parent=b.root)
        P = [T.tube('fk', [(s_ * .055, -.38, .25), (s_ * .05, -.27, .62)], .018, Rd) for s_ in (-1, 1)] + [B.rbox('fm', (.10, .30, .03), (0, -.37, .54), Rd, None, .012, (rad(8), 0, 0)), T.tube('stm', [(0, -.265, .60), (0, -.23, .88)], .022, Mt), T.tube('hb', [(-.30, -.14, .97), (-.20, -.20, .97), (0, -.24, .87), (.20, -.20, .97), (.30, -.14, .97)], .017, Mt)] + [T.cyl('g', .028, .028, .13, (s_ * .31, -.13, .97), M('BkGrip', '#33c6d0', .6), seg=12, rot=(0, rad(90), rad(-s_ * 28))) for s_ in (-1, 1)]
        P += [B.rbox('bs', (.30, .20, .18), (0, -.38, .80), Cr, None, .03)] + [B.rbox('bs2', (.304, .204, .03), (0, -.38, z), M('BkBand', '#ff9ac0', .6), None, .01) for z in (.76, .84)]; put(join(P, 'BkFork'), (0, 0, 0), parent=fr)
        T.cyl('lm', .065, .05, .07, (0, -.40, .655), Mt, seg=18, rot=(rad(90), 0, 0)).parent = fr; T.sphere('lg', .056, (0, -.435, .655), B.glow('BkLamp', '#fff0b0', 2.2), (1, .5, 1), 18, 12).parent = fr
        b.bell = B.empty('BkBell', (.15, -.235, .985), fr); T.sphere('bl', .062, (0, 0, .02), Br, (1, 1, .8), 20, 12).parent = b.bell; T.cyl('bb', .05, .05, .02, (0, 0, -.02), Mt, seg=18).parent = b.bell; b.lever = B.empty('BkLev', (0, 0, -.02), b.bell); T.tube('lv', [(0, 0, 0), (.05, -.06, .0), (.10, -.075, .02)], .011, Mt).parent = b.lever; T.sphere('lk', .02, (.105, -.077, .022), M('BkRed', '#ff3040', .28), seg=10, ring=7).parent = b.lever; b.stream = []
        for s_ in (-1, 1):
            e = B.empty('BkSt', (s_ * .37, -.10, .97), fr); b.stream.append((e, s_))
            for j in range(6): a = (j - 2.5) * .22; T.tube('rb', [(0, 0, 0), (s_ * .07, .02 + a * .06, .0), (s_ * (.11 + .02 * (j % 2)), .03 + a * .16, -.10), (s_ * (.10 + .03 * (j % 3)), .03 + a * .24, -.25 - .03 * (j % 2))], .011, W._c((1, 7, 4, 2, 6, 3)[j], 'Ribbon')).parent = e
    def ding(b, *fs):
        L = lambda f, x: Q_k(b.lever, f, (0, 0, x))
        L(0, 0)
        for f in fs:
            for df, v in ((-1.2, 0), (0, -58), (.8, 10), (1.6, 0)): L(f + df, v)
            for df, v in ((-.5, 0), (0, 9), (.5, -8), (1, 6), (1.5, -4), (2.2, 0)): Q_k(b.bell, f + df, (v, v * .7, 0))
def Q_k(o, f, r): k(o, f, rot=r)
def rings(loc, f, parent=None, n=2, s=1.0):
    """Little golden sound arcs that pop off a bell and fade by shrinking thin."""
    g = B.glow('DingGlow', '#ffe07a', 1.6)
    for j in range(n):
        for a0 in (-1, 1):
            o = T.tube('ding', [((.10 + .045 * j) * math.cos(q) * a0, 0, (.10 + .045 * j) * math.sin(q)) for q in [rad(-30 + 12 * i) for i in range(6)]], .008, g); o.location = loc; o.parent = parent; o.hide_render = True; o.keyframe_insert('hide_render', frame=0); o.hide_render = False; o.keyframe_insert('hide_render', frame=f + .5 * j); o.hide_render = True; o.keyframe_insert('hide_render', frame=f + 3 + .5 * j)
            for df, v in ((0, .7), (3.6, 1.5)): k(o, f + df, s=v * s)
