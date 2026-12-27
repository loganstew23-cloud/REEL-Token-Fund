"""World for 'If Everything You Ever Lost Came Back in One Night' (Roblox-style; steep lane of bright narrow wooden row houses with porches).   import world as W
Metres, Z up, keys in 12 fps units (rendered at 24 fps). Base kit = shadow-walked-out world (W.N: sky, haze, lights, crowd, umbrella, hill); its places are never reused.

START  s = W.setup(look, spp, pct) -> sets -> cast -> T.anim_setup(F) -> keys -> camera -> W.finish() -> A.render_block(...)
LOOK   'night' | 'evening' | 'day' | 'dinner' (day -> night with W.state) | 'morning' (indoor, sunny) | 'sunrise' (night palette 1 -> sunrise 0) | 'indoor' (indoor, night, warm)
STATE  W.state(f, night=0..1, lit=0..1)
AXES   A Blocky faces -Y at rot_z 0; +X = 90; +Y = 180; -X = -90. The LANE runs along Y (road |x| < 4, pavement 4..5.6) and climbs: height W.lz(y) (0 for y < 12). House fronts at |x| = 8, porch decks 5.9..8 at z +.8.
       MY HOUSE = left row, y = 0 (yellow, red door, porch swing chair). MRS. COLE = left row, y = 7.8 (pink). My driveway: x -8..-4, y -7..-4 (gap in the row).
SETS   W.lane(y0, y1, skip, far) the whole street | W.rowhouse(k, x, y, side) one house | W.porch_chair(loc, rz)
       W.living() room of shots 2 + 11 (4.6 x 4.4 m, floor z 0, back wall y = 2.2, sofa at (0, 1.2) facing -Y, open front y < -2.2)
THINGS W.item(kind, loc, rot, s) one lost thing, kinds = W.KINDS (real size) | W.scatter(n, area, ...) loose things on the ground
       W.flood(F, front(f), h, ...) rolling wave of lost things down the lane | W.pile(loc, R, H, snow) mountain of lost things
PROPS  W.red_shoe(loc, rot, s) the tiny red kid's shoe | W.hair_clip(loc, rot, s) the giant girl's green clip with a daisy (shot 6 on the pile, twin in her hair in 14, 15)
CAST   W.me() narrator | W.kid() me aged 8 (both shoes, or shoe=False) | W.cole() Mrs. Cole | W.folk(i) | W.crowd(spots, poses, faces)
       d = W.Dog(loc) Biscuit: d.stand(f, loc, rz, ...) | d.sit(f, ...) | d.run(f0, f1, a, b) | d.wag(f0, f1, amp) | d.head(f, nod, turn, tilt) | d.jaw = empty at the mouth (parent things to it)
       W.face_light(loc, power) soft warm lamp near faces (always use one at night)
"""
import bpy, bmesh, math, random, os, sys, importlib.util
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
import blocky_act as A
_sp = importlib.util.spec_from_file_location('shadkit', os.path.join(HERE, '..', '..', 'shadow-walked-out', 'blender', 'world.py')); N = importlib.util.module_from_spec(_sp); sys.modules['shadkit'] = N; _sp.loader.exec_module(N)
S, V, K = N.S, N.V, N.K; rad = math.radians; M = B.mat; two, join, put, sm, n2 = K.two, K.join, K.put, K.sm, K.n2; mk, light, st, state, boxes = V.mk, V.light, S.st, S.state, S._boxes
H, _P = N.H, N._P; crowd, folk, face_light, tint_glow = N.crowd, N.folk, N.face_light, N.tint_glow
_once = N._once
N.PAL['indoor'] = ('#0c1038', '#2a2468', '#7a4a9e', '#3a2a5e', '#d8b8c8', .62, (.6, (.7, .75, 1.0)), 42, -30, ('#5a3a78', 60, 900, .3), 1.0, '#6a4a96', .4)
N.PAL['night'] = ('#101a56', '#2f3f9a', '#8a6ad0', '#3a3a80', '#8fa0f0', .72, (2.0, (.66, .76, 1.0)), 44, -35, ('#4a4a9a', 60, 900, .55), 1.0, '#6a62b8', .6)
N.LOOKS.update(indoor=('indoor', 'indoor'), night=('night', 'night'), sunrise=('sunrise', 'night'), dinner=('evening', 'night'), dusk=('evening', 'night'))
def setup(look='night', spp=16, pct=100):
    s = N.setup(look, spp, pct)
    if look == 'indoor': state(None, 1.0, 0.0, 1.0)
    return s
finish = N.finish

# ==================================================================================== THE LANE
def lz(y): return .17 * max(0.0, y - 12) * sm(12, 40, y)
HOUSE = [('#ffd23f', '#e0402f', '#c8503c'), ('#ff8fb4', '#2f6fc0', '#5a4a8a'), ('#3fc0b8', '#ffb02e', '#c85a3c'), ('#ff8a4a', '#2f8a6a', '#4a5a9a'), ('#6fa8ff', '#ffd23f', '#a8443c'), ('#a8d84a', '#d83f7a', '#5a4a8a'), ('#b088f0', '#ffe07a', '#c8503c'), ('#ff6a5e', '#fff0d0', '#3f5a8a')]   # wall, door, roof
def win_mat():
    if 'RowWin' in B._M: return B._M['RowWin']
    g = mk('RowWin'); oi = g.N.new('ShaderNodeObjectInfo'); P = g.g.outputs['Position']; c = g.N.new('ShaderNodeVectorMath'); c.operation = 'SNAP'; g.L.new(P, c.inputs[0]); c.inputs[1].default_value = (2.6, 2.6, 3.0); w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector']); r = g.xyz(w.outputs['Color'])
    g.p.inputs['Base Color'].default_value = (*B.lin('#7fc4ee'), 1); g.p.inputs['Roughness'].default_value = .12; g.L.new(g.ramp(r['X'], [(0, '#ffc860'), (.5, '#ffe09a'), (.85, '#ff9f60')], 'CONSTANT'), g.p.inputs['Emission Color'])
    on = g.math('MULTIPLY', st(g.m.node_tree)['Lit'], g.math('GREATER_THAN', r['Y'], .22)); g.L.new(g.math('MULTIPLY', on, 1.25 * T.gain()), g.p.inputs['Emission Strength']); T.add_haze(g.N, g.L, g.p); return g.m
def house_mesh(k):
    """Narrow wooden house, front to -Y at y = 0, 7.2 m wide, 9 deep, floor at z .8, porch y -2.1..0."""
    key = f'P_row{k % 8}'
    if key in _P: return _P[key]
    wc, dc, rc = HOUSE[k % 8]; w, d = 7.2, 9.0; fl = (2, 3, 2, 3, 2, 3, 3, 2)[k % 8]; h = .8 + 3.1 * fl; Sd, Wt, Gl, Rf, Dr = V.siding(wc), M('RowTrim', '#fffaf0', .5), win_mat(), N._tilem(rc), M('RowDoor' + dc, dc, .35); Dk = N.wood('RowDeck', '#b07a4a', '#c89460')
    o = [T.box('b', (w, d, h), (0, d / 2, h / 2), Sd), T.box('base', (w + .1, d + .1, .75), (0, d / 2, .37), M('RowStone', '#8a86a0', .9))]
    rise = 3.6; bm = bmesh.new(); f_ = [bm.verts.new((x, y, z)) for y in (0, d) for x, z in ((-w / 2, h), (w / 2, h), (0, h + rise))]; bm.faces.new(f_[:3]); bm.faces.new(f_[3:][::-1]); o.append(T.mesh_obj('g', bm, Sd))   # steep gable to the street
    an = math.atan2(rise, w / 2); L_ = math.hypot(rise, w / 2) + .5
    for s_ in (-1, 1):
        o.append(T.box('r', (L_, d + 1.0, .18), (s_ * (w / 4 + .15), d / 2 - .1, h + rise / 2 - .06), Rf, rot=(0, s_ * an, 0))); o.append(T.box('rt', (L_, .14, .34), (s_ * (w / 4 + .15), -.58, h + rise / 2 - .08), Wt, rot=(0, s_ * an, 0)))
        o.append(T.box('cn', (.24, .24, h - .7), (s_ * (w / 2 - .05), 0, h / 2 + .35), Wt))
    o += [T.box('band', (w + .1, .16, .22), (0, -.04, z), Wt) for z in [.8 + 3.1 * q for q in range(1, fl + 1)]]; o += [T.cyl('gw', .55, .55, .1, (0, -.05, h + 1.25), Wt, seg=24, rot=(rad(90), 0, 0)), T.cyl('gg', .42, .42, .14, (0, -.05, h + 1.25), Gl, seg=24, rot=(rad(90), 0, 0))]
    def win(x, z, ww=1.15, hh=1.65):
        o.extend([T.box('wf', (ww + .3, .14, hh + .3), (x, -.05, z), Wt), T.box('wg', (ww, .18, hh), (x, -.05, z), Gl), T.box('wb', (.07, .22, hh), (x, -.05, z), Wt), T.box('wb', (ww, .22, .07), (x, -.05, z + .1), Wt), T.box('ws', (ww + .5, .3, .1), (x, -.12, z - hh / 2 - .18), Wt)])
        o.extend(T.box('sh', (.34, .1, hh + .2), (x + q * (ww / 2 + .36), -.05, z), Dr) for q in (-1, 1))
    for q in range(1, fl):
        z = .8 + 3.1 * q + 1.55; [win(x, z) for x in (-2.0, 1.9)]
        if (q + k) % 2:
            bx = M('RowBox', '#d8643c', .7); r = random.Random(k + q); o.append(T.box('fb', (1.6, .3, .26), (-2.0, -.3, z - 1.15), bx)); o += [T.sphere('fl', .13, (-2.0 + r.uniform(-.7, .7), -.3 + r.uniform(-.1, .1), z - .96 + r.uniform(0, .1)), M(('RowFlA', 'RowFlB')[j % 2], ('#ff4f7a', '#ffe04a')[j % 2], .7), seg=7, ring=5) for j in range(9)]
    win(1.75, 2.55, 1.9, 1.7); o += [T.box('dfr', (1.5, .16, 2.6), (-1.6, -.04, 2.1), Wt), T.box('door', (1.16, .22, 2.3), (-1.6, -.05, 1.95), Dr), T.box('dg', (.7, .26, .6), (-1.6, -.05, 2.6), Gl), T.sphere('kn', .06, (-1.2, -.2, 1.85), M('Brass', '#ffc24a', .25, .7), seg=10, ring=6)]
    # porch: deck, posts, rail, roof, steps
    o += [T.box('dk', (w - .1, 2.1, .16), (0, -1.05, .74), Dk), T.box('dkf', (w - .1, .1, .7), (0, -2.05, .35), Wt), T.box('pr', (w + .3, 2.5, .16), (0, -1.1, 3.75), Rf, rot=(rad(8), 0, 0)), T.box('prf', (w + .3, .12, .3), (0, -2.3, 3.5), Wt)]
    o += [T.cyl('po', .10, .10, 2.8, (x, -1.95, 2.2), Wt, seg=10) for x in (-3.4, -.7, 3.4)] + [T.box('rl', (4.0, .09, .09), (1.35, -1.95, 1.65), Wt)] + [T.box('rb', (.06, .06, .8), (-.55 + j * .32, -1.95, 1.22), Wt) for j in range(13)] + [T.box('st', (2.3, .42, .2), (-2.05, -2.3 - j * .36, .64 - j * .2), Dk) for j in range(3)]
    o += [T.sphere('pl', .12, (-1.6, -1.0, 3.35), B.glow('PorchBulb', '#ffd890', 2.0), seg=12, ring=8), T.box('ch', (.9, .9, 2.4), (w * .28, d * .6, h + rise * .75), M('RowBrick', '#b8583f', .9)), T.box('cht', (1.1, 1.1, .2), (w * .28, d * .6, h + rise * .75 + 1.2), Wt)]
    _P[key] = join(o, key); return _P[key]
def rowhouse(k, x, y, side=-1, z=None): return put(house_mesh(k), (x, y, lz(y) if z is None else z), (0, 0, rad(90 if side < 0 else -90)))
def porch_chair(loc=(-7.0, 1.9, .82), rz=90, s=1.0):
    """Two-seat wooden porch bench with a cushion, seat .46 high."""
    w, c = N.wood('BenchW', '#3f8fb0', '#5aa8c8'), M('BenchC', '#ff8a5a', .9)
    return put(_once('P_bench', lambda: [B.rbox('s', (1.3, .5, .07), (0, 0, .42), w, None, .02), B.rbox('b', (1.3, .07, .6), (0, .25, .78), w, None, .02, (rad(-8), 0, 0)), B.rbox('c', (1.2, .46, .1), (0, -.01, .5), c, None, .04)] + [T.box('l', (.07, .07, .42), (x, y, .21), w) for x in (-.6, .6) for y in (-.2, .22)] + [T.box('a', (.07, .5, .06), (x, 0, .72), w) for x in (-.62, .62)] + [T.box('a2', (.06, .06, .3), (x, -.2, .57), w) for x in (-.62, .62)]), loc, (0, 0, rad(rz)), s)
def lamp(x, y):
    z = lz(y); D = M('LampGreen', '#1f6a5a', .4, .3); return put(_once('P_rlamp', lambda: [T.cyl('a', .15, .10, .5, (0, 0, .25), D, seg=10), T.cyl('b', .05, .05, 3.0, (0, 0, 1.9), D, seg=8), T.cyl('c', .26, .16, .5, (0, 0, 3.65), tint_glow('RowLamp', 1.8, '#ffd890', 0), seg=8), T.cyl('d', .05, .34, .24, (0, 0, 4.02), D, seg=8)]), (x, y, z))
def lane(y0=-30, y1=150, skip=(), far=True, trees=True, lights=True):
    """Both rows, road, hill town behind. skip = {(side, index)}: index 0 = my house (y 0), 1 = Mrs. Cole (y 7.8) ... may be negative. (-1, -1) is always the driveway gap."""
    def strip(n, x0, x1, dz, m):
        bm = bmesh.new(); ny = 80; g_ = [[bm.verts.new((x, (yy := y0 - 60 + (y1 - y0 + 62) * j / ny), lz(yy) + dz - q)) for j in range(ny + 1)] for x, q in ((x0, .6), (x0, 0), (x1, 0), (x1, .6))]; [bm.faces.new((g_[i][j], g_[i + 1][j], g_[i + 1][j + 1], g_[i][j + 1])) for i in range(3) for j in range(ny)]; bm.faces.new((g_[0][ny], g_[1][ny], g_[2][ny], g_[3][ny])); bm.faces.new((g_[3][0], g_[2][0], g_[1][0], g_[0][0])); return T.mesh_obj(n, bm, m)
    Rd = BT.tex_mat('LaneRoad', '#7a6f98', '#8a7ea8', '#5a5078', scale=1.3, bw=.5, rh=.28, msize=.02, offset=.5, rough=.8); Pv = BT.tex_mat('LanePave', '#f0d8b8', '#e4c8a8', '#b89a88', scale=.9, msize=.02, rough=.8); Gr = two('LaneGrass', '#4fae4a', '#7fcf55', .5, .9)
    strip('road', -4, 4, 0, Rd); strip('grass', -260, 260, -.12, Gr); [strip('pave', s_ * 4.8 - .8, s_ * 4.8 + .8, .12, Pv) for s_ in (-1, 1)]; [strip('kerb', s_ * 4.0 - .1, s_ * 4.0 + .1, .16, M('RowTrim', '#fffaf0', .5)) for s_ in (-1, 1)]
    T.box('drive', (4.2, 3.6, .1), (-5.9, -6.0, -.03 + .0), M('Drive', '#c8b8c8', .8)); i0, i1 = math.ceil(y0 / 7.8), int(y1 / 7.8)
    for i in range(i0, i1 + 1):
        for s_ in (-1, 1):
            if (s_, i) in skip or (s_, i) == (-1, -1): continue
            k = 0 if (s_, i) == (-1, 0) else 1 if (s_, i) == (-1, 1) else ((i * 3 + (4 if s_ > 0 else 0)) % 7 + 1) if i else 4
            if (s_, i) == (-1, 2): k = 2
            rowhouse(k, s_ * 8, i * 7.8, s_)
        if i % 2 == 0: lamp(4.5, i * 7.8 + 3.9)
        else: lamp(-4.5, i * 7.8 + 3.9)
    porch_chair(); [put(V.tree_mesh(k), (s_ * (22 + 9 * ((k * 7) % 5)), y0 + k * 9, lz(y0 + k * 9)), (0, 0, k), 1.3 + .5 * (k % 3)) for k in range(int((y1 - y0) / 9)) for s_ in (-1, 1)] if trees else None
    if far: N.hill((-300, 300), (y1 - 6, y1 + 420), 420, 3, 0, lambda x, y: lz(y1) + 90 * sm(y1, y1 + 330, y + .2 * abs(x)) + 10 * n2(x, y, 80, 2) * sm(y1, y1 + 60, y), ground='#4a9a5a')
    if lights:
        for q, (x, y) in enumerate(((4.3, 3.9), (-4.3, 11.7), (4.3, 19.5))): light(f'LaneL{q}', (x, y, 3.3 + lz(y)), 160, '#ffc070', .5)

# ==================================================================================== LOST THINGS (real size, lying or standing at z 0)
COL = ['#ff4f5e', '#ffb02e', '#ffe04a', '#4fd06a', '#33c6d0', '#4a7aff', '#a86aff', '#ff7ac0', '#fff4e0']
def _c(k, n='Lost', r_=.6, met=0): c = COL[k % 9]; return M(f'{n}{k % 9}', c, r_, met)
def _sockm(k):
    n = f'SockM{k}'
    if n in B._M: return B._M[n]
    a, b = COL[k % 9], COL[(k * 4 + 8) % 9 if (k * 4 + 8) % 9 != k % 9 else 8]; g = mk(n); z = g.xyz(g.tc.outputs['UV'])['Y']; q = g.math('LESS_THAN', g.math('FRACT', g.math('MULTIPLY', z, 5.0)), .5); g.L.new(g.mix(q, a, b), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .95; T.add_haze(g.N, g.L, g.p); return g.m
def _sock(k):
    """Soft L-shaped striped sock, .36 m long, lying on its side."""
    pts = [((0, .20), .058), ((0, .12), .056), ((0, .03), .056), ((.012, -.05), .060), ((.05, -.10), .062), ((.11, -.125), .056), ((.17, -.135), .046), ((.205, -.135), .020)]; bm = bmesh.new(); uv = bm.loops.layers.uv.new(); rows = []
    for i, ((x, y), r) in enumerate(pts):
        a = pts[max(0, i - 1)][0]; b = pts[min(len(pts) - 1, i + 1)][0]; t = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(); n_ = Vector((-t.y, t.x, 0)); rows.append([bm.verts.new(Vector((x, y, .035)) + n_ * r * math.cos(q) + Vector((0, 0, 1)) * r * .55 * math.sin(q)) for q in [j * math.tau / 12 for j in range(12)]])
    for i in range(len(rows) - 1):
        for j in range(12):
            f = bm.faces.new((rows[i][j], rows[i][(j + 1) % 12], rows[i + 1][(j + 1) % 12], rows[i + 1][j]))
            for l, vv in zip(f.loops, (i, i, i + 1, i + 1)): l[uv].uv = (0, vv / 7)
    bm.faces.new(rows[-1]); bm.faces.new(rows[0]); return [T.mesh_obj('sock', bm, _sockm(k), True)]
def _shoe(k, c=None):
    m = M('Shoe' + c, c, .5) if c else _c(k, 'Shoe'); W_ = M('Sole', '#fff8ea', .6); return [B.rbox('a', (.105, .28, .05), (0, 0, .025), W_, None, .02), B.rbox('b', (.10, .27, .075), (0, 0, .075), m, None, .03), B.rbox('c', (.10, .14, .09), (0, .06, .13), m, None, .03), T.cyl('h', .036, .036, .012, (0, .075, .174), M('ShoeIn', '#3a2a30', .9), seg=12)] + [T.box('l', (.07, .012, .012), (0, -.02 - j * .035, .118 - j * .003), W_) for j in range(3)]
def _things(kind, k):
    Bk, Wh, Mt, Wd = M('LostBlack', '#2c2838', .4), M('LostWhite', '#fffaf0', .5), M('LostSteel', '#d8e0ea', .25, .8), N.wood('LostWood', '#c08048', '#d89a5a'); c, c2 = _c(k), _c(k + 3); Go = M('Brass', '#ffc24a', .25, .7); X, Y90 = (rad(90), 0, 0), (0, rad(90), 0)
    if kind == 'sock': return _sock(k)
    if kind == 'shoe': return _shoe(k)
    if kind == 'key': return [T.cyl('a', .05, .05, .014, (0, .07, .01), Go, seg=16), T.box('b', (.018, .16, .014), (0, -.05, .01), Go), T.box('c', (.045, .018, .014), (.02, -.12, .01), Go), T.box('c', (.035, .018, .014), (.02, -.085, .01), Go)]
    if kind == 'umbrella': return [T.cyl('a', .010, .05, .62, (0, 0, .05), c, seg=8, rot=X), T.cyl('t', .006, .006, .9, (0, .02, .05), Mt, seg=6, rot=X), T.tube('h', [(0, .46, .05), (0, .54, .05), (.03, .58, .05), (.07, .57, .05), (.085, .53, .05)], .013, Wd)]
    if kind == 'brolly': return None
    if kind == 'teddy': return [T.sphere('b', .15, (0, 0, .15), (f := two('Fur%d' % (k % 3), *(('#a8683a', '#c08850'), ('#f0c890', '#ffe0b0'), ('#c88ad0', '#e0a8e8'))[k % 3], 9, .95)), (1, .85, 1.05), 16, 10), T.sphere('h', .115, (0, -.02, .38), f, seg=16, ring=10), T.sphere('m', .05, (0, -.12, .36), Wh, seg=10, ring=7), T.sphere('n', .018, (0, -.168, .372), Bk, seg=8, ring=5)] + [T.sphere('e', .045, (s_ * .085, 0, .475), f, seg=10, ring=7) for s_ in (-1, 1)] + [T.sphere('y', .014, (s_ * .045, -.12, .405), Bk, seg=8, ring=5) for s_ in (-1, 1)] + [T.sphere('a', .055, (s_ * .16, -.05, .2), f, (1, 1, 1.6), 10, 7) for s_ in (-1, 1)] + [T.sphere('l', .062, (s_ * .09, -.14, .055), f, (1, 1.7, 1), 10, 7) for s_ in (-1, 1)]
    if kind == 'ball': return [T.sphere('b', .13, (0, 0, .13), _beach(k), seg=20, ring=14)]
    if kind == 'tennis': return [T.sphere('b', .035, (0, 0, .035), M('Tennis', '#c8f03a', .9), seg=12, ring=8)]
    if kind == 'glove': return [B.rbox('p', (.10, .12, .05), (0, 0, .025), c, None, .02), B.rbox('w', (.09, .06, .055), (0, .085, .027), c2, None, .015)] + [B.rbox('f', (.021, .085, .035), (-.038 + j * .025, -.095, .02), c, None, .01) for j in range(4)] + [B.rbox('t', (.025, .07, .035), (.065, -.02, .02), c, None, .01, (0, 0, rad(-35)))]
    if kind == 'glasses': return [T.tube('r', [(s_ * .04 + .03 * math.cos(q), .025 * math.sin(q), .012) for q in [j * math.tau / 14 for j in range(15)]], .005, c) for s_ in (-1, 1)] + [T.box('b', (.03, .008, .008), (0, .01, .012), c)] + [T.box('t', (.006, .13, .008), (s_ * .072, .065, .012), c) for s_ in (-1, 1)]
    if kind == 'remote': return [B.rbox('r', (.06, .19, .025), (0, 0, .013), Bk, None, .01)] + [T.box('b', (.010, .010, .008), (-.015 + i * .015, -.06 + j * .022, .027), _c(i + j, 'Btn')) for i in range(3) for j in range(6)]
    if kind == 'case': return [B.rbox('b', (.62, .22, .42), (0, 0, .21), c, None, .05)] + [T.box('s', (.05, .235, .43), (x, 0, .21), Wd) for x in (-.18, .18)] + [T.tube('h', [(-.09, 0, .42), (-.08, 0, .48), (.08, 0, .48), (.09, 0, .42)], .015, Bk)] + [T.box('k', (.05, .02, .05), (x, -.12, .32), Go) for x in (-.18, .18)]
    if kind == 'hat': return [T.cyl('a', .19, .19, .015, (0, 0, .01), c, seg=20), T.cyl('b', .115, .10, .12, (0, 0, .07), c, seg=20), T.cyl('d', .118, .114, .03, (0, 0, .03), c2, seg=20)]
    if kind == 'cap': return [T.sphere('a', .105, (0, 0, .02), c, (1, 1, .9), 16, 8), T.sphere('v', .10, (0, -.11, .02), c2, (.85, .95, .10), 14, 6), T.sphere('t', .014, (0, 0, .115), c2, seg=6, ring=4)]
    if kind == 'book': return [T.box('a', (.17, .23, .008), (0, 0, z), c) for z in (.004, .046)] + [T.box('p', (.155, .22, .036), (.004, 0, .025), Wh), T.box('s', (.008, .23, .05), (-.085, 0, .025), c)]
    if kind == 'phone': return [B.rbox('a', (.08, .16, .012), (0, 0, .008), Bk, None, .005), T.box('s', (.07, .14, .004), (0, 0, .014), M('LostScreen', '#5ac8ff', .1, emit=.5))]
    if kind == 'pack': return [B.rbox('a', (.32, .20, .42), (0, 0, .21), c, None, .08), B.rbox('p', (.24, .08, .18), (0, -.12, .13), c2, None, .03), T.tube('h', [(-.05, .03, .41), (0, .03, .47), (.05, .03, .41)], .012, Bk)]
    if kind == 'dice': return [B.rbox('d', (.07, .07, .07), (0, 0, .035), Wh, None, .012)] + [T.cyl('p', .008, .008, .004, (x, y, .071), Bk, seg=8) for x, y in ((-.018, -.018), (0, 0), (.018, .018))]
    if kind == 'pencil': return [T.cyl('a', .008, .008, .16, (0, 0, .008), c, seg=6, rot=X), T.cyl('t', .008, .001, .025, (0, -.092, .008), Wd, seg=6, rot=X), T.cyl('e', .009, .009, .015, (0, .087, .008), M('Eraser', '#ff9ab0', .8), seg=8, rot=X)]
    if kind == 'ring': return [T.tube('r', [(.02 * math.cos(q), .02 * math.sin(q), .005) for q in [j * math.tau / 14 for j in range(15)]], .004, Go), T.sphere('g', .010, (0, -.023, .006), M('Gem', '#4fe0ff', .05), seg=6, ring=4)]
    if kind == 'toycar': return [B.rbox('b', (.10, .20, .05), (0, 0, .045), c, None, .015), B.rbox('t', (.085, .10, .04), (0, .01, .085), M('LostGlass', '#a8e0ff', .1), None, .012)] + [T.cyl('w', .026, .026, .02, (s_ * .052, y, .026), Bk, seg=12, rot=Y90) for s_ in (-1, 1) for y in (-.06, .06)]
    if kind == 'guitar': return [T.cyl('a', .19, .19, .08, (0, 0, .04), c, seg=20), T.cyl('b', .145, .145, .08, (0, -.23, .04), c, seg=20), T.cyl('h', .05, .05, .004, (0, -.12, .082), Bk, seg=16), T.box('n', (.05, .62, .03), (0, -.55, .075), Wd), T.box('hd', (.09, .14, .03), (0, -.92, .07), Wd), T.box('br', (.12, .03, .02), (0, .08, .085), Bk)]
    if kind == 'clock': return [T.cyl('a', .14, .14, .05, (0, 0, .03), c, seg=24), T.cyl('f', .12, .12, .01, (0, 0, .055), Wh, seg=24), T.box('m', (.008, .09, .006), (0, -.04, .063), Bk), T.box('h', (.06, .010, .006), (.025, 0, .063), Bk)]
    if kind == 'duck': return [T.sphere('b', .08, (0, 0, .06), (q := M('Duck', '#ffd83a', .4)), (1, 1.25, .75), 14, 9), T.sphere('h', .052, (0, -.06, .14), q, seg=12, ring=8), T.box('k', (.035, .04, .014), (0, -.115, .135), M('Beak', '#ff8a2e', .5))] + [T.sphere('e', .009, (s_ * .024, -.10, .155), Bk, seg=6, ring=4) for s_ in (-1, 1)]
    if kind == 'mug': return [T.cyl('a', .045, .05, .10, (0, 0, .05), c, seg=16), T.cyl('i', .040, .040, .004, (0, 0, .1), Bk, seg=16), T.tube('h', [(.048, 0, .08), (.085, 0, .075), (.085, 0, .03), (.047, 0, .025)], .009, c)]
    if kind == 'skate': return [B.rbox('a', (.20, .74, .025), (0, 0, .085), c, None, .012)] + [T.cyl('w', .03, .03, .035, (s_ * .07, y, .03), Wh, seg=12, rot=Y90) for s_ in (-1, 1) for y in (-.24, .24)]
    if kind == 'chair': return [B.rbox('s', (.44, .44, .05), (0, 0, .44), c, None, .015), B.rbox('b', (.44, .04, .42), (0, .21, .76), c, None, .015)] + [T.box('l', (.045, .045, .44), (x, y, .22), Wd) for x in (-.18, .18) for y in (-.18, .18)]
    if kind == 'bike': return _bike(c)
    if kind == 'tent': return [B.rbox('b', (.5, .34, .3), (0, 0, .15), c, None, .06)]
    if kind == 'boot': return [B.rbox('f', (.11, .28, .10), (0, 0, .05), c, None, .035), B.rbox('l', (.11, .13, .26), (0, .07, .19), c, None, .035), B.rbox('s', (.12, .29, .025), (0, 0, .012), Bk, None, .01)]
    if kind == 'kite': bm = bmesh.new(); v = [bm.verts.new(p) for p in ((0, .4, .02), (.26, .08, .02), (0, -.4, .02), (-.26, .08, .02), (0, .08, .06))]; [bm.faces.new((v[a], v[b], v[4])) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]; return [T.mesh_obj('k', bm, c), T.tube('t', [(0, -.4, .02), (.06, -.55, .02), (-.05, -.7, .02), (.05, -.85, .02)], .012, c2)]
    raise KeyError(kind)
def _beach(k):
    n = f'BeachB{k % 3}'
    if n in B._M: return B._M[n]
    g = mk(n); q = g.xyz(g.tc.outputs['Object']); a = g.math('FRACT', g.math('MULTIPLY', g.math('ADD', g.math('DIVIDE', g.math('ARCTAN2', q['X'], q['Y']), math.tau), .5), 1.0)); c = COL[k % 3 * 2]; g.L.new(g.ramp(a, [(0, c), (.17, '#fff8ea'), (.33, COL[(k * 2 + 3) % 9]), (.5, '#fff8ea'), (.67, COL[(k * 2 + 5) % 8]), (.83, '#fff8ea')], 'CONSTANT'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .35; T.add_haze(g.N, g.L, g.p); return g.m
def _bike(c):
    Bk, Mt = M('LostBlack', '#2c2838', .4), M('LostSteel', '#d8e0ea', .25, .8); r = .24; o = []
    for y in (-.42, .42): o += [T.tube('w', [(0, y + r * math.cos(q), .26 + r * math.sin(q)) for q in [j * math.tau / 24 for j in range(25)]], .024, Bk)] + [T.tube('s', [(0, y + r * math.cos(q), .26 + r * math.sin(q)), (0, y - r * math.cos(q), .26 - r * math.sin(q))], .004, Mt) for q in [j * math.pi / 5 for j in range(5)]]
    o += [T.tube('f', p, .022, c) for p in ([(0, .42, .26), (0, .05, .28), (0, -.28, .62), (0, .16, .60), (0, .42, .26)], [(0, .05, .28), (0, .2, .72)], [(0, -.42, .26), (0, -.26, .80)])] + [T.tube('h', [(-.24, -.16, .84), (0, -.25, .82), (.24, -.16, .84)], .016, Mt), B.rbox('st', (.12, .24, .06), (0, .22, .75), Bk, None, .025), T.sphere('bl', .045, (.10, -.24, .87), M('Brass', '#ffc24a', .25, .7), (1, 1, .8), 12, 8), T.cyl('pd', .07, .07, .02, (0, .05, .28), Mt, seg=12, rot=(0, rad(90), 0))] + [T.sphere('g', .026, (s_ * .24, -.15, .84), M('GripR', '#ff4f5e', .6), (1.8, 1, 1), 8, 6) for s_ in (-1, 1)]; return o
KINDS = ['sock', 'shoe', 'key', 'umbrella', 'teddy', 'ball', 'tennis', 'glove', 'glasses', 'remote', 'case', 'hat', 'cap', 'book', 'phone', 'pack', 'dice', 'pencil', 'ring', 'toycar', 'guitar', 'clock', 'duck', 'mug', 'skate', 'chair', 'bike', 'boot', 'kite']
BIG = ['sock', 'sock', 'sock', 'shoe', 'boot', 'umbrella', 'umbrella', 'teddy', 'ball', 'ball', 'case', 'case', 'hat', 'cap', 'book', 'pack', 'guitar', 'clock', 'duck', 'skate', 'chair', 'bike', 'kite', 'toycar', 'glove', 'mug']   # what reads from far
ENL = dict(sock=2.0, shoe=1.7, glove=2.0, duck=1.7, clock=1.5, cap=1.7, hat=1.4, book=1.7, toycar=1.8, mug=1.8, boot=1.5, ball=1.4, teddy=1.35, skate=1.1, umbrella=1.2)   # cartoon size in crowds of things
def item(kind='sock', loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, k=0, parent=None):
    """One lost thing; k picks the colour. rot in degrees."""
    k = k % 9; return put(_once(f'P_it_{kind}{k}', lambda: _things(kind, k)), loc, tuple(rad(a) for a in rot), s, parent)
def scatter(n=60, area=(-4, 4, -6, 10), seed=1, z=lz, kinds=None, s=1.0, keep=lambda x, y: True):
    r = random.Random(seed); out = []
    for _ in range(n):
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3]); kd = r.choice(kinds or BIG)
        if keep(x, y): out.append(item(kd, (x, y, z(y) + .01), (0, 0, r.uniform(0, 360)), s * ENL.get(kd, 1), r.randrange(9)))
    return out
def _heap_mat():
    if 'HeapFill' in B._M: return B._M['HeapFill']
    g = mk('HeapFill'); vo = g.N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.6; g.L.new(g.tc.outputs['Object'], vo.inputs['Vector']); r = g.xyz(vo.outputs['Color']); c = g.ramp(r['X'], [(i / 9, x) for i, x in enumerate(COL)], 'CONSTANT'); g.L.new(g.mix(g.rng(vo.outputs['Distance'], .1, .42), c, '#4a2a5a', 'MIX'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .8
    b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .2; g.L.new(g.math('SUBTRACT', 1.0, vo.outputs['Distance']), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def wave_curve(h=9.0, crest=4.2, depth=60):
    """Side view of the wave, from its foot over a curling lip to the long back: list of (arc length, d behind the foot, z)."""
    P = [(0, -.4), (.55, .25), (1.35, .10 * h), (2.0, .26 * h), (2.15, .44 * h), (1.75, .62 * h), (1.05, .78 * h), (.75, .88 * h), (1.15, .96 * h), (2.3, h), (crest, .985 * h), (crest + 5, .90 * h), (crest + 13, .80 * h), (depth, .70 * h)]
    q = []
    for i in range(len(P) - 1):
        a, b, c, e = (Vector((*P[max(0, min(len(P) - 1, k))], 0)) for k in (i - 1, i, i + 1, i + 2)); m = 8
        for k in range(m): u = k / m; q.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3))
    q.append(Vector((*P[-1], 0))); out = [(0, q[0].x, q[0].y)]
    for a, b in zip(q, q[1:]): out.append((out[-1][0] + (b - a).length, b.x, b.y))
    return out
def _flood_mat():
    if 'FloodFill' in B._M: return B._M['FloodFill']
    g = mk('FloodFill'); vo = g.N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.1; g.L.new(g.tc.outputs['Object'], vo.inputs['Vector']); r = g.xyz(vo.outputs['Color']); c = g.ramp(r['X'], [(i / 5, x) for i, x in enumerate(('#6a2a4a', '#2a3a7a', '#7a4a22', '#1f5a5a', '#4a2a6a'))], 'CONSTANT'); g.L.new(g.mix(g.rng(vo.outputs['Distance'], .55, 1.0), c, '#2a1c44', 'MIX'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .9; T.add_haze(g.N, g.L, g.p); return g.m
def flood(F, front, h=9.0, half=7.6, depth=60, n=2100, seed=3, s=1.9, roll=1.0, crest=4.2, step=3, light_w=900):
    """Wave of lost things rolling down the lane toward -Y. front(f) = y of its foot at frame f. Crest height h with a curling lip; things ride over the top, tumble over the lip and down the face. 80% of the things sit on the first 24 m of the surface."""
    import bisect
    r = random.Random(seed); C = wave_curve(h, crest, depth); S = [c[0] for c in C]; smax = S[-1]; half_ = lambda x: 1 - .22 * (abs(x) / half) ** 3
    def at(q):
        q = max(0, min(smax - .001, q)); i = max(0, bisect.bisect_right(S, q) - 1); a, b = C[i], C[i + 1]; u = (q - a[0]) / (b[0] - a[0]); n = Vector((-(b[2] - a[2]), b[1] - a[1])).normalized(); return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, n.x, n.y   # last two = the way out of the surface
    bm = bmesh.new(); nx = 24; g_ = []
    for i in range(nx + 1):
        x = (i / nx * 2 - 1) * half; row = []
        for (q, d, z) in C: v = .45 + .45 * noise.noise(Vector((x * .5, q * .5, seed))); (_, _, ny, nz) = at(q); row.append(bm.verts.new((x, d - ny * v, z * half_(x) - nz * v)))
        g_.append(row)
    [bm.faces.new((g_[i][j], g_[i + 1][j], g_[i + 1][j + 1], g_[i][j + 1])) for i in range(nx) for j in range(len(C) - 1)]
    fill = T.mesh_obj('HeapFlood', bm, _flood_mat(), True); fs = list(range(-1, F + 5, step))
    for f in fs: y = front(f); fill.location = (0, y, lz(y + 4)); fill.rotation_euler = (math.atan2(lz(y + 30) - lz(y + 4), 26), 0, 0); fill.keyframe_insert('location', frame=f); fill.keyframe_insert('rotation_euler', frame=f)
    if light_w:
        for x, c in ((-3.5, '#ffc890'), (3.5, '#ff9ac0')): l = light('WaveL', (x, -6.5, h * .62), light_w, c, 1.5); l.parent = fill
    out = [fill]
    for q in range(n):
        x = r.uniform(-half, half); near = r.random() < .8; s0 = (r.uniform(7.5, 15) if r.random() < .42 else r.uniform(.2, 23)) if near else r.uniform(24, smax); kd = r.choice(BIG); o = item(kd, (0, 0, 0), (0, 0, 0), s * (1 if near else 1.35) * ENL.get(kd, 1) * r.uniform(.8, 1.25), r.randrange(9)); o.rotation_mode = 'XYZ'; ph = [r.uniform(0, 6.28) for _ in range(3)]; ax = r.uniform(.5, 1.4); up = r.uniform(-.15, .30); a0 = [r.uniform(-.9, .9), r.uniform(-.9, .9), r.uniform(0, 6.28)]
        for f in fs:
            sf = s0 - .10 * roll * f * (1 + .3 * ax); sf = sf if sf > .2 else .2 + .5 * abs(math.sin(ph[0] + f * .4)); d, z0, ny, nz = at(sf); y = front(f) + d; edge = sm(16, 10, sf)
            base = lz(front(f) + 4) + (lz(front(f) + 30) - lz(front(f) + 4)) / 26 * d; tw = (s0 - sf) * .5 * edge + f * .16 * roll * edge * ax
            o.location = (x + .15 * math.sin(f * .3 + ph[2]), y + ny * up, base + z0 * half_(x) + nz * up + .16 * math.sin(f * .55 + ph[1])); o.rotation_euler = (a0[0] + tw * 1.6 + .25 * math.sin(f * .4 + ph[0]), a0[1] + .3 * math.sin(f * .33 + ph[1]), a0[2] + .2 * tw); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        out.append(o)
    return out
def pile(loc=(0, 0, 0), R=30.0, Hh=40.0, snow=.72, n=1500, seed=5, s=3.0, face=None, snow_key=None):
    """Mountain of lost things. snow = share of the height where the white cap starts (1 = none). s = size of the things on it. face = degrees of the side that is seen (things only there: cheaper); -90 = seen from -Y.
    snow_key(o) = lets you key the cap object (its scale z / hide)."""
    L = Vector(loc); hh = lambda x, y: Hh * max(0, 1 - (math.hypot(x, y) / R)) ** 1.25 * (1 + .22 * noise.noise(Vector((x / R * 3.1, y / R * 3.1, seed)))) ; r = random.Random(seed)
    def cone(nm, m, r1, dz, na=90, nr=40):
        bm = bmesh.new(); c = bm.verts.new((0, 0, hh(0, 0) + dz)); g_ = [[bm.verts.new(((q := r1 * (j + 1) / nr) * math.cos(a), q * math.sin(a), hh(q * math.cos(a), q * math.sin(a)) + dz * ((1 if j < nr - 6 else 1 - .5 * (j - nr + 6) * (1 + .9 * math.sin(a * 11 + 2 * math.sin(a * 5)))) if dz > 0 else 1 if j < nr - 1 else -1.5) + (Hh * (.022 * noise.noise(Vector((math.cos(a) * q * .35, math.sin(a) * q * .35, 3))) + .010 * noise.noise(Vector((math.cos(a) * q * 1.1, math.sin(a) * q * 1.1, 7)))) if dz > 0 else 0))) for j in range(nr)] for a in [i * math.tau / na for i in range(na)]]
        for i in range(na): bm.faces.new((c, g_[i][0], g_[(i + 1) % na][0])); [bm.faces.new((g_[i][j], g_[i][j + 1], g_[(i + 1) % na][j + 1], g_[(i + 1) % na][j])) for j in range(nr - 1)]
        o = T.mesh_obj(nm, bm, m, True); o.location = L; return o
    fill = cone('HeapPile', _heap_mat(), R, -.05); cap = None; r1 = R * (1 - snow ** .8)
    if snow < 1: cap = cone('HeapSnow', two('SnowCap', '#ffffff', '#e4eeff', 1.2, .85), r1, .035 * Hh)
    its = []
    for _ in range(n):
        a = r.uniform(0, math.tau) if face is None else rad(face + r.uniform(-100, 100)); q = R * math.sqrt(r.uniform(0, 1)) * 1.02; x, y = q * math.cos(a), q * math.sin(a); z = hh(x, y)
        if q < r1 * .92 and snow < 1: continue
        kd = r.choice(BIG); its.append(item(kd, L + Vector((x, y, z)), (r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(0, 360)), s * ENL.get(kd, 1) * r.uniform(.6, 1.3), r.randrange(9)))
    return dict(fill=fill, cap=cap, items=its, top=L + Vector((0, 0, hh(0, 0))))

# ==================================================================================== LIVING ROOM (shots 2 and 11)
def living(night=False):
    """Warm teal room, sofa in the middle, window left, door right. Ceiling z 3.0 with a hanging lamp: returned dict(lamp=empty at the ceiling, key 'rotation_euler' to swing it)."""
    Wl = V.siding('#3fb0a8'); Fl = BT.wood_floor(); Wt = M('RowTrim', '#fffaf0', .5); w, d, h = 4.6, 4.4, 3.0
    T.box('fl', (w + 2, d + 6, .1), (0, -2, -.05), Fl); T.box('bk', (w + .4, .1, h), (0, d / 2 + .05, h / 2), Wl); [T.box('sd', (.1, d + 4, h), (s_ * (w / 2 + .05), -2, h / 2), Wl) for s_ in (-1, 1)]; T.box('ce', (w + .4, d + 4.4, .1), (0, -2, h + .05), M('LivCeil', '#fff0d8', .8)); T.box('sk', (w, .06, .16), (0, d / 2 - .02, .08), Wt); T.box('cr', (w, .06, .12), (0, d / 2 - .02, h - .06), Wt)
    T.box('wf', (1.3, .1, 1.5), (-1.25, d / 2 - .02, 1.85), Wt); T.box('wg', (1.08, .12, 1.28), (-1.25, d / 2 - .03, 1.85), M('LivNight', '#24398a', .2, emit=.35) if night else M('LivDay', '#9fe0ff', .2, emit=.9)); T.box('wb', (.06, .14, 1.28), (-1.25, d / 2 - .04, 1.85), Wt); T.box('wb', (1.08, .14, .06), (-1.25, d / 2 - .04, 1.85), Wt)
    Cu = two('Curtain', '#ff7a5a', '#ff946a', 3, .9); [B.rbox('cu', (.34, .12, 1.75), (-1.25 + s_ * .75, d / 2 - .12, 1.8), Cu, None, .05) for s_ in (-1, 1)]; T.cyl('rod', .02, .02, 2.1, (-1.25, d / 2 - .14, 2.72), M('Brass', '#ffc24a', .25, .7), seg=8, rot=(0, rad(90), 0))
    So = two('Sofa', '#c8405a', '#d8506a', 5, .95); [B.rbox(*a, None, .10) for a in (('s', (2.3, .95, .36), (0, 1.15, .28), So), ('b', (2.3, .34, .80), (0, 1.68, .68), So), ('a1', (.30, .98, .62), (-1.16, 1.15, .42), So), ('a2', (.30, .98, .62), (1.16, 1.15, .42), So), ('c1', (.96, .82, .20), (-.5, 1.08, .52), two('SofaC', '#e0607a', '#ec7a90', 5, .95)), ('c2', (.96, .82, .20), (.5, 1.08, .52), two('SofaC', '#e0607a', '#ec7a90', 5, .95)))]; B.rbox('pl', (.42, .16, .40), (-.82, 1.42, .82), M('PillowY', '#ffd23f', .9), None, .07, (rad(-15), 0, rad(10)))
    Rg = M('RugB', '#3a4a9a', .95); T.cyl('rug', 1.55, 1.55, .02, (0, -.35, .01), Rg, seg=48); T.cyl('rug2', 1.30, 1.30, .024, (0, -.35, .012), M('RugO', '#ffb85a', .95), seg=48); T.cyl('rug3', 1.05, 1.05, .028, (0, -.35, .014), Rg, seg=48)
    B.rbox('tt', (.9, .5, .06), (.25, -.25, .42), N.wood('Table', '#a86a3a', '#c08048'), None, .02); [T.box('tl', (.05, .05, .40), (.25 + x, -.25 + y, .2), N.wood('Table', '#a86a3a', '#c08048')) for x in (-.38, .38) for y in (-.18, .18)]
    [T.box('sh', (1.15, .24, .05), (1.35, d / 2 - .14, z), Wt) for z in (1.75, 2.2)]; r = random.Random(3); [T.box('bo', (r.uniform(.04, .07), .17, r.uniform(.2, .32)), (.86 + j * .075, d / 2 - .14, 1.90), _c(j * 4 + 1, 'Book')) for j in range(9)]; N.potplant(1.7, d / 2 - .16, 2.22, .7, 1); N.potplant(-2.0, 1.75, 0, 1.6, 2)
    for x, z, c in ((.35, 2.2, 2), (.0, 1.75, 5), (.48, 1.62, 7)): T.box('pf', (.34, .05, .28), (x, d / 2 - .02, z), M('Brass', '#ffc24a', .25, .7)); T.box('pi', (.28, .06, .22), (x, d / 2 - .03, z), _c(c, 'Pic'))
    e = B.empty('LivLamp', (0, .2, h)); T.cyl('lw', .012, .012, .55, (0, 0, -.27), M('LostBlack', '#2c2838', .4), seg=6).parent = e; T.cyl('ls', .30, .12, .24, (0, 0, -.62), M('LampSh', '#ffb02e', .6, emit=.25), seg=24).parent = e; T.sphere('lb', .08, (0, 0, -.72), B.glow('LivBulb', '#ffe0a0', 2.2), seg=12, ring=8).parent = e
    light('LivA', (0, -.6, 2.15), 75 if night else 60, '#ffd09a', .35); light('LivB', (-1.6, -2.4, 2.3), 45, '#8fb0ff' if night else '#e0f0ff', .8); light('LivC', (1.8, -2.2, 1.6), 30, '#ffb090', .6); return dict(lamp=e)

# ==================================================================================== CAST
RED = '#e8303c'
def red_shoe(loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, parent=None):
    """My shoe from when I was 8 (tiny, red, white laces; toe to -Y). s 1 = .28 m long."""
    return put(_once('P_redshoe', lambda: _shoe(0, RED)), loc, tuple(rad(a) for a in rot), s, parent)
CLIP = '#35d07a'
def hair_clip(loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, parent=None):
    """The giant girl's hair clip: shiny green bar with a yellow-hearted white daisy. s 1 = 1 m long along X, lies flat (up = +Z)."""
    def mk_():
        G, Wh, Y = M('ClipG', CLIP, .2), M('ClipW', '#fffaf0', .4), M('ClipY', '#ffd23f', .4)
        return [B.rbox('b', (1.0, .20, .09), (0, 0, .05), G, None, .045), B.rbox('b2', (.80, .07, .05), (0, 0, .10), M('ClipD', '#1f9a58', .25), None, .02)] + [T.sphere('p', .12, (-.28 + .15 * math.cos(q), .15 * math.sin(q), .14), Wh, (1, 1, .4), 14, 8) for q in [j * math.tau / 6 for j in range(6)]] + [T.sphere('h', .085, (-.28, 0, .17), Y, (1, 1, .6), 14, 8)]
    return put(_once('P_clip', mk_), loc, tuple(rad(a) for a in rot), s, parent)
def me(name='me', robe=True):
    """NARRATOR, 28: 1.72 m, brown skin, short black curly hair, big orange round glasses, open purple dressing gown over a white tee, light blue pyjama trousers; ONE red sneaker (right foot), the left foot has only a green striped sock."""
    c = B.Blocky(name, 1.72, shirt='#6f48d8', sleeves='#6f48d8', accent='#fffaf0', pants='#8fd0ff', skin='#a86a44', shoes=RED, hair='#1f1718', hair_style='messy', eyes='#4a2a18', outfit='jacket'); U = c.U
    if robe:
        G = M('RobeT', '#8f6af0', .95); D_ = M('RobeM', '#6f48d8', .95); [B.rbox(f'{name}rs{s_}', (.90 * U, 1.16 * U, .62 * U), (s_ * .60 * U, .0, -.20 * U), D_, c.pelvis, .06 * U, (0, rad(-5 * s_), 0)) for s_ in (-1, 1)]; B.rbox(name + 'belt', (2.10 * U, 1.12 * U, .20 * U), (0, 0, .16 * U), G, c.pelvis, .05 * U)
        [B.rbox(f'{name}bt{s_}', (.13 * U, .07 * U, .55 * U), (s_ * .10 * U, -.60 * U, -.10 * U), G, c.pelvis, .03 * U, (0, rad(12 * s_), 0)) for s_ in (-1, 1)]
    for o in c.kn['R'].children_recursive:
        if o.name.startswith(f'{name}.shoeR'): o.scale = (1.06, 1.08, 1.5); o.location.z += .05 * U   # the red shoe must read on a phone
    one_sock(c); glasses(c); return c
def glasses(c, col='#ff9a2e'):
    U = c.U; g = M('SpecRim' + col, col, .35); r = .30 * U; y = -c.hr - .10 * U; z = c.hh / 2 + .13 * U
    for s_ in (-1, 1): T.tube(f'{c.name}sp{s_}', [(s_ * .36 * U + r * math.cos(q), y, z + r * math.sin(q)) for q in [j * math.tau / 24 for j in range(25)]], .035 * U, g).parent = c.head; T.box(f'{c.name}st{s_}', (.05 * U, .75 * U, .05 * U), (s_ * (c.hr + .03 * U) * .97, -c.hr * .45, z + .05 * U), g).parent = c.head
    T.box(c.name + 'spb', (.14 * U, .05 * U, .05 * U), (0, y, z + .04 * U), g).parent = c.head
def one_sock(c, side='L', a='#3fc06a', b='#fffaf0'):
    """Swap that side's shoe for a striped sock."""
    U = c.U; k = c.kn[side]; Ma, Mb = M('OneSockA', a, .95), M('OneSockB', b, .95)
    for o in list(k.children_recursive):
        if o.name.startswith(f'{c.name}.shoe{side}') or 'sole' in o.name.lower() or 'lace' in o.name.lower() or 'toe' in o.name.lower(): bpy.data.objects.remove(o)
    B.rbox(f'{c.name}sk{side}', (.88 * U, 1.08 * U, .26 * U), (0, -.08 * U, -.87 * U), Ma, k, .10 * U); B.rbox(f'{c.name}st{side}', (.89 * U, .30 * U, .27 * U), (0, -.50 * U, -.87 * U), Mb, k, .09 * U)
    for j in range(3): B.rbox(f'{c.name}sc{side}{j}', (1.02 * U, 1.02 * U, .11 * U), (0, 0, (-.68 + j * .11) * U), (Mb, Ma, Mb)[j], k, .03 * U)
def kid(name='kid', shoe=True):
    """Me aged 8: 1.18 m, same skin and hair, small orange glasses, purple hoodie, blue shorts-trousers, red sneakers; shoe=False = the left one is gone (Biscuit took it)."""
    c = B.Blocky(name, 1.18, shirt='#8f6af0', sleeves='#8f6af0', accent='#ffd23f', pants='#4a7ad8', skin='#a86a44', shoes=RED, hair='#1f1718', hair_style='messy', eyes='#4a2a18', outfit='hoodie'); glasses(c)
    if not shoe: one_sock(c)
    return c
def cole(name='cole'):
    """MRS. COLE: 1.60 m, 65, silver bun, mint cardigan over a pink dress, pearl necklace, big round purple glasses."""
    c = B.Blocky(name, 1.60, shirt='#7fe0c0', sleeves='#7fe0c0', accent='#ff8fb4', pants='#ff8fb4', skin='#f4cfae', shoes='#a83a6a', hair='#e4e6f0', hair_style='bun', eyes='#3a6aa8', outfit='jacket'); U = c.U
    B.rbox(name + 'sk', (2.14 * U, 1.22 * U, 1.05 * U), (0, 0, -.42 * U), M('ColeDress', '#ff8fb4', .9), c.pelvis, .16 * U); [T.sphere(f'{name}pe{j}', .065 * U, ((j - 3) * .14 * U, -.60 * U, (1.80 - .22 * math.cos((j - 3) * .45)) * U), M('Pearl', '#fff8f0', .15), seg=10, ring=7).__setattr__('parent', c.pelvis) for j in range(7)]; glasses(c, '#8a4ad8'); return c

class Dog:
    """BISCUIT: small blocky caramel dog, cream muzzle + chest + paws, dark floppy ears, red collar with a gold bone tag. Faces -Y at rz 0. .62 m at the back (scale s).
    joints: root > body > neck > head; ear[L,R]; tail; leg[FL,FR,BL,BR] > shin."""
    def __init__(d, name='biscuit', loc=(0, 0, 0), rz=0, s=1.0):
        d.n = name; E = B.empty; d.root = E(name, loc, None, (0, 0, rad(rz))); d.root.scale = (s, s, s); d.s = s; Fu, Cr, Dk, Bk, Re = two('DogFur', '#c8803c', '#dc9850', 7, .95), M('DogCream', '#fff0d4', .95), two('DogEar', '#7a4422', '#8a5230', 7, .95), M('DogBlack', '#241a20', .3), M('DogCollar', RED, .5); q = lambda nm, sz, l, m, p, b=.03, r=(0, 0, 0): B.rbox(f'{name}.{nm}', sz, l, m, p, b, r)
        d.body = E(name + 'b', (0, 0, .42), d.root); q('bd', (.30, .62, .30), (0, 0, 0), Fu, d.body, .07); q('ch', (.24, .10, .24), (0, -.29, -.02), Cr, d.body, .04); q('be', (.22, .46, .06), (0, 0, -.13), Cr, d.body, .02); q('sp', (.20, .22, .05), (0, .12, .14), Dk, d.body, .02)
        d.neck = E(name + 'n', (0, -.27, .10), d.body); q('nk', (.19, .19, .24), (0, -.03, .06), Fu, d.neck, .05, (rad(18), 0, 0)); q('co', (.225, .225, .055), (0, -.035, .06), Re, d.neck, .02, (rad(18), 0, 0)); T.cyl(name + 'tag', .032, .032, .012, (0, -.165, .01), M('Brass', '#ffc24a', .25, .7), seg=14, rot=(rad(80), 0, 0)).parent = d.neck
        d.head_ = E(name + 'h', (0, -.05, .20), d.neck); q('hd', (.34, .30, .29), (0, -.04, .10), Fu, d.head_, .07); q('mz', (.20, .17, .15), (0, -.24, .045), Cr, d.head_, .045); q('bl', (.07, .06, .20), (0, -.175, .155), Cr, d.head_, .02); q('no', (.085, .05, .055), (0, -.325, .095), Bk, d.head_, .02)
        d.jaw = E(name + 'jw', (0, -.17, -.01), d.head_); q('jw', (.15, .14, .035), (0, -.06, -.012), Cr, d.jaw, .015); d.tongue = q('tg', (.075, .13, .018), (0, -.10, .012), M('DogTongue', '#ff6a88', .5), d.jaw, .008); q('mi', (.13, .11, .012), (0, -.055, .010), M('DogMouth', '#7a2a3a', .7), d.jaw, .004); d.lids = {}
        for s_ in (-1, 1):
            T.sphere(f'{name}ew{s_}', .048, (s_ * .088, -.188, .145), M('EyeW', '#ffffff', .2), (1, .45, 1.15), 16, 10).parent = d.head_; T.sphere(f'{name}ey{s_}', .036, (s_ * .084, -.202, .143), Bk, (1, .45, 1.15), 14, 9).parent = d.head_; T.sphere(f'{name}eg{s_}', .011, (s_ * .084 + .012, -.221, .160), B.glow('DogGlint', '#ffffff', 1.0), (1, .5, 1), 8, 6).parent = d.head_
            q(f'br{s_}', (.075, .025, .024), (s_ * .088, -.192, .222), Dk, d.head_, .01, (0, rad(8 * s_), 0)); l = B.empty(f'{name}li{s_}', (s_ * .088, -.150, .195), d.head_); q(f'lid{s_}', (.125, .085, .12), (0, -.034, -.052), Fu, l, .035); l.scale = (1, 1, .02); d.lids[s_] = l
        d.ear = {k: E(name + 'e' + k, (s_ * .165, .02, .215), d.head_) for k, s_ in (('L', 1), ('R', -1))}; [q('ea' + k, (.055, .16, .23), (s_ * .02, 0, -.10), Dk, d.ear[k], .025) for k, s_ in (('L', 1), ('R', -1))]
        d.tail = E(name + 't', (0, .30, .10), d.body); q('t1', (.075, .20, .075), (0, .08, .05), Fu, d.tail, .03, (rad(35), 0, 0)); q('t2', (.065, .14, .065), (0, .165, .15), Cr, d.tail, .03, (rad(65), 0, 0)); d.leg, d.shin = {}, {}
        for k, x, y in (('FL', .095, -.22), ('FR', -.095, -.22), ('BL', .095, .22), ('BR', -.095, .22)): d.leg[k] = E(name + k, (x, y, -.08), d.body); q('u' + k, (.105, .13, .20), (0, 0, -.07), Fu, d.leg[k], .035); d.shin[k] = E(name + 's' + k, (0, 0, -.16), d.leg[k]); q('l' + k, (.085, .095, .16), (0, 0, -.07), Fu, d.shin[k], .03); q('p' + k, (.10, .135, .06), (0, -.018, -.15), Cr, d.shin[k], .025)
        d.parts = [d.root, d.body, d.neck, d.head_, d.jaw, d.tail] + list(d.ear.values()) + list(d.leg.values()) + list(d.shin.values()); d.rz = rz; d.p = Vector(loc)
    def _r(d, o, x=0, y=0, z=0): o.rotation_euler = (rad(x), rad(y), rad(z))
    def key(d, f, parts=None):
        for o in parts or [p for p in d.parts if p not in (d.tail,)]:
            o.keyframe_insert('rotation_euler', frame=f)
            if o in (d.root, d.body): o.keyframe_insert('location', frame=f)
    def pose(d, legs=(0, 0, 0, 0), shins=(0, 0, 0, 0), body=(0, 0, 0), dz=0, neck=(0, 0, 0), head=(0, 0, 0), ears=(0, 0), jaw=0):
        """legs / shins in order FL FR BL BR, + = forward / foot back; head = (nod up +, turn to its left +, tilt); ears = flap out; jaw = open degrees."""
        d.body.location = (0, 0, .42 + dz); d._r(d.body, *body); d._r(d.neck, -neck[0], neck[2], neck[1]); d._r(d.head_, -head[0], head[2], head[1]); d._r(d.jaw, jaw); d._r(d.ear['L'], 0, -ears[0], 0); d._r(d.ear['R'], 0, ears[1], 0)
        for k, a, b in zip(('FL', 'FR', 'BL', 'BR'), legs, shins): d._r(d.leg[k], -a); d._r(d.shin[k], b)
    def _at(d, loc, rz):
        if loc is not None: d.p = Vector(loc)
        if rz is not None: d.rz = rz
        d.root.location = d.p; d.root.rotation_euler = (0, 0, rad(d.rz))
    def stand(d, f, loc=None, rz=None, **kw): d._at(loc, rz); d.pose(**kw); d.key(f)
    def sit(d, f, loc=None, rz=None, **kw):
        d._at(loc, rz); a = dict(legs=(-30, -30, 80, 80), shins=(0, 0, 110, 110), body=(-30, 0, 0), dz=-.12, neck=(-18, 0, 0), head=(-8, 0, 0)); a.update(kw); d.pose(**a); d.key(f)
    def run(d, f0, f1, a, b, period=5.0, z=None, jaw=16, up=.09, amp=46):
        """Gallop from a to b, facing the way it goes. z(x, y) = ground."""
        a, b = Vector(a), Vector(b); v = b - a; rz = math.degrees(math.atan2(v.x, -v.y)); rz = d.rz + (rz - d.rz + 180) % 360 - 180; f = f0
        while f <= f1 + 1e-6:
            t = (f - f0) / max(1e-6, f1 - f0); p = a.lerp(b, t); ph = (f - f0) / period * math.tau; s0, s1 = math.sin(ph), math.sin(ph + 2.2); p.z = z(p.x, p.y) if z else p.z; d._at(p, rz); d.pose((amp * s0, amp * math.sin(ph - .5), amp * s1, amp * math.sin(ph + 1.7)), tuple(max(0, 55 * math.cos(ph + q)) for q in (0, -.5, 2.2, 1.7)), (9 * math.sin(ph + .6), 0, 0), up * max(0, math.sin(ph + 1.0)), (-14, 0, 0), (8 - 6 * s0, 0, 0), (22 + 26 * s0, 22 + 26 * s0), jaw); d.key(f); f += period / 6
    def walk(d, f0, f1, a, b, period=8.0, z=None, **kw): d.run(f0, f1, a, b, period, z, kw.get('jaw', 4), .012, 24)
    def wag(d, f0, f1, amp=38, period=2.6, up=10):
        f, k = f0, 0
        while f <= f1: d._r(d.tail, up, 0, amp * (1 if k % 2 else -1)); d.tail.keyframe_insert('rotation_euler', frame=f); f += period / 2; k += 1
    def tail_still(d, f, x=-20, z=0): d._r(d.tail, x, 0, z); d.tail.keyframe_insert('rotation_euler', frame=f)
    def blink(d, *fs):
        for l in d.lids.values():
            for f in fs:
                for df, v in ((-1.2, .02), (0, 1), (1.4, .02)): l.scale = (1, 1, v); l.keyframe_insert('scale', frame=f + df)
