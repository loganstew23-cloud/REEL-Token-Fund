"""Helpers of build agent q1 (shots 02, 03, 04).   import kit_q1 as Q"""
import math, random, bpy, bmesh
from mathutils import Vector, Matrix, Euler
import world as W, toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; M = B.mat; V3 = Vector

# ------------------------------------------------------------------ hands on targets (pelvis space, in U: feet -2, shoulders 1.75, head centre 2.65)
def ik(c, sd, tgt, pole=(0, .3, -1)):
    """Bend one arm so the fist centre lands on tgt (pelvis space, U). pole = where the elbow points. Call after c.P(...), before c.key."""
    sx = 1 if sd == 'L' else -1; s = V3((sx * 1.5, 0, 1.75)); d = V3(tgt) - s; D = max(.35, min(1.605, d.length)); d.normalize(); a1, b1 = .75, .86
    a = (a1 * a1 - b1 * b1 + D * D) / (2 * D); h = math.sqrt(max(a1 * a1 - a * a, 1e-6)); p = V3(pole); p = (p - d * p.dot(d)).normalized(); e = d * a + p * h; u = e / a1; f = (d * D - e) / b1; f.normalize(); u.normalize()
    cl = max(-.9999, min(.9999, u.dot(f))); le = math.acos(cl); ry = (u * cl - f) / math.sin(le); rz = -u; rx = ry.cross(rz); m = Matrix((rx, ry, rz)).transposed()
    pe = c.__dict__.setdefault('_pe', {}); pe[sd] = c.sh[sd].rotation_euler = m.to_euler('XYZ', pe.get(sd, c.sh[sd].rotation_euler)); c.el[sd].rotation_euler = (-le, 0, 0); return (V3(tgt) - s).length
def head_pt(c, p): return V3((0, 0, 2)) + c.neck.rotation_euler.to_matrix() @ V3(p)          # neck space (U) -> pelvis space
def pelvis_pt(c, w):                                                                              # world point -> pelvis space (U), unlaid figures only
    bpy.context.view_layer.update(); return (c.pelvis.matrix_world.inverted() @ V3(w)) / c.U

# ------------------------------------------------------------------ toothbrush held by mouth and fist
BR_DIR = V3((-.90, -.42, -.10)).normalized(); MOUTH = V3((0, -.68, .375))
def brush(c, col='#ff5a3c', side=-1, ink=None):
    """Toothbrush in head space, bristles in the mouth; c.brush = empty (key x along the brush)."""
    U = c.U; e = B.empty(c.name + '.brush', MOUTH * U, c.neck); d = V3((side * abs(BR_DIR.x), BR_DIR.y, BR_DIR.z)); c.bdir = d; e.rotation_euler = d.to_track_quat('X', 'Z').to_euler(); H = ink or M('BrushH' + col, col, .35); S = ink or M('BrushW', '#ffffff', .6)
    for o in (B.rbox('bh', (1.75 * U, .13 * U, .15 * U), (.92 * U, 0, 0), H, e, .05 * U), B.rbox('bb', (.34 * U, .15 * U, .15 * U), (.10 * U, 0, .12 * U), S, e, .02 * U)): o.name = c.name + o.name
    c.brush = e; c.bside = side; return e
def scrub(c, f, k, rz=None, loc=None, head=(0, 0, 0), body=(0, 0, 0), grip=.92, key=True, **kw):
    """One brushing key: k = stroke -1..1, the fist stays on the handle."""
    sd = 'R' if c.bside < 0 else 'L'
    if loc is not None: c.root.location = loc
    if rz is not None: c.root.rotation_euler = (0, 0, rad(rz))
    c.P('stand', head=head, body=body, **kw); off = .13 * k; c.brush.location = (MOUTH + c.bdir * off) * c.U; c.brush.keyframe_insert('location', frame=f); ik(c, sd, head_pt(c, MOUTH + c.bdir * (off + grip)), (c.bside * 1.0, .25, -.55)); 
    if key: c.key(f)
def foam(c, seed=1):
    """White toothpaste foam round the mouth; returns its empty (key the scale to make it grow)."""
    r = random.Random(seed); U = c.U; e = B.empty(c.name + '.foam', (0, -.66 * U, .375 * U), c.neck); m = M('Foam', '#ffffff', .45)
    for k in range(11):
        a = k / 11 * math.tau; q = T.sphere(c.name + 'fo', r.uniform(.055, .095) * U, (math.cos(a) * .21 * U, (.02 + .10 * abs(math.cos(a))) * U, (math.sin(a) * .13 - .02) * U), m, seg=12, ring=8); q.parent = e
    for x, z, s in ((.05, -.25, .08), (.07, -.34, .055)): q = T.sphere(c.name + 'fo', s * U, (x * U, .03 * U, z * U), m, seg=12, ring=8); q.parent = e
    return e
def mir_rz(rz): return 180 - rz
def sway(objs, top, F, deg=1.2, period=26):
    """Hang loose objects on a pivot and let them swing."""
    e = B.empty('sway', top); [(setattr(o, 'parent', e), setattr(o, 'location', V3(o.location) - V3(top))) for o in objs]
    for f in range(-2, F + 8, 3): e.rotation_euler = (rad(deg * .5 * math.sin(f / period * math.tau + 1)), rad(deg * math.sin(f / period * math.tau)), 0); e.keyframe_insert('rotation_euler', frame=f)
    return e
def free_hat(c):
    """Take the fedora off c's head: returns (P, R): P = place + flatten (scale y), R = turn. Key both."""
    P = B.empty('hatP'); R = B.empty('hatR', (0, 0, 0), P)
    for o in list(c.hat.children): o.parent = R
    return P, R

# ------------------------------------------------------------------ steam, numbers, food
def steam(loc, f0, f1, n=7, size=.045, rise=.38, period=16, seed=1, col='#fff4e0', alpha=.17):
    """Soft wisps rising from loc; no new wisp after f1."""
    if 'SteamQ1' not in B._M:
        g = W.mk('SteamQ1'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; oi = g.N.new('ShaderNodeObjectInfo'); em = g.N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = T.gain() * .85; g.L.new(oi.outputs['Color'], em.inputs['Color']); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); f = g.math('POWER', g.rng(lw.outputs['Facing'], .92, .12), 1.6); g.L.new(g.math('MULTIPLY', f, oi.outputs['Alpha']), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface'])
    me = W._once('q1_puff', lambda: [T.sphere('pf', 1.0, (0, 0, 0), B._M['SteamQ1'], (1, 1, 1.5), 20, 14)]); r = random.Random(seed)
    for k in range(n):
        o = W.put(me, loc, s=.001); o.visible_shadow = False; o.color = (*B.lin(col), alpha); f = f0 - period + k * period / n; dx = r.uniform(-.06, .06)
        while f < f1:
            for t, s in ((0, .01), (.3, .7), (.65, 1.0), (.99, .01)): A.key_obj(o, f + t * period, V3(loc) + V3((dx * t + .025 * math.sin(6 * t + k), 0, rise * t)), None, max(.0005, size * s))
            f += period
def number(txt, loc, size, m, parent=None):
    cu = bpy.data.curves.new('num', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = size * .04; cu.materials.append(m); o = bpy.data.objects.new('num', cu); T.link(o); o.location = loc; o.rotation_euler = (rad(90), 0, 0); o.parent = parent; return o
def spaghetti(loc, seed=1, s=1.0):
    """Plate of spaghetti with sauce, meatballs, a basil leaf (radius .15). Returns its empty."""
    r = random.Random(seed); e = B.empty('plate', loc); Wh = M('Plate', '#fffaf0', .2); Rm = M('PlateRim', '#3fb0c8', .3); N_ = W.two('Pasta', '#ffd36a', '#f2b23c', 12, .5); Sa = M('Sauce', '#d8301c', .3); Mb = W.two('Meatball', '#8a4424', '#6a3018', 30, .7); o = [T.cyl('p', .10, .155, .022, (0, 0, .011), Wh, seg=40), T.cyl('pr', .157, .157, .006, (0, 0, .024), Rm, seg=40), T.cyl('pi', .142, .142, .006, (0, 0, .0255), Wh, seg=40)]
    for k in range(20):
        a0 = r.uniform(0, 6.3); R = r.uniform(.045, .112); z = .036 + (.112 - R) * .55 + r.uniform(-.004, .008); cx, cy = r.uniform(-.018, .018), r.uniform(-.018, .018); o.append(T.tube('n', [(cx + R * math.cos(a0 + t * .42) * (1 + .12 * math.sin(t * 1.7 + k)), cy + R * math.sin(a0 + t * .42), z + .008 * math.sin(t * 1.3 + k)) for t in range(r.randint(10, 15))], .0085, N_))
    o += [T.sphere('s', .062, (0, 0, .070), Sa, (1.05, 1, .42), 20, 12)] + [T.sphere('m', .026, (.034 * math.cos(a), .034 * math.sin(a), .098), Mb, seg=14, ring=10) for a in (.4, 2.6, 4.6)] + [T.sphere('b', .022, (.0, .0, .112), M('Basil', '#3fae4a', .6), (1.3, .7, .25), 12, 8)]
    W.put(W.join(o, f'spag{seed}'), (0, 0, 0), parent=e, s=s); return e
def fork(loc, rz=0, parent=None):
    C = M('Chrome', '#dfe6ee', .2, .8); o = [B.rbox('fh', (.014, .13, .006), (0, -.045, 0), C, None, .002), B.rbox('fn', (.034, .03, .006), (0, .032, 0), C, None, .002)] + [T.box('ft', (.005, .042, .005), (q * .0095, .064, 0), C) for q in (-1.5, -.5, .5, 1.5)]
    e = B.empty('fork', loc, parent, (0, 0, rad(rz))); W.put(W.join(o, 'forkm'), (0, 0, 0), parent=e, s=1.6); return e

# ------------------------------------------------------------------ KITCHEN (shot 03)
TB_Z, TB_R = .78, .54
def kitchen(F):
    """Small warm kitchen on an upper floor: table for two at (0, 0), window over the sink (y 2.2) with the hill town. Returns dict(mh, hh clock hands, pend light, win light)."""
    Yb = 2.2; Tl = W.tiles('KiTile', '#ffd98a', '#ffcf70', '#fff6e0', .16); Fl = W.tiles('KiFloor', '#e8805a', '#f6e2c0', '#b8604a', .34, .3); Wl = W.two('KiWall', '#f8b978', '#fbc488', .7, .85); Te = M('KiCab', '#1f8f94', .45); Tp = W.wood('KiTop', '#b06c3a', '#cc8c50'); G = M('KiBrass', '#ffc24a', .3, .6); Wh = M('KiWhite', '#fffaf0', .4); Dk = W.wood('KiDark', '#7a4426', '#94552e'); C = M('Chrome', '#dfe6ee', .2, .8)
    x0, x1, z0, z1 = -.62, .82, 1.16, 2.30
    T.box('kf', (5, 7.4, .1), (0, -1.45, -.05), Fl); T.box('kc', (5, 7.4, .1), (0, -1.45, 2.95), M('KiCeil', '#ffeccc', .85)); [T.box('ks', (.1, 7.4, 2.9), (s * 2.3, -1.45, 1.45), Wl) for s in (-1, 1)]
    for a, b, lo, hi in ((-2.3, x0, 0, 2.9), (x1, 2.3, 0, 2.9), (x0, x1, 0, z0), (x0, x1, z1, 2.9)): T.box('kw', (b - a, .12, hi - lo), ((a + b) / 2, Yb + .06, (lo + hi) / 2), Wl)
    for a, b in ((-2.3, x0 - .06), (x1 + .06, 2.3)): T.box('kt', (b - a, .02, .52), ((a + b) / 2, Yb - .01, 1.17), Tl)
    T.box('kt', (x1 - x0 + .12, .02, .20), ((x0 + x1) / 2, Yb - .01, 1.0), Tl)
    for sz, lc in (((x1 - x0 + .16, .10, .08), ((x0 + x1) / 2, Yb - .01, z1 + .03)), ((x1 - x0 + .24, .22, .06), ((x0 + x1) / 2, Yb - .06, z0 - .02)), ((.08, .10, z1 - z0), (x0 - .03, Yb - .01, (z0 + z1) / 2)), ((.08, .10, z1 - z0), (x1 + .03, Yb - .01, (z0 + z1) / 2)), ((.035, .05, z1 - z0), ((x0 + x1) / 2, Yb + .04, (z0 + z1) / 2)), ((x1 - x0, .05, .035), ((x0 + x1) / 2, Yb + .04, 1.86))): B.rbox('kwf', sz, lc, Wh, None, .012)
    Cu = W.two('KiCurt', '#e83f5a', '#ff5a70', 5, .9)
    for s in (-1, 1):                                                    # short checked curtains
        xx = x0 - .02 if s < 0 else x1 + .02
        [T.cyl('cu', .045, .055, 1.02, (xx - s * (.02 + k * .062), Yb - .10, 1.76), Cu, seg=12) for k in range(3)]
    T.cyl('cr', .014, .014, x1 - x0 + .5, ((x0 + x1) / 2, Yb - .10, 2.30), G, seg=10, rot=(0, rad(90), 0))
    # counter, sink, tap, stove with pot
    B.rbox('kb', (4.6, .56, .84), (0, Yb - .29, .42), Te, None, .02); B.rbox('ktop', (4.62, .62, .06), (0, Yb - .30, .88), Tp, None, .02)
    for k in range(8): B.rbox('kd', (.50, .03, .62), (-1.96 + k * .56, Yb - .585, .46), M('KiDoor', '#28a3a4', .4), None, .015); T.sphere('kn', .022, (-1.96 + k * .56 + (.18 if k % 2 else -.18), Yb - .61, .62), G, seg=12, ring=8)
    B.rbox('sink', (.62, .36, .05), (.10, Yb - .30, .905), Wh, None, .02); B.rbox('sinki', (.50, .26, .02), (.10, Yb - .30, .928), M('SinkIn', '#9fcfd4', .2), None, .01); T.tube('ktap', [(.10, Yb - .10, .9), (.10, Yb - .10, 1.16), (.10, Yb - .15, 1.21), (.10, Yb - .24, 1.17)], .017, C)
    W.potplant(-.42, Yb - .10, 1.17, .42, 1); W.potplant(.62, Yb - .10, 1.17, .38, 2); [T.cyl('gl', .035, .03, .10, (.55 + k * .1, Yb - .25, .96), M(f'Gls{k}', ('#ff7a9a', '#8f6bff', '#5dc8ff')[k], .15), seg=14) for k in range(3)]
    B.rbox('hob', (.62, .46, .02), (-1.10, Yb - .30, .92), M('Hob', '#2a2038', .3), None, .008); T.cyl('pot', .17, .17, .22, (-1.10, Yb - .30, 1.04), M('PotRed', '#e8402c', .25), seg=30); T.cyl('potl', .18, .18, .02, (-1.10, Yb - .30, 1.15), M('PotRed', '#e8402c', .25), seg=30); T.tube('ph', [(-1.10 - .24, Yb - .3, 1.09), (-1.10 + .24, Yb - .3, 1.09)], .02, Dk)
    B.rbox('hood', (.8, .4, .12), (-1.10, Yb - .22, 1.86), G, None, .02); T.cyl('hood2', .30, .13, .95, (-1.10, Yb - .2, 2.4), M('KiHood', '#ff9a4a', .4), seg=4, smooth=False, rot=(0, 0, rad(45)))
    B.rbox('ksh', (.85, .20, .035), (1.52, Yb - .11, 1.62), Tp, None, .01); [T.cyl('jar', .055, .055, .15, (1.20 + k * .15, Yb - .11, 1.715), M(f'Jar{k}', ('#ffb02e', '#ff5a3c', '#5dcf7a', '#8f6bff', '#ff7ab0')[k], .3), seg=16) for k in range(5)]
    # clock: numbers only
    e = B.empty('clock', (1.30, Yb - .03, 2.12)); K = M('ClkK', '#2a2038', .4); T.cyl('ck', .27, .27, .06, (0, 0, 0), M('ClkRim', '#ff5a4a', .3), seg=44, rot=(rad(90), 0, 0)).parent = e; T.cyl('ckf', .235, .235, .02, (0, -.035, 0), Wh, seg=44, rot=(rad(90), 0, 0)).parent = e
    for n in range(1, 13): a = rad(n * 30); number(str(n), (.182 * math.sin(a), -.05, .182 * math.cos(a)), .072, K, e)
    hands = []
    for n, l, w, y, c in (('hh', .115, .026, -.056, '#2a2038'), ('mh', .175, .018, -.064, '#e8303c')): h = B.empty(n, (0, y, 0), e); B.rbox(n + 'b', (w, .008, l), (0, 0, l / 2 - .02), M('Clk' + n, c, .4), h, .003); hands.append(h)
    T.cyl('ckp', .018, .018, .03, (0, -.06, 0), G, seg=14, rot=(rad(90), 0, 0)).parent = e
    # hooks by the door side: my yellow raincoat on one, the other one empty
    # table with a checked cloth
    g = W.mk('Gingham'); q = g.xyz(g.tc.outputs['Object']); nz = g.xyz(g.g.outputs['Normal'])['Z']; top = g.math('GREATER_THAN', nz, .6); u = g.math('ADD', g.math('MULTIPLY', q['X'], top), g.math('MULTIPLY', g.math('MULTIPLY', g.math('ARCTAN2', q['Y'], q['X']), .573), g.math('SUBTRACT', 1.0, top))); v = g.math('ADD', g.math('MULTIPLY', q['Y'], top), g.math('MULTIPLY', q['Z'], g.math('SUBTRACT', 1.0, top)))
    s_ = g.math('ADD', *[g.math('GREATER_THAN', g.math('FRACT', g.math('MULTIPLY', w, 8.0)), .5) for w in (u, v)]); g.L.new(g.ramp(g.math('MULTIPLY', s_, .5), [(0, '#fff8ea'), (.3, '#ff8f86'), (.8, '#e0283c')], 'CONSTANT'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .85
    bm = bmesh.new(); nn = 72; rows = []
    for r_, z, wv in ((TB_R * .5, TB_Z, 0), (TB_R - .015, TB_Z, 0), (TB_R, TB_Z - .012, 0), (TB_R + .012, TB_Z - .07, .008), (TB_R + .035, TB_Z - .20, .030)): rows.append([bm.verts.new(((r_ + wv * math.sin(a * 11)) * math.cos(a), (r_ + wv * math.sin(a * 11)) * math.sin(a), z)) for a in [k * math.tau / nn for k in range(nn)]])
    bm.faces.new(rows[0]); [bm.faces.new((a[k], b[k], b[(k + 1) % nn], a[(k + 1) % nn])) for a, b in zip(rows, rows[1:]) for k in range(nn)]; T.mesh_obj('cloth', bm, g.m, True); T.cyl('tl', .05, .05, TB_Z - .05, (0, 0, .37), Dk, seg=16); T.cyl('tf', .26, .22, .05, (0, 0, .03), Dk, seg=30)
    # rug, pendant lamp
    T.cyl('rug', 1.32, 1.32, .02, (0, -.05, .010), W.two('Rug1', '#2f7fb8', '#3a90c8', 9, .95), seg=60); T.cyl('rug2', 1.16, 1.16, .02, (0, -.05, .014), W.two('Rug2', '#ffe2a8', '#ffd890', 9, .95), seg=60); T.cyl('rug3', 1.02, 1.02, .02, (0, -.05, .018), W.two('Rug3', '#e8586a', '#f06a7a', 9, .95), seg=60)
    W.put(W.boxes('rugd', [((.10, .10, .006), (.86 * math.cos(k * math.tau / 20), -.05 + .86 * math.sin(k * math.tau / 20), .029), B._M['Rug2']) for k in range(20)] + [((.05, .05, .006), (.70 * math.cos(k * math.tau / 20 + .157), -.05 + .70 * math.sin(k * math.tau / 20 + .157), .029), B._M['Rug1']) for k in range(20)]), (0, 0, 0))
    P_ = B.empty('pend', (0, .1, 3.02)); T.cyl('pw', .010, .010, .72, (0, 0, -.36), M('Wire', '#2a2038', .7), seg=8).parent = P_; T.cyl('ps', .30, .09, .24, (0, 0, -.80), M('PendShade', '#ff6a3c', .35), seg=40).parent = P_; T.cyl('psi', .285, .08, .22, (0, 0, -.812), M('PendIn', '#fff0c8', .6, emit=.5), seg=40).parent = P_; T.sphere('pb', .085, (0, 0, -.90), B.glow('PendBulb', '#ffe6a0', 2.4), seg=20, ring=14).parent = P_
    for f in range(-2, F + 8, 3): P_.rotation_euler = (0, rad(1.6 * math.sin(f / 30 * math.tau)), 0); P_.keyframe_insert('rotation_euler', frame=f)
    lamp = W.light('PendL', (0, .1, 2.0), 10, '#ffc070', .16); win = BT.area('WinL', (.1, Yb - .12, 1.75), 60, 1.2, (.80, .90, 1.0), (rad(-72), 0, 0)); fill = BT.area('KiF', (-.3, -3.1, 2.5), 60, 1.8, (1.0, .90, .78), (rad(58), 0, 0))
    W.hill((-100, 100), (62, 430), 330, 3, -21, lambda x, y: .42 * W.hz(x, y), ground='#4a8a5a')
    return dict(hh=hands[0], mh=hands[1], lamp=lamp, win=win, fill=fill)
def chair(loc, rz, cushion='#ffc23a'):
    """Wooden chair, seat top z .47, faces -Y at rz 0."""
    w = W.wood('KiChair', '#c0703a', '#d88a4c'); e = B.empty('chair', loc, None, (0, 0, rad(rz))); L_ = [B.rbox('s', (.44, .42, .04), (0, 0, .43), w, None, .012), B.rbox('cu', (.40, .37, .045), (0, 0, .46), W.two('Cush' + cushion, cushion, cushion, 9, .95), None, .02)] + [T.box('l', (.042, .042, .42), (x * .18, y * .17, .21), w) for x in (-1, 1) for y in (-1, 1)] + [B.rbox('p', (.045, .045, .62), (x * .195, .20, .74), w, None, .012) for x in (-1, 1)] + [B.rbox('r', (.42, .03, h), (0, .20, z), w, None, .012) for h, z in ((.10, .98), (.06, .82), (.06, .68))]
    for o in L_: o.parent = e
    return e
def basket(x, y, seed=2):
    Bk = W.two('Basket', '#c98a50', '#a8683a', 30, .9); T.cyl('bsk', .20, .25, .24, (x, y, .12), Bk, seg=26); T.tube('bh', [(x + .23 * math.cos(t), y, .22 + .26 * math.sin(t)) for t in [math.pi * k / 14 for k in range(15)]], .014, Bk); r = random.Random(seed)
    for k in range(9): T.sphere('or', .062, (x + r.uniform(-.14, .14), y + r.uniform(-.14, .14), .27 + (k > 5) * .06), W.two(f'Frt{k % 3}', ('#ff8a1c', '#ffd23f', '#6ac84a')[k % 3], ('#ff9a34', '#ffdc60', '#7ad85a')[k % 3], 9, .5), seg=18, ring=12)
    [B.rbox('bag', (.07, .07, .52), (x - .06 + k * .11, y + .10, .40), W.two('Bread', '#e0a050', '#c87a34', 9, .8), None, .03, (rad(-14), rad(16 - 14 * k), 0)) for k in range(2)]

# ------------------------------------------------------------------ CROSSING (shot 04)
def big_zebra(y0=7.4, y1=21.0, x=3.55, pitch=1.15, w=.62):
    """Wide sunny crossing: bars across the road (the world's own small zebra is removed)."""
    o = bpy.data.objects.get('zebra')
    if o: bpy.data.objects.remove(o)
    Z_ = W.two('ZebraQ1', '#fffaf0', '#f4ead8', 2.2, .6); n = int((y1 - y0) / pitch); W.put(W.boxes('zebraQ1', [((2 * x, w, .02), (0, y0 + k * pitch, .012), Z_) for k in range(n + 1)]), (0, 0, 0))
def icecream():
    e = B.empty('ice'); Co = W.two('Cone', '#e0a050', '#c88238', 40, .8); T.cyl('icc', .012, .045, .13, (0, 0, .02), Co, seg=18).parent = e; s = B.empty('scoop', (0, 0, .085), e); T.sphere('ic1', .058, (0, 0, .02), M('IcePink', '#ff7ab0', .4), seg=20, ring=14).parent = s; T.sphere('ic2', .046, (0, 0, .085), M('IceMint', '#7ff0c8', .4), seg=20, ring=14).parent = s; T.sphere('ic3', .016, (0, -.01, .135), M('Cherry', '#e8202c', .2), seg=12, ring=9).parent = s
    return e
def cone(x, y, rz=0):
    O = M('ConeO', '#ff6a1c', .45); Wh = M('ConeW', '#fffaf0', .5); T.box('cnb', (.36, .36, .035), (x, y, .035), O, rot=(0, 0, rad(rz))); T.cyl('cn', .13, .025, .52, (x, y, .31), O, seg=28); T.cyl('cnw', .105, .078, .13, (x, y, .30), Wh, seg=28)
