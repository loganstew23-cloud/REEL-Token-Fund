"""SHOT 12 (F26): My@4 knees@6 shook@10 the@14 whole@16 way@19 up.@22
Half way up the cable on hands and knees: knees rattle every frame, a slipper slips, I drop flat and hug the cable, eyes shut, then one eye opens. An unimpressed gull stares from a bulb. A black hand with a bright rim reaches in from above.
usage: /opt/bpy/bin/python shot12.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 26; KEYF = dict(a=8, b=17, c=25)
s = W.setup('bridge', spp, pct); T.anim_setup(F); Q.bridge(F); rad = math.radians
D0 = 80.0                                                 # metres up from the foot
# ---- me on a tilted rig: local ground = the top of the cable, facing up the slope
m = W.me(); W.no_shadow(m); Q.one_eye(m); U = m.U
g = B.empty('Slope', Q.ctop(D0), None, (0, 0, 0)); g.rotation_euler = (Q.SL, 0, 0); m.root.parent = g
def crawl(f, y, k=0, up=1.0, **o):
    """Hands and knees at slope distance y (m); k = knee shiver, up 1 = high, 0 = flat on the cable."""
    b = 74 + 12 * (1 - up); lift = (-.52 - 1.02 * (1 - up)) * U
    d = dict(body=(b, 0, 0), ll=(b - 4 + k, 8), rl=(b - 4 - k, 8), lk=86, rk=86, la=(b + 6, -13), ra=(b + 6, -13), le=10, re=10, head=(-52, 0, 0), lift=lift); d.update(o)
    m.root.location = (0, y + 1.0 * U, 0); m.root.rotation_euler = (0, 0, rad(180)); m.pose(**d); m.key(f)
f = 1.0; i = 0
while f <= 14.01:
    k = (8 if i % 2 else -8) * (.55 + .45 * W.sm(1, 9, f)); y = .16 * W.sm(1, 5, f) + .16 * W.sm(8, 12, f); r = 7 * math.sin(f * .8)
    crawl(f, y, k, la=(86 + r, -13), ra=(86 - r, -13), head=(-50, 5 * math.sin(f * 1.3), 2.6 * (1 if i % 2 else -1)), body=(74, 0, (2.0 if i % 2 else -2.0))); f += .5; i += 1
HUG = dict(la=(84, 52, 0), ra=(84, 52, 0), le=30, re=30, ll=(6, 24), rl=(6, 24), lk=16, rk=16)
y1 = .32
crawl(15, y1, 0, 1, rl=(20, 14), rk=30, body=(70, 0, 6), head=(-40, -14, -6)); crawl(16.5, y1 - .05, 0, .10, **{**HUG, 'rl': (2, 34), 'rk': 60, 'head': (-54, 0, 6)})
f = 17.5; i = 0
while f <= F + 3: k = 1.6 if i % 2 else -1.6; crawl(f, y1 - .08, 0, 0, **{**HUG, 'll': (6 + 2 * k, 24), 'rl': (6 - 2 * k, 24), 'lk': 16 + 5 * k, 'rk': 16 - 5 * k, 'body': (88, 0, k * .6), 'head': (-56 - (6 if f > 21.5 else 0), 0, 5 + k * .4)}); f += .5; i += 1
m.face(-1, 'worried'); m.face(9, 'strain'); m.face(14.5, 'scream'); m.face(16.5, 'strain'); m.set_face('frown', 'eyes_peek', 'brow_worried', f=20)
# ---- gull on the bulb beside my head, staring at me
bp = W.cable(-231, 1) + Vector((.45, 0, 1.21)); e, h = Q.gull('GullUp', bp, -62, .74, False, F)
for f, rz, rx in ((-1, 8, 6), (9, 8, 6), (11, -16, 14), (30, -16, 14)): h.rotation_euler = (rad(rx), 0, rad(rz)); h.keyframe_insert('rotation_euler', frame=f)
T.sphere('bulbS', .306, W.cable(-231, 1) + Vector((.45, 0, .95)), B.glow('BrBulb', '#ffd070', 2.4), seg=40, ring=24)
# ---- camera: up the cable with me
N = Vector((0, -math.sin(Q.SL), math.cos(Q.SL))); G = Q.ctop(D0); at = lambda x, u, n: G + Vector((x, 0, 0)) + Q.DIR * u + N * n       # x side, u up the slope, n off the cable
def path(f):
    t = (f - 1) / (F - 1); t = .5 * t + .5 * W.sm(1, F, f); return at(-.34 + .08 * t, 3.35 + .55 * t, 0) + Vector((0, 0, 1.35)), at(.16, 1.0 + .30 * t, 0) + Vector((0, 0, .92)), 29
# ---- the hand from above: one long black arm, open hand, stops in front of my nose
c = W.shade(t=.012); arm = Q.lone_arm(c)
for f, d, n, ro in ((-1, 2.2, 2.2, 20), (17, 2.0, 2.0, 20), (22, 0, 0, 0), (23.5, .05, .05, -4), (25, 0, .0, 3), (29, .02, .02, 0)):
    ha = at(-.33, 2.16 + d * .5, .88 + n); arm(f, ha + Q.DIR * .42 + N * .50 + Vector((-.20, 0, 0)), ha, 90 + ro, 8)
W.face_light(at(.6, 2.9, 1.9), 55, '#ffd9b0'); W.light('Warm', at(-1.6, .3, .2), 40, '#ff8a5a', .3)
Q.cam_path(path, F); W.finish(); A.render_block(s, mode, KEYF, __file__)
