"""helpers of r4 (shots 23 to 29)"""
from world import *
def about(F, c, yaw=0, pitch=0, roll=0): F.M = Tr(*c) @ Rz(yaw) @ Ry(pitch) @ Rx(roll) @ Tr(-c[0], -c[1], -c[2])     # turns all that is drawn after it round the point c (cm)
def fcow(t, name, x, y, z, yaw=0, k=1.0, pitch=0, roll=0, f=None, legs=16, p=0, **kw):
    """floating cow: x, y, z = the middle of its BODY in m, turns round it. f(F, H) draws more on its head"""
    def g(F): about(F, (0, 0, 92), 0, pitch, roll); H = cow(F, None, t + p, legs=legs, **kw); f and f(F, H)
    put(name, g, x, y, z - .92 * k, yaw, k=.01 * k)
def moons(t, x=-1.6, y=9, z=5, R=60, dx=1.5, dz=.7): put('moonA', lambda F: moon(F, (0, 0, 0), R), x, y, z, -80); put('moonB', lambda F: moon(F, (0, 0, 0), R * .72), x + dx, y + .5, z + dz + .04 * wave(t, .4), -110)
def chunk(F, p, r, seed=1):                                                 # a loose bit of cloud
    q = np.random.RandomState(seed)
    for i in range(6): F.blob(A3(p) + q.uniform(-.62, .62, 3) * r * [1.2, 1, .7], (r * q.uniform(.5, .8),) * 3, CLOUD, 3, .04, seed=i)
def fridge(F, M, col='#8fe0d0', magnets=1):                                 # 58 x 60 x 120, front +x, foot at z 0
    bx(F, (0, 0, 60), (54, 60, 120), col, M, seed=1); [bx(F, (28.5, 0, z), (4, 57, h), mix(col, '#ffffff', .18), M, seed=2) for z, h in ((38, 72), (98, 42))]; [F.tube([(32, 22, a), (35, 22, a + 2), (35, 22, b - 2), (32, 22, b)], 1.6, '#e6e9ee', 7, M=M, lump=0, mat='horn') for a, b in ((44, 70), (82, 106))]
    if magnets: [F.blob((31, y, z), (1, 3.4, 3.4), c, 2, .04, M, seed=3) for y, z, c in ((-14, 104, '#ff4f9a'), (-4, 92, '#ffd24a'), (-18, 58, '#e0342e'), (4, 62, '#2f63e0'))]
def washer(F, M, t=0):                                                      # 56 x 58 x 58
    bx(F, (0, 0, 29), (54, 58, 58), '#f4f5f8', M, seed=1); bx(F, (27.6, 0, 52), (1.6, 54, 9), '#2f63e0', M, seed=2); ring(F, (28, 0, 25), 17, 3, '#aab2c0', 'x', M, 22); F.blob((27, 0, 25), (3, 15, 15), '#5a86b8', 3, .02, M, mat='horn'); [F.blob((29, 16 - 9 * i, 52), (1.6, 2.6, 2.6), c, 2, 0, M) for i, c in enumerate(('#ffd24a', '#ff4f9a'))]
def laundry(F, M, seed=1):                                                  # round basket, clothes hang over its rim
    F.tube([(0, 0, 0), (0, 0, 24)], (19, 24), '#f0c070', 14, M=M, lump=.02, ends=False); q = np.random.RandomState(seed)
    for i, c in enumerate(('#ff4f9a', '#2f63e0', '#ffd24a', '#ffffff', '#35c06a', '#8a4fd0', '#ff7a1e')): a = 2 * math.pi * i / 7 + .3; r = q.uniform(8, 16); F.blob((r * math.cos(a), r * math.sin(a), 25 + q.uniform(0, 8)), (12, 12, 9), c, 2, .14, M, seed=i)
    for i, (a, c) in enumerate(((.2, '#ffffff'), (-.75, '#ff4f9a'), (1.3, '#35c06a'))): d = A3((math.cos(a), math.sin(a), 0)); F.tube([d * 18 + [0, 0, 27], d * 27 + [0, 0, 24], d * 27.5 + [0, 0, 8]], (6, 8, 6.5), c, 8, .25, M, side=tuple(d), seed=i)
def bigswitch(F, a, w=96, h=150):
    """old brass and china light switch, middle of the plate at 0, front +x. a = lever, deg above level (+ up). Returns the point where the lever ends"""
    bx(F, (-3, 0, 0), (8, w, h), '#fff6e2', seed=1); [F.tube([(1, s * (w / 2 - 3), -h / 2 + 3), (1, s * (w / 2 - 3), h / 2 - 3)], 3.4, GOLD, 9, lump=0, mat='horn') for s in (1, -1)]; [F.tube([(1, -w / 2 + 3, s * (h / 2 - 3)), (1, w / 2 - 3, s * (h / 2 - 3))], 3.4, GOLD, 9, lump=0, mat='horn') for s in (1, -1)]
    for s in (1, -1): F.blob((2, 0, s * 58), (3, 6, 6), GOLD, 3, 0, mat='horn'); bx(F, (4.6, 0, s * 58), (1, 9.5, 1.6), '#8a5a12', None, Rx(35), seed=2)
    F.tube([(0, 0, 0), (7, 0, 0)], (31, 28), GOLD, 26, lump=0, mat='horn', ends=False); F.tube([(5, 0, 0), (9, 0, 0)], (23, 20), '#d8942a', 26, lump=0, mat='horn', ends=False); bx(F, (9.4, 0, 0), (1.5, 15, 34), '#3a2a18', seed=3)
    d = A3((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); F.tube([d * 2, d * 30, d * 48], (6, 8, 10), RED, 14, lump=0, mat='horn'); F.blob(d * 52, (12.5, 12.5, 12.5), RED, 4, 0, mat='horn'); F.tube([d * 38, d * 41], (10.4, 10.8), GOLD, 14, lump=0, mat='horn', ends=False); return d * 52
def hbird(F, s=.5, y=0, hroll=14, hpitch=-8, up=1.6, **k):
    """hero8 with free words for the halo (hroll, hpitch), so that roll / pitch stay the body's"""
    o = hero(F, s, **k); halo(F, o['head'], y, hroll, hpitch, up); return o
def flask(F, M, col, k=1.0, full=.6, kind=0):
    """lab glass, foot at 0: 0 = cone, 1 = round, 2 = tube. The glass is a solid pale shape with the coloured juice below"""
    M = M @ Sc(k); g = '#d5ecf2'
    if kind == 0: F.tube([(0, 0, 0), (0, 0, 14 * full)], (9, 9 - 6 * full), col, 14, M=M, lump=0, mat='horn'); F.tube([(0, 0, 14 * full), (0, 0, 14), (0, 0, 21)], (9 - 6 * full, 3, 2.8), g, 14, M=M, lump=0, mat='horn'); F.tube([(0, 0, 20.4), (0, 0, 22)], 3.6, g, 14, M=M, lump=0, mat='horn', ends=False)
    elif kind == 1: F.blob((0, 0, 8), (8.4, 8.4, 8.2), col, 3, 0, M, mat='horn'); F.tube([(0, 0, 14), (0, 0, 25)], 2.6, g, 12, M=M, lump=0, mat='horn'); F.tube([(0, 0, 24.4), (0, 0, 26)], 3.5, g, 12, M=M, lump=0, mat='horn', ends=False)
    else: F.tube([(0, 0, 1), (0, 0, 10)], 2.1, col, 10, M=M, lump=0, mat='horn'); F.tube([(0, 0, 10), (0, 0, 18)], 2.1, g, 10, M=M, lump=0, mat='horn'); F.tube([(0, 0, 17.6), (0, 0, 18.8)], 2.7, g, 10, M=M, lump=0, mat='horn', ends=False)
def goo(F, p, r, col, t, seed=1):                                           # wobbling ball of juice that hangs in the air
    a = 1 + .16 * math.sin(6 * t + seed); F.blob(p, (r * a, r / a, r * (1 + .12 * math.sin(5 * t + 2 * seed))), col, 3, 0, mat='wet'); q = np.random.RandomState(seed)
    for i in range(3): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); F.blob(A3(p) + d * r * (1.5 + .5 * t), (r * q.uniform(.14, .3),) * 3, col, 2, 0, mat='wet')
def sheet_(F, M, seed=1, bend=5):                                           # sheet of paper 21 x 29 with a drawing, both sides
    V = []; n = 6
    for i in range(n + 1): x = -14.5 + 29 * i / n; V += [(x, -10.5, bend * math.sin(.35 * i + seed)), (x, 10.5, bend * math.sin(.35 * i + seed + .5))]
    T_ = [t for i in range(n) for a in [2 * i] for t in ((a, a + 2, a + 1), (a + 1, a + 2, a + 3))]; F.add(V, T_ + [t[::-1] for t in T_], '#fffdf4', 'clay', M, seed=seed)
def bigrec(F, M, col=RED):
    """receiver() for close-ups: smooth, no pinch in the middle, holes in the cups. Lies along y, 28 long, cups look down (-z)"""
    F.tube([(0, 11.5 * math.sin(a), 2.6 * math.cos(a) - .8) for a in np.linspace(-1.35, 1.35, 11)], (2.3, 2.0, 1.75, 1.6, 1.6, 1.65, 1.6, 1.6, 1.75, 2.0, 2.3), col, 16, M=M, lump=0, mat='horn', side=(1, 0, 0)); d = mix(col, '#000000', .25)
    for s in (1, -1): F.tube([(0, 11 * s, 1.4), (0, 11.1 * s, .2), (0, 11.3 * s, -2.2), (0, 11.4 * s, -3.2)], (2.2, 3.5, 4.3, 4.4), col, 24, M=M, lump=0, mat='horn', side=(1, 0, 0), ends=False); F.tube([(0, 11.4 * s, -2.9), (0, 11.42 * s, -3.6)], (4.5, 4.2), d, 24, M=M, lump=0, mat='horn', side=(1, 0, 0), ends=False); [F.blob((2.1 * math.cos(a), 11.42 * s + 2.1 * math.sin(a), -3.65), (.42, .42, .2), '#1c1418', 1, 0, M) for a in np.linspace(0, 5.24, 6)]
def bwalk(d, step=9, lift=5):
    """hero's feet after he has gone d cm (model units, /s) along his nose, and the head bob 0..1"""
    fe = []; ph = d / (2 * step / .6)
    for i in range(2):
        f = (ph + .5 * i) % 1
        if f < .6: fe.append((2 + step * (1 - 2 * f / .6), 7 * (1 - 2 * i), 0))
        else: u = (f - .6) / .4; fe.append((2 + step * (-1 + 2 * ease(u)), 7 * (1 - 2 * i), lift * math.sin(math.pi * u)))
    return fe, (2 * ph) % 1
def spot(loc, at, watt, deg, col=(1, .95, .82), blend=.25, size=.05):
    l = bpy.data.lights.new('spot', 'SPOT'); l.energy = watt; l.spot_size = math.radians(deg); l.spot_blend = blend; l.color = col; l.shadow_soft_size = size; o = bpy.data.objects.new('spot', l); bpy.context.scene.collection.objects.link(o); o.location = loc; from mathutils import Vector; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def lightcone(top, foot, r0, r1, a=.16, power=1.6, col=(1, .93, .75, 1)):
    """cone of dusty light from top to foot (m) that fades out at its sides, you can see through it"""
    m = bpy.data.materials.new('cone'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; e, tr, x = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'); e.inputs[0].default_value = col; e.inputs[1].default_value = power; f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .35; r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = -a; r.inputs[2].default_value = a
    K.new(f.outputs['Facing'], r.inputs[0]); K.new(r.outputs[0], x.inputs[0]); K.new(tr.outputs[0], x.inputs[1]); K.new(e.outputs[0], x.inputs[2]); K.new(x.outputs[0], N['Material Output'].inputs[0]); n = 48; V = []
    for c, r_ in ((top, r0), (foot, r1)): V += [(c[0] + r_ * math.cos(2 * math.pi * i / n), c[1] + r_ * math.sin(2 * math.pi * i / n), c[2]) for i in range(n)]
    me = bpy.data.meshes.new('cone'); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.polygons.foreach_set('use_smooth', [True] * n); me.materials.append(m); ob = bpy.data.objects.new('cone', me); bpy.context.scene.collection.objects.link(ob); ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
# ------------------------------------------------------------------ copied from kit_r3: LIVING ROOM of the sign lady (place='room'). 4 m wide, camera side open. She kneels at LADY; HOLE = where the sign comes through the ceiling (z CEIL)
LADY, HOLE, CEIL = (-.12, 2.55), (.78, 2.75), 2.62
def rug(F, r=105):
    for i, (k, c) in enumerate(((1, '#ff4f9a'), (.84, '#ffd24a'), (.66, '#18a08a'), (.48, '#ff7a3c'), (.30, '#fff4dc'))): F.tube([(0, 0, .6 + .5 * i), (0, 0, 1.4 + .5 * i)], r * k, c, 40, lump=0, side=(1, 0, 0), ends=False)
def ceiling_(F, hole=0, w=430, y0=-260, y1=470):
    """plates in the xy plane at z 0 with a ragged hole, radius 46 * hole, at HOLE; broken laths and crumbs of plaster hang from the edge"""
    hx, hy = HOLE[0] * 100, HOLE[1] * 100; q = np.random.RandomState(3); n = 48; A = 2 * math.pi * np.arange(n) / n; R = 46 * hole * (1 + .16 * np.sin(5 * A + 1) + q.uniform(-.13, .13, n)); I = np.stack([hx + R * np.cos(A), hy + R * np.sin(A)], 1); O = []
    for a in A:                                                             # ray from the hole to the edge of the room
        c, s = math.cos(a), math.sin(a); k = min(((w / 2 - hx) / c if c > 1e-6 else (-w / 2 - hx) / c if c < -1e-6 else 1e9), ((y1 - hy) / s if s > 1e-6 else (y0 - hy) / s if s < -1e-6 else 1e9)); O.append((hx + k * c, hy + k * s))
    O = np.array(O); V = [(*p, 0) for p in I] + [(*p, 0) for p in O] + [(*p, 9) for p in I]; T_ = []
    for i in range(n): j = (i + 1) % n; T_ += [(i, n + i, n + j), (i, n + j, j), (i, j, 2 * n + j), (i, 2 * n + j, 2 * n + i)]
    V += [(-w / 2, y1, 0), (w / 2, y1, 0), (w / 2, y0, 0), (-w / 2, y0, 0)]; F.add(V, T_, '#f6efe0', 'clay', jit=.02)
    for c in range(4): X, Y = ((-w / 2, y1), (w / 2, y1), (w / 2, y0), (-w / 2, y0))[c]; m = 4 * n + 0; k = np.argsort(np.hypot(O[:, 0] - X, O[:, 1] - Y))[:2]; F.add([(*O[k[0]], 0), (*O[k[1]], 0), (X, Y, 0)], [(0, 1, 2), (0, 2, 1)], '#f6efe0', 'clay', jit=.02)
    if hole > .05:
        for i in range(0, n, 3): a = A[i]; l = q.uniform(8, 20) * hole; p = A3((*I[i], 0)); F.tube([p + [6 * math.cos(a), 6 * math.sin(a), 1], p + [-l * .5 * math.cos(a), -l * .5 * math.sin(a), -2 - l * .25], p + [-l * math.cos(a), -l * math.sin(a), -4 - l * .8]], (2.2, 1.8, .5), ('#d9a066', '#f6efe0')[i % 2], 6, .5, seed=i)
def _beammat():
    m = bpy.data.materials.get('sunbeam')
    if not m:
        m = bpy.data.materials.new('sunbeam'); m.use_fake_user = True; m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; e, tr, x = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'); e.inputs[0].default_value = (1, .86, .5, 1); e.inputs[1].default_value = 2.2; f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .35; r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.inputs[1].default_value = -.075; r.inputs[2].default_value = .075
        K.new(f.outputs['Facing'], r.inputs[0]); K.new(r.outputs[0], x.inputs[0]); K.new(tr.outputs[0], x.inputs[1]); K.new(e.outputs[0], x.inputs[2]); K.new(x.outputs[0], N['Material Output'].inputs[0])
    return m
def beam(r=.44, dx=-.35, dy=-.25, name='beam'):
    """soft shaft of sunlight from HOLE down to the floor"""
    n = 40; V = []; [V.append((HOLE[0] + dx * u + r * (1 + .25 * u) * math.cos(a), HOLE[1] + dy * u + r * (1 + .25 * u) * math.sin(a), CEIL * (1 - u) + .03)) for u in (0, 1) for a in 2 * math.pi * np.arange(n) / n]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.polygons.foreach_set('use_smooth', [True] * n); me.materials.append(_beammat()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
def livingroom(t, hole=0, catlook=1):
    """whole room without the lady. hole 0 = whole ceiling, 1 = hole (r 46 cm) with laths, sky and a sunbeam. Floor z .01, back wall y 4.3, side walls x +-2.05, ceiling CEIL (it throws no shadow, so the room stays bright)"""
    floor('#b9774a'); put('bk', lambda F: wall(F, 440, 300, '#2fa8a0', '#ffd24a'), 0, 4.3, 0, -90); [put('sd%d' % s, lambda F: wall(F, 700, 300, '#38b4a8', '#ffd24a'), 2.05 * s, 1.0, 0, 180 if s > 0 else 0) for s in (1, -1)]
    put('ceil', lambda F: ceiling_(F, hole), 0, 0, CEIL); c = bpy.data.objects['ceil']; c.visible_shadow = False; c.visible_diffuse = False; hole > .05 and beam(.44 * hole)
    put('rug', rug, LADY[0], LADY[1], .012); put('couch', lambda F: couch(F, 170, '#ff7a3c'), -.25, 3.82, 0, -90); put('cush', lambda F: (cushion(F, (6, -50, 60), '#ffd24a'), cushion(F, (6, 48, 60), '#c85ae0')), -.25, 3.82, 0, -90)
    put('plant', lambda F: plant(F, 1.25, 3), -1.62, 3.75); put('pic', lambda F: bird_picture(F, np.eye(4)), -.25, 4.20, 1.75, -90)
    def lampf(F): F.tube([(0, 0, 0), (0, 0, 3)], (17, 15), '#8a4fd0', 16, lump=0, side=(1, 0, 0)); F.tube([(0, 0, 2), (0, 0, 138)], 1.8, GOLD, 8, lump=0, mat='horn'); F.tube([(0, 0, 122), (0, 0, 158)], (25, 14), '#ff9cc4', 16, lump=.01, side=(1, 0, 0), ends=False); F.blob((0, 0, 138), (6, 6, 8), '#fff0c0', 2, 0, mat='glow')
    put('lamp', lampf, 1.55, 3.85)
    for i, (x, y, h) in enumerate(((-.62, 2.20, 15), (-.52, 1.90, 9), (.18, 1.84, 11), (.38, 2.06, 17), (-.70, 2.55, 11))): put('cnd%d' % i, lambda F: (F.tube([(0, 0, 0), (0, 0, 1.6)], (6.5, 7.5), ('#8a4fd0', '#ffd24a', '#2f63e0')[i % 3], 14, lump=0, side=(1, 0, 0)), candle(F, (0, 0, 1.6), t, i, h)), x, y, .035)
KNEEL = dict(hip=(0, 0, 34), feet=((-25, 9, 1, 62), (-25, -9, 1, 62)), knees=(1, 1))
