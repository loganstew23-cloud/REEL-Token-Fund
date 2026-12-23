"""Kit q3 (shots 09-12 of Sky Fishing).   import kit_q3 as Q  (after `import world as W`)
CAMP    c = Q.camp_cast(F) bucket + camp + mailman, lady on couch, 9 acting folk, 15 still ones: c.mail c.lady c.couch c.near c.far | Q.turn(c, f, target, expr) head first, body after | Q.sunpool() moving pool of sunshine
HANDS   Q.fingers(c, 'L') block hand -> palm + 4 fingers + thumb on a wrist; Q.grip(c, f, curl, wrist=(x, y, z)) | Q.ik(c, side, target) arm angles that put the hand on a point
NOTE    n = Q.note(w): n.root = grip point, n.bill, shape key 'fan' (squeezed in a fist)
RIDE    r = Q.riders(F) everybody on the line as in shot 13, hook + 100 at the bottom; key r.root"""
import bpy, math, random, types
from mathutils import Vector, Matrix, Euler
import world as W, toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; M = B.mat; sm = W.sm
ME = Vector((.3, -5, .02)); MAIL = Vector((-3, -1, .02)); COUCH = Vector((4, 0, 0)); LADY = (3.70, -.15, .50); ME_RZ = 245
# the frame shared by the end of 10 and the start of 11: loc, target, lens
FIST_CAM = (Vector((-.62, -6.85, 1.92)), Vector((-.17, -4.95, 1.27)), 33)

# ==================================================================================== ACTING
def turn(c, f, target, expr=None, k=.55, dur=4.0, pitch=0, **over):
    """Standing person looks at `target` from f to f + dur: eyes, then head, then body (small steps, feet on the floor)."""
    loc = c.root.location.copy(); r0 = c.rz; tot = A.unwrap(A.face_to(loc, target), r0) - r0; kw = dict(getattr(c, 'kw', {})); kw.update(over)
    p0 = dict(kw, head=getattr(c, 'hd', (0, 0, 0))); A.plant(c, f, loc, r0, 'stand', None, **p0); side = 1 if tot - p0['head'][1] > 0 else -1
    body = tot * k; hd = max(-58, min(58, tot - body)); c.gaze(f, *getattr(c, 'gz', (0, 0))); c.gaze(f + dur * .3, .8 * side, 0); c.gaze(f + dur, 0, 0); c.gz = (0, 0)
    A.plant(c, f + dur * .55, loc, r0 + body * .30, 'stand', None, **dict(kw, head=(pitch - 3, p0['head'][1] * .3 + (tot - body * .3) * .62 if abs(tot) < 90 else hd * .8, 0), lk=9, ll=(7, 0)))
    if expr: c.face(f + dur * .4, expr)
    c.rz = r0 + body; c.hd = (pitch, hd, 0); A.plant(c, f + dur, loc, c.rz, 'stand', None, **dict(kw, head=c.hd)); return c
def hold(c, f, **over): A.plant(c, f, c.root.location.copy(), c.rz, 'stand', None, **dict(getattr(c, 'kw', {}), **dict(dict(head=getattr(c, 'hd', (0, 0, 0))), **over)))
def head_look(c, f, target, dur=4.0, expr=None, pitch=0, **kw):
    """Sitting person: only the head turns (c.rz = root turn, c.hd = head now)."""
    c.neck.rotation_euler = (rad(c.hd[0]), 0, rad(c.hd[1])); c.neck.keyframe_insert('rotation_euler', frame=f); y = max(-75, min(75, A.unwrap(A.face_to(c.root.matrix_world.translation, target), c.rz) - c.rz)); c.hd = (pitch, y, 0)
    c.neck.rotation_euler = (rad(pitch), 0, rad(y)); c.neck.keyframe_insert('rotation_euler', frame=f + dur)
    if expr: c.face(f + dur * .4, expr)
NEAR = [(3, -1.55, .7), (5, -5.0, .9), (12, 1.75, .9), (10, .35, 2.7), (9, -3.1, 2.3), (14, 6.6, 1.6), (17, 2.3, -2.3), (21, -5.4, -2.7), (6, 3.3, 2.7)]
FAR = [(-1.0, 4.6), (1.9, 4.9), (-4.6, 4.6), (4.9, 4.8), (-7.2, 2.6), (8.2, 3.9), (-2.7, 6.9), (.5, 7.1), (3.4, 7.6), (-6.4, 7.3), (7.2, 7.7), (-8.4, -.6), (8.7, -.6), (-1.6, 10.2), (4.4, 10.6)]
ARMS = [dict(la=(4, 8), ra=(-3, 8), le=14, re=10), dict(la=(42, -20), ra=(42, -20), le=82, re=82), dict(la=(2, 10), ra=(10, 6), le=10, re=22), dict(la=(-8, 14), ra=(-8, 14), le=30, re=30), dict(la=(0, 6), ra=(34, -12), le=8, re=92)]
def camp_cast(F=60, target=(0, 0, 3), lights=True, move={}):
    """The bucket camp. Everybody looks at `target` at frame 1."""
    W.bucket(F); W.camp(); c = types.SimpleNamespace(near=[], far=[]); c.mail = W.mailman(); c.couch = W.couch(); c.couch.location = COUCH; c.lady = W.lady(); c.lady.sit_at(LADY, 0, 'sit', 1, 'smile', la=(38, -6), ra=(38, -6), le=62, re=62); c.lady.rz = 0; c.lady.hd = (0, 0, 0)
    for j, (i, x, y) in enumerate(NEAR): x, y = move.get(i, (x, y)); p = W.folk(i, f'near{j}'); p.root.location = (x, y, .02); p.kw = ARMS[j % 5]; c.near.append(p)
    c.mail.root.location = MAIL; c.mail.kw = {}
    for p in c.near + [c.mail]:
        q = A.unwrap(A.face_to(p.root.location, target), 0); p.rz = q * .75; p.hd = (0, q * .25, 0); A.plant(p, 1, p.root.location.copy(), p.rz, 'stand', 'smile', **dict(p.kw, head=p.hd))
    c.far = W.crowd([(x, y, .02, A.face_to((x, y), target) + 9 * math.sin(k * 2.3)) for k, (x, y) in enumerate(FAR)], poses=('stand', 'idle', 'point'), faces=('smile', 'flat'), kinds=12)
    if lights: c.lamps = lanterns() + floaters()
    sunset_tint(); return c
def far_turn(c, f, target, dur=5):
    for k, e in enumerate(c.far):
        d = f + (k * .37) % 1.6; r0 = math.degrees(e.rotation_euler.z); r1 = A.unwrap(A.face_to(e.location, target), r0)
        for ff, r, z in ((d, r0, .02), (d + dur * .5, (r0 + r1) / 2, .07), (d + dur, r1, .02)): W.fkey(e, ff, rotation_euler=(0, 0, rad(r)), location=(e.location.x, e.location.y, z))
def lanterns():
    """Paper lanterns on two ropes over the camp. Dark by day; Q.lamp(f, v) lights them."""
    cols = ('#ffb03a', '#ff7a5c', '#ffd85a', '#ff8fb0'); ms = []
    for k, col in enumerate(cols): m = M(f'Lant{k}', col, .7, emit=.05, haze=False); ms.append(m)
    for (a, b, sag) in ((Vector((-13, 3, 8.6)), Vector((13, 6.5, 8.6)), 2.9), (Vector((-11, -4, 7.6)), Vector((-3, 16, 8.8)), 1.8)):
        pt = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); W.sweep('LRope', [pt(t / 16) for t in range(17)], .03, M('RopeW', '#fff2d8', .9), 6)
        for k in range(9): p = pt((k + 1) / 10); T.sphere('Lan', .34, p - Vector((0, 0, .42)), ms[k % 4], (1, 1, 1.15), 18, 12); T.cyl('LanC', .13, .13, .10, p - Vector((0, 0, .02)), M('LanCap', '#7a4a2a', .7), seg=12)
    return ms
def floater(loc, col='#ffb03a', s=1.0, glow_=.45):
    """Little paper lantern floating on the water (near ground at sunset)."""
    e = B.empty('Floater', loc); e.scale = (s,) * 3; B.rbox('FlP', (.42, .42, .05), (0, 0, .02), M('LanCap', '#7a4a2a', .7), e, .02); B.rbox('FlB', (.30, .30, .34), (0, 0, .22), M('FlL' + col, col, .7, emit=glow_, haze=False), e, .05); [B.rbox('FlE', (.035, .035, .40), (x, y, .23), M('LanCap', '#7a4a2a', .7), e, .01) for x in (-.15, .15) for y in (-.15, .15)]; return e
def lamp(ms, f, v):
    for m in ms:
        for n in m.node_tree.nodes:
            for s in n.inputs:
                if s.name == 'Emission Strength': s.default_value = (.05 + v * .75) * T.gain(); s.keyframe_insert('default_value', frame=f)
def sunpool(power=62000, r=26, name='SunPool', color=(1.0, .88, .66)):
    """Hard-edged round pool of sun falling over the bucket rim. Returns the lamp object; Q.pool(o, f, (x, y), radius) puts the pool on the floor."""
    d = bpy.data.lights.new(name, 'SPOT'); d.energy = power * T.gain(); d.color = color; d.spot_blend = .06; d.shadow_soft_size = .25; o = bpy.data.objects.new(name, d); T.link(o); o.location = (-13, -11, 44); return o
def pool(o, f, xy, radius=9.0, power=None):
    d = Vector((*xy, 0)) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); o.data.spot_size = 2 * math.atan(radius / d.length)
    if power is not None: o.data.energy = power * T.gain()
    if f is not None: o.keyframe_insert('rotation_euler', frame=f); o.data.keyframe_insert('spot_size', frame=f); o.data.keyframe_insert('energy', frame=f)

# ==================================================================================== HANDS + ARM SOLVER
def ik(c, side, target, near=None, bend=None):
    """Arm angles ((fwd, out), bend) that put the hand centre on a world point; c is posed and placed already. near = angles to stay close to. Prints the miss if > 3 cm."""
    bpy.context.view_layer.update(); U = c.U; sx = 1 if side == 'L' else -1; Pm = c.pelvis.matrix_world.copy(); S = c.sh[side].location.copy(); t = Pm.inverted() @ Vector(target) - S; n = near or (70, 5, 40)
    def pt(a, o, b): return Euler((rad(-a), rad(-sx * o), 0)).to_matrix() @ (Vector((0, 0, -.75 * U)) + Euler((rad(-b), 0, 0)).to_matrix() @ Vector((0, 0, -.90 * U)))
    def cost(v): return (pt(*v) - t).length / U + .0006 * sum(abs(p - q) for p, q in zip(v, n))
    best = min(((cost((a, o, b)), (a, o, b)) for a in range(-60, 201, 20) for o in range(-60, 121, 20) for b in ((0, 30, 60, 90, 120) if bend is None else (bend,))), key=lambda q: q[0]); st = 12.0
    while st > .3:
        b0 = best[0]
        for i in range(3):
            if i == 2 and bend is not None: continue
            for s_ in (-st, st):
                v = list(best[1]); v[i] += s_; v[2] = max(0, min(150, v[2])); q = cost(v)
                if q < best[0]: best = (q, tuple(v))
        if best[0] >= b0 - 1e-7: st *= .5
    a, o, b = best[1]; miss = (pt(a, o, b) - t).length
    if miss > .03: print(f'ik {c.name} {side}: miss {miss:.2f} m')
    return (a, o), b
def fingers(c, sd='L'):
    """Real hand: thin palm, four fingers, a thumb, on a wrist (c.wr[sd]) that can roll."""
    U = c.U; sx = 1 if sd == 'L' else -1; Sk = bpy.data.objects[f'{c.name}.hand{sd}'].data.materials[0]; bpy.data.objects.remove(bpy.data.objects[f'{c.name}.hand{sd}']); n = c.name + 'fh' + sd
    for a in ('wr', 'fg', 'th'): setattr(c, a, getattr(c, a, {}))
    w = c.wr[sd] = B.empty(n + 'w', (0, 0, -.70 * U), c.el[sd]); B.rbox(n + 'p', (.88 * U, .50 * U, .46 * U), (0, .06 * U, -.20 * U), Sk, w, .12 * U, seg=5); c.fg[sd] = []; T.cyl(n + 'wrist', .30 * U, .30 * U, .30 * U, (0, .04 * U, .02 * U), Sk, seg=20).parent = w
    for j in range(4):
        x = (-.33 + .22 * j) * U; ln = (.36, .42, .40, .31)[j if sx < 0 else 3 - j]; a = B.empty(f'{n}a{j}', (x, .10 * U, -.38 * U), w); B.rbox(f'{n}fa{j}', (.205 * U, .24 * U, (ln + .12) * U), (0, 0, -ln * .5 * U), Sk, a, .09 * U, seg=5); b = B.empty(f'{n}b{j}', (0, 0, -ln * U), a); B.rbox(f'{n}fb{j}', (.195 * U, .225 * U, .36 * U), (0, 0, -.12 * U), Sk, b, .09 * U, seg=5); c.fg[sd].append((a, b))
    t = c.th[sd] = B.empty(n + 't', (sx * .34 * U, -.10 * U, -.12 * U), w); B.rbox(n + 'ta', (.24 * U, .25 * U, .56 * U), (0, 0, -.24 * U), Sk, t, .10 * U, seg=5); return c
def grip(c, f, curl, sd='L', wrist=None, thumb=None):
    """curl 0 = flat open hand, 1 = fist. wrist = (bend, tilt, roll) in degrees."""
    sx = 1 if sd == 'L' else -1; ob = []
    for j, (a, b) in enumerate(c.fg[sd]): a.rotation_euler = (rad(-8 - 70 * curl), rad(sx * (j - 1.5) * 3 * (1 - curl)), 0); b.rotation_euler = (rad(-10 - 92 * curl), 0, 0); ob += [a, b]
    k = curl if thumb is None else thumb; t = c.th[sd]; t.rotation_euler = (rad(-14 - 66 * k), rad(-sx * (42 * (1 - k) - 34 * k)), 0); ob.append(t)
    if wrist: c.wr[sd].rotation_euler = [rad(v) for v in wrist]; ob.append(c.wr[sd])
    if f is not None: [o.keyframe_insert('rotation_euler', frame=f) for o in ob]
def note(w=.9, name='Note', F=60, amp=.4):
    """100 note with a shape key 'fan': lower edge squeezed together, the top fans out. root = the squeezed point; bill sits above it."""
    r = B.empty(name + 'r'); b = W.bill(w, name); W.flutter(b, F, amp=amp); b.parent = r; b.location = (0, 0, .17 * w); k = b.shape_key_add(name='fan'); k.slider_max = 1; k.value = 0
    for v, d in zip(b.data.vertices, k.data):
        x, y, z = v.co; y0 = y - W._bend_bill(x, z, 0) * .35; q = max(0, min(1, (z + .23) / .46)); s = .15 + .75 * sm(-.05, .62, q); d.co = Vector((x * s, y0 * 2.2 + .055 * math.sin(x * 15) * (1 - q) ** 1.2 + .035 * math.sin(x * 9 + 1) * q, z + .05 * q - .26 * x * x * q))
    return types.SimpleNamespace(root=r, bill=b, w=w, fan=k)
def nkey(n, f, loc=None, rot=None, fan=None, up=None):
    if loc is not None: W.fkey(n.root, f, location=loc)
    if rot is not None: W.fkey(n.root, f, rotation_euler=[rad(v) for v in rot])
    if fan is not None: n.fan.value = fan; n.fan.keyframe_insert('value', frame=f)
    if up is not None: W.fkey(n.bill, f, location=(0, 0, up * n.w))

# ==================================================================================== THE RIDE HOME
def parent_new(before, root):
    for o in bpy.data.objects:
        if o.name not in before and o.parent is None and o is not root: o.parent = root
def rope(pts, r=.035, parent=None, name='Rope'): return W.sweep(name, pts, r, W.two('RopeR', '#ffe9b8', '#e8b86a', 9, .9), 10, parent)
def riders(F=60):
    """Everybody on the line, SAME layout as shot 13 (kit_q4.step planks with floats): me 0 m right, mailman -.92 left, lady's couch in its sling -3.80, folk -6.1 .. -10.0, and at the very bottom the hook with the 100.
    Built round the origin = my plank; returns .root (key loc / rot) .me .mail .lady .couch .folk .hook .bill"""
    import kit_q4 as Q4
    r = types.SimpleNamespace(folk=[]); r.root = B.empty('Ride'); old = {o.name for o in bpy.data.objects}; V_ = Vector
    W.line(V_((0, 0, -1.55)), V_((0, 0, 80)), .024); MZ, LZ = -.92, -3.80; Q4.step((0, 0, 0), 1, '#ff3f4a'); Q4.step((0, 0, MZ), -1, '#ffb52e'); co = r.couch = W.couch(); CO = V_((.12, .15, LZ)); co.location = CO; co.rotation_euler = (0, 0, rad(-8)); knot_ = V_((0, 0, -1.5)); Rp = M('RopeW', '#fff2d8', .9); T.sphere('Knot', .075, knot_, Rp, seg=14, ring=10)
    [W.sweep('Sling', [knot_, CO + V_(q)], .020, Rp, 7) for q in ((-1.05, .52, .95), (1.05, .54, .95), (-1.08, -.30, .70), (-.12, -.44, .42))]; W.line(CO + V_((-.12, -.15, .1)), V_((0, 0, -11.4)), .024, name='L2')
    m, p, l = r.me, r.mail, r.lady = W.me(), W.mailman(), W.lady(); sn = math.sin
    for f in list(range(26, F + 6, 4)):
        m.root.location = (.41, .02, 0); m.root.rotation_euler = (0, 0, rad(-56)); m.pose(head=(10 + 3 * sn(f * .3), 30 + 6 * sn(f * .2), 0), body=(6 + 2 * sn(f * .35), 0, 0), ll=(6, 0), rl=(-2, 0), lk=8, rk=4); Q4.arm(m, 'R', (0, 0, 1.52), (.3, .6, -1)); Q4.arm(m, 'L', (.62, -.50, .74 + .03 * sn(f * .4)), (.6, 0, -1)); m.key(f)
        p.root.location = (-.43, .02, MZ); p.root.rotation_euler = (0, 0, rad(56)); p.pose(head=(-2 + 3 * sn(f * .28), -32, 0), body=(2 + 2 * sn(f * .3 + 1), 0, 0), ll=(-2, 0), rl=(6, 0), lk=4, rk=8); Q4.arm(p, 'L', (0, 0, MZ + 1.62), (-.3, .6, -1)); Q4.arm(p, 'R', (-.80, .16, MZ + .80), (-.5, 0, -1)); p.key(f)
    r.seat = CO + V_((.45, -.10, .505)); hk = r.hook = W.hook(bill_=False, lr=.02); hk.root.location = (0, 0, -11.35); hk.root.rotation_euler = (0, 0, rad(-14)); bpy.data.objects.remove(hk.line); k = hk.k; b = r.bill = W.bill(1.3, 'RBill'); b.parent = hk.root; b.location = V_((hk.tip.x + .56, -.10, hk.tip.z - .16)); b.rotation_euler = (0, rad(8), rad(10)); W.flutter(b, F, amp=.6)
    for i, (z, sx) in enumerate(((-6.1, 1), (-7.4, -1), (-8.7, 1), (-10.0, -1))):
        Q4.step((0, 0, z), sx, ('#3f8fe8', '#ff3f4a')[i % 2]); c = W.folk((3, 11, 6, 20)[i], f'ride{i}'); r.folk.append(c); c.face(1, ('smile', 'smile', 'flat', 'smile')[i])
        for f in range(26, F + 6, 5): c.root.location = (sx * .42, 0, z); c.root.rotation_euler = (0, 0, rad(-50 * sx)); c.pose(head=(-10 + 6 * sn(f * .3 + i), sx * (22 + 6 * sn(f * .2 + i)), 0), la=(10, 10), ra=(10, 10), le=20, re=20); Q4.arm(c, 'R' if sx > 0 else 'L', (0, 0, z + 1.5), (0, .6, -1)); c.key(f)
    parent_new(old, r.root); return r

# ==================================================================================== DAY -> DUSK IN THE BUCKET
def dusk(c, f, v):
    """The bucket's own lamps: 0 = day, 1 = sunset (warm orange, a bit lower, lanterns take over)."""
    for nm, e0, e1, c0, c1 in (('BucketL', 9000, 7600, (1.0, .92, .80), (1.0, .60, .44)), ('BucketW', 2600, 4200, None, None)):
        o = bpy.data.objects.get(nm)
        if not o: continue
        d = o.data
        if nm not in _E: _E[nm] = d.energy / e0
        d.energy = _E[nm] * (e0 + (e1 - e0) * v)
        if c0: d.color = [p + (q - p) * v for p, q in zip(c0, c1)]
        if f is not None: d.keyframe_insert('energy', frame=f); d.keyframe_insert('color', frame=f)
_E = {}

def fist_me(m, f, h=1.0, rz=None, head=(16, 34, 0), expr=None, curl=1.0, roll=1.0, flex=0, thumb=None, **kw):
    """Me in the bucket, left hand held out in front at chest height. h 0 = arm down .. 1 = up. roll 1 = thumb up (fist), 0 = palm up. Returns the hand centre (world)."""
    q = dict(la=(6 + 42 * h, 6 + 8 * h), le=16 + 52 * h, ra=(3, 8), re=12, head=head); q.update(kw); A.plant(m, f, ME, ME_RZ if rz is None else rz, 'stand', expr, **q); grip(m, f, curl, wrist=(-flex, 0, -88 * roll), thumb=thumb); bpy.context.view_layer.update(); return m.wr['L'].matrix_world @ Vector((0, -.10 * m.U, -.24 * m.U))
NOTE_ROT = (-8, 6, -14); NOTE_FLAT = (-38, 2, -10); NOTE_OFF = (-.11, -.17, .055)          # note in the fist / on the open palm (degrees)
def fist_lights(): W.face_light((-1.5, -6.6, 2.4), 45).visible_glossy = False

FLOAT = [((-1.25, -4.55, .10), '#ff9a3a'), ((-.95, -3.1, .10), '#ff7ab0'), ((-1.9, -2.6, .10), '#ffc04a'), ((1.7, -4.2, .10), '#ffc04a'), ((-.55, -.95, .10), '#ff9a3a'), ((2.05, -.55, .10), '#ff7ab0'), ((.95, -1.45, .10), '#ffb84a')]
def floaters():
    for p, q in FLOAT: floater(p, q, .72, .05)
    return [B._M[k] for k in list(B._M) if k.startswith('FlL')]
def sunset_tint():
    """World state night 1 = the water and the wood in the bucket turn orange-pink too (W.bucket only follows the lamps)."""
    from_ = (('BucketW', '#a24cf0', .66), ('Staves', '#e0603c', .34))
    for nm, col, k in from_:
        m = B._M.get(nm) or bpy.data.materials.get(nm); nt = m.node_tree; p = nt.nodes['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k
        nt.links.new(W.st(nt)['Night'], mu.inputs[0]); nt.links.new(mu.outputs[0], mx.inputs[0]); A_, B_ = [i for i in mx.inputs if i.type == 'RGBA'][:2]; nt.links.new(src, A_); B_.default_value = (*B.lin(col)[:3], 1); nt.links.new([o for o in mx.outputs if o.type == 'RGBA'][0], p.inputs['Base Color'])
def palm_frame(m, sd='L'):
    """(palm point, rotation of a note lying on the open left palm with the print the right way up)."""
    Mw = m.wr[sd].matrix_world; nn = (Mw.to_3x3().normalized() @ Vector((0, -1, 0))).normalized(); x = Vector((0, 0, 1)).cross(-nn).normalized() * -1; x = -x if x.x < 0 else x; y = -nn
    return Mw @ Vector((0, -.20 * m.U, -.24 * m.U)), Matrix((x, y, x.cross(y))).transposed().to_quaternion(), x, nn

# ==================================================================================== SANDWICH
def sandwich(parent=None, s=1.0):
    """The last piece of the mailman's sandwich, about 20 cm: bread, lettuce, tomato, cheese, a bite missing."""
    e = B.empty('Sandw', (0, 0, 0), parent); e.scale = (s,) * 3; Br, Cr = W.two('Bread', '#f6dca8', '#e8bf80', 14, .95), M('Crust', '#b8733a', .9)
    for z, d in ((.055, 1), (-.055, -1)): B.rbox('SwB', (.20, .15, .045), (0, 0, z), Br, e, .02); B.rbox('SwC', (.21, .03, .05), (0, .07, z), Cr, e, .015)
    B.rbox('SwL', (.235, .17, .016), (0, -.005, .022), M('Lettuce', '#6fd04a', .7), e, .007, (.06, .05, 0)); B.rbox('SwT', (.19, .14, .024), (0, 0, .002), M('Tomato', '#f0453a', .4), e, .01); B.rbox('SwK', (.22, .16, .014), (0, -.004, -.022), M('Cheese', '#ffc93a', .5), e, .005, (-.05, 0, 0)); return e
def crumbs(c, f, F, n=9, seed=3):
    """Crumbs: some fall from the mouth at f, five stay on the chin and moustache."""
    r = random.Random(seed); U = c.U; Br = M('CrumbA', '#ffe2a6', .9); Mo = B.mouth_world(c, f)
    for k in range(6):
        a = (-30, -12, 4, 17, 31, -4)[k]; q = B.rbox(f'CrS{k}', (.05 * U * r.uniform(.9, 1.5),) * 3, (math.sin(rad(a)) * (c.hr + .02 * U), -math.cos(rad(a)) * (c.hr + .02 * U), (.20, .12, .23, .10, .22, .15)[k] * U), Br, c.head, .012 * U, (k, k * 2, 0)); show_scale(q, f)
    for k in range(n):
        q = B.rbox(f'CrF{k}', (.028 * r.uniform(.7, 1.3),) * 3, Mo, Br, None, .008); show_scale(q, f - 1 + k * .35); vx, vy = r.uniform(-.55, .55), r.uniform(-.45, -.05); f0 = f - 1 + k * .35
        for j in range(0, 9): t = j / 12 * 1.0; W.fkey(q, f0 + j, location=(Mo.x + vx * t, Mo.y + vy * t, max(.12, Mo.z + .3 * t - 4.9 * t * t)), rotation_euler=(t * 9, t * 6, 0))
def show_scale(o, f): W.fkey(o, f - .5, scale=(.001,) * 3); W.fkey(o, f, scale=(1, 1, 1))
