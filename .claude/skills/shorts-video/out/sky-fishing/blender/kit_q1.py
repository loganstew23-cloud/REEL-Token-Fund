"""q1 kit: the night street of shot 03 (party window, storm drain, quarter) + small helpers.   import kit_q1 as Q
Q.party_street(F) blue brick house at y = 3.2 (window x -1.5..1.5, z .85..2.75, lit party room behind), pavement z .14 (y .1 .. 3.1), wet road, open drain at Q.DR (x0, x1, y0, y1), its grate, cat, balloons
Q.quarter(r) silver 25 coin (faces -Y) | Q.glint(size) four-point sparkle (key .scale) | Q.hat(c, col, col2) party hat on any Blocky | Q.balloon(loc, col, s, F, ph)"""
import math, random, bpy, bmesh
import world as W
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
M, two, join, put, sm, rad = W.M, W.two, W.join, W.put, W.sm, W.rad
DR = (-.86, -.12, -.78, -.12)

def hat(c, col='#ff5a8a', col2='#ffe14a', tilt=8):
    U = c.U; e = B.empty(c.name + '.party', (.05 * U, 0, c.hh + .20 * U), c.head, (0, rad(tilt), 0)); T.cyl(c.name + 'ph', .44 * U, .02 * U, .95 * U, (0, 0, .47 * U), M('Hat' + col, col, .5), seg=24).parent = e
    for k, z in enumerate((.12, .40, .64)): T.cyl(f'{c.name}ps{k}', (.425 - .44 * z) * U, (.365 - .44 * z) * U, .10 * U, (0, 0, (z + .06) * U), M('HatS' + col2, col2, .5), seg=24).parent = e
    T.sphere(c.name + 'pp', .12 * U, (0, 0, .97 * U), M('HatS' + col2, col2, .5), seg=12, ring=8).parent = e; return e
def balloon(loc, col, s=1.0, F=60, ph=0.0, string=.9):
    e = B.empty('Ball', loc); m = M('Bal' + col, col, .18); o = [T.sphere('b', .19 * s, (0, 0, 0), m, (1, 1, 1.18), 24, 16), T.cyl('k', .030 * s, .010 * s, .04 * s, (0, 0, -.235 * s), m, seg=10), T.sphere('g', .05 * s, (-.075 * s, -.155 * s, .09 * s), M('BalShine', '#ffffff', .2, emit=.4), (1, .35, 1.4), 10, 7)]
    put(join(o, 'Ball'), (0, 0, 0), parent=e); T.tube('bs', [(0, 0, -.24 * s), (.03, 0, -.24 * s - string * .5), (0, 0, -.24 * s - string)], .005, M('BalStr', '#fff4e0', .8), e)
    for f in range(-2, F + 7, 6): W.fkey(e, f, rotation_euler=(rad(2.5 * math.sin(f / 9 + ph)), rad(4 * math.sin(f / 7 + ph * 2)), 0), location=Vector(loc) + Vector((.02 * math.sin(f / 8 + ph), 0, .03 * math.sin(f / 6 + ph * 3))))
    return e
def quarter(r=.085, name='Quarter'):
    S = M('CoinS', '#d3dbea', .25, .7); D = M('CoinD', '#8a94ac', .4, .4); L = M('CoinL', '#bcc7dc', .35, .35); o = [T.cyl('c', r, r, r * .20, (0, 0, 0), S, seg=48, rot=(rad(90), 0, 0))] + [T.box('rg', (r * .05, r * .20, r * .05), (math.cos(a) * r, 0, math.sin(a) * r), D, rot=(0, -a, 0)) for a in [k * math.tau / 40 for k in range(40)]]
    for sd in (-1, 1):
        o.append(T.cyl('d', r * .86, r * .86, r * .01, (0, sd * r * .103, 0), D, seg=40, rot=(rad(90), 0, 0))); o.append(T.cyl('d2', r * .80, r * .80, r * .01, (0, sd * r * .110, 0), L, seg=40, rot=(rad(90), 0, 0)))
        t = BT.text('t', '25', (0, sd * r * .122, 0), (90, 0, 0 if sd < 0 else 180), r * 1.0, D, extrude=0); q = bpy.data.objects.new('tm', bpy.data.meshes.new_from_object(t)); q.data.materials.clear(); q.data.materials.append(M('CoinN', '#3a4468', .5)); T.link(q); q.location, q.rotation_euler = t.location, t.rotation_euler; bpy.data.objects.remove(t); o.append(q)
    return put(join(o, name), (0, 0, 0))
def glint(s=.2, name='Glint'):
    m = B.glow('GlintW', '#fff6d0', 2.2); bm = bmesh.new(); vs = [bm.verts.new((math.sin(k * math.pi / 4) * (s if k % 2 == 0 else s * .10), 0, math.cos(k * math.pi / 4) * (s if k % 2 == 0 else s * .10))) for k in range(8)]; bm.faces.new(vs); return T.mesh_obj(name, bm, m)
def cat(loc, rz, F):
    O, C, D = two('CatO', '#f29a3c', '#e07f28', 9, .9), M('CatC', '#fff0d8', .9), M('CatD', '#2a1a28', .5); e = B.empty('Cat', loc, None, (0, 0, rad(rz)))
    b = lambda n, s, l, m, p=e, bv=.03, r=(0, 0, 0): B.rbox('cat' + n, s, l, m, p, bv, r)
    b('bd', (.20, .26, .30), (0, .06, .17), O, bv=.07, r=(rad(-14), 0, 0)); b('ch', (.13, .05, .17), (0, -.085, .19), C); [b(f'l{x}', (.065, .10, .16), (x * .055, -.09, .08), C, bv=.025) for x in (-1, 1)]; hd = B.empty('CatH', (0, -.06, .36), e); b('hd', (.25, .20, .19), (0, 0, .05), O, hd, .06); b('mz', (.12, .04, .07), (0, -.10, .015), C, hd, .015)
    for x in (-1, 1): T.cyl(f'cate{x}', .05, .004, .10, (x * .08, .01, .175), O, seg=4).parent = hd; T.sphere(f'caty{x}', .026, (x * .062, -.098, .075), D, (1, .4, 1.2), 12, 8).parent = hd; T.sphere(f'catg{x}', .008, (x * .062 - .007, -.110, .087), M('BalShine', '#ffffff', .2, emit=.4), seg=8, ring=6).parent = hd
    T.sphere('catn', .013, (0, -.122, .038), M('CatN', '#ff7a8a', .5), seg=8, ring=6).parent = hd; tl = B.empty('CatT', (0, .18, .05), e); T.tube('catt', [(0, 0, 0), (.10, .06, .02), (.20, .05, .08), (.26, .02, .18)], .028, O, tl)
    for f in range(-2, F + 8, 5): W.fkey(tl, f, rotation_euler=(0, 0, rad(16 * math.sin(f / 5)))); W.fkey(hd, f, rotation_euler=(rad(8), rad(4 * math.sin(f / 11)), rad(6 * math.sin(f / 13))))
    return e
def cake(loc, s=1.0, F=60):
    e = B.empty('Cake', loc); e.scale = (s,) * 3; P, C, Y = M('CakeP', '#ff8fb8', .5), M('CakeC', '#fff2dc', .5), M('CakeY', '#ffd23f', .5)
    o = [T.cyl('pl', .34, .36, .03, (0, 0, .015), M('Plate', '#ffffff', .2), seg=36), T.cyl('a', .29, .29, .20, (0, 0, .13), P, seg=36), T.cyl('b', .20, .20, .16, (0, 0, .31), C, seg=36), T.cyl('ai', .30, .30, .035, (0, 0, .235), C, seg=36), T.cyl('bi', .21, .21, .03, (0, 0, .395), P, seg=36)]
    o += [T.sphere('d', .032, (math.cos(a) * .285, math.sin(a) * .285, .215 - .03 * (k % 2)), C, seg=10, ring=7) for k, a in enumerate([k * math.tau / 20 for k in range(20)])] + [T.sphere('ch', .032, (math.cos(a) * .15, math.sin(a) * .15, .43), M('Cherry', '#e8283c', .2), seg=10, ring=7) for a in [k * math.tau / 7 for k in range(7)]] + [T.sphere('sp', .018, (math.cos(k * 2.4) * .293, math.sin(k * 2.4) * .293, .06 + .11 * ((k * .37) % 1)), Y, seg=7, ring=5) for k in range(26)]
    o += [T.cyl('cd', .014, .014, .13, (x, 0, .47), M('Cand' + c, c, .5), seg=10) for x, c in ((-.09, '#3fb8ff'), (0, '#ffd23f'), (.09, '#5fd07a'))]; put(join(o, 'CakeM'), (0, 0, 0), parent=e)
    for k, x in enumerate((-.09, 0, .09)):
        fl = T.sphere(f'Fl{k}', .021, (x, 0, .565), B.glow('CandF', '#ffc23a', 4.0), (1, 1, 1.9), 10, 8); fl.parent = e
        for f in range(-2, F + 7, 2): W.fkey(fl, f, scale=(1, 1, 1.9 + .35 * math.sin(f * 1.7 + k * 2)))
    return e

def party_street(F=60):
    """See docstring. Returns the four guests."""
    r = random.Random(4); x0, x1, y0, y1 = DR; Rd = W.P.wet_road(1.0); L_ = 40
    for k, (a, b, c, d) in enumerate(((-L_, x0, -20, .1), (x1, L_, -20, .1), (x0, x1, -20, y0), (x0, x1, y1, .1))): T.box(f'road{k}', (b - a, d - c, .16), ((a + b) / 2, (c + d) / 2, -.08), Rd)
    Pv = BT.tex_mat('PartyPave', '#7f86b8', '#747aae', '#4a4c80', scale=1.0, bw=.8, rh=.8, msize=.018, offset=.5, rough=.45); T.box('pave', (2 * L_, 3.0, .30), (0, 1.72, -.01), Pv); [B.rbox(f'kerb{k}', (1.18, .20, .30), (-9.6 + k * 1.2, .16, .0), two('KerbQ', '#c4c0e0', '#a8a4d0', 4, .6), None, .03) for k in range(17)]
    # ---- the drain: brick shaft, slime, a ledge, water, its grate pushed to one side
    Br, Sl = BT.tex_mat('DrainB', '#3f8f8c', '#357c80', '#1f4a58', scale=1.0, bw=.24, rh=.10, msize=.012, offset=.5, rough=.35), two('Slime', '#7fd05a', '#58b04a', 7, .25); cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; e = .05
    [T.box('dw', s_, l, Br) for s_, l in (((w + .2, e, .9), (cx, y1 + e / 2 - .001, -.46)), ((w + .2, e, .9), (cx, y0 - e / 2 + .001, -.46)), ((e, d, .9), (x0 - e / 2 + .001, cy, -.46)), ((e, d, .9), (x1 + e / 2 - .001, cy, -.46)))]; T.box('dfl', (w, d, .04), (cx, cy, -.62), B.water_mat('DrainW', '#1f8f9a', '#6fe8d8')); B.rbox('ledge', (w, .30, .10), (cx, y1 - .15, -.44), Sl, None, .04)
    Rm = M('DrainRim', '#5a6488', .35, .6); [B.rbox('rim', s_, l, Rm, None, .012) for s_, l in (((w + .16, .07, .035), (cx, y1 + .02, .012)), ((w + .16, .07, .035), (cx, y0 - .02, .012)), ((.07, d, .035), (x0 - .02, cy, .012)), ((.07, d, .035), (x1 + .02, cy, .012)))]
    gr = B.empty('Grate', (.42, -.66, .04), None, (0, 0, rad(-17))); [B.rbox('gb', (.045, d + .02, .05), (-w / 2 + .03 + k * (w - .06) / 7, 0, 0), Rm, gr, .012) for k in range(8)]; [B.rbox('gc', (w, .05, .055), (0, y, 0), Rm, gr, .012) for y in (-d / 2, 0, d / 2)]
    W.light('DrainL', (cx, cy - .12, -.16), 5, '#7ffff0', .12)
    # ---- the house
    Wl = BT.tex_mat('PartyBrick', '#3a6fb4', '#3463a6', '#22407c', scale=1.0, bw=.42, rh=.16, msize=.014, offset=.5, rough=.8); BT.wall('House', (-9, 3.3), (9, 3.3), 7.0, .24, Wl, [(9.0, 3.0, .85, 2.75)]); Wh, Tr = M('PWhite', '#fff4de', .5), M('PTrim', '#ff7a5c', .55)
    for s_, l in (((3.24, .20, .13), (0, 3.16, 2.81)), ((.13, .20, 2.0), (-1.56, 3.16, 1.8)), ((.13, .20, 2.0), (1.56, 3.16, 1.8)), ((3.5, .36, .10), (0, 3.08, .82)), ((.05, .07, 1.9), (-.52, 3.24, 1.8)), ((.05, .07, 1.9), (.52, 3.24, 1.8))): B.rbox('wf', s_, l, Wh, None, .025)
    for k in range(12): B.rbox('aw', (.302, .95, .05), (-1.66 + k * .302, 2.78, 3.16), Wh if k % 2 else Tr, None, .015, (rad(24), 0, 0)); B.rbox('av', (.302, .04, .20), (-1.66 + k * .302, 2.345, 2.87), Wh if k % 2 else Tr, None, .018)
    B.rbox('fbox', (3.0, .26, .20), (0, 2.86, .66), two('PotW', '#b5653a', '#9a5230', 5, .7), None, .03); G = two('FBLeaf', '#3f9e50', '#6fc85a', 6, .8)
    for k in range(34): T.sphere('lf', r.uniform(.055, .085), (-1.4 + k * .085, 2.86 + r.uniform(-.09, .07), .78 + r.uniform(-.02, .03)), G, seg=9, ring=6)
    for k in range(20): T.sphere('fw', .042, (-1.38 + k * .145, 2.78 + r.uniform(-.05, .05), .83 + r.uniform(-.02, .03)), M('FBf%d' % (k % 3), ['#ff5a8a', '#ffd23f', '#ff8a3c'][k % 3], .6), seg=9, ring=6)
    q = lambda t: Vector((-2.6 + 5.2 * t, 2.98 - .7 * math.sin(math.pi * t), 3.62 - .28 * math.sin(math.pi * t * 4) ** 2)); T.tube('fwire', [q(k / 48) for k in range(49)], .008, M('Wire', '#2a2038', .7)); cs = ['#ffd23f', '#ff5a8a', '#4fe0ff', '#8cff7a']; [T.sphere('bulb', .05, q((k + .5) / 18) - Vector((0, 0, .05)), B.glow('Blb%d' % (k % 4), cs[k % 4], 2.6), (1, 1, 1.25), 12, 8) for k in range(18)]
    for sx in (-1, 1):                                                                                                                      # door on the right, small window on the left, lamps
        B.rbox('dr', (1.0, .10, 2.1), (sx * 2.75, 3.14, 1.2), M('DoorQ', '#ff7a5c' if sx > 0 else '#2fb58a', .5), None, .04); [B.rbox('dp', (.34, .04, .62), (sx * 2.75 + a * .22, 3.08, z), M('DoorP', '#ffb08c' if sx > 0 else '#7fe0bc', .5), None, .03) for a in (-1, 1) for z in (.75, 1.65)]; B.rbox('df', (1.24, .14, .12), (sx * 2.75, 3.12, 2.32), Wh, None, .02)
        T.sphere('lampb', .12, (sx * 1.92, 2.92, 2.35), B.glow('LampQ', '#ffd68a', 3.0), seg=16, ring=10); T.cyl('lampc', .17, .05, .10, (sx * 1.92, 2.92, 2.50), M('LampT', '#2a3a6a', .4, .4), seg=16); T.tube('lampa', [(sx * 1.92, 3.18, 2.62), (sx * 1.92, 2.92, 2.62), (sx * 1.92, 2.92, 2.52)], .02, M('LampT', '#2a3a6a', .4, .4))
    for k, (x, y, z, c, s_) in enumerate(((-1.95, 2.75, 1.55, '#ff5a8a', 1.1), (-2.2, 2.65, 1.25, '#ffd23f', 1.0), (-1.75, 2.6, 1.15, '#4fd0ff', .95), (1.95, 2.75, 1.55, '#ffd23f', 1.1), (2.2, 2.6, 1.22, '#5fd07a', 1.0), (1.76, 2.62, 1.12, '#ff8a3d', .95))): balloon((x, y, z), c, s_, F, k * 1.3, .95)
    for sx in (-1, 1):                                                                                                                      # upstairs: two lit windows with shutters and flowers
        X = sx * 1.12; T.box('ug', (.92, .06, 1.2), (X, 3.17, 4.95), B.glow('UpGlow', '#ffb85a', .95)); [B.rbox('uf', s_, l, Wh, None, .02) for s_, l in (((1.08, .10, .10), (X, 3.13, 5.58)), ((1.2, .22, .10), (X, 3.08, 4.32)), ((.08, .10, 1.3), (X - .49, 3.13, 4.95)), ((.08, .10, 1.3), (X + .49, 3.13, 4.95)), ((.05, .08, 1.2), (X, 3.13, 4.95)), ((.95, .08, .05), (X, 3.13, 5.05)))]
        for a in (-1, 1): B.rbox('sh', (.40, .07, 1.28), (X + a * .76, 3.14, 4.95), M('ShutQ', '#2fb58a', .6), None, .025); [B.rbox('shs', (.30, .03, .05), (X + a * .76, 3.09, 4.45 + j * .125), M('ShutL', '#5fd8b0', .6), None, .01) for j in range(9)]
        for k in range(9): T.sphere('uf', .075, (X - .44 + k * .11, 2.98, 4.44 + .03 * (k % 2)), M('FBf%d' % (k % 3), ['#ff5a8a', '#ffd23f', '#ff8a3c'][k % 3], .6) if k % 2 else G, seg=9, ring=6)
    # ---- the party room
    Wp = BT.tex_mat('PartyWall', '#ffd27a', '#ffc45f', '#ff9e4a', scale=1.0, bw=.5, rh=40, msize=.03, rough=.8); T.box('rb', (7, .1, 3.4), (0, 6.6, 1.7), Wp); [T.box('rs', (.1, 3.4, 3.4), (s_ * 2.6, 5.0, 1.7), Wp) for s_ in (-1, 1)]; T.box('rf', (7, 3.4, .1), (0, 5.0, .08), W.P.wood('PFloor')); T.box('rc', (7, 3.4, .1), (0, 5.0, 3.2), Wh)
    B.rbox('tab', (2.7, .85, .07), (0, 4.25, 1.02), M('Cloth', '#ff6f8f', .8), None, .03); [B.rbox('tabd', (.225, .03, .20), (-1.24 + k * .2255, 3.82, .93), M('Cloth2', '#fff0d0', .8) if k % 2 else M('Cloth', '#ff6f8f', .8), None, .014) for k in range(12)]; cake((0, 4.12, 1.055), 1.12, F)
    for k, (x, c) in enumerate(((-1.05, '#4fd0ff'), (-.62, '#ffd23f'), (.62, '#5fd07a'), (1.05, '#ff8a3d'))): T.cyl('cup', .040, .052, .12, (x, 4.02, 1.12), M('Cup' + c, c, .4), seg=14); T.cyl('pla', .13, .11, .015, (x * .96 + .02, 4.25, 1.065), M('Plate', '#ffffff', .2), seg=24)
    P0, P1 = Vector((-2.5, 6.4, 2.75)), Vector((2.5, 6.4, 2.75)); fl = lambda t: P0.lerp(P1, t) - Vector((0, 0, 1.1 * t * (1 - t)))
    for k in range(13):
        t = (k + .5) / 13; bm = bmesh.new(); p = fl(t); bm.faces.new([bm.verts.new(p + Vector(v)) for v in ((-.14, 0, 0), (.14, 0, 0), (0, 0, -.30))]); T.mesh_obj('flag', bm, M('Fl%d' % (k % 5), ['#ff5a8a', '#4fd0ff', '#5fd07a', '#ff7a3c', '#ffffff'][k % 5], .7))
    for k, (x, y, z, c, s_) in enumerate(((-1.24, 5.6, 2.42, '#ff5a8a', 1.15), (-.84, 5.7, 2.55, '#4fd0ff', 1.1), (1.24, 5.6, 2.40, '#5fd07a', 1.15), (.84, 5.7, 2.56, '#ff8a3d', 1.1), (0, 5.4, 2.55, '#ffd23f', 1.1))): balloon((x, y, z), c, s_, F, k * 2.1 + 1, .7)
    gs = []
    for k, (x, i, hh, c1, c2, ex) in enumerate(((-1.12, 3, 1.62, '#4fd0ff', '#ffffff', 'flat'), (-.50, 8, 1.72, '#ffd23f', '#ff5a8a', 'meh'), (.50, 5, 1.66, '#5fd07a', '#ffe14a', 'flat'), (1.12, 12, 1.58, '#ff8a3d', '#ffffff', 'meh'))):
        g = B.person(i, f'guest{k}', hh, skin=('#f3c9a2', '#8d5a3a', '#f0bd92', '#c98a5c')[k]); hat(g, c1, c2, 8 * (-1) ** k); L = (x, 5.0, .14); gs.append(g)
        for f in range(-2, F + 10, 9):                                                                                                      # waiting: look out, look at each other, tap the table
            n = (f + 2) // 9 + k; tap = 6 if n % 2 else -4; A.plant(g, f, L, 0, 'stand', None, head=(4 + 3 * (n % 2), (-16, 6, 14, -5)[n % 4], (3, -2, 0, 2)[n % 4]), la=(26, -4), le=62 + (tap if k % 2 else 0), ra=(26, -4), re=62 + (0 if k % 2 else tap))
        g.face(-2, ex); [g.gaze(f, x_, z_) for f, x_, z_ in ((-2, 0, -.2), (12 + 3 * k, .5 * (-1) ** k, 0), (26 + 2 * k, 0, -.5), (40 + k, -.4, 0))]
    W.light('RoomL', (0, 3.9, 2.9), 290, '#ffe0b0', .35); return gs

# ==================================================================================== shot 04: the field seen from above
POND = (8.6, 23.0, 5.2, 3.6)
def in_pond(x, y, k=1.0): return ((x - POND[0]) / POND[2]) ** 2 + ((y - POND[1]) / POND[3]) ** 2 < k
def in_meadow(x, y): return x < -2.2 and 15 < y + .10 * x < 20.5
def from_above(F):
    """Blue duck pond, green meadow strip with flowers and two cows, white birds under me: colour for the look down (hidden behind the wheat at eye level). Leave wheat out with in_pond(x, y, 1.35) / in_meadow."""
    r = random.Random(8); x, y, a, b = POND; ring = lambda k, z: [(x + math.cos(t) * a * k * (1 + .07 * math.sin(3 * t)), y + math.sin(t) * b * k * (1 + .05 * math.sin(2 * t + 1)), z) for t in [j * math.tau / 60 for j in range(60)]]
    for n, k, z, m in (('bank', 1.16, .03, two('Bank', '#7fd05a', '#5fb84c', .9, .9)), ('sand', 1.04, .05, two('Sand', '#f2dca0', '#e6c880', 1.5, .9)), ('pond', .96, .07, B.water_mat('Pond', '#1f8fd8', '#6fe0f0', .1))): bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ring(k, z)]); T.mesh_obj(n, bm, m)
    for k in range(5): e = B.empty('Duck', (x, y, .10)); W_ = M('DuckW', '#ffffff', .6); [setattr(o, 'parent', e) for o in (T.sphere('db', .34, (0, 0, .14), W_, (1, .62, .55), 14, 10), T.sphere('dh', .17, (.30, 0, .46), W_, seg=12, ring=8), T.cyl('dk', .07, .02, .16, (.50, 0, .44), M('DuckO', '#ff9a2a', .5), seg=8, rot=(0, rad(90), 0)))]; [W.fkey(e, f, location=(x - 2.4 + k * 1.0 + f * .03, y + .9 * math.sin(k * 2.1) + .1 * math.sin(f / 6 + k), .10), rotation_euler=(0, 0, .15 * math.sin(f / 7 + k))) for f in range(-2, F + 7, 6)]
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-26, 17.2, .03), (-2.0, 15.0, .03), (-2.0, 20.8, .03), (-26, 23.4, .03))]); T.mesh_obj('meadow', bm, two('Meadow', '#74c94f', '#4fae48', .5, .9))
    fl = join([T.sphere('f', .13, (0, 0, .28), M('MeadF', '#ffffff', .7), (1, 1, .5), 8, 6), T.sphere('f', .06, (0, 0, .34), M('SunfY', '#ffcf1f', .7), seg=6, ring=5)], 'mf'); fp = join([T.sphere('f', .14, (0, 0, .28), M('MeadP', '#ff5a8a', .7), (1, 1, .5), 8, 6)], 'mp')
    for k in range(90): px = r.uniform(-20, -2.6); put(fl if k % 3 else fp, (px, r.uniform(15.5, 20.2) - .10 * px, 0), (0, 0, k), r.uniform(.8, 1.4))
    for k, (cx, cy, rz) in enumerate(((-5.6, 18.6, 25), (-9.4, 18.2, 160))):
        e = B.empty('Cow', (cx, cy, 0), None, (0, 0, rad(rz))); Wt, Bk, Pk = M('CowW', '#fffaf0', .8), M('CowB', '#5a3a30', .8), M('CowP', '#ffb0b0', .7); b_ = lambda s, l, m: B.rbox('cow', s, l, m, e, .08); b_((1.7, .8, .85), (0, 0, 1.05), Wt); b_((.62, .84, .5), (-.25, 0, 1.26), Bk); b_((.4, .84, .4), (.6, 0, .95), Bk); [b_((.22, .22, .7), (q * .62, w * .26, .35), Wt) for q in (-1, 1) for w in (-1, 1)]; hd = B.empty('CowH', (.95, 0, 1.35), e); [setattr(o, 'parent', hd) for o in (B.rbox('ch', (.5, .5, .5), (.12, 0, 0), Wt, None, .08), B.rbox('cm', (.16, .44, .26), (.40, 0, -.12), Pk, None, .05), B.rbox('ce', (.12, .9, .14), (-.02, 0, .20), Bk, None, .04))]
        for f in range(-2, F + 7, 6): W.fkey(hd, f, rotation_euler=(0, rad(20 + 14 * math.sin(f / 7 + k * 2)), rad(12 * math.sin(f / 9 + k))))
    for k, (bx, by, bz, v) in enumerate(((-3.4, 10.5, 9.6, .16), (-4.6, 11.6, 9.1, .16), (-2.6, 12.0, 8.8, .16), (4.2, 13.5, 8.0, -.13), (5.4, 14.4, 7.6, -.13))):
        e = B.empty('Bird', (bx, by, bz), None, (0, 0, 0 if v > 0 else math.pi)); Wt = M('BirdW', '#ffffff', .7, emit=.3); T.sphere('bb', .16, (0, 0, 0), Wt, (1.7, .8, .8), 12, 8).parent = e; T.cyl('bk', .045, .005, .14, (.32, 0, .01), M('DuckO', '#ff9a2a', .5), seg=8, rot=(0, rad(90), 0)).parent = e
        for s_ in (-1, 1):
            w = B.empty('Wing', (0, s_ * .08, .05), e); B.rbox('wg', (.26, .56, .03), (0, s_ * .28, 0), Wt, w, .012)
            for f in range(-2, F + 5): W.fkey(w, f, rotation_euler=(rad(s_ * (12 + 34 * math.sin(f * 1.35 + k * 1.7))), 0, 0))
        for f in (-2, F + 6): W.fkey(e, f, location=(bx + v * f, by + abs(v) * .3 * f, bz + .01 * f))
