"""SHOT 07 (24.01-30.13 s, F73): First@4 stop,@7 dancing.@15 I@27 don't@28 dance.@31 My@42 shadow,@45 it@51 turns@52 out,@56 is@61 incredible.@63
I shuffle into the dance hall, do ONE stiff knee bend, back off against a speaker; the camera glides past me to the shadow, which dances like a star and hits its hero pose @63.
usage: /opt/bpy/bin/python shot07.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q2 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 73; KEYF = dict(a=30, b=57, c=70)
s = W.setup('club', spp, pct); T.anim_setup(F); W.hall(F); T.box('dfloor2', (12, 2.4, .12), (0, -7.2, -.06), B._M['DanceFloor'])
# ---- camera: one glide from me at the edge to a low hero view of the shadow
def path(f): t = W.sm(26, 62, f) * .93 + (f - 1) / (F - 1) * .07; return Vector((-.30, -9.5, 1.80)).lerp(Vector((.62, -5.6, .66)), t), Vector((-.62, -5.6, 1.12)).lerp(Vector((.38, -1.9, 1.24)), t), 29 + .6 * t
# ---- the shadow
c = W.shade(); c.rig.location = (.35, -1.35, 0); Q.dance(c, 1, 63); Q.tile_rings(.35, -1.9, 63)
# ---- me: shuffle in, one stiff knee bend, back against the speaker
m = W.me(); W.no_shadow(m); Y = -5.75; X = -1.08; hands = dict(la=(34, -14), ra=(34, -14), le=78, re=78)
A.walk(m, 1, 13, (X - 1.05, Y - .15, 0), (X, Y, 0), 8, 58, dict(head=(2, -28, 0), **hands), expr='worried')
for f, rz, kw in ((15, 44, dict(head=(-6, 10, 0), **hands)), (19, 30, dict(head=(-2, 34, 0), **hands)), (22, 30, dict(head=(-2, 30, 4), **hands)), (25, 22, dict(head=(4, -8, 0), la=(10, 12), ra=(10, 12), le=30, re=30))): A.plant(m, f, (X, Y, 0), rz, 'stand', {15: 'open', 25: 'flat'}.get(f), **kw)
m.gaze(14, .2, .3); m.gaze(18, .9, 0); m.gaze(23, .8, 0); m.gaze(25, -.1, 0)
st = dict(la=(0, 24), ra=(0, 24), le=0, re=0)
A.plant(m, 27.5, (X, Y, 0), 16, 'stand', 'strain', head=(0, 0, 0), **st); A.plant(m, 30, (X, Y, 0), 16, 'stand', None, head=(2, 0, 0), la=(26, 34), ra=(26, 34), le=8, re=8, ll=(52, 16), rl=(52, 16), lk=88, rk=88, body=(8, 0, 0))
A.plant(m, 31.2, (X, Y, 0), 16, 'stand', None, head=(2, 0, 0), la=(28, 36), ra=(28, 36), le=8, re=8, ll=(55, 16), rl=(55, 16), lk=94, rk=94, body=(8, 0, 0)); A.plant(m, 33.4, (X, Y, 0), 16, 'stand', 'worried', head=(0, 0, 0), **st); A.plant(m, 35.5, (X, Y, 0), 16, 'stand', None, head=(6, 20, 0), **st); m.gaze(35, .8, 0)
A.walk(m, 36.5, 40, (X, Y, 0), (X - .08, Y + .38, 0), 4, 10, dict(la=(-12, 34), ra=(-12, 34), le=0, re=0)); flat = dict(la=(-16, 58), ra=(-16, 58), le=0, re=0, body=(-6, 0, 0))
for f, h in ((41.5, (-10, 0, 0)), (45, (-4, 44, 0)), (49, (-4, 62, 0)), (76, (-6, 62, 0))): A.plant(m, f, (X - .08, Y + .38, 0), 10, 'stand', {41.5: 'shock'}.get(f), head=h, **flat)
m.gaze(41, .4, 0); m.gaze(45, 1, 0)
Q.speaker(X - .42, Y + 1.12, 2, 0, F)
# ---- crowd: on the stands and round the floor, bouncing on the beat, arms up @63
spots = [(sx * (6.6 + j), y * 1.12 - 3.6, .45 * (j + 1), -90 * sx) for sx in (-1, 1) for y in range(9) for j in range(3)] + [(-4.6 + i * .92, 4.0 + (i % 2) * .8, 0, 0) for i in range(11)] + [(sx * (3.5 + (k % 2) * .8), -2.6 + k * .95, 0, -78 * sx) for sx in (-1, 1) for k in range(7)] + [(-3.4 + i * 1.7, 7.9 + (i % 2) * .5, .8, 0) for i in range(5) if i != 2]
P1 = W.crowd(spots, ('stand', 'clap_b', 'idle', 'cheer', 'clap_a', 'wave_b', 'clap_b', 'idle'), ('grin', 'open', 'smile'), 5); P2 = W.crowd(spots, ('cheer', 'cheer', 'wave_a', 'cheer'), ('open', 'grin', 'happy'), 5)
Q.bounce(P1, F); Q.bounce(P2, F, hit=63); Q.swap(P1, P2, 63)
Q.confetti(.35, -1.9, 55, F); W.face_light((-.2, -7.9, 2.0), 110, '#ffc0dc'); W.light('BackL', (.35, 1.6, 2.6), 160, '#ffd0a0', .6)
cam = T.camera(*path(1)[:2], 29)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.linear(W.H['linear']); A.render_block(s, mode, KEYF, __file__)
