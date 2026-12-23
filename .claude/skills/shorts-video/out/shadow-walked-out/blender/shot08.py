"""SHOT 08 (30.13-34.29 s, F50): Then@4 noodles@7 with@11 friends@13 at@22 a@23 place@25 I've@28 been@29 meaning@32 to@35 try@37 for@40 years.@42
Noodle bar in the rain: my shadow slurps noodles, tells a story and laughs with five other shadows (top hat, bun, cap, a small one, a cat); the camera pulls back out through the opening to me, wet and alone at the glass; @42 my breath fogs the pane.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 50; KEYF = dict(a=8, b=20, c=49)
s = W.setup('night', spp, pct); T.anim_setup(F); Q.noodle_bar(F)
# ---- the street round the bar
T.box('road', (40, 26, .2), (0, -10, -.1), W.wet_road(1.0))
for x, k, fl in ((-5.9, 2, 4), (5.9, 7, 3)): e = W.shophouse(x, .4, -1, 7.0, 8.0, fl, k); e.rotation_euler = (0, 0, 0)
e = W.shophouse(0, 3.9, -1, 7.0, 6.0, 4, 5, False); e.rotation_euler = (0, 0, 0); W.neon('bowl', (.55, -.62, 3.72), 1.35, '#ff4f9a', (0, 0, 0), '#ffe9a0', power=60)
W.lanterns((-2.7, -.98, 2.80), (2.7, -.98, 2.80), 7, .10, ('#ff4a34', '#ff6a3c'), .82); W.potplant(-2.35, -.75, 0, 1.0, 0); W.potplant(2.05, -1.0, 0, 1.25, 2); W.scooter(-1.75, -2.35, 0, 62, '#33c6c0')
W.B.glow('RainRing', '#8fa8e8', .42)
dry = lambda x, y: y > -.95 and abs(x) < 2.9
W.rain(F, (-5, 5, -1.9, 3), dry, 330, 11.0); Q.drips(-2.6, 2.6, -.93, 2.62, F, 20)
for v in W._P['P_rring'].vertices: v.co *= 1 if v.co.length > .93 else .955 / .86       # thinner drop rings
# ---- camera: inside with the friends, one slow pull back through the opening
def path(f): t = W.sm(1, 41, f) * .95 + (f - 1) / (F - 1) * .05; return Vector((.58, .12, 1.46)).lerp(Vector((.78, -3.55, 1.52)), t), Vector((.26, 2.2, 1.12)).lerp(Vector((-.22, .4, 1.20)), t), 25 + 1.5 * t
# ---- six shadows round the table
Wd = W.wood()
def sticks(c): e = B.empty('Stk', (0, 0, -.95 * c.U), c.el['R']); [setattr(T.tube('st', [(dx, 0, .05), (dx * .3, 0, -.24)], .007, W.M('Stick', '#ffd070', .5)), 'parent', e) for dx in (-.025, .025)]
def strand(c, keys):
    """Noodles that hang from the mouth: keys = [(f, length 0..1)]."""
    e = B.empty('Str', (0, -c.hr - .02, c.hh / 2 - .18 * c.U), c.neck); q = [T.tube('sr', [(dx, .004 * math.sin(j + dx * 90), -.055 * j) for j in range(7)], .0075, W.two('Noodle', '#ffd978', '#ffc24a', 30, .6)) for dx in (-.03, -.01, .012, .032)]; [setattr(o, 'parent', e) for o in q]
    for f, v in keys: e.scale = (1, 1, max(.001, v)) if v > .02 else (.001,) * 3; e.keyframe_insert('scale', frame=f)
def stool(x, y, z=.52): W.put(W._once('P_stool', lambda: [T.cyl('s', .20, .20, .06, (0, 0, -.03), W.M('BarRed', '#e8483c', .5), seg=24), T.cyl('s2', .035, .035, .5, (0, 0, -.30), Wd, seg=10), T.cyl('s3', .16, .16, .03, (0, 0, -.42 + .02), Wd, seg=20)]), (x, y, z))
TZ = .80; cast = []
def sit(name, x, y, rz, z=.52, bw=None, bc='#e8483c', **kw):
    c = W.shade(name, **kw); stool(x, y, z); bx, by = bw or (x, y - .52); Q.bowl(bx, by, TZ, bc, F, True, 1.0, len(cast)); cast.append(c); return c, (lambda f, **k: c.sit_at((x, y, z), rz, 'sit', f, **dict(dict(ll=(84, 8), rl=(84, 8), lk=84, rk=84), **k)))
h, H = sit('hero', .36, 2.14, 0, bc='#33a6e0'); t, Tp = sit('tall', -.66, 2.16, 8, rim_='#ffd27a', hat=('top', '#101010'), h=1.66); b, Bn = sit('bun', 1.36, 2.14, -8, rim_='#ff9ad8', hat=None, hair='#101011', hair_style='bun', h=1.54, bc='#ffb02e')
c, Cp = sit('cap', -1.42, 1.42, 70, bw=(-.92, 1.45), rim_='#a8ffb8', hat=('cap', '#101010'), h=1.60, bc='#5fc08a'); k, Sm = sit('small', 2.0, 1.42, -72, z=.70, bw=(1.62, 1.42), rim_='#ffb08a', hat=('beanie', '#101010'), h=1.0)
cat = Q.shadow_cat((-.24, 1.36, TZ), 78, t.rimmat, F); Q.bowl(.02, 1.32, TZ, '#ff8ac0', F, False, .62)
sticks(h); sticks(t); sticks(c)
dip = dict(ra=(46, -12), re=52, la=(44, 4), le=46); lift = dict(ra=(62, -16), re=112, la=(44, 4), le=46)
def eat(P, f0, f1, ph=0, per=8):
    f = f0 + ph
    while f <= f1 - 4: P(f, head=(20, 0, 0), body=(10, 0, 0), **dip); P(f + 2, head=(10, 0, 0), body=(8, 0, 0), **lift); P(f + 5, head=(-8, 0, 3), body=(0, 0, 0), **lift); f += per
def laugh(P, f0, f1, slap=(), side=1, back=-14):
    f = f0; i = 0
    while f <= f1:
        u = 1 if i % 2 else -1; sl = any(abs(f - q) < .8 for q in slap); up = any(0 < q - f < 2.2 for q in slap)
        arm = dict(ra=(58, 4), re=12) if sl else dict(ra=(128, 16), re=20) if up else dict(ra=(44, 14), re=60)
        P(f, body=(back * .5 + 5 * u, 0, 5 * side), head=(back + 6 * u, 0, 7 * u), la=(40, 24 + 3 * u), le=70, **arm); f += 1.5; i += 1
# hero: slurps, tells a story with big arms, laughs, throws its arms round its neighbours
H(1, head=(18, 0, 0), body=(10, 0, 0), **dip); H(4, head=(6, 0, 0), body=(6, 0, 0), **lift); H(7, head=(-2, 0, 0), body=(0, 0, 0), **lift); H(10, head=(-4, 0, 0), body=(-3, 0, 0), **lift); strand(h, ((1, 0), (3, .1), (4, 1), (7, .95), (10, .05), (11, 0), (60, 0)))
H(13, head=(0, 24, 0), body=(4, 0, 0), la=(60, 74), ra=(60, 74), le=30, re=30); H(16, head=(-6, -24, 6), body=(-6, 0, 4), la=(40, 122), ra=(70, 60), le=20, re=40); H(19, head=(-6, 20, -6), body=(-6, 0, -4), la=(70, 60), ra=(40, 122), le=40, re=20)
laugh(H, 22, 34, (25, 28), 1, -3); H(37, head=(4, 20, 0), body=(2, 0, 0), la=(20, 70), ra=(20, 70), le=20, re=20)
for f in range(40, 56, 2): u = 1 if (f // 2) % 2 else -1; H(f, head=(3 + 5 * u, 0, 8 * u), body=(-5 + 3 * u, 0, 3 * u), la=(8, 96), ra=(8, 96), le=8, re=8)
eat(Tp, -2, 12); laugh(Tp, 14, 55, (17, 20, 32, 46), 1); eat(Bn, 1, 14, 1); laugh(Bn, 15, 55, (30, 44), -1); eat(Cp, 0, 16, 2); laugh(Cp, 18, 55, (22, 38), 1, -10); laugh(Sm, 1, 55, (6, 9, 19, 34, 49), -1, -10)
strand(t, ((-2, 0), (0, 1), (4, .1), (5, 0), (7, .9), (11, .1), (12, 0)))
# ---- the cook tosses noodles
q = W.folk(5, h=1.72); hatW = W.M('CookHat', '#fffaf0', .8); T.cyl('ch', q.hr * 1.1, q.hr * 1.1, .10, (0, 0, q.hh + .06), hatW, seg=28).parent = q.head; T.sphere('ch2', q.hr * 1.25, (0, 0, q.hh + .20), hatW, (1, 1, .62), 24, 14).parent = q.head
wok = B.empty('Wok', (1.0, 2.95, 1.24)); T.cyl('wk', .07, .21, .11, (0, 0, 0), W.M('WokI', '#4a3a5a', .3, .7), seg=30).parent = wok; T.tube('wh', [(0, .18, .03), (0, .42, .06)], .018, Wd).parent = wok; [T.sphere('fl', .05, (.05 * d, -.02, -.10), B.glow('Flame', '#ff8a2a', 2.0), (1, 1, 1.4), 12, 8).__setattr__('parent', wok) for d in (-2, 0, 2)]
nd = W.put(W.join([T.tube('tn', [(.10 * math.cos(j * .9 + p), .10 * math.sin(j * .9 + p), .02 * math.sin(j * 2 + p)) for j in range(8)], .011, W.two('Noodle', '#ffd978', '#ffc24a', 30, .6)) for p in range(6)], 'TossM'), (0, 0, .06), parent=wok)
for f in range(-3, F + 6, 8):
    q.at(f, (1.0, 3.42, .22), 0, 'stand', la=(40, 18), le=50, ra=(56, -4), re=26, head=(8, 0, 0)); q.at(f + 3, pose='stand', la=(40, 18), le=50, ra=(72, -4), re=34, head=(-6, 0, 0)); q.at(f + 6, pose='stand', la=(40, 18), le=50, ra=(56, -4), re=26, head=(6, 0, 0))
    for d, z, r_ in ((0, .05, 0), (2.5, .10, 0), (4.5, .52, 2.4), (6.8, .06, 4.8)): nd.location = (0, 0, z); nd.rotation_euler = (r_, 0, 0); nd.keyframe_insert('location', frame=f + d); nd.keyframe_insert('rotation_euler', frame=f + d)
    for d, x_ in ((0, 0), (2.5, -.25), (5, .1)): wok.rotation_euler = (x_, 0, 0); wok.keyframe_insert('rotation_euler', frame=f + d)
q.face(1, 'smile'); Q.steam(1.0, 2.95, 1.34, F, 5, .8, .12, 9)
# ---- me: at the glass in the wet, alone
m = W.me(); W.no_shadow(m); P0 = (-.93, -.40, .08); RZ = 104
low = dict(la=(6, 8), ra=(6, 8), le=14, re=14)
A.plant(m, 1, P0, RZ, 'stand', 'worried', head=(0, 8, 0), body=(4, 0, 0), **low); A.plant(m, 20, P0, RZ, 'stand', None, head=(0, 10, 3), body=(5, 0, 0), **low); m.gaze(1, .5, 0); A.plant(m, 28, P0, RZ, 'stand', 'open', head=(-2, 6, 0), body=(7, 0, 0), **low)
A.plant(m, 33, P0, RZ, 'stand', 'smile', head=(-2, 4, 2), body=(6, 0, 0), **low); A.plant(m, 37, P0, RZ, 'stand', None, head=(-3, 2, 3), body=(5, 0, 0), ra=(6, 8), re=14, la=(34, 8), le=50)
up = dict(ra=(6, 8), re=14); A.plant(m, 40, P0, RZ, 'stand', 'ah', head=(-6, 4, 0), body=(4, 0, 0), la=(66, 6), le=56, **up); A.plant(m, 42, P0, RZ, 'stand', None, head=(4, 8, 0), body=(9, 0, 0), la=(70, 6), le=54, **up)
A.plant(m, 44.5, P0, RZ, 'stand', 'worried', head=(3, 6, 5), body=(6, 0, 0), la=(72, 6), le=54, **up); A.plant(m, 50, P0, RZ, 'stand', None, head=(6, -10, 8), body=(6, 0, 0), la=(56, 6), le=46, **up); A.plant(m, 55, P0, RZ, 'stand', None, head=(8, -12, 9), body=(6, 0, 0), la=(30, 6), le=30, **up); m.gaze(44, .7, .1)
Q.fog_spot(-.56, 1.46, ((1, 0), (40, 0), (43, 1), (47, .85), (56, .55)), r=.25)
for i in range(5):                                       # drops run off my hair and sleeves
    r = random.Random(i); o = W.put(W._P['P_drip'], (0, 0, -5)); o.visible_shadow = False; f = -r.uniform(0, 8); x, y = P0[0] + r.uniform(-.25, .25), P0[1] - r.uniform(.05, .28)
    while f < F + 4: [(setattr(o, 'location', (x, y, 1.52 - .05 * d * d)), o.keyframe_insert('location', frame=f + d)) for d in range(6)]; f += r.uniform(9, 13); o.location = (x, y, 1.52); o.keyframe_insert('location', frame=f - .1)
# ---- light: gold inside, blue outside
W.light('In', (.3, 1.0, 2.45), 120, '#ffc070', .4); W.light('In2', (1.7, 2.7, 2.3), 45, '#ff9a4a', .3); W.light('Spill', (.35, -.45, 2.25), 70, '#ffb060', .3); W.light('Blue', (1.4, -4.6, 3.6), 230, '#5a86ff', .8); W.face_light((.15, -1.9, 1.5), 60, '#ffd9b0')
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, k_, le = path(f); T.cam_key(cam, f, l, k_, lens=le)
W.finish(); A.linear(W.H.get('linear', [])); A.render_block(s, mode, KEYF, __file__)
