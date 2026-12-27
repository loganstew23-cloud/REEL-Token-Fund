"""SHOT 11 (F23): Then@4 somebody@7 knocked@11 on@14 the@16 roof.@17
Night, living room. Biscuit dozes against me under the quilt. Three knocks on the roof (9, 13, 17): the lamp swings, plaster rains down, frames tilt, a book topples, the things on the table hop. I look up and freeze; Biscuit pricks his ears and wags.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame,frame,10.5> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q, bpy
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 23; KEYF = dict(a=5, b=14, c=21); sm, rad = W.sm, math.radians; KN = [(8.6, .7), (12.6, .85), (16.6, 1.15)]
s = W.setup('indoor', spp, pct); T.anim_setup(F); lamp = W.living(night=True)['lamp']; bpy.data.objects['LivC'].data.energy = 48; bpy.data.objects['LivB'].data.energy = 62
# ---- night outside the window, things on the table
for x, z in ((-1.62, 2.30), (-1.42, 2.16), (-1.10, 2.36), (-.88, 2.12), (-1.70, 1.62), (-.95, 1.70)): T.sphere('star', .012, (x, 2.105, z), B.glow('RoomStar', '#fff2c8', 2.0), seg=8, ring=6)
T.sphere('moon', .11, (-1.66, 2.10, 2.08), B.glow('RoomMoon', '#fff0c0', 1.3), (1, .1, 1), 24, 14)
tab = [W.item('mug', (.02, -.30, .452), (0, 0, 200), 1.25, 2), W.item('remote', (.30, -.36, .452), (0, 0, 60), 1.1), W.item('book', (.55, -.18, .452), (0, 0, 15), 1.0, 5), W.item('duck', (.56, -.18, .502), (0, 0, 20), .9)]
W.item('teddy', (1.25, .12, .02), (0, 0, -25), 1.35, 1); W.item('sock', (-.75, -.62, .03), (0, 0, 60), 1.6, 3); W.item('ball', (-1.55, .25, .02), (0, 0, 0), 1.3, 1); W.item('case', (-1.75, .95, .0), (0, 0, 20), 1.0, 3)
# ---- cast
m = W.me(); d = W.Dog('biscuit', (0, 0, 0), 0); S = (-.40, 1.10, .62); U = m.U; D = (.50, 1.16, .62)
LAP = dict(ll=(84, 5), rl=(84, 5), lk=78, rk=78)
def sit(f, expr=None, up=0, **kw): kw = dict(LAP, **kw); m.sit_at((S[0], S[1], S[2] + up), 4, 'sit', f, expr, **kw)
R0 = dict(la=(36, -4), ra=(34, -6), le=50, re=52)
sit(1, 'meh', head=(4, 10, 3), **R0); m.gaze(1, .1, -.2); sit(6.5, None, head=(6, 12, 5), **R0); m.gaze(8, .1, -.2)
sit(8.6, None, head=(6, 12, 5), **R0); sit(9.7, 'open', .035, head=(-8, 4, 0), la=(40, 12), ra=(44, 20), le=52, re=52); m.gaze(9.6, 0, .8)
sit(11.4, None, head=(-15, -2, 0), la=(36, 8), ra=(38, 18), le=52, re=52); sit(12.6, None, head=(-15, -2, 0), la=(36, 8), ra=(38, 18), le=52, re=52)
G2 = dict(la=(52, 4), ra=(52, 4), le=84, re=84); sit(13.8, 'shock', .04, head=(-19, 0, 0), **G2); sit(15.4, None, head=(-18, 6, 0), **G2); sit(16.6, None, head=(-18, 6, 0), **G2)
G3 = dict(la=(46, 24), ra=(56, 0), le=12, re=100); sit(17.7, None, .05, head=(-23, 3, 0), body=(-4, 0, 0), **G3); sit(19.2, None, head=(-20, 3, 0), body=(-3, 0, 0), **G3); sit(25, None, head=(-19, 3, 0), body=(-3, 0, 0), **G3); m.gaze(25, 0, .8)
# Biscuit: chin down, eyes shut -> ears up -> tail
def ds(f, up=0, **kw): d.sit(f, (D[0], D[1], D[2] + up), kw.pop('rz', -30), **kw)
ds(1, neck=(-34, 14, -10), head=(-14, 8, -12)); ds(8.6, neck=(-34, 14, -10), head=(-16, 8, -12)); ds(9.8, .03, neck=(-12, 16, 0), head=(-4, 10, 0), ears=(50, 50))
ds(11.4, neck=(-12, 16, 0), head=(0, 12, -8), ears=(34, 34)); ds(12.6, neck=(-12, 16, 0), head=(0, 12, -8), ears=(34, 34)); ds(13.8, .035, neck=(-8, 16, 0), head=(3, 12, 0), ears=(74, 74), jaw=8); ds(16.6, neck=(-10, 16, 0), head=(0, 12, 9), ears=(58, 58), jaw=12)
ds(17.7, .05, neck=(-6, 16, 0), head=(4, 12, -4), ears=(88, 88), jaw=20); ds(19.6, neck=(-9, 16, 0), head=(1, 10, -12), ears=(70, 70), jaw=22); ds(22, neck=(-9, 16, 0), head=(2, 14, 11), ears=(80, 80), jaw=18); ds(25, neck=(-9, 16, 0), head=(1, 12, -8), ears=(72, 72), jaw=22)
for l in d.lids.values():
    for f, v in ((1, 1), (8.7, 1), (9.5, .02), (25, .02)): l.scale = (1, 1, v); l.keyframe_insert('scale', frame=f)
d.tail_still(1, -10, 60); d.tail_still(12.5, -10, 60); d.wag(13.8, 26, 46, 2.4, 25)
# ---- quilt over both laps
def top(x, y):
    leg = max(math.exp(-((x - S[0] - q) / .17) ** 4) for q in (-.5 * U, .5 * U)); dog = math.exp(-((x - D[0]) / .22) ** 4); return max(.64, .66 + .30 * leg * sm(.02, .20, y + .1) , .66 + .20 * dog)
Q.blanket(top, back=lambda x: .82 - .10 * math.exp(-((x - D[0]) / .26) ** 4))
# ---- the knocks
nails = Q.living_parts(); books = [o for o in bpy.data.objects if o.name.split('.')[0] == 'bo']; last = min(books, key=lambda o: o.location.x); L0 = last.location.copy(); hz = last.dimensions.z / 2; pots = [o for o in bpy.data.objects if o.name.startswith('P_pot')]; pr = [(o, o.rotation_euler.copy()) for o in pots]; tl = [(o, o.location.copy()) for o in tab]
la = bpy.data.objects['LivA']; la.data.energy *= 1.25; E0 = la.data.energy
for f2 in range(2, 2 * F + 6): 
    f = f2 / 2; k = Q.kick(f, KN, 1.15, .12); A.key_obj(lamp, f, None, (9 * Q.kick(f, KN, .95, .07), 13 * k, 0))
    for i, n in enumerate(nails): A.key_obj(n, f, None, (0, (1, -1, 1)[i] * (12 * Q.kick(f, KN, 1.4, .3) + (9, 12, 15)[i] * sum(a * sm(q, q + 1.5, f) for q, a in KN) * .5), 0))
    for i, (o, r) in enumerate(pr): o.rotation_euler = (r.x, r.y + rad(6 * Q.kick(f, KN, 1.8, .3)), r.z); o.keyframe_insert('rotation_euler', frame=f)
    for i, (o, l) in enumerate(tl): A.key_obj(o, f, l + Vector((0, 0, (.05 + .02 * (i % 2)) * Q.hop(f, KN, 2.2 + .3 * i))))
    la.data.energy = E0 * (1 - .28 * Q.hop(f, KN, 1.6)); la.data.keyframe_insert('energy', frame=f)
    t = -sm(17.0, 19.4, f) ** 1.5 * rad(100) - max(0, f - 19.4) * .22; g = max(0, f - 18.9); last.location = L0 + Vector((-.03 + hz * math.sin(t) - .03 * g if f > 17 else 0, 0, hz * (max(-.1, math.cos(t)) - 1) - .034 * g * g if f > 17 else 0)); last.rotation_euler = (0, t, 0); last.keyframe_insert('location', frame=f); last.keyframe_insert('rotation_euler', frame=f)      # a book tips off the shelf
for i, (f, k) in enumerate(KN): p = ((-.62, .75), (.82, .35), (.2, -.25))[i]; Q.crack(*p, f, 5 + i); Q.crumbs(f + .3, F, k, 11 + i, at=p)
W.face_light((.1, -1.0, 1.75), 46, '#ffd6a8', .35)
# ---- camera: slow push that tilts up to the lamp
def path(f): t = sm(-6, 27, f); return Vector((.12, -3.55 + .75 * t, 1.42 - .22 * t)), Vector((.02, .9, 1.02 + .62 * t)), 29
cam = T.camera(*path(1)[:2], 29)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); Q.render(s, mode, KEYF, __file__)
