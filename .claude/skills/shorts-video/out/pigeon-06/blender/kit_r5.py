"""r5 helpers: shots 26-31. lawbook, dust, feather, sheets, the judge without his robe, flying robe"""
from world import *
import clay, claybody; from clay import ico
from claybody import ik, unit
def rnd(i, n=0): return (math.sin(12.9898 * i + 78.233 * n + 3.1) * 43758.5453) % 1
def shift(names, dx=0, dy=0, dz=0):
    """moves finished objects (judge(), court() are fixed at x = 0)"""
    for n in names:
        o = bpy.data.objects.get(n)
        if o: o.location.x += dx; o.location.y += dy; o.location.z += dz
def lawbook(F, M, f=0, W=46, D=44, T=9, col='#8c1f2c', flips=()):
    """very thick law book, z up, spine = x axis at y 0. half 1 lies at y 0..W, the other at -W..0. f 0 open .. 1 shut (the -y half swings over on top). flips = 0..1 = sheets in the air (0 at -y, 1 at +y)"""
    for s in (1, -1):
        m = M if s > 0 else M @ Tr(0, 0, 2 + T) @ Rx(-180 * f) @ Tr(0, 0, -2 - T)
        bx(F, (0, s * W / 2, 1), (D, W, 2.2), col, m, seed=1); bx(F, (0, s * (W / 2 - .8), 2 + T / 2), (D - 4, W - 3.5, T), '#efe3c6', m, seed=2)
        for z in (.25, .5, .75): bx(F, (0, s * (W / 2 - .8), 2 + T * z), (D - 3.6, W - 3.1, .5), '#cdbb92', m, seed=3)
        for x in (D / 2 - 3.5, -D / 2 + 3.5): bx(F, (x, s * (W - 3.5), .7), (7.6, 7.6, 2.4), '#f0b428', m, seed=4)
    F.tube([(-D / 2, -.6, 1 + (T + 1) * f), (D / 2, -.6, 1 + (T + 1) * f)], 2.2 + (T - .6) * f, col, 10, .45 if f > .5 else 1, M, side=(0, 1, 0), lump=0)
    for i, q in enumerate(flips):
        b = 9 * math.sin(math.pi * q); m = M @ Tr(0, 0, 2 + T) @ Rx(180 - 180 * q) @ Rz(90); page(F, m, [((W - 3) * u, b * math.sin(math.pi * u ** .8) * (1 if q < .5 else 1)) for u in (0, .12, .25, .4, .55, .7, .85, 1)], D - 5, seed=i)
def feather(F, p, a=0, b=0, k=1.0, col='#5d6884'):
    m = Tr(*p) @ Rz(a) @ Ry(b) @ Sc(k); F.tube([(-7, 0, .8), (-3, 0, 0), (3, 0, 0), (8, 0, 1.4)], (1.0, 2.6, 2.8, .7), col, 7, .16, m, side=(0, 0, 1), lump=.05); F.tube([(-11, 0, 2), (-3, 0, .5), (7, 0, 1.4)], .32, '#e9e6de', 5, M=m, lump=0)
def sheet(F, p, a, b, c, k=1.0, col='#fffaf0', seed=0, w=19, l=26, bend=4):
    """one loose page (w x l cm), softly bent"""
    m = Tr(*p) @ Rz(a) @ Ry(b) @ Rx(c) @ Sc(k); page(F, m, [(l * (i / 6 - .5), bend * math.sin(3.6 * (i / 6 - .5) + seed)) for i in range(7)], w, col, seed)
def page(F, m, prof, w, col='#fffaf0', seed=0):
    """strip along the profile [(x, z)], w wide along y, .35 thick, with faint lines of print"""
    V, T_ = [], []
    for x, z in prof: V += [(x, -w / 2, z), (x, w / 2, z), (x, -w / 2, z + .35), (x, w / 2, z + .35)]
    for i in range(len(prof) - 1): a = 4 * i; b = a + 4; T_ += [(a, a + 1, b + 1), (a, b + 1, b), (a + 2, b + 3, a + 3), (a + 2, b + 2, b + 3)]
    F.add(V, T_, col, 'clay', m, jit=.015, seed=seed)
def puff_mat():
    m = bpy.data.materials.get('r5_puff')
    if m: return m
    m = bpy.data.materials.new('r5_puff'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); x = N.new('ShaderNodeMixShader'); d = N.new('ShaderNodeBsdfDiffuse'); tr = N.new('ShaderNodeBsdfTransparent'); lw = N.new('ShaderNodeLayerWeight'); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'
    lw.inputs[0].default_value = .5; mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .15; mr.inputs[2].default_value = .95; mr.inputs[3].default_value = .52; mr.inputs[4].default_value = 0
    K.new(a.outputs[0], d.inputs[0]); K.new(lw.outputs[1], mr.inputs[0]); K.new(mr.outputs[0], x.inputs[0]); K.new(tr.outputs[0], x.inputs[1]); K.new(d.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs[0]); return m
def puffs(name, f, x, y, z, yaw=-90):
    """like put(), but everything f(F) adds is soft see-through dust"""
    F = Fig(); f(F)
    if not F.P: return
    F.P = [(v, t, c, 1, r) for v, t, c, m, r in F.P]; F.build(name, (x, y, z), .01, yaw); o = bpy.data.objects[name]; o.visible_shadow = False
    for i in range(len(o.data.materials)): o.data.materials[i] = puff_mat()
    bpy.context.scene.cycles.transparent_max_bounces = 40
def smoke(F, p, u, n=40, R=70, r=12, seed=0, up=.6, flat=.35, col='#c9b185'):
    """dust cloud that bursts from p (cm) and thins out: use inside puffs(). u 0..1 its life"""
    if not 0 < u < 1: return
    e = 1 - (1 - u) ** 3
    for i in range(n):
        a = 6.283 * (i + rnd(i, seed)) / n; d = R * (.35 + .75 * rnd(i, seed + 1)) * e; k = r * (.6 + .8 * rnd(i, seed + 2)) * (.35 + .75 * e) * min(1, (1 - u) * 2.5); v, tt = ico(3)
        F.add(v * np.array((k, k, k * .8)) * (1 + .13 * np.sin(v @ np.array((3.1, 4.3, 2.7)) + i))[:, None] + np.array((p[0] + d * math.cos(a) * flat * 1.6, p[1] + d * math.sin(a), p[2] + R * up * rnd(i, seed + 3) * e + 2)), tt, mix(col, '#ffffff', .4 * rnd(i, seed + 4)), 'skin')
