"""SHOT 15 (F43): It was my basement, and I was the one holding the hammer.
THE TWIST: over my shoulder through the big hole: my own basement, my red door, and ME with the hammer, back half turned. @22 he turns and looks straight at us, @27-34 lifts the hammer: last frame = his pose in shot 01 frame 1 (loop).
usage: RTHREADS=2 /opt/bpy/bin/python shot15.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q, bpy
import toolkit as T, blocky as B, blocky_act as A
mode, pct, spp = Q.args(); F = 43; KEYF = dict(a=3, b=25, c=43)
s = Q.setup(spp, pct); Q.cave(F=F, stair=False, lights='VC', power=.7); W.basement(230); Q.close_gap(); w = Q.wall('open'); T.anim_setup(F); NX, NY = -.50, 1.60
Q.burst_done(w); Q.settle(w, ((NX, NY, .75), (NX, NY - .5, .55), (-.36, .48, .56), (.95, .48, .56), (.50, .48, .56)))
# the last three bricks drop out of the top edge as we look in
for k, (x, z, f0) in enumerate(((-.30, 2.42, 1), (.95, 2.48, 3.5), (.42, 2.62, 7))):
    o = W.put(W.brick(k), (x, 0, z), name=f'last{k}'); p = W.Vector((x, .02, z)); v = W.Vector((.1 * (k - 1), .55, 0)); f = 1; ro = [0, 0, 0]; A.key_obj(o, 1, p, ro); A.key_obj(o, f0, p, ro); f = f0
    hit = False; tg = None
    while f < F:
        for _ in range(4):
            v.z -= 9.8 / 48; p = p + v / 48
            if p.z < .11: p.z = .11; hit = True; v = W.Vector((v.x * .5, v.y * .5, -v.z * .25)) if v.z < -.8 else W.Vector()
        if not hit: ro = [ro[0] + 14, ro[1] + 5, ro[2] + 8]
        else:       # rolls over flat within a few frames, never snaps
            tg = tg or [round(ro[0] / 180) * 180, round(ro[1] / 180) * 180, ro[2] + 10]; ro = [x + (y - x) * .45 for x, y in zip(ro, tg)]
        lean = max(abs(W.math.sin(W.rad(ro[0]))) * .0, abs(W.math.sin(W.rad(ro[0]))) * .012 + abs(W.math.sin(W.rad(ro[1]))) * .18)
        f += 1; A.key_obj(o, f, p + W.Vector((0, 0, lean if hit else 0)), ro)
        if tg and not v.length and max(abs(x - y) for x, y in zip(ro, tg)) < .5: break
    Q.grit(f0, 5, (x, z), seed=k, F=F, spread=.3, out=.3)
for f, x in ((1, 0), (8, 4), (16, -4), (24, 3), (33, -3), (43, 0)): A.key_obj(W.H['bulb_e'], f, rot=(x, x * .6, 0))
# ---- the near me: lowers the lantern when the other one turns round
m, e = Q.hero(power=260); G = dict(ra=(12, 10), re=24)
def k(f, r=0, ex=None, y=NY, **p): A.plant(m, f, (NX, y, 0), r, 'stand', ex, None, **{**G, **p})
k(1, 8, 'shock', la=(74, 14), le=30, head=(2, 4, 0), body=(8, 0, 0), ll=(10, 0), lk=8); k(10, 8, None, la=(72, 14), le=28, head=(0, 8, 3), body=(6, 0, 0), ll=(10, 0), lk=8); k(21, 8, None, la=(70, 14), le=28, head=(0, 8, 4), body=(5, 0, 0), ll=(10, 0), lk=8)
k(25, 6, None, y=NY + .05, la=(58, 12), le=26, ra=(20, 22), re=44, head=(-8, 4, 0), body=(-6, 0, 0), ll=(8, 0), lk=6); k(33, 6, None, y=NY + .06, la=(24, 10), le=14, ra=(16, 16), re=34, head=(-4, 6, 0), body=(-3, 0, 0)); k(45, 6, None, y=NY + .06, la=(14, 9), le=10, ra=(12, 14), re=28, head=(-5, 6, -3), body=(-4, 0, 0))
Q.lamp_keys(e, F, ((24, 12, 6), (31, 10, 7)))
# ---- the other me
n, _ = Q.hero('me2', None); hm = W.hammer(n, name='Ham2'); OX, OY = .05, -1.42
END = dict(ra=(158, 4), re=26, la=(150, -20), le=30, body=(-10, 0, 0), head=(-6, 0, 0))          # shot 01 frame 1
def o(f, r, ex=None, **p): A.plant(n, f, (OX, OY, 0), r, 'stand', ex, None, **p)
H0 = dict(ra=(22, 6), re=14, la=(8, 10), le=16)
o(1, 322, 'flat', **H0, head=(6, -6, 0), body=(3, 0, 0)); o(9, 322, None, **H0, head=(3, -4, 2), body=(1, 0, 0)); o(17, 322, None, **H0, head=(2, -2, 0), body=(2, 0, 0))
o(20.5, 312, None, **H0, head=(-2, -46, 0), body=(1, -8, 0)); o(23, 258, None, **{**H0, 'ra': (28, 8)}, head=(-2, -52, 0), body=(0, -6, 0), ll=(22, 0), lk=34, rl=(-6, 0), rk=6); o(25.5, 200, None, **{**H0, 'ra': (26, 6)}, head=(-2, -18, 0), body=(1, 0, 0), ll=(-4, 0), lk=6, rl=(16, 0), rk=24); o(27.5, 180, None, **{**H0, 'ra': (28, 4), 're': 20}, la=(20, 0), le=30, head=(0, 0, 0), body=(2, 0, 0)) if 0 else o(27.5, 180, None, ra=(28, 4), re=20, la=(22, 0), le=34, head=(2, 0, 0), body=(2, 0, 0))
o(30, 180, None, ra=(62, -2), re=34, la=(58, -22), le=44, head=(2, 0, 0), body=(3, 0, 0)); o(33, 180, None, ra=(112, 0), re=26, la=(108, -22), le=34, head=(0, 0, 0), body=(-3, 0, 0)); o(36.5, 180, 'determined', ra=(152, 4), re=22, la=(146, -20), le=28, head=(-4, 0, 0), body=(-8, 0, 0)); o(40, 180, None, ra=(160, 4), re=28, la=(152, -20), le=32, head=(-7, 0, 0), body=(-11, 0, 0)); o(43, 180, None, **END); o(45, 180, None, **END)
# the sledge leans over his hair as it goes up (from the front it would hide in line with the door frame), head turned broadside to us
def aim_ham(d, roll):
    d = W.Vector(d).normalized(); y = -d; x = W.Vector((1, 0, 0)); x = (x - y * x.dot(y)).normalized(); return W.Matrix((x, y, x.cross(y))).transposed().to_quaternion() @ W.Euler((0, W.rad(roll), 0)).to_quaternion()
q0 = W.Euler((W.rad(45), 0, 0)).to_quaternion(); q1 = aim_ham((.42, -.30, -.85), 58)
for f in range(1, F + 3): hm.rotation_euler = q0.slerp(q1, T.ease((f - 30.5) / 7.0)).to_euler('XYZ', hm.rotation_euler); hm.keyframe_insert('rotation_euler', frame=f)
for nm, c, mt in (('HamS', '#8496c0', .35), ('HamF', '#d3dcf0', .35)): pr = B._M[nm].node_tree.nodes['Principled BSDF']; pr.inputs['Base Color'].default_value = (*B.lin(c), 1); pr.inputs['Metallic'].default_value = mt
gl = W.light('HamGlint', (.75, -.45, 2.75), 0, '#ffd190', .12).data
for f, v in ((1, 0), (28, 0), (34, 26), (45, 28)): gl.energy = v; gl.keyframe_insert('energy', frame=f)
W.light('HimL', (.95, -.25, 2.2), 30, '#ffe0b8', .3)
Q.camera([(1, (1.02, 4.05, 1.80), (.02, -1.5, 1.22), 25), (16, (.98, 3.15, 1.76), (.04, -1.5, 1.24), 25), (30, (.86, 1.95, 1.70), (.05, -1.5, 1.28), 25), (45, (.62, .92, 1.63), (.06, -1.5, 1.34), 25)], F)
Q.done(s, mode, KEYF, __file__)
