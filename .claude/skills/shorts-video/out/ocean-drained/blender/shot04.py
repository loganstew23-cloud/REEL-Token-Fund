"""SHOT 04 (12.75-17.83 s, F61): First, everyone went treasure hunting. There are about three million shipwrecks down there.
Camera: one move, a slow back-off from me and the chest that turns into a crane straight up and back: wrecks behind wrecks to the horizon.
everyone@12 folk run + dig | treasure@19 I flip the lid, gold light on my face | hunting@23 chalice up | million@44 shipwrecks@49 the whole field.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A, kit_q1 as K, deep as D
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
FRAMES = 61; KEYF = dict(a=1, b=23, c=61); t0 = time.time()
s = W.setup('day', spp, pct); s.render.use_motion_blur = False; rad = math.radians; CY = -480.0
rg = K.far_shelf(-1400); rg.inputs['From Min'].default_value = -900; rg.inputs['From Max'].default_value = -120
gz = W.gz; Z0 = gz(0, CY)
G = lambda x, y, dz=0.0: Vector((x, CY + y, gz(x, CY + y) + dz))          # shot space: +x = away from the camera, +y = screen left
def path(f):
    t = (f - 1) / 60.0; g = .26 * K.soft(t, .1) + .74 * K.soft((f - 21) / 38.0, .34); d = 4.0 * (92.0 / 4.0) ** g; el = rad(17 + 24 * K.sm(.10, .95, g)); az = rad(5 - 3 * g)
    tg = Vector((K.lerp(.15, 2.0, g), CY + .20 - .15 * g, Z0 + 1.02)); loc = tg + Vector((-math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el))) * d
    pit = -el * (1 - .52 * K.sm(.25, 1, g)); look = loc + Vector((math.cos(az) * math.cos(pit), math.sin(az) * math.cos(pit), math.sin(pit))) * 10; return loc, look, 28 - 1.5 * g
# ---------------------------------------------------------------- cast + props first (small scene = fast foot solves)
T.anim_setup(FRAMES)
Q = lambda c, f, x, y, rz, pose, e=None, **k: K.at(c, f, x, CY + y, rz, pose, e, **k)
CH = (0.0, -.38); ch = D.chest('ch', G(*CH, -.04), -86, .92); lid = W.H['ch_lid']
heap = B.empty('heap', (0, 0, 0), ch)                                   # coins + gems stay down inside until the lid flies up, then swell to the brim
for o in list(ch.children):
    if o.name[:3] in ('chc', 'chg'): o.parent = heap
for f, z in ((1, -.34), (16.5, -.34), (19, .06), (20.5, 0)): A.key_obj(heap, f, loc=(0, 0, z))
for f, v in ((1, 0), (14.5, 0), (15.5, -9), (16.5, -4), (18.8, -116), (21, -98), (23, -103), (26, -101)): A.key_obj(lid, f, rot=(v, 0, 0))
gl = bpy.data.lights.new('gold', 'POINT'); gl.color = (1.0, .68, .22); gl.shadow_soft_size = .25; go = bpy.data.objects.new('gold', gl); T.link(go); go.location = G(CH[0] - .1, CH[1] + .1, 1.25)
for f, e in ((1, 0), (16, 0), (19, 130), (22, 90), (26, 110), (32, 100), (61, 100)): gl.energy = e; gl.keyframe_insert('energy', frame=f)
g2_ = bpy.data.lights.new('gold2', 'POINT'); g2_.color = (1.0, .66, .20); g2_.shadow_soft_size = .3; o2 = bpy.data.objects.new('gold2', g2_); T.link(o2); o2.location = G(-.62, .12, 1.22)      # the glow that reaches my face
for f, e in ((1, 0), (16, 0), (19, 105), (22, 75), (26, 90), (61, 80)): g2_.energy = e; g2_.keyframe_insert('energy', frame=f)
K.coins('cn', G(CH[0], CH[1], .85), 18.6, 18)
m = W.me(); MX, MY, MR = .10, .82, -26
Q(m, 1, MX, MY, MR, 'stand', 'open', ra=(52, 4), re=18, la=(48, -12), le=30, body=(16, 0, 0), head=(12, -10, 0)); Q(m, 7, MX, MY, MR, 'stand', None, ra=(56, 0), re=14, la=(52, -16), le=26, body=(20, 0, 0), head=(14, -4, 0)); Q(m, 11, MX, MY, MR, 'stand', 'determined', ra=(50, 2), re=20, la=(48, -12), le=30, body=(22, 0, 0), head=(16, -6, 0)); Q(m, 14.5, MX, MY, MR, 'stand', None, ra=(46, 2), re=24, la=(44, -12), le=34, body=(25, 0, 0), head=(16, -4, 0))
Q(m, 18.6, MX, MY + .04, MR, 'stand', 'shock', ra=(128, 6), re=8, la=(118, -4), le=12, body=(-8, 0, 0), head=(4, -8, 0)); Q(m, 21, MX, MY + .06, MR, 'stand', None, ra=(30, 70), re=80, la=(8, 82), le=70, body=(6, 0, 0), head=(20, -8, 0)); Q(m, 24, MX, MY + .06, MR - 6, 'stand', 'grin', ra=(26, 70), re=85, la=(6, 84), le=75, body=(8, 0, 0), head=(16, -12, 0))
for i, f in enumerate((28, 32, 36, 40, 44, 48, 52, 56, 61)): Q(m, f, MX, MY + .06, MR - 10, 'cheer', None, ra=(20, 150 - 25 * (i % 2)), la=(20, 150 - 25 * (i % 2)), head=(-6, -10, 5 if i % 2 else -5), lift=.02)
m.face(27, 'grin')
# digger, right of the chest
dg = W.beach_folk(5); DX, DY = 4.0, -2.0; sh = K.shovel('dgs', '#ff5d8f', 1.25)
for i in range(6):
    f = 1 + i * 10
    Q(dg, f, DX, DY, -62, 'stand', None, la=(58, -10), ra=(30, -8), le=20, re=50, ll=(26, 0), rl=(-14, 0), lk=30, rk=10, body=(26, -12, 0), head=(-4, 0, 0)); Q(dg, f + 3, DX, DY, -62, 'stand', None, la=(44, -10), ra=(20, -8), le=20, re=60, ll=(32, 0), rl=(-16, 0), lk=42, rk=14, body=(36, -14, 0), head=(-8, 0, 0)); Q(dg, f + 6, DX, DY, -62, 'stand', None, la=(92, -4), ra=(66, 0), le=20, re=40, ll=(14, 0), rl=(-16, 0), lk=12, rk=10, body=(-4, 22, 0), head=(-6, 16, 0))
    K.spurt(f'dg{i}', G(DX - .75, DY - .55, .1), f + 4.6, 9, .9, 1.0, .06, i + 1, '#f0c98a', 6, (.6, .9))
dg.face(1, 'determined'); dg.face(20, 'shock'); dg.face(26, 'grin')
# puller: tugs a gold chalice out of the sand and lifts it high on 'hunting'
pu = W.beach_folk(1); PX, PY = 4.7, 3.0; cp = K.chalice('cup', 1.25)
for f, b, l_ in ((1, 44, 60), (5, 38, 66), (8, 47, 58), (12, 34, 70), (15, 47, 58)): Q(pu, f, PX, PY, -78, 'stand', None, la=(l_, -8), ra=(l_, -8), le=6, re=6, ll=(18, 5), rl=(18, 5), lk=26, rk=26, body=(b, 0, 0), head=(4, 0, 0))
Q(pu, 19, PX, PY, -78, 'stand', None, la=(120, 0), ra=(120, 0), le=15, re=15, body=(-12, 0, 0), head=(-12, 0, 0)); Q(pu, 22, PX, PY, -78, 'stand', None, la=(20, 60), ra=(168, 8), le=60, re=4, body=(-4, 0, 0), head=(-14, 0, 0))
for i, f in enumerate(range(26, 62, 5)): Q(pu, f, PX, PY, -78, 'stand', None, la=(20, 130 if i % 2 else 100), ra=(172, 6 + 8 * (i % 2)), le=30, re=4, head=(-10, 0, 6 if i % 2 else -4), lift=.02)
pu.face(1, 'strain'); pu.face(18, 'shock'); pu.face(23, 'grin'); K.spurt('pl', G(PX - .8, PY - .15, .05), 16.5, 12, .7, .9, .05, 9, '#f0c98a', 6)
# runners: a dad with a shovel over his shoulder and two kids race to the wreck, then more behind them
def runner(i, p0, p1, fe, per, e, name=None, side=None, col='#ffd23f'):
    c = W.beach_folk(i, name); K.walk(c, 1, fe, lambda f: (K.lerp(p0[0], p1[0], (f - 1) / (fe - 1)), CY + K.lerp(p0[1], p1[1], (f - 1) / (fe - 1))), None, per, e, run=True, over=(lambda f: dict(ra=(150, 12), re=60)) if side else None)
    if side: h = K.shovel(c.name + 'rs', col); BT.hold(c, h, side, (0, .0, -.86), (rad(100), 0, 0)); h.location = (0, 0, -.86 * c.U)
    rz = math.degrees(math.atan2(p1[0] - p0[0], -(p1[1] - p0[1])))
    for j, f in enumerate(range(fe + 2, 62, 4)): Q(c, f, *p1, rz, 'cheer' if j % 2 else 'scream', None, lift=.02)
    return c
RUN = [((5.6, -1.5), (10.4, 1.9)), ((5.2, -3.0), (10.0, .4)), ((8.4, -5.2), (12.4, -.6)), ((7.4, 6.2), (11.6, 1.6))]
runner(0, *RUN[0], 33, 6, 'yell', None, 'R'); runner(2, *RUN[1], 35, 5, 'grin'); runner(7, *RUN[2], 33, 5, 'grin'); runner(4, *RUN[3], 31, 6, 'open')
B.finish()
def cup(f):
    if f < 16: return G(PX - .80, PY - .17, -.30 + .05 * math.sin(f * 1.3)), (rad(12), 0, 0), None
    R_, L_ = K.hand_at(pu, 'R', f), K.hand_at(pu, 'L', f); w = K.sm(16, 18, f); h = (R_ + L_) / 2 * (1 - K.sm(19, 22, f)) + R_ * K.sm(19, 22, f); p = G(PX - .80, PY - .17, -.30).lerp(h + Vector((0, 0, .02)), w); return p, (rad(12 * (1 - w)), 0, .1 * f), None
K.follow(cp, cup, 1, 61, .5)
def sho(f):      # shovel runs through both fists of the digger, blade away from him
    R_, L_ = K.hand_at(dg, 'R', f), K.hand_at(dg, 'L', f); d = (L_ - R_).normalized(); q = (-d).to_track_quat('Z', 'X').to_euler(); return R_ + d * 1.02, q, None
K.follow(sh, sho, 1, 61, .5)
print('cast', time.time() - t0)
# ---------------------------------------------------------------- sets
W.terrain(x=(-150, 1900), y=(-1250, -60), fx=(-14, 34), fy=(CY - 24, CY + 24), fine=.6); K.crisp_sand(18)
CL = [(q[0], q[1], 1.7) for q in K.lane(path, 40, 1)] + [(-2.2, CY + .2, 1.6)] + [(0, CY, 1.9), (4.0, CY - 2.0, 1.3), (4.7, CY + 3.0, 1.4)] + [(K.lerp(p[0], q[0], t / 5), CY + K.lerp(p[1], q[1], t / 5), .9) for p, q in RUN for t in range(6)]
WR = [(19, 6.5, 118, 12, 1.0, 0), (27, -11, 62, -15, 1.1, 1), (4, 23, 20, 17, 1.0, 2), (10, -22, 155, -13, 1.05, 3), (-13, -21.5, 80, 20, .85, 0), (46, 14, 40, 14, 1.25, 3), (52, -26, 110, -12, 1.2, 2)]; r = random.Random(11); x = 62.0
while x < 1600:
    hw = .47 * (x + 45) + 12; n = 6; sp = 2 * hw / n
    for j in range(n):
        if r.random() < .93: WR.append((x + r.uniform(-.25, .25) * x * .15, -hw + sp * (j + .5) + r.uniform(-.25, .25) * sp, r.uniform(0, 360), r.choice((-1, 1)) * r.uniform(9, 24), 1.15 + r.uniform(.1, .5) + x / 420, r.randrange(4)))
    x *= 1.175
cg = K.to_col(W.cargo('cgo', 130), 'cgoC'); fb = [K.to_col(W.fishing_boat(f'fbk{k}', c1, roof=c2, s=1.0), f'fbC{k}') for k, (c1, c2) in enumerate((('#19a7ce', '#ff6b4a'), ('#ff5a4a', '#2f7fe0'), ('#ffb02e', '#7a5cf0')))]; sb = [K.to_col(W.sailboat(f'sbk{k}', c1), f'sbC{k}') for k, c1 in enumerate(('#ff5d8f', '#19c8c0'))]
CG = [(205, 88, 28, 13, .95), (470, -150, 140, -14, 1.35), (980, 270, 40, 12, 2.2)]
for x, y, rz, ln, sc in CG: K.stamp(cg, G(x, y, -2.5 * sc), (0, rad(ln), rad(rz)), sc)
KEEP = [(x, y, 12 * sc) for x, y, _, _, sc, _ in WR[:7]]; nw = 0; FOLK = []
for i, (x, y, rz, ln, sc, ci) in enumerate(WR):
    if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (70 * q[4]) ** 2 for q in CG): continue
    CL.append((x, CY + y, 3.4 * sc)); nw += 1
    if i > 6 and i % 6 == 0: K.stamp(fb[i % 3], G(x, y, .2), (0, rad(ln * 1.5), rad(rz)), sc * 1.3)
    elif i > 6 and i % 9 == 1: K.stamp(sb[i % 2], G(x, y, .4), (0, rad(ln * 1.8), rad(rz)), sc * 1.4)
    else: W.put(D.galleon_mesh(ci), G(x, y, -.5 * sc), (rad(r.uniform(-4, 5)), rad(ln), rad(rz)), sc)
    if x < 330:
        for _ in range(9 if x < 70 else 6): an = r.uniform(0, 6.28); dd = (6 + r.uniform(0, 7)) * sc; px, py = x + math.cos(an) * dd, y + math.sin(an) * dd; FOLK.append((*G(px, py), math.degrees(math.atan2(x - px, -(y - py))) + r.uniform(-50, 50)))
FOLK = [q for q in FOLK if not (q[0] < 15 and abs(q[1] - CY) < 7) and not (q[0] < -2 and abs(q[1] - CY) < 10)]
W.crowd(FOLK, 3); print('wrecks', nw, 'crowd', len(FOLK))
W.reef(420, (-34, 90), (CY - 46, CY + 46), 1, CL, (.7, 1.9), big=.08); W.reef(150, (-4, 16), (CY - 9, CY + 9), 5, CL, (.3, .7), 1.0, 0); W.reef(130, (-9, 7), (CY - 6, CY + 6), 9, [(q[0], q[1], q[2] * .5) for q in CL], (.12, .3), 1.0, 0); W.reef(420, (80, 620), (CY - 260, CY + 260), 2, CL, (2.0, 5.5), big=.08)
for i, (x, y, z, sz) in enumerate([(900, 330, 190, 80), (1100, -60, 260, 95), (1000, -380, 170, 85), (1500, 160, 150, 90), (1500, -260, 330, 110), (800, 90, 330, 70), (1700, -20, 120, 90)]): B.cloud(f'cl{i}', (x, CY + y, z), sz, i + 3)
# near the lens: loose loot, shells, a shovel stuck in the sand, a cup somebody dropped
for kd, ci, x, y, sc in (('star', 0, -1.55, .95, .32), ('anemone', 2, -1.0, 1.95, .26), ('star', 3, -2.15, -.35, .26), ('fan', 1, -1.35, -1.15, .3), ('tubes', 6, .3, 1.95, .28), ('brain', 5, -2.0, 1.25, .16), ('star', 1, -3.4, .9, .4), ('anemone', 0, -4.4, -.8, .35), ('branch', 7, -5.2, 1.7, .5), ('star', 6, -5.6, -.3, .5), ('clam', 2, -6.6, .9, .35)): W.put(W.coral_mesh(kd, ci), G(x, y), (0, 0, x * 3), sc)
gm = B.mat('Gold', '#ffbf1f', .3, emit=.28); rc = random.Random(4)
for k in range(34): x, y = rc.uniform(-5.5, -.7), rc.gauss(-.1, .85); T.cyl(f'loot{k}', .07, .07, .024, G(x, y, .02), gm, seg=12, rot=(rc.uniform(-.25, .25), rc.uniform(-.25, .25), 0))
st = K.shovel('stk', '#19c8c0', 1.2); st.location = G(-.75, -1.62, -.12); st.rotation_euler = (rad(10), rad(-14), rad(40)); c2 = K.chalice('cup2', .9); c2.location = G(-1.45, .28, .10); c2.rotation_euler = (rad(82), 0, rad(50))
cam = T.camera((0, CY, 2), (10, CY, 2), 28); K.cam_keys(cam, path, FRAMES); B.finish(); A.linear([cp, sh])
print('build', time.time() - t0)
if os.environ.get('RTHREADS'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['RTHREADS'])
A.lean_paths(s, 1)
A.render_block(s, mode, KEYF, __file__); print('total', time.time() - t0)
