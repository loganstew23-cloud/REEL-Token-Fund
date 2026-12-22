"""Quarter 3 kit (shots 09-11) for every-volcano: exact hand / foot solving without depsgraph, lookout deck, telescope, heavy furniture, nebula band."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise
import world as W
T, B, A, BT, M = W.T, W.B, W.A, W.BT, W.M; rad = math.radians; Wt = lambda: M('TrimW', '#fffdf6', .5); Gold = lambda: M('Gold2', '#ffd23f', .3); Brass = lambda: M('BrassQ', '#e8a83a', .28, .35); Rope = lambda: M('Rope', '#e8c890', .9)
MX = lambda loc, rot: Matrix.LocRotScale(Vector(loc), Euler(rot), None)

# ------------------------------------------------------------------ poses with feet + hands exactly placed (pure maths, fast)
def _root(c): return MX(c.root.location, c.root.rotation_euler)
def _pel(c): return _root(c) @ MX(c.pelvis.location, c.pelvis.rotation_euler)
def hand(c, sd, a, bend):
    U = c.U; sx = 1 if sd == 'L' else -1; a = tuple(a) + (0,) * (3 - len(a))
    return _pel(c) @ MX(c.sh[sd].location, (rad(-a[0]), rad(-sx * a[1]), rad(sx * a[2]))) @ MX((0, 0, -.75 * U), (rad(-bend), 0, 0)) @ Vector((0, 0, -.9 * U))
def solve_arm(c, sd, tgt, prefer=None):
    """Best (fwd, out), bend so the hand centre sits on tgt (root space parent = none). Returns miss, arm, bend."""
    tgt = Vector(tgt); best = None; p = prefer or (70, 5, 30)
    for b in range(0, 131, 10):
        for o in range(-50, 121, 10):
            for f in range(-30, 181, 10):
                m = (hand(c, sd, (f, o), b) - tgt).length + .0004 * (abs(f - p[0]) + abs(o - p[1]) + abs(b - p[2]))
                if best is None or m < best[0]: best = (m, f, o, b)
    st = 5.0
    while st > .3:
        m, f, o, b = best; q = best
        for df, do, db in ((st, 0, 0), (-st, 0, 0), (0, st, 0), (0, -st, 0), (0, 0, st), (0, 0, -st)):
            if not 0 <= b + db <= 140: continue
            n = (hand(c, sd, (f + df, o + do), b + db) - tgt).length + .0004 * (abs(f + df - p[0]) + abs(o + do - p[1]) + abs(b + db - p[2]))
            if n < q[0]: q = (n, f + df, o + do, b + db)
        if q is best: st /= 2
        best = q
    m, f, o, b = best; return (hand(c, sd, (f, o), b) - tgt).length, (f, o, 0), b
def soles(c):
    U = c.U; z = 1e9
    for sd in 'LR':
        m = _pel(c) @ MX(c.hip[sd].location, c.hip[sd].rotation_euler) @ MX((0, 0, -U), c.kn[sd].rotation_euler)
        for y in (-.6, .48): z = min(z, (m @ Vector((0, y * U, -U))).z)
    return z
def act(c, f, loc, rz, pose='stand', expr=None, L=None, R=None, up=0.0, keep=True, **ov):
    """One key: soles exactly on loc z (+ up), body lean does not tilt the legs, hands on world points L / R. Returns worst hand miss."""
    d = dict(B.POSES[pose]); d.update(ov); lean = (tuple(d.get('body', (0, 0, 0))) + (0, 0))[0]
    if keep and lean: d['ll'] = (d.get('ll', (0, 0))[0] + lean, d.get('ll', (0, 0))[1]); d['rl'] = (d.get('rl', (0, 0))[0] + lean, d.get('rl', (0, 0))[1])
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.pose(**d); c.pelvis.location.z += loc[2] + up - soles(c); w = 0; h = c.pelvis.location.z
    for sd, t, ak, bk in (('L', L, 'la', 'le'), ('R', R, 'ra', 're')):
        if t is not None: m, a, b = solve_arm(c, sd, t); d[ak], d[bk] = a, b; w = max(w, m)
    c.pose(**d); c.pelvis.location.z = h; c.key(f)
    if expr: c.face(f, expr)
    if w > .06: print(f'  hand miss {c.name} f{f}: {w:.2f} m')
    return w
def flutter(c, F, amp=1.0, sp=.7):
    for f in range(1, F + 3, 3): A.key_obj(c.tail, f, rot=(-22 - 16 * amp * math.sin(f * sp), 0, 12 * amp * math.sin(f * sp * .7)))
def part(par, *objs):
    for o in objs: o.parent = par
    return par
def merge(name, objs, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, parent=None): return W.put(W.join(objs, name), loc, rot, s, parent, name)
def bev(o):
    """Bake a bevel modifier into plain mesh data so W.join keeps the round edges."""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def rb(size, loc, m, b=.05, rot=(0, 0, 0)):
    """Rounded box as pure mesh (bmesh bevel), ready for W.join."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(b, min(size) * .45), segments=3, affect='EDGES', profile=.5)
    o = T.mesh_obj('rb', bm, m, smooth=True); o.location = loc; o.rotation_euler = rot; return o

# ------------------------------------------------------------------ shot 09: lookout end of the porch (deck z .5, rail at y = ry), telescope
def lookout(ry=6.4, y0=-2.0, w=9.0):
    """The open end of our porch: same planks, white rail and posts, no roof. Looks toward +Y."""
    Wd = W.two('Deck2', '#d99a5e', '#b97a45', 1.6, .75); o = []; n = int(w / .5)
    for k in range(n): o.append(rb((.48, ry - y0 + .3, .12), (-w / 2 + .25 + k * .5, (ry + y0) / 2, .44), Wd, .02))
    o += [T.box('sk', (w, .14, .5), (0, ry + .2, .22), Wt()), T.box('un', (w, ry - y0, .12), (0, (ry + y0) / 2, .3), M('DeckD', '#7a4a30', .9))]
    for x in [k * 1.5 for k in range(-3, 4)]: o += [rb((.17, .17, 1.12), (x, ry, 1.02), Wt(), .02), T.sphere('pt', .11, (x, ry, 1.66), Gold(), seg=12, ring=8)]
    o += [rb((w, .16, .08), (0, ry, 1.44), Wt(), .02), T.box('r2', (w, .07, .08), (0, ry, .68), Wt())] + [T.box('bl', (.06, .06, .74), (-w / 2 + .15 + j * .25, ry, 1.04), Wt()) for j in range(int(w / .25))]
    return merge('Lookout', o)
def telescope(loc, yaw, pitch, parent=None):
    """Brass telescope on a wooden tripod. loc = pivot. Tube points along local +Y, eyepiece at y = -.62. Returns the swivel empty."""
    x, y, z = loc; h = z - .5; o = []; Wd = W.two('TriW', '#a8683a', '#7a4526', 6, .6)
    for a in (rad(yaw + 90), rad(yaw + 210), rad(yaw + 330)):
        p, q = Vector((0, 0, h - .06)), Vector((math.cos(a) * .42, math.sin(a) * .42, 0)); d = q - p; o.append(T.cyl('l', .032, .026, d.length, (p + q) / 2, Wd, seg=8, rot=d.to_track_quat('Z', 'Y').to_euler())); o.append(T.sphere('ft', .04, q + Vector((0, 0, .03)), Brass(), seg=8, ring=6))
    o += [T.cyl('hb', .07, .09, .12, (0, 0, h - .08), Brass(), seg=14)]; merge('Tripod', o, (x, y, .5), parent=parent); K = M('LensDark', '#17243f', .05); R90 = (rad(-90), 0, 0)
    t = [T.cyl('t1', .085, .105, .62, (0, .42, 0), Brass(), seg=20, rot=R90), T.cyl('t2', .068, .072, .52, (0, -.10, 0), M('TelT', '#1f8f8a', .4), seg=20, rot=R90), T.cyl('t3', .046, .046, .34, (0, -.42, 0), Brass(), seg=16, rot=R90), T.cyl('t4', .062, .05, .09, (0, -.585, 0), M('LanC', '#8a2f3f', .6), seg=16, rot=R90), T.cyl('t5', .092, .092, .01, (0, .735, 0), K, seg=20, rot=R90)] + [T.cyl('b', r, r, .045, (0, yy, 0), Gold(), seg=20, rot=R90) for r, yy in ((.122, .72), (.10, .13), (.082, -.25), (.115, .45))] + [T.cyl('kn', .035, .035, .3, (0, 0, 0), Gold(), seg=10, rot=(0, rad(90), 0))]
    for sx in (-1, 1): t += [T.tube('hd', [(0, -.30, -.05), (sx * .17, -.36, -.13), (sx * .33, -.40, -.16), (sx * .33, -.52, -.16)], .017, Brass()), T.cyl('gp', .03, .03, .16, (sx * .33, -.47, -.16), M('LanC', '#8a2f3f', .6), seg=12, rot=R90)]
    e = B.empty('Tele', loc, parent, (rad(pitch), 0, rad(yaw))); e.rotation_mode = 'XYZ'; merge('TeleTube', t, parent=e); return e
def dress(x, y):
    """Crate with cocoa mug, paper star map and a big lantern; fern pot; rope coil (deck z .5)."""
    Wd = W.two('CrateW', '#c98a4e', '#9a6234', 4, .8); D = M('DeckD', '#7a4a30', .9); o = [rb((.62, .5, .42), (0, 0, .23), Wd, .02)] + [rb((.66, .06, .07), (0, sy * .24, z), D, .01) for z in (.08, .38) for sy in (-1, 1)] + [rb((.07, .54, .07), (sx * .31, 0, z), D, .01) for z in (.08, .38) for sx in (-1, 1)]
    o += [T.cyl('mg', .06, .055, .13, (-.17, -.10, .51), M('MugR', '#ff4f6d', .35), seg=18), T.cyl('mc', .05, .05, .01, (-.17, -.10, .572), M('Cocoa', '#5a2e1c', .3), seg=16), rb((.30, .22, .008), (.05, .06, .449), M('PaperQ', '#fff0cf', .8), .002, (0, 0, .3))]; merge('Crate', o, (x, y, .5), (0, 0, .25))
    paper_lantern('BigL', (x + .14, y - .04, 1.18), 1.05)
    merge('Coil', [T.tube('c', [(math.cos(a) * (.20 - .006 * j), math.sin(a) * (.20 - .006 * j), .04 + .012 * j) for j, a in enumerate([q * .5 for q in range(26)])], .03, Rope())], (x - 2.75, y - .35, .5))
def column(v, F, H=1.0, n=13, fat=.8, per=30.0, seed=0):
    """Slim living ash column: puffs climb from the crater, swell and thin out at the top; hangs on the crater empty, so it tips with the mountain."""
    r = random.Random(seed + 40); h, Rc = v['h'], v['Rc']; Mh = W.puff_mat('ColHot', '#8a3040', '#e08a78', '#ff6a1c'); Mc = W.puff_mat('ColAsh', '#3f2a63', '#a87aa8', None, .10)
    for i in range(n):
        ph = i / n; a = i * 2.4; o = W.put(W.puff_mesh(i, Mh if i % 4 == 0 else Mc), (0, 0, 0), (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)), .001, v['top'], f"{v['name']}_c{i}"); rz = math.degrees(o.rotation_euler.z); rx, ry = [math.degrees(x) for x in o.rotation_euler[:2]]; pv = None
        for f in range(1, F + 4, 3):
            t = (ph + f / per) % 1; q = Rc * fat * (.55 + 1.15 * t ** .8) * (1 if t < .82 else max(.001, (1 - t) / .18)) * min(1, t * 9 + .05); w = Rc * (.12 + .75 * t)
            if pv is not None and t < pv: A.key_obj(o, f - .6, scale=.001); A.key_obj(o, f - .5, loc=(0, 0, 0))
            pv = t; A.key_obj(o, f, (math.cos(a) * w * .55, math.sin(a) * w * .55, h * (.04 + H * t)), (rx + 25 * t, ry + 30 * t, rz), q)
def paper_lantern(name, loc, s=1.0, c1='#ffb84a', c2='#ff8a2a'):
    """Ribbed paper lantern with soft top-to-bottom colour (never a flat white blob)."""
    g = W.mk('PapL') if 'PapL' not in B._M else None
    if g: z = g.xyz(g.tc.outputs['Generated'])['Z']; rib = g.math('SINE', g.math('MULTIPLY', z, 55)); c = g.ramp(g.math('ADD', z, g.math('MULTIPLY', rib, .05)), [(.0, '#ff7a22'), (.45, '#ffc95a'), (.62, '#ffd46a'), (1, '#ff8a2a')]); em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs[0]); em.inputs[1].default_value = T.gain() * 1.05; g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
    e = B.empty(name, loc); T.sphere(name + '_g', .17 * s, (0, 0, 0), B._M['PapL'], (1, 1, 1.2), seg=20, ring=14).parent = e; K = M('LanC', '#8a2f3f', .6); [T.cyl(f'{name}c{z}', .085 * s, .085 * s, .045 * s, (0, 0, z * s), K, seg=14).parent.__class__ for z in ()]
    for z in (.20, -.20): o = T.cyl(f'{name}c{z}', .085 * s, .085 * s, .045 * s, (0, 0, z * s), K, seg=14); o.parent = e
    o = T.tube(name + 'h', [(-.07 * s, 0, .22 * s), (-.05 * s, 0, .33 * s), (.05 * s, 0, .33 * s), (.07 * s, 0, .22 * s)], .010 * s, K, e); return e
def rug(loc, R=1.1):
    """Round knitted rug with colour rings + fringe."""
    c = ['#ff4f6d', '#fff0cf', '#18b8b0', '#ffb02e', '#7a5cf0', '#fff0cf', '#ff8fc0']; return merge('Rug', [T.cyl('r', R * (1 - k / 7.4), R * (1 - k / 7.4), .012, (0, 0, .008 + .004 * k), W.two(f'RugQ{k}', x, tuple(q * .82 for q in [int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)]), 24, .95), seg=44) for k, x in enumerate(c)] + [T.box('f', (.07, .02, .008), (math.cos(a) * R * 1.04, math.sin(a) * R * 1.04, .008), M('RugF', '#fff0cf', .9), rot=(0, 0, a)) for a in [j * math.tau / 60 for j in range(60)]], loc)
def armchair(loc, rz, col='#7a5cf0', parent=None, s=1.0):
    m = W.two(f'Sofa{col}', col, tuple(q * .8 for q in [int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)]), 5, .85); Wd = W.two('CrateW', '#c98a4e', '#9a6234', 4, .8)
    o = [rb((.95, .85, .26), (0, 0, .28), m, .07), rb((.62, .66, .18), (0, -.06, .48), m, .07), rb((.95, .24, .85), (0, .36, .68), m, .09, (rad(-8), 0, 0))] + [rb((.20, .85, .36), (sx * .42, 0, .54), m, .08) for sx in (-1, 1)] + [T.cyl('l', .045, .03, .16, (a, b, .08), Wd, seg=8) for a in (-.38, .38) for b in (-.32, .32)]
    return merge('Armchair', o, loc, (0, 0, rad(rz)), s, parent)
def fix_rest(v):
    """world.py volcano_mat reads Object coordinates AFTER the lean bends the mesh, so the lava streams swim and make star patterns. Feed it the rest position instead."""
    me = v['mesh'].data; at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for p in me.vertices for c in p.co]); nt = v['mat'].node_tree; n = nt.nodes.new('ShaderNodeAttribute'); n.attribute_name = 'rest'
    for l in [l for l in nt.links if l.from_node.type == 'TEX_COORD' and l.from_socket.name == 'Object']: to = l.to_socket; nt.links.remove(l); nt.links.new(n.outputs['Vector'], to)
def crumble(v, f0, n=9, seed=1, F=60):
    """Blocks break off the bending rim and roll down the +X side into the lava."""
    r = random.Random(seed); h, R = v['h'], v['R']
    for k in range(n):
        u = r.uniform(.62, .98); a = r.uniform(-.9, .9); q = Vector((math.cos(a) * R * .22, math.sin(a) * R * .22, u * h)); p = q.lerp(W._bend(q, u, h), .45); s = h * r.uniform(.022, .05); o = W.put(W.K.rock_mesh(k % 6), p, (0, 0, 0), .001, v['root']); f = f0 + r.uniform(0, 12); vx, vy = h * r.uniform(.010, .035), h * r.uniform(-.012, .012)
        for t in (-1, 0, 3, 6, 9, 12, 16, 20, 26):
            z = p.z - h * .0022 * max(t, 0) ** 2; A.key_obj(o, f + t, (p.x + vx * max(t, 0), p.y + vy * max(t, 0), z), (22 * max(t, 0), 31 * max(t, 0), 0), .001 if t < 0 else s if z > 0 else .001)

# ------------------------------------------------------------------ shot 10: heavy things (origin = middle of the bottom, front = -Y)
def _tone(c, k=.8): return tuple(q * k for q in [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def sofa(name='Sofa', col='#e8303f'):
    m = W.two('SofaRed', col, _tone(col, .78), 5, .8); m2 = W.two('SofaRed2', '#ff5a5f', col, 5, .8); Wd = W.two('CrateW', '#c98a4e', '#9a6234', 4, .8); o = [rb((2.1, .86, .30), (0, 0, .30), m, .07), rb((2.1, .26, .82), (0, .34, .66), m, .10)]
    o += [rb((.24, .88, .46), (sx * .98, 0, .58), m, .10) for sx in (-1, 1)] + [rb((.84, .62, .20), (sx * .43, -.10, .53), m2, .07) for sx in (-1, 1)] + [rb((.80, .16, .44), (sx * .43, .20, .80), m2, .07, (rad(-8), 0, 0)) for sx in (-1, 1)] + [rb((.40, .14, .38), (-.62, -.02, .82), W.two('PillY', '#ffd23f', '#ffb02e', 12, .8), .06, (rad(-22), rad(10), 0))] + [T.cyl('l', .05, .035, .16, (a, b, .08), Wd, seg=8) for a in (-.9, .9) for b in (-.3, .3)]
    return merge(name, o)
def fridge(name='Fridge'):
    """Mint fridge with a real opening door. Returns root, door empty (hinge at +X), list of food objects sitting inside."""
    e = B.empty(name); C, C2, In = M('FrM', '#7fe0cf', .35), M('FrM2', '#5cc4b4', .35), M('FrIn', '#f4fbff', .4, emit=.35); part(e, merge('FrBox', [rb((.86, .10, 1.75), (0, .33, .9), C, .03), rb((.08, .70, 1.75), (-.39, .02, .9), C, .03), rb((.08, .70, 1.75), (.39, .02, .9), C, .03), rb((.86, .72, .10), (0, .02, 1.73), C, .03), rb((.86, .72, .12), (0, .02, .08), C2, .03), T.box('in', (.72, .02, 1.6), (0, .27, .9), In)] + [T.box('sh', (.72, .5, .025), (0, .04, z), M('FrSh', '#bfe6ff', .15)) for z in (.5, .9, 1.3)]))
    d = B.empty('FrDoor', (.42, -.34, .9), e); part(d, merge('FrD', [rb((.86, .09, 1.72), (-.42, -.03, 0), C, .035), T.box('fl', (.88, .10, .02), (-.42, -.035, .42), C2), rb((.05, .06, .42), (-.74, -.11, .12), M('Chrome2', '#e8eef5', .2, .5), .02), rb((.05, .06, .22), (-.74, -.11, .60), M('Chrome2', '#e8eef5', .2, .5), .02), rb((.14, .02, .14), (-.35, -.09, .55), M('MagY', '#ffd23f', .5), .01), T.cyl('mg', .06, .06, .02, (-.20, -.09, .22), M('MagR', '#ff4f6d', .5), seg=16, rot=(rad(90), 0, 0)), rb((.24, .015, .30), (-.36, -.085, .1), M('PaperQ', '#fff0cf', .8), .003), T.cyl('sun', .06, .06, .02, (-.36, -.09, .14), M('MagO', '#ff9a2e', .5), seg=16, rot=(rad(90), 0, 0))])); food = []
    def fd(objs, x, z): f = merge(f'food{len(food)}', objs, (x, .0, z), parent=e); f['p0'] = (x, 0.0, z); food.append(f)
    for k, (x, z) in enumerate(((-.22, .58), (-.05, .58), (.12, .58))): fd([T.sphere('a', .075, (0, 0, 0), M(f'App{k % 2}', ['#ff3f4f', '#8fd14a'][k % 2], .35), seg=14, ring=10), T.cyl('s', .008, .008, .06, (0, 0, .09), M('Stem2', '#6b4a2a', .8), seg=5)], x, z)
    fd([rb((.13, .13, .26), (0, 0, .13), M('Milk', '#ffffff', .2), .01), rb((.135, .135, .09), (0, 0, .12), M('MilkB', '#3f8fe8', .4), .005)], -.2, .92); fd([rb((.26, .18, .14), (0, 0, .07), M('Cheese', '#ffc93a', .5), .02)] + [T.sphere('h', .025, (x, -.09, z), M('CheeseH', '#d99a1e', .7), seg=8, ring=6) for x, z in ((-.06, .06), (.05, .09))], .12, .92); fd([T.cyl('p', .19, .15, .03, (0, 0, .015), M('TrimW', '#fffdf6', .5), seg=20), T.cyl('ck', .15, .15, .13, (0, 0, .09), M('CakeP', '#ff8fc0', .6), seg=22), T.cyl('ci', .155, .15, .04, (0, 0, .16), M('CakeW', '#fff4dc', .5), seg=22), T.sphere('ch', .035, (0, 0, .2), M('App0', '#ff3f4f', .35), seg=10, ring=8)], .0, 1.32); fd([T.cyl('mel', .11, .11, .22, (0, 0, .1), M('Mel', '#3fae5a', .5), seg=18, rot=(0, rad(90), 0))], -.18, .18)
    return e, d, food
def piano(name='Piano'):
    """Small upright piano, keys on the -Y side (tops loose: list of key objects)."""
    e = B.empty(name); m = W.two('PianoP', '#7a4ae0', '#5a34b8', 4, .35); D = M('PianoD', '#3a2078', .4); part(e, merge('PiBox', [rb((1.30, .42, .92), (0, .10, .52), m, .035), rb((1.38, .48, .06), (0, .10, .99), D, .02), rb((1.30, .34, .10), (0, -.24, .52), m, .03), rb((1.1, .02, .26), (0, -.115, .76), D, .01)] + [rb((.10, .30, .46), (sx * .58, -.22, .25), m, .02) for sx in (-1, 1)] + [T.cyl('w', .05, .05, .05, (a, b, .045), M('Tyre', '#222222'), seg=10, rot=(0, rad(90), 0)) for a in (-.5, .5) for b in (-.25, .22)] + [T.sphere('n', .035, (x, -.13, .78 + .05 * (k % 2)), Gold(), (1, .3, 1), seg=10, ring=8) for k, x in enumerate((-.3, -.1, .1, .3))])); K = []
    for k in range(12): o = rb((.085, .26, .05), (0, 0, 0), M('KeyW', '#fffdf6', .3), .01); o.name = f'pk{k}'; o.parent = e; o.location = (-.52 + k * .0945, -.28, .595); K.append(o)
    for k in range(11):
        if k % 7 not in (2, 6): o = rb((.05, .16, .05), (0, 0, 0), M('KeyB', '#1f1a2a', .3), .01); o.name = f'pb{k}'; o.parent = e; o.location = (-.473 + k * .0945, -.235, .635); K.append(o)
    return e, K
def tub(name='Tub'):
    bm = bmesh.new(); rows = []; n = 28
    for sx, sy, z in ((.30, .16, .10), (.62, .28, .13), (.80, .38, .36), (.86, .42, .60), (.94, .48, .64), (.93, .47, .67), (.82, .39, .63), (.76, .34, .38), (.56, .23, .20)): rows.append([bm.verts.new((math.copysign(abs(math.cos(a)) ** .75, math.cos(a)) * sx, math.sin(a) * sy, z)) for a in [j * math.tau / n for j in range(n)]])
    for r0, r1 in zip(rows, rows[1:]): [bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j])) for j in range(n)]
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); return merge(name, [T.mesh_obj('t', bm, M('TubW', '#fdf6ff', .2), smooth=True)] + [T.sphere('f', .08, (a, b, .07), Gold(), seg=10, ring=8) for a in (-.5, .5) for b in (-.2, .2)] + [T.tube('tp', [(.78, 0, .6), (.78, 0, .95), (.62, 0, .98), (.60, 0, .88)], .03, Gold()), T.sphere('dk', .11, (-.3, 0, .72), M('Duck', '#ffe066', .5), seg=14, ring=10), T.sphere('dh', .075, (-.38, 0, .86), M('Duck', '#ffe066', .5), seg=12, ring=8), T.cyl('db', .025, .005, .06, (-.47, 0, .85), M('DuckB', '#ff8a2e', .5), seg=8, rot=(0, rad(-90), 0))])
def pan(k): c = ['#e07a45', '#5d6f9a', '#d8a83a'][k % 3]; m = M(f'Pan{k % 3}', c, .3, .3); return merge(f'Pan{k}', [T.cyl('p', .17, .19, .13, (0, 0, 0), m, seg=20), T.cyl('pi', .165, .165, .01, (0, 0, .066), M('PanI', '#3a3048', .5), seg=20), rb((.05, .26, .03), (0, .31, .03), M('MugK', '#2b2438', .5), .01)])
def fly(o, f0, p, v, spin, F, base=None, g=.068, s=1.0, rot0=(0, 0, 0)):
    """Ballistic keys (every frame) from f0: metres per frame, spin deg per frame."""
    p, v = Vector(p), Vector(v)
    for t in range(0, int(F + 2 - f0)): A.key_obj(o, f0 + t, p + v * t - Vector((0, 0, g * t * t / 2)), tuple(rot0[i] + spin[i] * t for i in range(3)), s)

# ------------------------------------------------------------------ shot 11: nebula band, garden rail
def nebula(parent=None, az=20, lean=.55, D=9400.0, w=17, c=('#2b2a8c', '#8a3fc4', '#ff6fae', '#5fd6e8')):
    """Soft milky band across the sky (emission, only the camera sees it); parent it to the star dome so it slides with the stars."""
    u = Vector((math.sin(rad(az)), math.cos(rad(az)), 0)); v = Vector((lean * u.y, -lean * u.x, 1.0)); v = (v - u * v.dot(u)).normalized(); n = u.cross(v); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); rows = []
    for i in range(49):
        a = rad(-14 + i * 4); rows.append([(bm.verts.new((u * math.cos(a) + v * math.sin(a)) * math.cos(rad(b)) * D + n * math.sin(rad(b)) * D), (i / 48, j / 12)) for j, b in enumerate([-w + k * w / 6 for k in range(13)])])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(12):
            q = (r0[j], r0[j + 1], r1[j + 1], r1[j]); f = bm.faces.new([x[0] for x in q])
            for l, x in zip(f.loops, q): l[uv].uv = x[1]
    g = W.mk('Nebula'); P = g.tc.outputs['UV']; mp = g.N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 1.9, 1); g.L.new(P, mp.inputs[0]); n1 = g.noise(mp.outputs[0], 1.6, 6, .6); n2 = g.noise(mp.outputs[0], 3.6, 5, 1.2); y = g.xyz(P)['Y']; k = g.math('ABSOLUTE', g.math('SUBTRACT', y, .5))
    core = g.rng(g.math('ADD', k, g.math('MULTIPLY', g.math('SUBTRACT', n1, .5), .55)), .42, .02); dust = g.rng(n2, .60, .44, .25, 1); al = g.math('MULTIPLY', g.math('MULTIPLY', core, dust), g.rng(k, .5, .30)); co = g.ramp(g.math('ADD', g.math('MULTIPLY', n1, .9), g.math('MULTIPLY', g.math('SUBTRACT', .5, k), .35)), [(.30, c[0]), (.50, c[1]), (.66, c[2]), (.82, c[3])], 'LINEAR')
    em = g.N.new('ShaderNodeEmission'); g.L.new(co, em.inputs[0]); em.inputs[1].default_value = T.gain() * .95; tr = g.N.new('ShaderNodeBsdfTransparent'); ms = g.N.new('ShaderNodeMixShader'); g.L.new(g.math('MULTIPLY', al, .85), ms.inputs[0]); g.L.new(tr.outputs[0], ms.inputs[1]); g.L.new(em.outputs[0], ms.inputs[2]); g.L.new(ms.outputs[0], g.N['Material Output'].inputs['Surface'])
    o = T.mesh_obj('NebulaBand', bm, g.m, smooth=True); T.camera_only(o)
    if parent: o.parent = parent
    return o
def edge_rail(pts, h=.78, parent=None):
    """Low white rail along a line of ground points, like the porch rail; gold knobs."""
    o = []; pts = [Vector(p) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = b - a; rz = math.atan2(d.y, d.x); n = max(1, int(d.length / .24)); mid = (a + b) / 2; o += [rb((d.length + .04, .12, .07), mid + Vector((0, 0, h)), Wt(), .02, (0, 0, rz)), T.box('r', (d.length, .06, .06), mid + Vector((0, 0, .16)), Wt(), rot=(0, 0, rz))] + [T.box('b', (.05, .05, h - .16), a + d * ((j + .5) / n) + Vector((0, 0, h / 2 + .08)), Wt(), rot=(0, 0, rz)) for j in range(n)]
    for p in pts: o += [rb((.15, .15, h + .20), p + Vector((0, 0, h / 2 + .02)), Wt(), .02), T.sphere('k', .10, p + Vector((0, 0, h + .20)), Gold(), seg=12, ring=8)]
    return merge('EdgeRail', o, parent=parent)
