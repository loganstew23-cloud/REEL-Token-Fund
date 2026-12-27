"""SHOT 06 (F46): So@4 the@5 town@7 made@11 a@13 pile@14 and@23 by@25 lunch@28 it@31 had@33 snow@36 on@39 top@41
Bright day. The whole street stands in a chain and hands lost things on, from hand to hand, up the lane; behind the roofs the mountain of lost things grows @5-26, then snow settles on its top @30-41, a small cloud hugs it, birds circle.
The giant green daisy clip lies half buried on its flank. I pass a chair on and look up. Camera: steady crane up.
usage: /opt/bpy/bin/python shot06.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 46; KEYF = dict(a=6, b=24, c=45); sm = W.sm; rad = math.radians; lz = W.lz
s = W.setup('day', spp, pct); T.anim_setup(F)
W.lane(-16, 62, far=False, trees=False, lights=False)
W.scatter(90, (-3.6, 3.8, -4, 40), 11, keep=lambda x, y: abs(x + .75) > 1.5)
for q, (x, y, R, h) in enumerate(((3.1, 5.0, 1.3, 1.2), (3.0, 12.5, 1.7, 1.7), (-3.3, 17, 1.2, 1.3), (3.0, 22, 1.9, 2.0), (-3.2, 32, 1.6, 1.7), (3.0, 36, 2.0, 2.2))): Q.heap((x, y), R, h, 70, 1.15, q + 12)
for kd, x, y, rz, k, sc in (('teddy', .95, -.9, 25, 0, 1.6), ('case', 1.75, .6, 60, 1, 1.1), ('ball', .55, -1.75, 0, 1, 1.5), ('duck', 1.45, -1.7, 15, 0, 2.2), ('sock', .2, -.55, 40, 5, 2.4), ('bike', 2.35, 2.2, 70, 3, 1.1), ('toycar', -.1, -2.2, -30, 6, 2.4), ('mug', 2.2, -.9, 30, 4, 2.2), ('book', .75, .7, 20, 6, 2.0)): W.item(kd, (x, y, .01), (0, 0, rz), sc, k)
def path(f): t = .25 * (f - 1) / 45 + .75 * sm(1, 46, f); return Vector((1.95, -3.5, 1.42)).lerp(Vector((1.25, -7.4, 5.9)), t), Vector((-.62, 3.0, 1.35)).lerp(Vector((.15, 4, 6.55)), t), 23 - 2 * t

# ------------------------------------------------------------------ the mountain: comes up behind the top of the lane
TOP = Vector((0, 112, 4)); H = 80; E = B.empty('MountE', (0, 0, 0)); p = W.pile(tuple(TOP), 52, H, n=1500, s=6.5, face=-90)
r = random.Random(4); me = p['fill'].data; cv = p['cap'].data; r1 = max(math.hypot(v.co.x, v.co.y) for v in cv.vertices)
CX, CY = -11.5, -15.0; near = min(me.vertices, key=lambda v: (v.co.x - CX) ** 2 + (v.co.y - CY) ** 2); n = near.normal.copy(); n = n if n.z > 0 else -n
clipm = Q.look_m(TOP + near.co + n * .8, n.cross(Vector((.90, 0, .42))), n); clip = W.hair_clip((0, 0, 0), (0, 0, 0), 13.5); clip.location = clipm.translation; clip.rotation_euler = clipm.to_euler()
def along(o): d = o.location - clipm.translation; x = clipm.to_3x3().col[0].normalized(); q = max(-6.0, min(6.0, d.dot(x))); return (d - x * q).length
for o in list(p['items']):
    if along(o) < 6.2: p['items'].remove(o); W.bpy.data.objects.remove(o)
tops = [v for v in me.vertices if math.hypot(v.co.x, v.co.y) < r1 * .95 and v.co.y < 8]; caps = []
for _ in range(70): v = r.choice(tops); kd = r.choice(W.BIG); caps.append(W.item(kd, TOP + v.co, (r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(0, 360)), 4.2 * W.ENL.get(kd, 1) * r.uniform(.6, 1.0), r.randrange(9)))
for o in p['items'] + caps + [clip, p['fill']]: o.parent = E
grow = lambda f: -77 * (1 - (.12 * max(0, min(1, (f - 1) / 26)) + .88 * sm(2, 27, f)))
for f in range(-1, F + 4): E.location = (0, 0, grow(f)); E.keyframe_insert('location', frame=f)
cap = p['cap']
for f in range(-1, F + 4): u = sm(29, 41, f); cap.location = TOP + Vector((0, 0, 1.2 - 9.0 * (1 - u))); cap.keyframe_insert('location', frame=f)
for o in caps:                                                          # the snow swallows the things on the very top
    for f in (28, 34, 41): o.location.z -= 0 if f == 28 else 1.7; o.keyframe_insert('location', frame=f)
Q.vis(cap, 1, False); Q.vis(cap, 28.5, True)
for i in range(34):                                                     # things still flying up onto it
    kd = r.choice(('case', 'chair', 'ball', 'bike', 'teddy', 'pack', 'guitar', 'umbrella')); o = W.item(kd, (0, 0, 0), k=i, s=5.0 * W.ENL.get(kd, 1)); f0 = r.uniform(-4, 25); d = r.uniform(7, 10); v = r.choice([q for q in tops] if i % 2 else [me.vertices[k] for k in r.sample(range(len(me.vertices)), 60) if me.vertices[k].co.y < -4]); x0 = r.uniform(-20, 20); sp = [r.uniform(-60, 60) for _ in range(3)]
    for k in range(int(d) + 1):
        u = k / int(d); q = Vector((x0, 70, 2)).lerp(TOP + v.co + Vector((0, 0, grow(f0 + d))), u); q.z += 26 * 4 * u * (1 - u) * (.5 if f0 < 5 else 1); o.location = q; o.rotation_euler = [rad(c * k * .6) for c in sp]; o.keyframe_insert('location', frame=f0 + k); o.keyframe_insert('rotation_euler', frame=f0 + k)
    for f in range(int(f0 + d) + 1, 30): o.location = TOP + v.co + Vector((0, 0, grow(f))); o.keyframe_insert('location', frame=f)
W.N.H.setdefault('linear', []).append(E)
Sn = W.B.glow('Flake', '#ffffff', 1.0)
fl = W._once('P_flake', lambda: [T.sphere('f', .26, (0, 0, 0), Sn, seg=8, ring=6)])
for i in range(170):
    x, y, z0 = r.gauss(0, 9), r.uniform(80, 112), r.uniform(0, 1); o = W.put(fl, (x, y, 0), (0, 0, 0), r.uniform(.6, 1.2)); t0 = r.uniform(27, 40)
    for f in range(26, F + 4, 2): zz = 104 - ((z0 * 34 + 1.3 * (f - 26)) % 34); o.location = (x + 2.2 * math.sin(f * .22 + i), y, zz); o.keyframe_insert('location', frame=f)
    Q.vis(o, 1, False); Q.vis(o, t0, True)
cl = [B.cloud('hug', TOP + Vector((15, -20, H * .66)), 11.0, 5, 9), B.cloud('hug2', TOP + Vector((-19, -8, H * .80)), 7.0, 8, 7)]
for c, f0, dx in zip(cl, (26, 30), (9, -8)):
    b = c.location.copy()
    for f in range(f0 - 1, F + 4, 2): u = sm(f0, f0 + 10, f); c.location = b + Vector((dx * (1 - sm(f0, F + 6, f)), 0, 0)); c.scale = (max(.001, u),) * 3; c.keyframe_insert('location', frame=f); c.keyframe_insert('scale', frame=f)
    Q.vis(c, 1, False); Q.vis(c, f0, True)
Q.birds(F, (4, 84, 66), 21, 9, 2.6)

# ------------------------------------------------------------------ the chain: people i = 0..N-1 stand along the lane; at every beat the things go on by one pair of hands
STEP, N, HB, X0, RZ = 1.42, 14, 6.0, -.85, 62
px = lambda i: X0 + .10 * math.sin(i * .9) + .012 * i * i * .3; pyy = lambda i: (i - 2) * STEP; fw = Vector((math.sin(rad(RZ)), -math.cos(rad(RZ)), 0)); lf = Vector((math.cos(rad(RZ)), math.sin(rad(RZ)), 0))
def spot(i): y = pyy(i); return Vector((px(i), y, lz(y)))
def meet(i): return spot(i).lerp(spot(i + 1), .62) + fw * .25 + Vector((0, 0, 1.09))
def phase(i, f): q = (f / HB + i) % 2; return (q, True) if q < 1 else (2 - q, False)             # (how far from the receiving to the giving side, has something in the hands)
def thing_at(i, f):
    q, _ = phase(i, f); u = sm(.14, .86, q); z = math.sin(math.pi * u); return meet(i - 1).lerp(meet(i), u) + fw * .20 * z + Vector((0, 0, -.05 * z)), u
cast = [W.me() if i == 2 else W.cole('cole') if i == 5 else W.folk(i * 3 + 1, f'ch{i}') for i in range(N)]
if N > 7: pass
faces = ['smile', 'open', None, 'grin', 'smile', 'meh', 'open', 'smile', 'grin', 'flat', 'smile', 'open', 'smile', 'grin']
for i, c in enumerate(cast):
    P = spot(i); st = 1.0 if i < 9 else 2.0; f = -1.0; up = 1.0 if i in (1, 2, 4, 6) else .55
    c.hands = {}
    while f <= F + 3:
        (h, u), (_, has) = thing_at(i, f), phase(i, f); tw = -12 + 36 * u; ax = (lf * math.cos(rad(tw)) + Vector((-lf.y, lf.x, 0)) * math.sin(rad(tw))); gz = .97 * c.U * .24; hz = h - Vector((0, 0, .13)) - fw * .07
        look = sm(12, 20, f) if i == 2 else sm(16 + i, 24 + i, f) * up                         # looking up at the mountain, still passing things on
        kR = 1 - sm(.45, .95, u); kL = sm(.05, .5, u); rest = P + fw * .42 + Vector((0, 0, .92))
        R = rest - lf * .42 if kR == 0 else (rest - lf * .42).lerp(hz + (-ax * .23).lerp(Vector((0, .15, 0)), 1 - sm(0, .4, u)), kR); L = (rest + lf * .42).lerp(hz + (ax * .23).lerp(Vector((0, -.15, 0)), sm(.6, 1, u)), kL)
        er = Q.keyp(c, f, P, RZ, 'stand', None, L=L, R=R, body=(5 + 3 * math.sin(math.pi * u), tw, 0), head=(6 - 30 * look, (tw * .5 - 14) * (1 - look) + look * (52 - tw * .6), 0), ll=(0, 5), rl=(0, 5), lk=4, rk=4, prefL=(45, 10, 0, 50), prefR=(45, 10, 0, 50))
        if os.environ.get('DBG') and i in (2, 3) and has: print('CLIP', i, f, round(u, 2), round(er, 3))
        f += st
    if faces[i]: c.face(1, faces[i])
    if i not in (2,) and up == 1: c.face(20, 'open')
m = cast[2]; m.face(1, 'flat'); m.face(14, 'open'); m.face(30, 'smile'); m.face(36, 'open')
for f, x, z in ((1, .3, -.3), (10, .5, .1), (14, .9, .9), (46, .8, .9)): m.gaze(f, x, z)
KN = ['chair', 'teddy', 'case', 'duck', 'guitar', 'clock', 'pack', 'ball', 'skate', 'boot', 'mug', 'hat', 'umbrella']; SZ = dict(chair=.92, teddy=1.45, case=.92, duck=2.6, guitar=.8, clock=1.7, pack=1.0, ball=1.7, skate=1.0, boot=1.6, mug=2.6, hat=1.7, umbrella=1.2); M2 = 34
for j in range(-(M2 // 2) - 1, 5):                                      # thing j is with person u = T - 2 j
    kd = KN[(j + 1) % 13]; o = W.item(kd, (0, 0, 0), k=2 if kd == 'chair' else (j * 5 + 2) % 9, s=SZ[kd]); f = -1.0; tz = 0 if kd not in ('guitar', 'skate', 'umbrella') else 0
    while f <= F + 3:
        T_ = f / HB - 2 * j; i = math.floor(T_); pt, u = thing_at(i, f); tw = -12 + 36 * u
        o.location = pt + Vector((0, 0, .02 if kd != 'chair' else -.47)); o.rotation_euler = (0, 0, rad(RZ + tw + dict(guitar=90, umbrella=90, skate=90).get(kd, 0))); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); f += 1.0
Pk = [(px(i), pyy(i), lz(pyy(i)), RZ) for i in range(N, M2)]                                   # further up: light copies that swing from side to side
for i, e in zip(range(N, M2), W.crowd(Pk, ('hold', 'hold'), ('smile', 'open'), 3, 6)):
    for f in range(-1, F + 4, 2): u = thing_at(i, f)[1]; e.rotation_euler = (0, 0, rad(RZ - 27 + 54 * u)); e.keyframe_insert('rotation_euler', frame=f)
W.light('FillC', (3.6, -3.6, 3.6), 130, '#ffe2b8', 1.2)
cam = T.camera(*path(1)[:2], 23)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
from bpy_extras.object_utils import world_to_camera_view as wv; W.bpy.context.scene.frame_set(45); print('CLIP', wv(s, cam, clip.matrix_world.translation), clip.matrix_world.translation) if os.environ.get('DBG') else None
W.finish(); Q.render(s, mode, KEYF, __file__)
