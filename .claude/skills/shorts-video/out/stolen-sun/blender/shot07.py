"""SHOT 07 (F48): Two@4 giants@7 were guarding@14 the gate.@20 Luckily,@28 they were both@39 snoring.@42
Two giants asleep left and right of the gate. I tiptoe toward the keyhole. They breathe IN (f8-16): snow, scarf and I are sucked toward them on my heels. OUT (f17-26): lips flap, I am blown back. IN again (f30-37): I run for the lens and go backwards. OUT (f38-46): I fly past belly first and land in front of the camera.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, kit_q2 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 48; KEYF = dict(a=5, b=22, c=46); rad = math.radians
s = W.setup('castle', spp, pct); T.anim_setup(F); Q.courtyard(); W.cloudland(near=(-14, 14, 26, 64), fine=.7, seed=4); W.aurora(F)
C0, C1 = Vector((1.7, 29.4, 1.75)), Vector((.95, 33.4, 2.0))
def path(f): t = (f - 1) / (F - 1); t = .5 * T.ease(t) + .5 * t; c = C0.lerp(C1, t); p = rad(13.0 - 1.2 * t); y = rad(-1.6 + .8 * t); return c, c + Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p))) * 40, 23
Q.castle(F, C1, wisps=True); Q.clear([(-36, 36, 68, 132), (-4.8, 4.8, 20, 72)]); W.H['keep'] = 1
for x, y, sz, k, rz in ((9.6, 58, 3.6, 1, 24), (-12.2, 63, 4.0, 5, -18)): Q.toy_block((x, y, W.cz(x, y) + sz * .46), sz, k, (0, 0, rz))
# ---- the snore: b(f) for both guards, the right one half a beat late
G = [Q.Guard(0), Q.Guard(1)]
CYC = ((-3, 1, 0), (1, .9, 0), (6.5, .95, 0), (8, .5, 0), (12, -.6, 0), (16.2, -1, 0), (17.2, -.7, 0), (18, .1, 1), (26, 1, 0), (29, .95, 0), (30.4, .4, 0), (34, -.7, 0), (37.2, -1, 0), (38.2, -.6, 0), (39, .1, 1), (47, 1, 0), (52, 1, 0))
def bval(f):
    for (f0, b0, _), (f1, b1, _) in zip(CYC, CYC[1:]):
        if f0 <= f <= f1: return b0 + (b1 - b0) * T.ease((f - f0) / (f1 - f0))
    return 1.0
for i, g in enumerate(G):
    fs = sorted({-1, 1, 4, 7, 8, 10, 12, 14, 16, 17, 28, 30, 32, 34, 36, 37.4, 38, 49, 52} | {18 + .5 * k for k in range(18)} | {39 + .5 * k for k in range(19)})
    for f in fs:
        out = 17.6 < f < 26.6 or 38.6 < f < 48.4; k = int(round(f * 2)); fl = ((.95, .55, .10)[(k + i) % 3] * (1 - .45 * ((f - 18) / 9 if f < 27 else (f - 39) / 10))) if out else 0.0; b = bval(f - .5 * i); sw = 0
        g.breath(f, max(b, .02) if out else b, fl, bub=None if i == 0 else .02, sway=sw)
# ---- wind you can see: snow, streaks, frosty breath
MID = Vector((0, 92, 20)); r = random.Random(3); SC = ((1, 1.0), (8, 1.02), (12, .90), (16.4, .74), (18, .78), (22, 1.04), (26, 1.16), (30, 1.17), (34, .95), (37.4, .78), (39, .84), (43, 1.10), (47, 1.22), (51, 1.24))
for k in range(5):
    pts = [(r.uniform(-15, 15), r.uniform(48, 82), r.uniform(.3, 17)) for _ in range(95)]
    o = W.put(W.join([T.sphere('fl', r.uniform(.022, .055), Vector(p) - MID, B.glow('SnowDot', '#e6f4ff', 1.0), scale=(1, 1.9, 1), seg=8, ring=6) for p in pts], f'Wind{k}'), MID); o.visible_shadow = False
    for f, v in SC: q = 1 + (v - 1) * (.8 + .12 * k); o.scale = (q,) * 3; o.keyframe_insert('scale', frame=f)
g_ = W.mk('WindLine_'); em = g_.N.new('ShaderNodeEmission'); tr = g_.N.new('ShaderNodeBsdfTransparent'); mx = g_.N.new('ShaderNodeMixShader'); em.inputs['Color'].default_value = (*B.lin('#eaf8ff'), 1); em.inputs['Strength'].default_value = .95 * T.gain(); mx.inputs[0].default_value = .55; g_.L.new(tr.outputs[0], mx.inputs[1]); g_.L.new(em.outputs[0], mx.inputs[2]); g_.L.new(mx.outputs[0], g_.N['Material Output'].inputs['Surface'])
def streak(k, f0, inward, x, z, L=9.0):
    """One curved wind line that shoots from the lens to a mouth (inward) or back."""
    m = G[0 if x < 0 else 1]; A_, B_ = Vector((x * .5, 36.5, z)), Vector((m.x * .82, 82, 17)); P = (A_, B_) if inward else (B_, Vector((x * .30, 38.5, .35 + z * .12))); n = 15; bm = W.bmesh.new(); curl = r.uniform(.12, .32) * r.choice((-1, 1)); rows = []
    for i in range(n + 1): t = i / n; w = .085 * math.sin(math.pi * t) ** .6 + .004; c = Vector((math.sin(t * 5.2) * curl, (t - .5) * L, math.cos(t * 4.1) * curl * .6)); rows.append([bm.verts.new(c + Vector((math.cos(q) * w, 0, math.sin(q) * w))) for q in [math.tau * j / 6 for j in range(6)]])
    for p, q in zip(rows, rows[1:]): [bm.faces.new((p[j], p[(j + 1) % 6], q[(j + 1) % 6], q[j])) for j in range(6)]
    o = T.mesh_obj('streak', bm, g_.m, smooth=True); o.visible_shadow = False; d = P[1] - P[0]; o.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    for f, t, z_ in ((1, 0, .001), (f0, 0, .001), (f0 + 1, .10, 1), (f0 + 3.4, .55, 1), (f0 + 4.8, .80, .001)) if inward else ((1, .44, .001), (f0 + .6, .44, .001), (f0 + 1.8, .56, 1), (f0 + 4.2, .84, 1), (f0 + 5.4, .94, .001)): o.location = P[0].lerp(P[1], t); o.scale = (max(z_, .001), z_, max(z_, .001)); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
for base, inw in ((8.4, True), (30.6, True), (17.6, False), (38.6, False)):
    for k in range(11): streak(k, base + k * .52, inw, r.choice((-1, 1)) * r.uniform(1.5, 8), r.uniform(.5, 5.5), r.uniform(5, 10))
Pm = W.mk('Breath_'); Pm.p.inputs['Base Color'].default_value = (*B.lin('#dcd6ff'), 1); Pm.p.inputs['Roughness'].default_value = 1; Pm.p.inputs['Emission Color'].default_value = (*B.lin('#cfe0ff'), 1); Pm.p.inputs['Emission Strength'].default_value = .10 * T.gain(); lw = Pm.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; Pm.L.new(Pm.rng(lw.outputs['Facing'], .95, .35, 0, .42), Pm.p.inputs['Alpha'])
for i, g in enumerate(G):
    for f0 in (18.0, 39.0):
        M0 = g.mouth(f0 + 1) + Vector((0, -4.5, -3.5))
        for k in range(7):
            q = W.put(W.puff(k, Pm.m), M0, (0, 0, k)); q.visible_shadow = False; fs = f0 + k * .95 + .4 * i; D = Vector((-g.sg * r.uniform(-1, 9), -r.uniform(16, 28), -r.uniform(9, 13)))
            for f, t, z in ((1, 0, .001), (fs, 0, .001), (fs + .8, .14, .8), (fs + 3, .60, 1.9), (fs + 6, 1.0, 2.6), (fs + 7.5, 1.1, .001)): q.location = M0 + D * t; q.scale = (z,) * 3; q.keyframe_insert('location', frame=f); q.keyframe_insert('scale', frame=f)
# ---- me
m = Q.me(); X = -.50; Y_ = lambda y: 36.0 + (y - 36.2) * .86; gz = lambda y: W.cz(X, y) + .02; NO = 180
def st(f, y, rz, ex=None, z=0.0, x=X, free=False, wv=(0, 0, 4), hr=0.0, **k): y = Y_(y); x += .52 * W.sm(18, 27, f); Q.act(m, f, (x, y, gz(y) + z), rz, ex, 'stand', free=free, **k); Q.wave(m, f, wv[0], wv[1], wv[2], f * 1.3); Q.hair(m, f, hr)
SN = lambda sg: dict(la=(62 + 8 * sg, 10), ra=(62 - 8 * sg, 10), le=96, re=96, ll=(54 if sg > 0 else -4, 0), rl=(54 if sg < 0 else -4, 0), lk=88 if sg > 0 else 14, rk=88 if sg < 0 else 14, body=(12, 0, 0))           # sneaking paws
SH = dict(la=(10, 10), le=20, ra=(76, -34, 0), re=128)                    # finger on the lips
st(1, 36.2, 14, 'flat', head=(4, -6, 0), body=(6, 0, 0), **SH); st(3.4, 36.2, 14, None, head=(8, -6, 4), body=(9, 0, 0), **SH)
st(5, 36.5, 120, 'flat', head=(-4, 40, 0), **SN(1)); st(6.4, 37.0, NO, None, head=(-10, 0, 0), **SN(-1)); st(7.8, 37.6, NO, None, head=(-12, 0, 0), **SN(1)); st(9, 38.1, NO, None, head=(-10, 0, 0), wv=(30, 0, 8), hr=20, **SN(-1))
LB = lambda q: dict(body=(-24 - q, 0, 0), ll=(34 + q * .4, 5), rl=(30 + q * .4, 5), lk=4, rk=4)                                                                    # sucked in: heels dig, leaning back
st(10.4, 38.8, NO, 'shock', head=(0, 0, 0), wv=(72, 0, 12), hr=60, la=(70, 50), ra=(110, 40), le=10, re=10, **LB(0)); st(12, 40.0, NO - 12, None, head=(-4, -60, 0), wv=(88, 0, 16), hr=80, la=(130, 40), ra=(50, 60), le=10, re=10, **LB(4))
st(13.6, 41.5, NO - 26, 'scream', head=(-4, -100, 0), wv=(86, 0, 16), hr=84, la=(60, 60), ra=(140, 40), le=10, re=10, **LB(6)); st(15.2, 42.9, NO - 26, None, head=(-4, -104, 0), wv=(90, 0, 14), hr=84, la=(140, 36), ra=(60, 60), le=10, re=10, **LB(4)); st(16.6, 43.6, NO - 16, None, head=(0, -60, 0), wv=(60, 0, 10), hr=50, la=(80, 40), ra=(90, 40), le=20, re=20, **LB(-8))
WL = lambda q: dict(body=(34 + q, 0, 0), ll=(-22, 6), rl=(16, 6), lk=20, rk=46, la=(96, -20), ra=(104, -14), le=84, re=70)                                          # blown out: arms before the face, shoes slide back
st(18, 43.3, NO, 'strain', head=(10, 0, 0), wv=(-60, 0, 10), hr=-40, **WL(-8)); st(19.6, 42.2, NO, None, head=(12, 0, 0), wv=(-124, -60, 18), hr=-70, **WL(4)); st(21.4, 40.9, NO + 6, None, head=(8, 0, 0), wv=(-136, -50, 20), hr=-74, **WL(8)); st(23.2, 39.4, NO - 6, None, head=(10, 0, 0), wv=(-126, -64, 20), hr=-74, **WL(6)); st(25, 38.2, NO, None, head=(6, 0, 0), wv=(-110, -40, 16), hr=-60, **WL(-4))
ND = dict(la=(2, 10), ra=(2, 10), le=6, re=6)
st(26.8, 37.8, 90, 'flat', head=(0, 0, 0), wv=(-60, 0, 8), hr=-46, body=(2, 0, 0), **ND); st(28.2, 37.7, 8, 'flat', head=(4, -8, 0), wv=(6, 0, 6), hr=-44, **ND); st(29.8, 37.7, 8, None, head=(8, -8, 8), wv=(0, 0, 4), hr=-44, **ND)      # deadpan, hair on end
for k in range(9):                                                       # running for the lens, going backwards
    f = 31 + k * .85; sg = (1, -1)[k % 2]; t = k / 8; st(f, 37.7 + 5.4 * T.ease(t * .9 + .05), 6, 'scream' if k == 1 else 'shock' if k == 0 else None, head=(-12, -6, 0), wv=(-30 - 96 * min(1, k / 2), 0, 16), hr=-40 - 40 * min(1, k / 3), z=.02, la=(96 + 26 * sg, 6), ra=(96 - 26 * sg, 6), le=16, re=16, ll=(62 * sg if sg > 0 else -40, 0), rl=(-62 * sg if sg < 0 else -40, 0), lk=60 if sg > 0 else 84, rk=60 if sg < 0 else 84, body=(24, 6 * sg, 0))
U = m.U
def fly(f, y, z, lean, ex=None, hr=70, wv=(60, 0, 20), rz=4, x=X, **k): Q.act(m, f, (x, y, gz(y) + z - 2.0 * U), rz, ex, 'stand', free=True, **{**dict(la=(150, 30), ra=(150, 30), le=10, re=10, ll=(-8, 8), rl=(4, 8), lk=20, rk=30, body=(lean, 0, 0), head=(-lean * .80, -4, 0)), **k}); Q.wave(m, f, *wv, f * 1.7); Q.hair(m, f, hr)
fly(39.4, 41.6, 1.05, 48, 'scream', hr=20, wv=(20, 0, 16), x=.0); fly(41, 41.0, 1.50, 76, None, la=(120, 60), ra=(160, 40), x=.06); fly(42.6, 40.1, 1.15, 86, None, la=(160, 40), ra=(120, 60), ll=(10, 8), rl=(-10, 8), x=.14); fly(43.8, 39.2, .56 * U + .02, 88, 'strain', la=(150, 34), ra=(150, 34), ll=(-16, 10), rl=(-22, 10), x=.20)
EL = dict(la=(2, 138), ra=(2, 128), le=6, re=16, ll=(0, 10), rl=(0, 10))                                # belly on the ice, chin up, deadpan
fly(45, 38.75, .52 * U, 88, 'flat', hr=52, wv=(40, 30, 8), lk=40, rk=8, head=(-66, -6, 0), x=.22, **EL); fly(46.6, 38.6, .52 * U, 88, None, hr=48, wv=(36, 30, 6), lk=8, rk=50, head=(-70, -6, 7), x=.25, **EL); fly(51, 38.58, .52 * U, 88, None, hr=48, wv=(36, 30, 6), lk=40, rk=8, head=(-68, -6, 8), x=.25, **EL)
# ---- light
K_ = Q.fill('KeyWarm', (1.6, 33, 3.6), 240, '#ffd2a0', .8)
for f, y in ((1, 33.0), (16, 37.0), (28, 34.0), (37, 37.5), (48, 35.6)): K_.location.y = y; K_.keyframe_insert('location', frame=f)
for g in G: Q.fill(f'gf{g.i}', (g.x * .62, 78, 25), 8500, '#ffcf9a', 4); Q.fill(f'gr{g.i}', (g.x * 1.7, 78, 36), 12000, '#7f8cff', 5)
cam = T.camera(*path(1)[:2], 23)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
