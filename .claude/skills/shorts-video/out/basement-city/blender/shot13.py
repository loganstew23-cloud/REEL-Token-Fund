"""SHOT 13 (F42): One crack, two cracks, then a hammer came through.
The wall fills the frame. @6 first jagged crack, @18 the second crosses it, @31-34 the sledge head punches 7 bricks out: warm beam + dust, pulled back @38.
usage: RTHREADS=2 /opt/bpy/bin/python shot13.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, kit_q4 as Q, bpy
import toolkit as T, blocky as B, blocky_act as A
mode, pct, spp = Q.args(); F = 42; KEYF = dict(a=9, b=21, c=37)
s = Q.setup(spp, pct); Q.cave(F=F, stair=False, lights='VC', power=.7); w = Q.wall('whole'); T.anim_setup(F); HIT = 31.5
# ---- knocks behind each crack, then the big one
Q.hits(w, [(5.4, .07), (17.4, .11), (28.6, .05)], F); near = [(o, p) for o, p in w['ring'] if abs(p.x - Q.PC[0]) < 1.1 and abs(p.z - Q.PC[1]) < .8]
for (o, p) in near:   # the ring round the hole is shoved outward by the blow
    d = W.Vector((p.x - Q.PC[0], 0, p.z - Q.PC[1])); n = 1 / (.6 + d.length * 1.6); s0 = W.random.Random(int(p.x * 40 + p.z * 90)); r0 = o.rotation_euler.copy(); l0 = o.location.copy(); r1 = tuple(W.math.degrees(x) for x in r0)
    for f, a, b in ((HIT - .2, 0, 0), (HIT + 1, .11, 9), (HIT + 2.4, .06, 6), (HIT + 4, .075, 7)): A.key_obj(o, f, l0 + W.Vector((d.x * .03, a * n, d.z * .02)), (r1[0] + s0.uniform(-1, 1) * b * n, r1[1] + s0.uniform(-1, 1) * b * .5 * n, r1[2] + s0.uniform(-1, 1) * b * n))
x0, z0 = Q.PC
o1, i1 = Q.crack(1, 5.6, [(-.85, 2.25), (-.42, 1.92), (-.12, 1.60), (.22, 1.44), (.62, 1.16), (.95, .72), (1.20, .55)], [(.18, [(-.42, 1.92), (-.72, 1.66), (-.86, 1.40)]), (.52, [(.62, 1.16), (.98, 1.10), (1.22, 1.22)])], seed=3)
o2, i2 = Q.crack(2, 17.6, [(1.22, 2.35), (.92, 1.95), (.60, 1.66), (.26, 1.40), (-.10, 1.12), (-.42, .82), (-.60, .42)], [(.20, [(.92, 1.95), (1.18, 1.72), (1.42, 1.70)]), (.45, [(.26, 1.40), (.30, 1.78), (.14, 2.12), (.22, 2.42)]), (.62, [(-.10, 1.12), (.12, .80), (.06, .48)])], seed=8)
Q.punch(w, HIT, F, .46, i1 + i2); Q.stubs(HIT)
for f, n in ((5.6, 9), (17.6, 14), (28.6, 5)): Q.dust_falls(f, n, seed=int(f)); Q.grit(f, n * 2, seed=int(f) + 1, F=F)
BD = Q.soft_mat('BeamDust', '#ffcf92', .34, .8)
for sx, sd in ((1, 4), (-1, 5)): Q.puffs(HIT + .3, (x0 + sx * .55, .15, z0 + .1), (sx * 1.0, .55, .25), 9, 1.15, .30, sd, BD, 10)
Q.puffs(HIT + .5, (x0, .15, z0 - .45), (0, .6, -.5), 8, .9, .28, 7, BD, 10); Q.grit(HIT, 44, seed=9, F=F, spread=.7, out=1.6)
# ---- warm light behind the hole
bg = Q.warm_back(); B.show(bg, 1, False); B.show(bg, HIT, True)
cl = W.light('CrackL', (x0, .45, z0), 0, '#ffb860', .3).data
for f, v in ((1, 0), (5.5, 0), (7, 26), (9, 12), (17.5, 12), (19, 46), (22, 24), (HIT - .5, 26), (HIT + .8, 120), (HIT + 3, 45), (44, 38)): cl.energy = v; cl.keyframe_insert('energy', frame=f)
sp = bpy.data.lights.new('Beam', 'SPOT'); sp.color = B.lin('#ffb457'); sp.spot_size = W.rad(70); sp.spot_blend = .6; sp.shadow_soft_size = .08; so = bpy.data.objects.new('Beam', sp); T.link(so); so.location = (x0, -1.3, z0 + .35); T.aim(so, W.Vector((x0 - .1, 2.6, .9)))
for f, v in ((1, 0), (HIT - .3, 0), (HIT + .6, 1800), (HIT + 4, 1300), (44, 1250)): sp.energy = v; sp.keyframe_insert('energy', frame=f)
# ---- the hammer head comes through, hangs, is pulled back
h = W.hammer(name='Ham'); P0 = W.Vector((x0 + .05, 0, z0 + .02))
def ham(f, y, dz, tilt, roll=52):   # y, dz = where the head is; the handle runs back to the hands behind the wall
    R = (W.Euler((0, 0, W.rad(180))).to_matrix() @ W.Euler((W.rad(tilt), 0, W.rad(14))).to_matrix() @ W.Euler((0, W.rad(roll), 0)).to_matrix()).to_euler('XYZ', h.rotation_euler); hd = P0 + W.Vector((0, y, dz)); h.rotation_euler = R; h.location = hd - R.to_matrix() @ W.Vector((0, -.77, 0)); h.keyframe_insert('location', frame=f); h.keyframe_insert('rotation_euler', frame=f)
for q in ((1, -1.1, .55, -40), (HIT - 2.4, -1.1, .55, -40), (HIT - .2, -.10, .06, 4), (HIT + 1, .84, -.10, 30), (HIT + 2.4, .74, -.04, 24), (HIT + 4.8, .77, -.06, 26), (HIT + 6.4, .72, -.02, 21), (HIT + 8.6, -.05, -.02, 4), (HIT + 10, -.9, -.45, -10), (HIT + 13, -1.0, -1.2, -20)): ham(*q)
B.show(h, 1, False); B.show(h, HIT - .5, True); B.show(h, HIT + 9.8, False)
W.light('HamL', (x0 + .9, 2.3, 2.1), 26, '#dfe8ff', .25)
# ---- my shoulder and lantern at the frame edge
m, e = Q.hero(power=520); G = dict(ra=(16, 14), re=30)
def k(f, x, y, r, ex=None, **p): A.plant(m, f, (x, y, 0), r, 'stand', ex, None, **{**G, **p})
k(1, -.78, 2.02, 14, 'worried', la=(58, 6), le=20, head=(-2, -6, 0), body=(2, 0, 0)); k(5.4, -.78, 2.02, 14, None, la=(60, 6), le=20, head=(-3, -8, 0), body=(4, 0, 0))
k(7, -.80, 2.08, 14, 'shock', la=(54, 14), le=34, head=(-8, -4, -4), body=(-8, 0, 0)); k(11, -.79, 2.06, 14, None, la=(64, 4), le=16, head=(-3, -8, 2), body=(3, 0, 0)); k(17, -.79, 2.06, 14, None, la=(66, 4), le=16, head=(-2, -8, 3), body=(4, 0, 0))
k(19, -.82, 2.16, 16, None, la=(56, 16), le=40, head=(-9, -4, -4), body=(-10, 0, 0), ll=(14, 0), lk=16); k(24, -.82, 2.14, 16, None, la=(68, 4), le=16, head=(-3, -8, 0), body=(1, 0, 0), ll=(6, 0), lk=6); k(HIT - .5, -.82, 2.14, 16, None, la=(70, 4), le=16, head=(-3, -8, 2), body=(3, 0, 0), ll=(6, 0), lk=6)
k(HIT + 1.5, -.74, 2.20, 22, 'scream', la=(78, 26), le=66, ra=(90, 36), re=96, head=(-14, -4, -6), body=(-18, 0, 0), ll=(20, 0), lk=26, rl=(-6, 0), rk=12); k(HIT + 5, -.74, 2.28, 22, None, la=(74, 16), le=50, ra=(80, 30), re=90, head=(-8, -8, 0), body=(-10, 0, 0), ll=(16, 0), lk=14, rl=(-10, 0), rk=12); k(44, -.74, 2.28, 22, None, la=(72, 14), le=44, ra=(74, 28), re=86, head=(-6, -10, 2), body=(-7, 0, 0), ll=(16, 0), lk=14, rl=(-10, 0), rk=12)
Q.lamp_keys(e, F, ((6, 16, 6), (18, 22, 6), (HIT + .5, 34, 7)))
Q.camera([(1, (.98, 4.30, 1.50), (.12, 0, 1.44), 25), (20, (.88, 4.02, 1.49), (.13, 0, 1.43), 25.6), (44, (.76, 3.68, 1.47), (.14, 0, 1.42), 26.4)], F)
Q.done(s, mode, KEYF, __file__)
