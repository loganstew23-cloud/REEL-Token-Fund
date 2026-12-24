"""Kit q6: shots 12, 13, 14 (Granny's yard, golden hour).   import kit_q6 as J"""
import bpy, math, random
from mathutils import Vector
import world as W, toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; M = B.mat
FX = 3.1                                                     # fence near the table (13, 14), so the goat behind it is big
SEAT = (1.80, .42, .50); RZ = -52                            # my chair at the right end of the table
def yard(F, near=False):
    """granny_yard; near = fence at FX and only my chair, at the table's right end."""
    W.granny_yard(F)
    if near:
        for o in list(bpy.data.objects):
            if o.name.startswith('Fence') and o.location.x > 7: o.location.x = FX
            if o.name.startswith('P_chair') and abs(o.location.y + .35) < .3: o.hide_render = True
        W.chair((SEAT[0], SEAT[1], 0), RZ, '#ff7a5a')
def shoot(path, F, mode, KEYF, file, s):
    cam = T.camera(*path(1)[:2], path(1)[2])
    for f in range(-1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
    W.finish(); A.render_block(s, mode, KEYF, file)
def tuft_bits(centre, f0, n=60, r=9.0, seed=4, size=1.0, up=6.0, life=16):
    """Grass blades, petals and flowers kicked up at f0, falling back (nothing pops: they start under the lawn)."""
    q = random.Random(seed); c = Vector(centre); ms = [M('Bit%d' % i, k, .8) for i, k in enumerate(('#62cf44', '#a5e85c', '#ff7ab8', '#ffffff', '#ffb52e'))]; base = [T.box(f'bt{i}', (.30 * size, .10 * size, .035 * size), (0, 0, -9), m) for i, m in enumerate(ms)]
    for k in range(n):
        o = bpy.data.objects.new('bit', base[k % 5].data); T.link(o); a = q.uniform(0, 6.28); p = c + Vector((math.cos(a) * r * q.uniform(.55, 1.1), math.sin(a) * r * q.uniform(.4, .8), 0)); v = Vector((math.cos(a) * q.uniform(.5, 2.5), math.sin(a) * q.uniform(.5, 2.5), 0)); h = up * q.uniform(.35, 1); L = life * q.uniform(.8, 1.2)
        for i in range(9): t = i / 8; W.fkey(o, f0 + L * t - (0 if i else .5), location=p + v * t + Vector((0, 0, 4 * h * t * (1 - t) - .3)), rotation_euler=(q.uniform(-1, 1) + 5 * t, 3 * t + k, 4 * t))
def bender(k):
    """The king's hind legs and tail stay on the ground while k.body leans: J.lean(f, deg)."""
    bpy.context.view_layer.update()
    for o in list(k.body.children):
        if any(o.name.startswith(k.name + t) for t in ('th', 'hl', 'hs', 'hh', 'tl', 'tt')): o.parent = k.root
    def lean(f, a): k.body.rotation_euler = (rad(a), 0, 0); k.body.keyframe_insert('rotation_euler', frame=f)
    k.lean = lean; return k
def curve(Z):
    """Eased function through {frame: value}."""
    ks = sorted(Z)
    def g(f):
        f = max(ks[0], min(ks[-1], f))
        for q, r in zip(ks, ks[1:]):
            if q <= f <= r: u = (f - q) / (r - q); return Z[q] + (Z[r] - Z[q]) * u * u * (3 - 2 * u)
    return g
def box(n, sz, p, m, par): o = T.box(n, sz, p, m); o.parent = par; return o
def news():
    """Big front page, origin = middle, faces -Y: the cow with a crown over a huge 501, a grey-blue somebody over 500."""
    e = B.empty('BigNews'); w, h = .94, .66; P_, I_, L_ = M('NewsP', '#fbf5e6', .95), M('NewsI', '#23304a', .9), M('InkL', '#a8b4c4', .9); y = -.007
    box('p', (w, .008, h), (0, 0, 0), P_, e); box('p2', (w * .985, .008, h * .98), (.012, .010, -.008), M('NewsQ', '#e8dfc8', .95), e); box('h', (w * .90, .003, .045), (0, y, .275), I_, e)
    box('a', (.44, .003, .27), (-.215, y, .10), M('NewsS', '#8fd8f4', .8), e); box('ag', (.44, .0036, .06), (-.215, y, -.005), M('NewsG', '#62cf44', .8), e); box('b', (.36, .003, .27), (.235, y, .10), M('NewsO', '#ffc9a0', .8), e)
    C = lambda r, p, m, sc: setattr(T.sphere('n', r, (p[0], y - p[2], p[1]), m, sc, 24, 16), 'parent', e); Br, Dk = M('NewsB', W.FUR, .9), M('CowDark', '#3a1a18', .7); x, z = -.215, .115
    C(.10, (x, z - .085, .001), Br, (1.15, .02, .62)); C(.075, (x, z + .02, .003), Br, (1, .02, 1)); C(.054, (x, z - .015, .005), M('NewsPk', '#f2b8a4', .9), (1.1, .02, .7)); [C(.036, (x + q * .098, z + .04, .002), Br, (1.3, .02, .6)) for q in (-1, 1)]; [C(.013, (x + q * .032, z + .038, .007), Dk, (1, .05, 1.2)) for q in (-1, 1)]; [C(.009, (x + q * .022, z - .012, .008), Dk, (1, .05, 1.2)) for q in (-1, 1)]
    import bmesh; bm = bmesh.new(); bm.faces.new([bm.verts.new((x + a, y - .008, z + .085 + b)) for a, b in ((-.055, 0), (-.065, .06), (-.03, .03), (0, .07), (.03, .03), (.065, .06), (.055, 0))][::-1]); T.mesh_obj('cr', bm, M('NewsY', '#ffb41c', .6)).parent = e
    Q = M('NewsM', '#7f95b4', .9); C(.055, (.235, .125, .003), Q, (1, .02, 1.1)); C(.10, (.235, -.005, .002), Q, (1, .02, .60)); box('bb', (.36, .0036, .03), (.235, y - .001, -.05), P_, e)
    BT.text('n1', '501', (-.215, y - .002, -.145), (90, 0, 0), .235, M('NewsR', '#d8203a', .8), e); BT.text('n2', '500', (.235, y - .002, -.145), (90, 0, 0), .185, I_, e); [box('ln', (.40 - .06 * (k % 2), .003, .011), (q * .225, y, -.255 - .026 * k), L_, e) for k in range(3) for q in (-1, 1)]; return e
def grips(c, pts, f, pose, **o):      # a point may be None: that arm keeps the pose in o
    """Both hands on world points (its left, its right): small search near a bent-arm guess, then key."""
    best = {}
    for sd, p in zip('LR', pts):
        if p is None: continue
        key, ek = ('la', 'le') if sd == 'L' else ('ra', 're'); b_ = None
        for st, sp in ((8, 40), (2, 8)):
            c0 = b_[1:] if b_ else (50, 0, 50)
            for fw in range(int(c0[0]) - sp, int(c0[0]) + sp + 1, st):
                for be in range(max(0, int(c0[2]) - sp), int(c0[2]) + sp + 1, st):
                    for ou in range(int(c0[1]) - sp // 2, int(c0[1]) + sp // 2 + 1, st):
                        q = hand_fk(c, sd, fw, ou, be, o.get('body', (0, 0, 0))); d = (q - Vector(p)).length
                        if b_ is None or d < b_[0]: b_ = (d, fw, ou, be)
        best[key] = b_[1:3]; best[ek] = b_[3]
        if b_[0] > .05: print('GRIP MISS', c.name, sd, f, round(b_[0], 3))
    c.P(pose, **dict(o, **best)); c.key(f); return best
def hand_fk(c, sd, fw, ou, be, body=(0, 0, 0)):
    """Hand centre in world for these arm angles (no depsgraph update: fast). c.root placed first, pelvis upright."""
    from mathutils import Euler, Matrix
    U = c.U; sx = 1 if sd == 'L' else -1; R0 = Euler(c.root.rotation_euler).to_matrix(); Rs = Euler((rad(-fw), rad(-sx * ou), 0)).to_matrix(); Re = Euler((rad(-be), 0, 0)).to_matrix(); v = Rs @ (Vector((0, 0, -.75 * U)) + Re @ Vector((0, 0, -.9 * U)))
    b = tuple(body) + (0,) * (3 - len(body)); Rb = Euler((rad(b[0]), rad(b[2]), rad(b[1]))).to_matrix()
    return Vector(c.root.location) + R0 @ (Vector((0, 0, 2 * U + c.pelvis.location.z - 2 * U)) + Rb @ (Vector((sx * 1.5 * U, 0, 1.75 * U)) + v))
def my_plate():
    B.rbox('hem', (.05, 1.40, .10), (1.262, .60, .775), M('Cloth', '#fffaf0', .85), None, .02)
    x, y = 1.03, .60; Wh = M('Plate', '#ffffff', .15); T.cyl('mp', .175, .20, .025, (x, y, .83), Wh, seg=30); T.cyl('mq', .12, .12, .012, (x, y, .845), M('PlateP', '#ffc4d4', .2), seg=26); R_ = W.two('Roast', '#c8752a', '#a8541a', 7, .32)
    for i, (a, b, r) in enumerate(((-.05, .02, .05), (.05, .04, .045), (.0, -.05, .042))): T.sphere(f'mb{i}', r, (x + a, y + b, .87), R_, (1.2, .9, .7), 14, 10)
    for i in range(5): T.sphere(f'ml{i}', .035, (x + .12 * math.cos(i * 1.2), y + .10 * math.sin(i * 1.2), .86), M('Leaf', '#4fbf3e', .7), (1.2, .8, .35), 10, 6)
def cheeks(c):
    """Full cheeks: two skin balls beside the mouth. J.puff(ck, f, 0..1)."""
    U = c.U; o = []
    for q in (-1, 1): b = T.sphere(c.name + 'chk', .25 * U, (q * .37 * U, -.37 * U, .34 * U), bpy.data.materials['skin#8a5230'], (1, 1, 1), 24, 16); b.parent = c.head; o.append(b)
    return o
def puff(ck, f, v):
    for b in ck: b.scale = (max(.3, v),) * 3; b.keyframe_insert('scale', frame=f)
def guilty(c, f): c.set_face('flat', 'eyes_wide', 'brow_worried', f=f)
def eater(m, fk):
    """X(f, 'up'|'plate'|'mid', (nod, turn)): I sit at the table's end; the right hand with the fork goes there, the left rests on the cloth."""
    BT.hold(m, fk, 'R', (0, -.30, -.92), (rad(90), 0, 0)); fk.scale = (1.35,) * 3; U = m.U
    def X(f, w, hd=(4, -8)):
        m.sit_at(SEAT, RZ, lift=0); m.root.rotation_euler = (0, 0, rad(RZ)); bpy.context.view_layer.update(); Q = m.root.matrix_world
        P = dict(plate=Q @ Vector((-.85 * U, -1.22 * U, 2.90 * U)), mid=Q @ Vector((-.60 * U, -1.20 * U, 3.22 * U)), up=Q @ Vector((-.75 * U, -1.35 * U, 4.0 * U)))[w]; L = Q @ Vector((.95 * U, -1.15 * U, 2.75 * U))
        q = grips(m, (L, P), f, 'sit', head=(hd[0], hd[1], 0)); a = dict(plate=165, mid=100, up=95)[w]; fk.rotation_euler = (rad(a), 0, rad(dict(mid=52, up=15, plate=0)[w])); fk.keyframe_insert('rotation_euler', frame=f)
    return X
def wink(c, f, side='R', on=True):
    """Goat (animal face): one eye shut under the open face. c.wk = the extra lid, built on first call; scale-keyed."""
    if not hasattr(c, 'wk'):
        U = c.U; q = -.33 if side == 'R' else .33; e = B.empty(c.name + 'wk', (q * U, -.47 * U, 1.06 * U), c.head, (0, 0, rad(16 if q > 0 else -16))); r = .19 * 1.27 * U; T.sphere('wl', r, (0, 0, 0), W.fur_mat('GoatFur'), seg=28, ring=18).parent = e
        T.tube('wt', [(math.sin(a) * r, -math.cos(a) * r * 1.03, .10 * r + .30 * r * math.cos(a / .95 * 1.57)) for a in [i * .16 - .96 for i in range(13)]], .034 * U, M('CowLash', '#24110a', .6), e); c.wk = e
    c.wk.scale = (1, 1, 1) if on else (.001,) * 3; c.wk.keyframe_insert('scale', frame=f)
def point_prop(c, o, f, sd, d):
    """Turn a held prop (its +Z) to world direction d at frame f, whatever the arm does."""
    bpy.context.view_layer.update(); v = c.el[sd].matrix_world.to_3x3().normalized().inverted() @ Vector(d); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler('XYZ', o.rotation_euler); o.keyframe_insert('rotation_euler', frame=f)
