"""SHOT 14 (F29): So I held up my light, and I looked in.
From the dark side of the small hole looking OUT at me: I come close, lift the lantern @7-13 beside my face, lean in @22-25 until my face fills the hole: curious -> shocked. The basement bulb shines in both eyes.
usage: RTHREADS=2 /opt/bpy/bin/python shot14.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q, bpy
import toolkit as T, blocky as B, blocky_act as A
mode, pct, spp = Q.args(); F = 29; KEYF = dict(a=3, b=14, c=27)
s = Q.setup(spp, pct); Q.cave(F=F, lights='VCB', power=1.2); w = Q.wall('punched'); T.anim_setup(F); X = Q.PC[0]
for o, p in w['ring']:   # the ring is loose and crooked after the blow
    d = W.math.hypot(p.x - X, p.z - Q.PC[1]); r = W.random.Random(int(p.x * 40 + p.z * 90)); n = max(0, 1 - d / 1.3); o.rotation_euler = [W.rad(r.uniform(-1, 1) * n * v) for v in (3, 7, 2)]; o.location.y += r.uniform(-.022, .008) * n
Q.stubs()
# last crumbs still trickle from the top of the hole
Q.grit(2, 7, (X + .42, 1.70), seed=3, F=F, spread=.25, out=.1, y=-.02); Q.grit(12, 5, (X - .42, 1.70), seed=6, F=F, spread=.25, out=.1, y=-.02)
m, e = Q.hero(power=340); G = dict(ra=(8, 10), re=20)
def lan(f, u): return dict(la=(42 + 54 * u, 12 + 20 * u), le=24 + 68 * u)
Q.stride(m, 1, 9, (X - .05, 2.75, 0), (X, 1.30, 0), 0, 8, lambda f: dict(lan(f, T.ease((f - 5) / 8)), head=(3, 6 - f, 0), ra=(10, 10)), 1)
def k(f, y, ex=None, **p): A.plant(m, f, (X, y, 0), 0, 'stand', ex, None, **{**G, **p})
k(11, 1.10, **lan(0, .85), head=(0, -2, 3), body=(3, 0, 0), ll=(12, 0), rl=(-10, 0), lk=8, rk=8)
k(13.5, 1.02, **lan(0, 1), head=(-2, 2, 5), body=(4, 0, 0), ll=(8, 0), rl=(-8, 0), lk=6, rk=6)
k(19, 1.0, **lan(0, 1), head=(0, 4, 7), body=(6, 0, 0), ll=(8, 0), rl=(-8, 0), lk=6, rk=6)
k(21.5, .98, **lan(0, 1), head=(-1, 1, 5), body=(8, 0, 0), ll=(8, 0), rl=(-8, 0), lk=6, rk=6)
k(25, .69, la=(86, 32), le=94, ra=(66, 22), re=60, head=(-17, 0, 0), body=(23, 0, 0), ll=(38, 0), rl=(0, 0), lk=26, rk=16)
k(26.5, .71, la=(88, 34), le=96, ra=(70, 24), re=64, head=(-20, 0, 0), body=(20, 0, 0), ll=(34, 0), rl=(0, 0), lk=24, rk=16)
k(31, .69, la=(88, 34), le=96, ra=(68, 24), re=62, head=(-19, 0, -2), body=(21, 0, 0), ll=(35, 0), rl=(0, 0), lk=24, rk=16)
for f, x in ((1, 'worried'), (10, 'flat'), (21, 'open'), (25.5, 'shock')): m.face(f, x)
# the bulb of the room mirrored in both eyes (warm dots on the ink)
U = m.U; zc = m.hh / 2 + .04 * U; BG = B.glow('EyeBulb', '#ffbf58', 2.0)
for key, dx, dz, r_ in (('eyes', .035, .18, .027), ('eyes_wide', .05, .24, .040)):
    for sg in (-1, 1): o = T.sphere(f'bulb{key}{sg}', 1.0, ((sg * .26 + dx) * U, -.638 * U, zc + dz * U), BG, (r_ * U, .026 * U, r_ * 1.1 * U), seg=12, ring=8); o.parent = m.faces[key]
for o in m.faces['eyes_wide'].children: o.hide_render = '_g' in o.name      # the stock white glints sit crooked on this head
Q.lamp_keys(e, F, ((13, 14, 7), (25, 16, 6)))
b = W.light('RoomBulb', (X - .55, -1.75, 2.25), 62, '#ffd9a0', .10).data
for f, v in ((1, 62), (9, 60), (10, 30), (11, 62), (24, 66)): b.energy = v; b.keyframe_insert('energy', frame=f)
W.light('FaceF', (X - .30, -.55, 1.15), 7, '#ffcf98', .2); W.light('InRim', (X + .9, -.75, .55), 5, '#6f8cff', .2)
Q.camera([(1, (X + .10, -1.62, 1.33), (X, 1.0, 1.36), 25), (14, (X + .06, -1.45, 1.35), (X, 1.0, 1.37), 25.8), (31, (X + .01, -1.02, 1.39), (X, 1.0, 1.40), 30)], F)
Q.done(s, mode, KEYF, __file__)
