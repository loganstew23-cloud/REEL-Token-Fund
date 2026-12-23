"""SHOT 13 (F46): The@4 sun@6 came@10 up@13 and@20 there@21 it@23 was@25 back@34 at@36 my@38 feet.@40
Tower top. We sit side by side while the sun comes up out of the water. My shadow looks at the light, at me, takes off its hat and puts it down, lies back on the warm steel, goes flat and slides to my feet:
an ordinary long shadow again. I get up, look down at it, raise a hand: it raises the same hand.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, world as W, kit_q4 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 46; KEYF = dict(a=13, b=29, c=46)
s = W.setup('sunrise', spp, pct); T.anim_setup(F); Q.bridge(F); print('dry road slots', Q.dry_road()); Q.dress_top(F); Z = W.TOP.z
for o in list(bpy.data.objects):                                         # one chain span is gone: my shadow will lie there
    if (o.name.split('.')[0] == 'ch' and .9 < o.data.splines[0].points[0].co.x < 3.1) or (o.name.startswith('Q3_stump') and 2.9 < o.location.x < 3.1): bpy.data.objects.remove(o)
for f, n, l in ((1, .96, 1), (4, .85, 1), (12, .32, .9), (20, 0, .7), (F + 2, 0, .5)): W.state(f, night=n, lit=l)
# ---- camera: behind us, one slow rise
def path(f): t = W.sm(4, 42, f) * .9 + .1 * (f - 1) / (F - 1); return Vector((1.15, -145.7, Z + 2.25)).lerp(Vector((1.75, -145.0, Z + 3.9)), t), Vector((1.62, -151.6, Z + .95)).lerp(Vector((2.12, -151.2, Z + 1.62)), t), 28.5 + t
# ---- the sun: a big disc out of the bay, left of my head
C = Vector((1.3, -144.3, Z + 3)); D = 3000; AZ = math.radians(8)
def sunpos(e): return C + Vector((math.sin(AZ) * D, -math.cos(AZ) * D, 0)) + Vector((0, 0, D * math.tan(math.radians(e))))
su = W.S.sun(sunpos(-6), 215, C); W.H['sunball'].data.materials.clear(); W.H['sunball'].data.materials.append(B.glow('SunQ', '#ffe48a', 1.7))
for f, e in ((-1, -8.2), (5, -7.2), (13, -1.5), (24, 2.6), (F + 2, 4.6)): Q.kl(su, f, sunpos(e))
# ---- me
m = W.me(); W.no_shadow(m); U = m.U; SM = Q.SEAT_ME; X, Yf = 2.52, -151.22
sit = lambda f, rz=0, expr=None, **k: (m.sit_at(SM, rz, 'sit', f, expr, **dict(dict(ll=(88, -4), rl=(88, -4), lk=80, rk=80, la=(34, -9), ra=(34, -9), le=22, re=22), **k)))
sit(1, body=(12, 0, 0), head=(12, 0, 0), expr='worried'); sit(6, body=(12, 0, 0), head=(6, 6, 0)); sit(12, body=(6, 0, 0), head=(-6, 5, 0), expr='open'); sit(18, body=(2, 0, 0), head=(-8, 4, 3), expr='smile')
sit(22, body=(2, -8, 0), head=(0, -56, 0)); sit(26, body=(2, -16, 0), head=(2, -66, 0)); sit(28, body=(2, -24, 0), head=(8, -72, 0), expr='open')
pl = lambda f, x, y, rz, expr=None, **k: A.plant(m, f, (x, y, Z), rz, 'stand', expr, **k)
pl(30.5, 2.40, -151.30, -80, ll=(106, 4), rl=(104, 4), lk=126, rk=124, body=(20, 0, 0), la=(30, 24), ra=(30, 24), le=30, re=30, head=(6, -34, 0))
pl(33, 2.44, -151.26, -125, ll=(84, 6), rl=(78, 6), lk=112, rk=106, body=(28, 0, 0), la=(40, 26), ra=(36, 26), le=36, re=36, head=(8, -24, 0))
pl(36, 2.50, Yf, -160, ll=(30, 5), rl=(26, 5), lk=44, rk=40, body=(14, 0, 0), la=(12, 26), ra=(12, 26), le=26, re=26, head=(18, -8, 0))
pl(38.5, X, Yf, -172, ll=(0, 4), rl=(0, 4), la=(2, 14), ra=(2, 14), head=(24, 0, 0)); pl(41, X, Yf, -172, ll=(0, 4), rl=(0, 4), la=(2, 12), ra=(2, 12), head=(24, 0, 0), expr='smile')
UP = lambda o: dict(la=(2, 12), ra=(6, o), re=14, ll=(0, 4), rl=(0, 4))
pl(43.5, X, Yf, -172, head=(4, 0, 4), body=(0, 0, 3), **UP(166)); pl(45, X, Yf, -172, head=(2, 0, 5), body=(0, 0, 3), **UP(152)); pl(47, X, Yf, -172, head=(2, 0, 5), body=(0, 0, 3), **UP(164)); m.face(43, 'grin')
m.gaze(1, 0, -.3); m.gaze(12, 0, .2); m.gaze(20, -.8, 0); m.gaze(30, -.6, -.5); m.gaze(38, 0, -.8); m.gaze(43, 0, -.7)
# ---- the shadow: sits, hat off, leans back, lies down, goes flat, slides to my feet
c = W.shade(hair='#101011'); W.no_shadow(c); Q.joints(c, 35, 38.5); SS = Q.SEAT_SHADE; O = (0, 0, 0)
sh = lambda f, **k: Q.kp(c, f, O, 0, 'stand', **k)
SIT = dict(ll=(88, 9), rl=(90, 9), lk=78, rk=84); ARM = dict(la=(-32, 26), ra=(-34, 26), le=6, re=6)
sh(1, body=(-10, 0, 0), head=(6, 0, 0), **SIT, **ARM); sh(8, body=(-10, 0, 0), head=(4, 4, 3), **dict(SIT, lk=62, rk=92), **ARM); sh(14, body=(-12, 0, 0), head=(-4, 4, 0), **dict(SIT, lk=90, rk=64), **ARM); sh(18.5, body=(-10, 0, 0), head=(-8, 4, 0), **SIT, **ARM)
sh(21, body=(-6, 6, 0), head=(0, 52, 6), **SIT, **ARM); HL = (1.55, -.25, 3.42)
kH = dict(ra=(-34, 26), re=6); sh(22.6, body=(-4, 4, 0), head=(4, 40, 0), L=HL, pl=(1, .2, -.3), **SIT, **kH); sh(24, body=(-2, 6, 0), head=(2, 40, 0), L=(2.4, -.6, 3.5), pl=(1, .2, -.4), **SIT, **kH)
HATP = Vector((1.60, -151.28, Z + .012)); sh(26, body=(4, 10, 6), head=(12, 44, 0), L=(2.2, -.45, .55), pl=(1, .5, 0), **SIT, **kH); sh(27.2, body=(0, 4, 0), head=(0, 26, 0), la=(-20, 26), le=10, **SIT, **kH)
for f, k in ((29, .25), (31, .68), (33.4, 1)): sh(f, body=(-6 * (1 - k), 0, 0), head=(14 * (1 - k), 8 * (1 - k), 0), ll=(88 * (1 - k), 9 - 5 * k), rl=(90 * (1 - k), 9 - 5 * k), lk=78 * (1 - k), rk=84 * (1 - k), la=(-30 + 28 * k, 26), ra=(-34 + 30 * k, 26), le=8, re=8)
sh(38.5, ll=(0, 4), rl=(0, 4), la=(2, 14), ra=(2, 14)); sh(41, ll=(0, 4), rl=(0, 4), la=(2, 12), ra=(2, 12))
for f, o in ((43.5, 166), (45, 152), (47, 164)): sh(f, ll=(0, 4), rl=(0, 4), ra=(2, 12), la=(4, o), le=14, body=(0, 0, 3), head=(0, 0, 5))      # my right hand = its hand on the same side
def rig(f, px, py, pz, tilt, rz=0, th=1.0, sz=1.0):
    q = Q.Matrix.Rotation(math.radians(rz), 3, 'Z') @ Vector((0, math.sin(math.radians(tilt)), math.cos(math.radians(tilt)))) * 2 * U * sz; W.lay(c, f, Vector((px, py, pz)) - q, rz, tilt, th, sz)
for f in (1, 28): rig(f, SS.x, SS.y, Z + .49 * U, 0)
f = 28.5
while f <= 33.5: k = W.sm(28, 33.4, f); rig(f, SS.x, SS.y + .56 * k, Z + .50 * U, 90 * k); f += .5
S2 = 1.42; RZs = 8
for f, k in ((34.5, .10), (36, .42), (38, .86), (39.5, 1.03), (40.5, 1.0), (48, 1.0)):
    th = [1, .30, .06, .012, .010, .010][[34.5, 36, 38, 39.5, 40.5, 48].index(f)]; z_ = 1 + (S2 - 1) * k; e = Q.Matrix.Rotation(math.radians(RZs * k), 3, 'Z') @ Vector((0, 2 * U * z_, 0)); feet = Vector((SS.x, SS.y + .56 - 2 * U, 0)).lerp(Vector((X, Yf + .06, 0)), k)
    rig(f, feet.x + e.x, feet.y + e.y, Z + .5 * U * th * z_ + .008, 90, RZs * k, th, z_)
for f, v in ((1, 1), (33, 1), (39, 0)): W.rim(c, f, v)
# ---- its hat: from the head into the hand onto the steel (a second, equal hat takes over)
s.frame_set(22); h = Q.hat('HatDown', c.hr, 'ink', '#ff4f3c', .5); Q.ks(c.hat, 1, 1); Q.ks(c.hat, 22.5, 1); Q.ks(c.hat, 23, .001); Q.ks(h, 1, .001); Q.ks(h, 22.5, .001); Q.ks(h, 23, 1)
def hp(f):
    if f <= 23: return c.hat.matrix_world.translation.copy(), [math.degrees(v) for v in c.hat.matrix_world.to_euler()]
    q = Q.hand(c, 'L') + Vector((-.16 * (1 - W.sm(23, 26, f)), -.05, .04)); k = W.sm(24.8, 26.2, f); k0 = W.sm(23, 23.8, f); q = q0.lerp(q, k0); return q.lerp(HATP, k), [0, 12 * k0 * (1 - k), 0]
q0 = hp(23)[0]; Q.follow(h, 22, 27, hp); Q.kl(h, 48, HATP, (0, 0, 0))
# ---- light on our backs and my face, foreground
W.face_light((1.1, -147.4, Z + 2.2), 300, '#ffd8b0', .6)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
for m_ in W.bpy.data.materials:                                       # low sun made white glare patches on hair and roofs
    if m_.name.startswith(('hair', 'Tile')) and m_.node_tree.nodes.get('Principled BSDF'): p_ = m_.node_tree.nodes['Principled BSDF']; p_.inputs['Roughness'].default_value = .95; p_.inputs['Specular IOR Level'].default_value = .08
W.finish(); A.render_block(s, mode, KEYF, __file__)
