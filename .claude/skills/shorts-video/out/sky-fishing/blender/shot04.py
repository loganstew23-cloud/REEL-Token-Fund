"""SHOT 04 (F34): So@4 I@7 grabbed@8 it,@13 and@19 it@20 grabbed@22 me@26 back.@28
Same field. The hook has sunk a little; I jump and grab the 100, land, grin at it; the empty hook slides in behind me and takes the HOOD; the line goes tight, up I go, legs dangling, the field falls away. Camera rises with me and ends looking down.
usage: /opt/bpy/bin/python shot04.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q1 as Q, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 34; KEYF = dict(a=8, b=22, c=33); rad = math.radians
s = W.setup('field', spp, pct); sc = bpy.context.scene; T.anim_setup(F); W.field(F, clear=lambda x, y: abs(x) < (1.72 if -.9 < y < 1.5 and x > 0 else 1.45 if y > -1.5 else 2.1) or Q.in_pond(x, y, 1.4) or Q.in_meadow(x, y)); Q.from_above(F)
for n, e in (('WheatS', .10), ('WheatH', .20), ('WheatH2', .22), ('WheatG', .10)): p_ = B._M[n].node_tree.nodes['Principled BSDF']; p_.inputs['Emission Color'].default_value = p_.inputs['Base Color'].default_value; p_.inputs['Emission Strength'].default_value = e * T.gain()   # from above the stems go dark
P = Vector((.30, .75, 0)); RISE = 17.0; LAG = 21.6
def up(f): t = max(0.0, f - LAG) / (F - LAG); return RISE * t ** 1.55                                   # height of my feet after the tug
# ---- me: crouch, jump, grab with the LEFT fist, land, look at the note, tug, dangle
m = W.me(); U = m.U; k_ = T.sphere('HoodKnot', .17 * U, (0, -.02 * U, .02 * U), B._M['me_shirt'], (1.5, 1.25, .62), 20, 14); k_.parent = m.hood; T.cyl('HoodC', .34 * U, .13 * U, .62 * U, (0, .03 * U, -.30 * U), B._M['me_shirt'], seg=20).parent = m.hood; L_ = dict(la=(168, 4), le=0)
A.plant(m, -2, P, 18, 'stand', 'smile', head=(-20, 14, 0), la=(30, 10), le=30, ra=(0, 8)); A.plant(m, 2, P, 16, 'stand', None, head=(-24, 10, 0), la=(-20, 8), ra=(-30, 8), le=20, re=20, ll=(34, 0), rl=(34, 0), lk=62, rk=62, body=(12, 0, 0))
A.plant(m, 4.5, P, 14, 'stand', None, head=(-26, 8, 0), la=(-34, 8), ra=(-40, 8), le=20, re=20, ll=(42, 0), rl=(42, 0), lk=78, rk=78, body=(16, 0, 0)); m.at(6.3, P + Vector((0, 0, .30)), 12, 'stand', 'open', head=(-24, 4, 0), ra=(20, 24), re=20, ll=(-6, 3), rl=(4, 3), lk=10, rk=20, **L_)
m.at(8, P + Vector((0, 0, .56)), 10, 'stand', None, head=(-22, 4, 0), ra=(20, 34), re=20, ll=(-8, 4), rl=(14, 4), lk=30, rk=52, **L_); m.at(9.5, P + Vector((0, 0, .46)), 8, 'stand', None, head=(-18, 6, 0), la=(160, 6), le=8, ra=(20, 34), re=20, ll=(0, 4), rl=(18, 4), lk=20, rk=44)
A.plant(m, 12, P, 6, 'stand', 'smile', head=(-6, 10, 0), la=(128, 10), le=26, ra=(10, 22), re=14, ll=(26, 2), rl=(26, 2), lk=48, rk=48, body=(8, 0, 0)); A.plant(m, 15, P, 4, 'stand', None, head=(-8, 22, -4), la=(100, 14), le=44, ra=(2, 9)); A.plant(m, 18.5, P, 4, 'stand', None, head=(-7, 20, -3), la=(102, 14), le=44, ra=(2, 9)); A.plant(m, 21.5, P, 4, 'stand', None, head=(-6, 16, -3), la=(100, 14), le=44, ra=(2, 9)); 
for f in range(22, F + 5):
    k = f - 22; sw = math.sin(k * .85); d = min(1, k / 3); m.at(f, P + Vector((0, 0, up(f))), 4 + 20 * math.sin(k * .14), 'stand', 'open' if f == 22 else None, head=(-6 - 16 * d, 8 * d * math.sin(k * .22), 0), la=(100 + 20 * d + 5 * sw, 14 + 18 * d), le=44 - 26 * d, ra=(26 * d + 8 * sw, 9 + 34 * d), re=8 + 26 * d, ll=(d * (22 + 24 * sw), 5 * d), rl=(d * (22 - 24 * sw), 5 * d), lk=d * (34 - 22 * sw), rk=d * (34 + 22 * sw), body=(7 * d, 0, 3 * sw * d))
m.face(29, 'smile')
for f, x, z in ((-2, .6, .8), (9, .5, .6), (13, .8, .1), (20, .8, 0), (22, 0, .9), (26, 0, .7), (30, 0, .1), (F + 3, 0, .1)): m.gaze(f, x, z)
for f, v in ((-2, 0), (20.5, 0), (22, 1), (F + 4, 1)): W.fkey(m.snag, f, scale=(max(.001, 1.45 * v), max(.001, 1.3 * v), max(.001, 2.15 * v)))   # a tall peak of hood, seen over my hair
def at(o, f): sc.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
# ---- the note: on the point until grab@8, then in my left fist (it stays there from now on)
h = W.hook(); b = h.bill; b.parent = None; W.flutter(b, F, amp=.8); W0 = b.scale.x
fist = B.empty('Fist', (0, -.05 * U, -.98 * U), m.el['L']); g8 = at(fist, 8); OFF = Vector((.40, -.02, .10)) * W0                       # from the fist to the middle of the note
bl = Vector((2 * .175 + .155, -.062 - .035, -.60)) * h.k; H0 = g8 + OFF - bl; PB = Vector((-.08, .30, 2.31))                                       # eye of the hook so that my fist closes on the note
def off(f): t = W.sm(8, 13, f); w = W0 * (1 - .32 * t); return Vector((.40 + .04 * t, -.02 + .025 * t, .10 + .06 * t)) * w, w
for f in [-2, 1, 3, 5, 7] + [x / 2 for x in range(16, 2 * F + 9)]:
    if f < 8: W.fkey(b, f, location=g8 + OFF + Vector((0, 0, .02 * math.sin(f))), rotation_euler=(0, rad(9), rad(-6)), scale=(W0,) * 3)
    else: o, w = off(f); t = W.sm(8, 13, f); u = W.sm(22, 26, f); W.fkey(b, f, location=at(fist, f) + o, rotation_euler=(rad(-10 * u), rad(9 - 14 * t + 4 * math.sin(f * .8)), rad(-6 + 5 * math.sin(f * .6))), scale=(w,) * 3)
# ---- the hook: springs up when the note is gone, sinks again behind me, bend slides under the hood, then pulls
hood = at(m.hood, 22); H1 = hood - Vector(h.bend) + Vector((0, 0, .045))
for f, p, r in ((-2, H0, 0), (7.5, H0, 0), (8.5, H0 + Vector((0, 0, .02)), 1), (11, H0 + Vector((-.10, .25, .75)), -5), (14.5, H0.lerp(H1, .55) + Vector((0, .45, .30)), 4), (18, H1 + Vector((0, .20, -.16)), -2), (20.3, H1 + Vector((0, .05, -.10)), 0)): W.fkey(h.root, f, location=p, rotation_euler=(0, rad(r), 0))
for f in [x / 2 for x in range(44, 2 * F + 9)]: W.fkey(h.root, f, location=at(m.hood, f) - Vector(h.bend) + Vector((0, 0, .045)), rotation_euler=(0, 0, 0))
# ---- camera: rises with me, from eye level to looking down on the field
def path(f):
    t = W.sm(19, 34, f); q = up(f) if f > LAG else 0; e = W.sm(1, 16, f); return Vector((.66, -3.85 + .25 * e, 1.45)).lerp(Vector((.85, -2.35, 4.05)), t) + Vector((0, 0, q)), Vector((.66, 1, 1.78 - .10 * e)).lerp(Vector((.60, .85, 2.0)), t) + Vector((0, 0, q)), 27 - 3 * t
L = W.face_light((.9, -1.5, 2.2), 60)
for f in range(1, F + 5): W.fkey(L, f, location=Vector((.9, -1.5, 2.2 + 1.2 * W.sm(20, 30, f) + up(f))))
cam = T.camera(*path(1)[:2], 27)
for f in range(1, F + 4): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
