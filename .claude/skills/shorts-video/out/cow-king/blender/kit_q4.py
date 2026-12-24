"""Kit q4 (shots 08, 09): inside the plane. Stronger cabin colours, sky turning outside, passengers that moo, mother + baby, handbag swing."""
import bpy, math
from mathutils import Vector, Matrix
import world as W, toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians

def _tune(name, base=None, emit=None):
    """Recolour / dim one cabin material (two() materials keep their noise: only the glow is changed there)."""
    for m in bpy.data.materials:
        if m.name != name: continue
        p = m.node_tree.nodes['Principled BSDF']
        if emit is not None: p.inputs['Emission Strength'].default_value = emit * T.gain()
        if base:
            i = p.inputs['Base Color']
            for l in list(i.links): m.node_tree.links.remove(l)
            i.default_value = (*B.lin(base), 1); p.inputs['Emission Color'].default_value = (*B.lin(base), 1)

def dress(F):
    """The plane cabin look of shots 8-11: warm walls, blue ceiling, patterned runner (no sun keys)."""
    W.cabin(F)
    _tune('CabW', '#ffe2ae', .34); _tune('CabC', '#ffc07a', .24); _tune('TrimW', '#ffedc4', .34); _tune('SeatC', None, .10); _tune('CabF', None, .13); _tune('CabA', None, .10); _tune('CabT', None, .14)
    y1 = W.ROW0 + W.PITCH * 8 + .8; L = y1 + 4.2; o = []
    Sk, Or, Tq = B.mat('CeilB', '#5cc4e6', .7), B.mat('CeilO', '#ff9a4a', .6), B.mat('CabT', '#19a8b0', .7)
    p = Sk.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*B.lin('#5cc4e6'), 1); p.inputs['Emission Strength'].default_value = .34 * T.gain()
    o.append(T.box('cb', (3.3, L, .03), (0, (y1 - 4.2) / 2, 3.485), Sk))
    for s in (-1, 1): o.append(T.box('co', (.07, L, .05), (s * 1.68, (y1 - 4.2) / 2, 3.475), Or)); o.append(T.box('cs', (.02, L, .10), (s * 2.135, (y1 - 4.2) / 2, 2.62), Or))
    Cm, Rd = B.mat('RunC', '#fff0c8', .9), B.mat('RunR', '#ff6a5a', .9)                 # runner: cream edges + coral and cream diamonds
    for s in (-1, 1): o.append(T.box('re', (.06, L, .012), (s * .46, (y1 - 4.2) / 2, .012), Cm))
    for k in range(int(L / .62)): o.append(T.box('rd', (.24, .24, .012), (0, -4.0 + .62 * k, .012), (Cm, Rd)[k % 2], rot=(0, 0, rad(45))))
    Gl = B.mat('CeilGlow', '#fff0c8', .5, emit=1.0, haze=False)
    for k in range(7): o.append(T.box('cl', (.9, .34, .03), (0, -3.0 + 2.6 * k, 3.462), Gl))
    W.put(W.join(o, 'CeilM'), (0, 0, 0))
def cabin(F, azim=(-104, -74), elev=(11, 13), turn=26, lamps=170, sun=9.0):
    """W.cabin with less white fill, a blue ceiling, orange stripe, sun patches that slide over the seats and the sky turning past the windows (the plane flies circles)."""
    dress(F)
    y1 = W.ROW0 + W.PITCH * 8 + .8; L = y1 + 4.2
    for l in [q for q in bpy.data.objects if q.type == 'LIGHT' and q.name.startswith('CabL')]: l.data.energy = lamps; l.location.z = 2.55; l.data.color = B.lin('#ffe0b0')
    for f, e, a in ((-1, elev[0], azim[0]), (F + 4, elev[1], azim[1])): W.sun(f, e, a)
    A.linear([W.H['sun']]); W.H['sun'].data.energy = sun
    ring = B.empty('Outside', (0, 4, 0)); k = 0
    for i in range(16):
        a = rad(i * 22.5 + 6); r = (110, 170, 240)[i % 3]; m = W.meadow((math.cos(a) * r, math.sin(a) * r, -r * (.10, .24, .17, .06)[i % 4]), (24, 34, 50)[i % 3], i, 1.0, n=7); m.root.parent = ring
    for f, r in ((-1, 0), (F + 4, turn)): A.key_obj(ring, f, rot=(0, 0, r))
    A.linear([ring]); return ring

def moo(c, f, on, **k):
    """Mouth round, eyes sleepy like the king / mouth shut again."""
    c.set_face('scream' if on else k.get('mouth', 'smile'), 'eyes_chill' if on else 'eyes', None, f=f)

def moo_seat(c, seat, col, f0, F, peaks, lean=13, up=.06, seed=0, **arms):
    """Seated passenger: idles, then moos on every peak frame (head back, small rise). Aisle people lean out so their faces show."""
    s = {1: 1, 2: -1}.get(col, 0); L = lean * s; n = (seed % 3 - 1)
    def k(f, nod, l=0, tw=0, t=0, **o): c.sit_at(seat, 0, 'sit', f, head=(nod, t, -L * .5 + n), body=(0, tw, L), lift=0, **dict(arms, **o)); c.pelvis.location.z += l; c.key(f)
    k(-2, 0, 0, 0, 10 * n); c.face(-2, ('smile', 'smile', 'flat')[seed % 3]); k(f0 - 5, 2, 0, 0, 14 * n); k(f0 - 2, 8, -.015)
    for i, p in enumerate(peaks):
        d = (seed % 4) * .25; k(p + d, -21 - 4 * (seed % 2), up, 0, 16 * s); moo(c, p - 1 + d, True); last = i == len(peaks) - 1
        if last: k(F + 4, -24 - 4 * (seed % 2), up * 1.15, 0, 16 * s)
        else: k(peaks[i + 1] - 2.5 + d, -3, 0); moo(c, peaks[i + 1] - 3 + d, False, mouth='flat')
    return c

def hair_hop(m, keys, name='me'):
    """My hair block jumps: keys (f, dz, dx, rot_y deg, squash) in units of U on top + sides."""
    U = m.U
    for o in m.head.children:
        if o.name in (name + 'top', name + 'bk', name + 'fade'):
            b, r = o.location.copy(), o.rotation_euler.copy(); w = 1.0 if o.name == name + 'top' else .22
            for f, dz, dx, ry, sq in keys:
                o.location = b + Vector((dx, 0, dz)) * U * w; o.rotation_euler = (r[0], rad(ry) * w, r[2]); o.scale = (1 + (1 - sq) * .5 * w,) * 2 + (1 - (1 - sq) * w,)
                for q in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(q, frame=f)

def swing(bag, c, dirs, side='R', step=.5):
    """After W.finish(): the bag (free object) hangs from c's hand; dirs = [(f, (dx, dy, dz) way the bag points, roll deg)]. Baked with linear keys."""
    s = bpy.context.scene; f = dirs[0][0]; bag.rotation_mode = 'QUATERNION'; prev = None
    while f <= dirs[-1][0]:
        for (a, da, ra), (b, db, rb) in zip(dirs, dirs[1:]):
            if a <= f <= b: t = (f - a) / max(1e-6, b - a); t = t * t * (3 - 2 * t); d = Vector(da).normalized().slerp(Vector(db).normalized(), t); r = ra + (rb - ra) * t; break
        s.frame_set(int(math.floor(f)), subframe=f % 1); bpy.context.view_layer.update()
        q = Vector((0, 0, -1)).rotation_difference(d) @ Matrix.Rotation(rad(r), 3, 'Z').to_quaternion()
        if prev and q.dot(prev) < 0: q.negate()
        prev = q; bag.location = c.el[side].matrix_world @ Vector((0, 0, -1.10 * c.U)); bag.rotation_quaternion = q
        bag.keyframe_insert('location', frame=f); bag.keyframe_insert('rotation_quaternion', frame=f); f += step
    A.linear([bag])

def fruit_roll(F, runs):
    """Fruit that rolls over the floor while the plane leans: runs = [(colour, r, [(f, x, y), ...])]."""
    for i, (c, r, ks) in enumerate(runs):
        e = B.empty(f'Fr{i}', (0, 0, r)); T.sphere(f'Fr{i}b', r, (0, 0, 0), B.mat(f'Fruit{c}', c, .45), (1, 1, .94), 28, 18).parent = e
        T.cyl(f'Fr{i}s', .012, .009, .07, (0, 0, r * 1.05), B.mat('FrStem', '#6a4020', .8), seg=10).parent = e; l = T.sphere(f'Fr{i}l', 1, (.05, 0, r * 1.18), B.mat('FrLeaf', '#38b848', .6), (.055, .026, .008), 14, 8); l.parent = e
        e.rotation_mode = 'QUATERNION'; q = Matrix.Identity(3).to_quaternion(); p0 = None
        from mathutils import Quaternion
        n = 2 * (ks[-1][0] - ks[0][0])
        for j in range(int(n) + 1):
            f = ks[0][0] + j / 2
            for a, b in zip(ks, ks[1:]):
                if a[0] <= f <= b[0]: t = W.sm(a[0], b[0], f); p = Vector((a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, r)); break
            if p0 is not None and (p - p0).length > 1e-5: d = p - p0; q = Quaternion(Vector((-d.y, d.x, 0)), d.length / r) @ q
            p0 = p; e.location = p; e.rotation_quaternion = q; e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_quaternion', frame=f)

def render(s, mode, KEYF, file):
    """A.render_block, also for a list of check frames ('6,14,30') in one go."""
    A.lean_paths(s, 0)                                     # no light bounces: the cabin materials glow a little by themselves, half the render time
    for m in mode.split(','): A.render_block(s, m, KEYF, file)

def watch_seat(c, seat, col, row, F, hit, seed=0):
    """Seated passenger in shot 09: last soft moo, then watches the lady and me (row 1), gasps on the hit, grins."""
    s = {1: 1, 2: -1}.get(col, 0); L = 12 * s; side = 1 if col < 2 else -1; tn = side * (30 if row == 0 else 14 if row > 1 else 40); d = (seed % 4) * .3
    def k(f, nod, l=0, tw=0): c.sit_at(seat, 0, 'sit', f, head=(nod, tw, -L * .5), body=(0, 0, L)); c.pelvis.location.z += l; c.key(f)
    k(-2, -22, .05); c.set_face('scream', 'eyes_chill', None, f=-2); k(4 + d, -22, .05); k(8 + d, 0); c.face(7 + d, 'smile'); k(12, 0); k(16 + d, 2, .02, -side * 10); k(23 + d, 0, 0, tn); k(hit - .5, 0, 0, tn); k(hit + 1.5 + d, -10, .07, tn); c.face(hit + .5, 'open'); k(hit + 5 + d, 0, .02, tn); c.face(hit + 6 + d, 'grin'); k(38, 0, .02, tn); k(39.5 + d, -7, .06, tn); k(42 + d, 0, .02, tn); k(F + 4, -3, .03, tn)
