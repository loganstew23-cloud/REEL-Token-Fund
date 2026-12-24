"""Shot 3, day 100. TOP (0 - 2.3 s): welding mask down, he welds the second arm on, joint by joint: ghost lines turn into metal; mask up, one step back, proud.
BOTTOM (2.3 - 4 s): the ceiling lamp flickers and dies; he glances up at it, then sinks back to the phone."""
import math, random, bpy
import life as L
from life import V, W, smooth
s = L.Shot(3); r1 = s.room[1]
A, B, R = s.man('A', 1), s.man('B', 0), s.bot('R1', 1, built=17)
# ---- robot: arm parts 17 shoulder, 18 upper arm, 19 elbow, 20 forearm, 21 hand (his right arm = screen left)
R.pose(0, p=(1.0, 1.9), yaw=-18); R.eyes.key(0, 0)
for t, n in ((.62, 18), (.80, 19), (1.22, 20), (1.38, 21), (1.80, 22)): R.built(t, n)
RL = R.rest('rh')                                 # the new arm hangs; he pulls it out by the hand and lets go: it swings, so it really is on
def swing(t):
    if t < 2.16: return .20 * smooth(1.88, 2.12, t)
    x = t - 2.16; c = math.cos(6.4 * x) * math.exp(-1.9 * x) * .20; return c if c > 0 else c * .35
for i in range(0, 56): t = 1.86 + i * .04; q = swing(t); R.pose(t, rhl=(RL[0] - q, 0, RL[2] + q * q * .9))
# ---- welding: spots, times
F, S_ = L.fwd(-18), L.left(-18); o = V((1.0, 1.9, 0)) - S_ * .325
P = [o + F * .095 + V((0, 0, 1.41)), o + F * .070 + V((0, 0, 1.115)), o + F * .050 + V((0, 0, .82))]
WELD = [(.12, .80, P[0]), (1.02, 1.38, P[1]), (1.58, 1.82, P[2])]
for a, b, p in WELD: s.spark(1, p, a, b, 1.7)
DIR = V((.74, .55, .10)).normalized(); LEN = .235
tip = L.Tr()
for t, p in ((0, P[0] - DIR * .03), (.12, P[0]), (.80, P[0] - V((0, 0, .03))), (1.02, P[1]), (1.38, P[1] - V((0, 0, .02))), (1.58, P[2]), (1.84, P[2])): tip.key(t, p)
for i in range(int(1.84 / .06) + 1): t = i * .06; A.pose(t, rh=V(tip(t)) - DIR * LEN)
# ---- builder
FL, FR = (.26, 1.90, .045), (-.16, 1.70, .045)
A.pose(0, p=(.06, 1.78), yaw=88, h=.83, lean=15, nod=16, lf=FL, rf=FR, lh=(.61, 2.0, 1.22), re=(-.7, -.3, -.8), le=(.3, -.3, -1))
A.pose(.82, p=(.06, 1.78), h=.83, lean=15, nod=16, lh=(.61, 2.0, 1.22)); A.pose(1.02, h=.78, lean=22, nod=22, lh=(.615, 2.0, .95)); A.pose(1.38, p=(.06, 1.78), h=.78, lean=22, nod=22, lh=(.615, 2.0, .95))
A.pose(1.58, p=(.04, 1.78), h=.66, lean=31, nod=22, lh=(.61, 1.99, .775)); A.pose(1.84, p=(.04, 1.78), h=.66, lean=31, nod=22, lh=(.61, 1.99, .775))
A.pose(2.06, h=.78, lean=16, nod=12, rhl=(-.22, .16, -.02)); A.pose(1.88, lh=(.61, 1.99, .775)); A.pose(2.12, lh=(.42, 2.05, .81)); A.pose(2.16, lh=(.41, 2.05, .815)); A.pose(2.2, p=(.02, 1.78))
A.pose(2.12, rf=FR, lf=FL); A.pose(2.22, rf=(-.28, 1.70, .12)); A.pose(2.34, rf=(-.42, 1.70, .045)); A.pose(2.34, lf=FL); A.pose(2.46, lf=(.08, 1.88, .11)); A.pose(2.58, lf=(-.10, 1.86, .045))
A.pose(2.24, yaw=88, turn=0, le=(.3, -.3, -1)); A.pose(2.62, p=(-.26, 1.78), yaw=46, turn=34, h=.885, lean=-4, nod=2, lhl=(.13, .05, .06), rhl=(-.27, .07, -.10), le=(1, -.35, .1)); A.pose(4, lean=-3, nod=4)     # proud: hand on the hip
# ---- welding mask: down while he welds, flips up on his head afterwards
def shell(name, r0, r1_, a0, a1, z0, z1, m, e, n=20):       # bent plate around the head, front = -Y
    vs = []
    for rr in (r0, r1_):
        for z in (z0, z1): vs += [(rr * math.sin(a0 + (a1 - a0) * i / n), -rr * math.cos(a0 + (a1 - a0) * i / n), z) for i in range(n + 1)]
    q = n + 1; fs = []
    for i in range(n): a, b, c, d = i, q + i, 2 * q + i, 3 * q + i; fs += [(c, c + 1, d + 1, d), (a + 1, a, b, b + 1), (b, d, d + 1, b + 1), (a, a + 1, c + 1, c)]
    fs += [(0, 2 * q, 3 * q, q), (n, q + n, 3 * q + n, 2 * q + n)]; return W.mesh(name, vs, fs, m, e, bevel=.006)
mk = W.link(bpy.data.objects.new('mask', None), r1); mk.rotation_mode = 'QUATERNION'; dark = W.mat('mask', rgb=(.03, .05, .11), rough=.28, coat=.8); glass = W.mat('glass', rgb=(.35, .68, 1), emit=.6); ge = glass.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
shell('mask', .158, .172, -1.35, 1.35, -.13, .10, dark, mk); shell('glass', .170, .177, -.62, .62, -.005, .058, glass, mk); shell('band', .152, .162, -math.pi, math.pi, -.012, .016, dark, mk, 40)
flip = L.Tr().key(0, 0).key(2.02, 0).key(2.34, 78).key(2.46, 70)
def mask(t):
    J = A.J; mk.location = J['head']; up = J['up2']; tq = L.Quaternion(up, math.radians(J['turn'])); m = L.mat3(-up, tq @ J['face']); mk.rotation_quaternion = L.Quaternion(tq @ J['side'], -math.radians(flip(t))) @ m.to_quaternion()
    on = any(a <= t < b for a, b, _ in WELD); ge.default_value = 5 if on else .5
s.on(mask)
# ---- torch in his right hand + its hose to the toolbox
te = W.link(bpy.data.objects.new('torch', None), r1); te.rotation_mode = 'QUATERNION'
W.cylinder('grip', (0, 0, -.05), (0, 0, .09), .019, dark, te); W.cylinder('neck', (0, 0, .09), (0, 0, .175), .011, W.mat('steel', rgb=(.55, .6, .7), rough=.25, metal=1), te); W.cylinder('nozzle', (0, 0, .17), (0, 0, .215), .016, W.mat('steel'), te)
hose = W.line([(0, 0, 0)] * 41, .009, 1.6, r1, 'hose'); hose.data.materials.clear(); hose.data.materials.append(W.mat('hosem', rgb=(.02, .028, .05), rough=.5))
def torch(t):
    h = V(A.J['rh']); w = smooth(1.86, 2.06, t); d = DIR.lerp(V((.45, -.25, -.85)).normalized(), w).normalized(); te.location = h; te.rotation_quaternion = d.to_track_quat('Z', 'Y')
    a = h - d * .05; fl = V((-.34, 1.42, .012)); tb = V((-1.36, 1.10, .10)); b = a - d * .16
    for i, q in enumerate(hose.data.splines[0].points):
        u = i / 40
        if u < .5: v = u * 2; c1, c2 = b, V((-.10, 1.45, .02)); c = a * (1 - v)**3 + c1 * 3 * v * (1 - v)**2 + c2 * 3 * v * v * (1 - v) + fl * v**3
        else: v = u * 2 - 1; c = fl.lerp(tb, v) + V((0, .07 * math.sin(v * math.pi * 2), 0)); c.z = .012 + .12 * max(0, (v - .8) / .2)**2
        q.co = (*c, 1)
s.on(torch)
# ---- falling embers and the hot spot that cools down
rn = random.Random(7); em = W.mat('spark', rgb=(.6, .85, 1), emit=50); E = []
for a, b, p in WELD:
    for _ in range(int(80 * (b - a))): E.append((rn.uniform(a, b), rn.uniform(.35, .75), p, V((rn.uniform(-1.5, .9), rn.uniform(-1.5, -.2), rn.uniform(-.2, 1.9))), W.cylinder('ember', (0, 0, -.5), (0, 0, .5), .0028, em, r1, 5)))
for q in E: q[4].rotation_mode = 'QUATERNION'
hot = []
for k, (a, b, p) in enumerate(WELD): m = W.mat(f'hot{k}', rgb=(.6, .85, 1), emit=1); c = p - F * .012; hot.append((a, b, W.cylinder('hot', c - S_ * .035, c + S_ * .035, .009, m, r1, 10), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']))
def embers(t):
    for t0, life, p, v, o in E:
        x = t - t0; o.hide_render = not 0 <= x < life
        if o.hide_render: continue
        q = p + v * x + V((0, 0, -4.9 * x * x)); w = v + V((0, 0, -9.8 * x))
        if q.z < .01: o.hide_render = True; continue
        o.location = q; o.rotation_quaternion = w.to_track_quat('Z', 'Y'); f = 1 - x / life; o.scale = (f, f, max(.012, w.length * .018))
    for a, b, o, e in hot: o.hide_render = not a < t < b + .9; e.default_value = 25 * (1 - smooth(b, b + .9, t))
s.on(embers)
# ---- bottom: he scrolls; lamp stutters, dies; glance up; back down
ph = s.phone(B); up, dn = dict(lhl=(.06, .32, .28), rhl=(-.06, .32, .28)), dict(lhl=(.06, .30, .20), rhl=(-.06, .30, .20))
B.pose(0, p=L.SEAT['p'], yaw=-12, h=.50, lean=5, nod=46, lf=(.74, 1.55, .045), rf=(.42, 1.58, .045), **up)
B.pose(2.80, yaw=-12, lean=5, nod=46, **up); B.pose(3.06, yaw=-26, lean=-9, nod=-28, **dn); B.pose(3.44, yaw=-26, lean=-9, nod=-28, **dn); B.pose(3.76, yaw=-12, lean=6, nod=47, **up)
main = s.dim(0, 'main')
FL_ = [(0, 1), (2.28, .15), (2.34, 1), (2.44, .3), (2.48, .05), (2.54, .9), (2.62, .1), (2.67, .6), (2.70, 1.25), (2.76, 0)]     # steps, no fades
for i, (t, v) in enumerate(FL_):
    if i: main.key(t - .012, FL_[i - 1][1])
    main.key(t, v)
# the lamp has to be ON before it can die: more light, the glass shade glows with it, and the grey front light sinks a little with it
for (l, e) in s.lamps[(0, 'main')]: l.data.color = (.70, .84, 1)
s.lamps[(0, 'main')] = [(l, e * 1.8) for l, e in s.lamps[(0, 'main')]]
LX = s.lamps[(0, 'main')][0][0]; near = lambda q: (q.matrix_world.translation - LX.matrix_world.translation).length < 1.2
bpy.context.view_layer.update(); shade = []
for o in bpy.data.objects:
    if o.type == 'MESH' and near(o) and 'lamp' in o.name.lower():
        for q in o.material_slots: print('LAMPMAT', o.name, q.material.name); q.material = q.material.copy() if q.material.users > 1 else q.material; shade.append(q.material)
glow = []
for m in shade:
    pr = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if pr and 'glass' in m.name.lower() or pr and len(shade) == 1: pr.inputs['Emission Color'].default_value = (.62, .8, 1, 1); glow.append(pr.inputs['Emission Strength'])
front = s.dim(0, 'front')
for t, v in main.k: front.key(t, .72 + .28 * min(1, v[0]))
white = []                                        # dead glass is dark glass
for m in shade[:1] + shade[2:]:
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; [m.node_tree.links.remove(k) for k in list(i.links)]; white.append(i)
def lampglow(t):
    for i in white: k = .10 + .55 * min(1, main(t)); i.default_value = (k * .8, k * .9, k * 1.1, 1)
    for g in glow: g.default_value = .02 + 1.6 * main(t)
s.on(lampglow)
s.run()
