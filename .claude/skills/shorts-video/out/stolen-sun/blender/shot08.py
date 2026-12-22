"""SHOT 08 (F21): so@4 I went@7 in@9 through@11 the keyhole.@14
The brass keyhole of the giant gate, taller than two of me, pours out gold light and coloured dust. I hang at its lip, one look back, pull myself up, belly over the edge, legs kick, slip through; one shoe last. The lens pushes in until the light fills the frame.
usage: /opt/bpy/bin/python shot08.py -- a|b|c|anim|<frame> [pct] [spp]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W
import bpy, bmesh
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, kit_q2 as Q
a = sys.argv[sys.argv.index('--') + 1:]; mode = a[0]; pct = int(a[1]) if len(a) > 1 else 40; spp = int(a[2]) if len(a) > 2 else 12
F = 21; KEYF = dict(a=3, b=11, c=19); rad = math.radians; PY, KZ = Q.PLATE_Y, Q.KZ
s = W.setup('castle', spp, pct); T.anim_setup(F); Q.courtyard(); W.cloudland(near=(-10, 10, 94, 110), fine=.5, seed=4)
C0, C1 = Vector((-3.5, PY - 6.7, 3.45)), Vector((-.55, PY - 2.75, KZ + 2.45)); L0, L1 = Vector((-.1, PY, 4.0)), Vector((.0, PY + 1.5, KZ + 2.15))
def path(f): t = (f - 1) / (F - 1); t = .45 * T.ease(t) + .55 * t; return C0.lerp(C1, t), L0.lerp(L1, t), 25
Q.S['close'] = True; Q.castle(F, C0, power=.55, back=False, wisps=False); Q.clear([(-40, 40, 60, 132)]); C = W.cloud_ice(); r = random.Random(9)
for k, (x, y, z, sz) in enumerate(((0, -1.25, .30, .82), (-1.3, -1.0, .2, .8), (1.5, -1.1, .22, .95), (2.9, -1.5, .3, 1.2), (-2.9, -1.2, .3, 1.1), (-4.9, -2.6, .25, 1.0), (4.8, -2.4, .4, 1.4), (-1.9, -4.6, .05, .5), (1.6, -4.2, .05, .45))): q = W.put(W.puff(k, C), (x, PY + y, z), (0, 0, k * 1.3)); q.scale = (sz * 1.2, sz, sz * (.62 if k else .72))
step_ = next(o for o in bpy.data.objects if o.name.startswith('P_cot') and o.parent is None and abs(o.location.x) < .01 and abs(o.location.y - PY + 1.25) < .01); bpy.context.view_layer.update(); pts_ = [step_.matrix_world @ v.co for v in step_.data.vertices]; G0 = max(p.z for p in pts_ if abs(p.x) < .34 and abs(p.y - PY + .84) < .22); G0 += (dz_ := 1.02 - G0); step_.location.z += dz_
# ---- light that pours out: fan of see-through gold, dust, stars turning inside
lo = Q.keyhole_loop(-.02); cz_ = 2.2; bm = bmesh.new(); rows = []
for d, g in ((.0, 1.0), (1.4, 1.16), (3.2, 1.40), (5.5, 1.75)): rows.append([bm.verts.new((x * g, PY - .2 - d, KZ + cz_ + (z - cz_) * g - d * .10)) for x, z in lo])
for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % len(lo)], q[(i + 1) % len(lo)], q[i])) for i in range(4, len(lo) - 1)]
def ray(g):
    q = g.xyz(g.g.outputs['Position']); d = g.math('SUBTRACT', PY - .2, q['Y']); an = g.math('ARCTAN2', q['X'], g.math('SUBTRACT', q['Z'], KZ + cz_)); c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('MULTIPLY', an, 3.2), c.inputs[0]); t = g.N.new('ShaderNodeValue'); t.name = 'RayT'; g.L.new(t.outputs[0], c.inputs[1])
    return g.ramp(g.rng(d, 0, 5.5), [(0, '#ffe08a'), (.5, '#ffb03a'), (1, '#ff7a5a')]), g.math('MULTIPLY', g.math('POWER', g.rng(d, 5.4, 0), 1.6), g.rng(g.noise(c.outputs[0], 1.6, 2), .36, .70, 0, 1.0))
fan = T.mesh_obj('KeyRays', bm, Q.additive('KeyRays_', '#ffc24a', .20, ray), smooth=True); T.camera_only(fan); n = fan.data.materials[0].node_tree.nodes['RayT'].outputs[0]
for f in (-1, F + 4): n.default_value = f * .07; n.keyframe_insert('default_value', frame=f)
for k, c in enumerate(('#ffd86a', '#ffd86a', '#ff9ad0', '#8fe8ff', '#fff3c0')):
    pts = []
    for _ in range(46): d = r.uniform(.1, 1.1); a_ = r.uniform(0, 6.28); R = r.uniform(.1, 1.0) * (1 + d * .95); pts.append((math.sin(a_) * R, PY - d, KZ + 2.3 + math.cos(a_) * R * 1.4, r.uniform(.009, .024)))
    o = W.put(W.join([T.sphere('d', q[3], q[:3], B.glow('Dust' + c, c, 1.7), seg=12, ring=8) for q in pts], f'Dust{k}'), (0, 0, 0)); o.visible_shadow = False
    for f in range(-1, F + 5, 3): o.location = (.12 * math.sin(f * .25 + k), -.045 * f, .16 * math.sin(f * .18 + k * 2)); o.keyframe_insert('location', frame=f)
for k, st in enumerate(Q.S['kstars']):
    p0 = st.location.copy()
    for f in range(-1, F + 5, 4): st.rotation_euler = (0, rad((f * 5 + k * 40) * (1 if k % 2 else -1)), 0); st.location = p0 + Vector((0, 0, .12 * math.sin(f * .3 + k * 1.7))); st.keyframe_insert('rotation_euler', frame=f); st.keyframe_insert('location', frame=f)
KL = Q.S['keylight'].data
for f in range(1, F + 3): KL.energy = 480 * (1 + .10 * math.sin(f * 1.3)); KL.keyframe_insert('energy', frame=f)
# ---- me
m = Q.me(); U = m.U; LIP = lambda x, y=-.26, z=.10: (x, PY + y, KZ + z); UPA = ((165, 4, 0), 14)
def pv(f, y, z, lean, ex=None, L=None, R=None, Ls=((70, 5, 0), 40), rz=180, x=0.0, wv=(0, 0, 6), **k): Q.act(m, f, (x, PY + y, KZ + z - 2.0 * U), rz, ex, 'stand', free=True, L=L, R=R, Ls=Ls, Rs=Ls, body=(lean, 0, 0), **k); Q.wave(m, f, wv[0], wv[1], wv[2], f)
def gd(f, ex=None, two=True, rz=180, **k): Q.act(m, f, (0, PY - .84, G0 - .10), rz, ex, 'stand', L=LIP(-.44) if two else None, R=LIP(.44), Ls=UPA, Rs=UPA, **k); Q.wave(m, f, 6, 0, 6, f)
gd(1, 'smirk', False, rz=232, head=(2, 70, 0), body=(2, 0, 0), la=(70, -30), le=122); gd(2.5, None, False, rz=232, head=(6, 74, 6), body=(4, 0, 0), la=(76, -30), le=126); gd(3.9, 'determined', head=(-16, 10, 0), body=(4, 0, 0), ll=(26, 4), rl=(26, 4), lk=48, rk=48)
pv(5.6, -.60, -.02, 6, L=LIP(-.44), R=LIP(.44), Ls=((100, 4, 0), 50), head=(-14, 10, 0), ll=(46, 4), rl=(-12, 4), lk=80, rk=30)
pv(7, -.44, .13, 24, 'strain', L=LIP(-.44, -.10), R=LIP(.44, -.10), Ls=((40, 6, 0), 30), head=(-12, 14, 0), ll=(-10, 6), rl=(52, 6), lk=30, rk=84, wv=(30, 0, 8))
pv(8.4, -.16, .30, 62, None, L=LIP(-.42, .62, .13), R=LIP(.42, .62, .13), Ls=((90, 0, 0), 20), head=(-34, 10, 0), ll=(30, 8), rl=(-24, 8), lk=70, rk=20, wv=(50, 0, 8))
KA = dict(la=(150, 0), ra=(120, 0), le=20, re=50); KB = dict(la=(120, 0), ra=(150, 0), le=50, re=20)
for f, y, sg in ((9.6, .06, 1), (10.8, .18, -1), (12, .32, 1), (13.2, .52, -1), (14.4, .95, 1)):               # belly on the lip, legs kick
    pv(f, y, .22, 84, None, x=.05 * sg, head=(-40, 8 * sg, 0), ll=(16, 10) if sg > 0 else (-34, 12), rl=(-34, 12) if sg > 0 else (16, 10), lk=84 if sg > 0 else 12, rk=12 if sg > 0 else 84, wv=(60, 0, 10), **(KA if sg > 0 else KB))
pv(15.8, 1.75, .20, 88, head=(-20, 0, 0), ll=(-14, 8), rl=(-6, 6), lk=8, rk=70, **KA); pv(17.2, 2.75, .20, 90, head=(-10, 0, 0), ll=(-10, 4), rl=(-6, 4), lk=78, rk=6, **KB)
pv(18.6, 4.05, .16, 96, head=(0, 0, 0), ll=(-20, 4), rl=(-6, 4), lk=60, rk=4, **KA); pv(19.8, 5.5, -.65, 120, head=(0, 0, 0), ll=(-16, 4), rl=(-10, 4), lk=20, rk=10, **KA); pv(21.2, 6.2, -2.9, 140, head=(0, 0, 0), ll=(-10, 4), rl=(-10, 4), **KA); pv(25, 6.2, -5, 140, head=(0, 0, 0), ll=(-10, 4), rl=(-10, 4), **KA)
# ---- cool sky side, soft face light
Q.fill('Cool', (-6.5, PY - 7, 7.5), 700, '#7f9cff', 2); Q.fill('Face', (-2.6, PY - 3.6, 3.6), 90, '#ffd9a8', .6); Q.fill('In', (.3, PY + 1.6, KZ + 2.6), 70, '#ffd27a', .5); Q.fill('Vio', (6, PY - 6, 8), 500, '#c07cff', 2)
cam = T.camera(*path(1)[:2], 25)
for f in range(1, F + 3, 2): l, t, le = path(f); T.cam_key(cam, f, l, t, lens=le)
W.finish(); A.render_block(s, mode, KEYF, __file__)
