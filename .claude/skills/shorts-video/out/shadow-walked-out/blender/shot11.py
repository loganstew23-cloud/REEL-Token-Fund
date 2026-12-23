"""SHOT 11 (F51): It@4 didn't@6 run.@10 It@19 moved@22 over@26 and@31 patted@34 the@37 spot@39 next@43 to@46 it.@47
Tower top. The shadow does not run: small wave, scoots over, pats the free steel twice, waits with its head tilted. The gap next to it glows warm.
usage: /opt/bpy/bin/python shot11.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q3 as Q
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 51; KEYF = dict(a=10, b=34, c=49)
s = W.setup('bridge', spp, pct); T.anim_setup(F)
Q.bridge(F); Q.dress_top(F)
S0, S1, SM = Q.SEAT_OLD, Q.SEAT_SHADE, Q.SEAT_ME
# ---- camera: in the air before the beam, slow push + small arc to the left
def path(f):
    t = W.sm(-6, 60, f); an = Vector((3.0, -157.0, 195.3)).lerp(Vector((1.72, -155.2, 194.55)), t)
    return an, Vector((1.6, -151.4, 192.72)).lerp(Vector((1.62, -151.4, 192.72)), t), 25 + 1.0 * t
# ---- the shadow
c = W.shade(); RE = dict(la=(16, 16), le=22, ra=(16, 16), re=22)
def sit(f, x, dz=0, lg=0, **o):
    d = dict(ll=(88, 11), rl=(88, 11), lk=80 + 2.2 * lg, rk=80 - 2.2 * lg); d.update(RE); d.update(o); c.sit_at(Vector((x, S0.y, S0.z + dz)), 0, 'sit', f, **d)
sit(1, S0.x, lg=8, head=(4, -22, 0)); sit(5, S0.x, lg=-6, head=(0, -10, 0)); WV = dict(head=(-4, 6, 8), body=(0, 0, -3))
sit(8, S0.x, lg=5, la=(20, 100, 0), le=62, **WV); sit(10, S0.x, lg=0, la=(18, 128, 0), le=38, **WV); sit(12, S0.x, lg=-5, la=(18, 104, 0), le=66, **WV); sit(14, S0.x, la=(18, 128, 0), le=38, **WV); sit(16.5, S0.x, lg=6, la=(18, 112, 0), le=55, **WV); sit(19.5, S0.x, lg=0, la=(-8, 26), ra=(-8, 26), le=12, re=12, head=(6, -12, 0), body=(5, 0, 4))
xm = (S0.x + S1.x) / 2
sit(21, S0.x - .15, .15, la=(-10, 34), ra=(-10, 34), le=4, re=4, body=(9, 0, -9), head=(2, -14, 6), lg=12); sit(22.4, xm, 0, la=(-8, 24), ra=(-8, 24), le=16, re=16, body=(5, 0, 5), head=(5, -10, -4), lg=-8)
sit(24, xm, 0, la=(-10, 30), ra=(-10, 30), le=10, re=10, body=(6, 0, 3), lg=0); sit(25.3, xm - .2, .15, la=(-10, 34), ra=(-10, 34), le=4, re=4, body=(9, 0, -9), head=(2, -14, 6), lg=12); sit(26.7, S1.x, 0, la=(-8, 24), ra=(-8, 24), le=16, re=16, body=(5, 0, 6), head=(5, -10, -4), lg=-8); sit(29, S1.x, 0, body=(2, 0, 0), head=(0, 6, 0))
# pat: its LEFT hand (+X, screen right) goes out to the free place; hand height solved
UP = dict(body=(6, 10, 9), head=(16, 38, 2)); TG = Vector((S1.x + .84, S0.y + .06, S0.z + .075))
def solve(z):
    best = None
    for o in range(30, 125, 3):
        for e in range(0, 60, 6):
            for w in (0, 20, 40):
                c.pose(**dict(RE, ll=(88, 7), rl=(88, 7), lk=88, rk=88, la=(w, o, 0), le=e, **UP)); p = c.hand_world('L'); m = (p - (TG + Vector((0, 0, z)))).length
                if best is None or m < best[0]: best = (m, (w, o, 0), e)
    print('pat miss', best); return dict(la=best[1], le=best[2])
c.sit_at(S1, 0, 'sit'); LO = solve(0.0); c.sit_at(S1, 0, 'sit'); HI = solve(.30)
sit(32, S1.x, **{**UP, **HI}); sit(34, S1.x, **{**UP, **LO}); sit(36, S1.x, **{**UP, **HI}); sit(38, S1.x, **{**UP, **LO}); sit(40.5, S1.x, lg=5, **{**UP, **LO, 'head': (6, 24, 6)})
# next@43: looks up at me / the lens, tilts its head, free hand pushes the hat back
hd = dict(head=(-4, 8, 8), body=(-1, 2, 2)); c.sit_at(S1, 0, 'sit', **hd); bpy.context.view_layer.update()
br = c.head.matrix_world @ Vector((-c.hr * 1.5, -c.hr * .9, c.hh + .05)); g = A.reach_grid(c, 'R', br, range(40, 181, 10), range(-30, 91, 10), (60, 90, 110, 130, 145), ll=(88, 7), rl=(88, 7), lk=88, rk=88, la=(14, 44, 0), le=8, **hd); print('hat miss', g[0]); PH = dict(ra=(g[1], g[2]), re=g[3])
sit(43, S1.x, lg=-3, la=(14, 44, 0), le=8, **hd, **PH); sit(44.5, S1.x, lg=0, la=(14, 44, 0), le=8, **PH, head=(-8, 10, 12), body=(-2, 3, 4)); sit(47.5, S1.x, lg=4, ra=(28, 14), re=34, la=(14, 44, 0), le=8, head=(-10, 14, 18), body=(-3, 4, 7)); sit(53, S1.x, lg=-6, ra=(28, 14), re=34, la=(14, 44, 0), le=8, head=(-10, 14, 21), body=(-3, 4, 8))
h = c.hat; h0 = h.location.copy()
for f, r, y in ((1, 0, 0), (42.8, 0, 0), (44.5, -13, .04), (53, -13, .04)): h.rotation_euler = (math.radians(r), 0, 0); h.location = h0 + Vector((0, y, .0)); h.keyframe_insert('rotation_euler', frame=f); h.keyframe_insert('location', frame=f)
for f in (34, 38): Q.dust(TG + Vector((0, -.05, -.05)), f, seed=f)
# ---- the warm place
L = W.light('Spot', SM + Vector((.25, -.2, 1.35)), 55, '#ffc070', .35)
for f, v in ((1, 25), (24, 30), (34, 110), (43, 190), (53, 210)): L.data.energy = v; L.data.keyframe_insert('energy', frame=f)
W.light('Key', (-1.0, -154.4, 194.6), 60, '#ff9ad0', .6)
Q.cam_path(path, F); W.finish(); A.render_block(s, mode, KEYF, __file__)
