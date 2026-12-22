"""Kit for shots 11-15 of Basement City: the crystal cave with ONE brick wall, and my basement behind it.   import kit_q4 as Q
AXES  brick wall = plane y 0 (as world.py). Cave = y > 0 (egg shell, y 0..14, floor z 0), stair comes down from y 10.2 (rises towards +Y). Basement = y < 0.
Q.setup(spp, pct) | Q.cave() | w = Q.wall('whole' | 'punched' | 'open') | Q.hits(w, [(f, power)]) | Q.crack(...) | Q.punch(w, f0, F)
Q.hero() -> (me, lantern) | Q.stride(...) feet solved on the ground | Q.lamp_keys(e, F, swing) | Q.camera(P, F)
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, noise
import world as W
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; V, H = W.V, W.H; put, join, light = W.put, W.join, W.light
PC = (.25, 1.375)                      # centre of the small punched hole (7 bricks)
VIO, CYA, PNK, BLU = '#a45cff', '#1fbdf2', '#ff5fb4', '#5f7bff'

def setup(spp, pct):
    s = W.setup('deep', spp, pct); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '2')); return s

# ==================================================================================== CAVE
R0, RX, RZ, DY = 2.75, 6.0, 5.6, 7.0
def shell_pt(th, s, amp=1.0):
    """Egg cave: s 0 = rim of the brick patch, 1 = widest, 2 = the stair mouth. th 0..pi (0 = +X)."""
    sn, cs = math.sin(s * math.pi / 2), math.cos(s * math.pi / 2); y = .17 + DY * (1 - cs); r0 = R0 * (1 + .10 * noise.noise(Vector((th * 2.3, 1.7, 0))) + .05 * noise.noise(Vector((th * 7, 4.4, 0))))
    if s > 1: r0 = 2.3
    ux = r0 + (RX - r0) * sn ** .8; uz = r0 * (1.10 if s < 1 else 1.45) + (RZ - r0) * sn ** .8
    p = Vector((.3 + math.cos(th) * ux, y, math.sin(th) * uz)); k = min(1, s * 5, (2 - s) * 6 + .25) * amp
    n = p * .55; d = .75 * noise.noise(n) + .42 * noise.noise(n * 2.3 + Vector((5, 1, 3))) + .20 * abs(noise.noise(n * 5.1)); c = Vector((.3, DY, 1.2)); return p + (c - p).normalized() * d * k * 1.15
def cave_mat():
    return W.stone('DeepSt', '#40479c', '#6a46a6', '#a4559f', .36)
def floor_mat():
    """Violet rock floor with shallow mirror puddles (noise mask: dark, glossy, no bump)."""
    if 'DeepFl' in B._M: return B._M['DeepFl']
    g = V.mk('DeepFl'); N, L, p = g.N, g.L, g.p; P = g.g.outputs['Position']; a = g.noise(P, .42, 2, .3); pud = g.rng(a, .53, .555); f = g.noise(P, 3.2, 5)
    col = g.mix(g.rng(g.noise(P, .8, 3), .35, .65), '#544a9a', '#7c5a9c'); col = g.mix(g.rng(f, .35, .7, .45, 0), col, '#241c4c'); rim = g.math('MULTIPLY', g.rng(a, .505, .53), g.math('SUBTRACT', 1.0, pud)); col = g.mix(g.math('MULTIPLY', rim, .55), col, '#2a2258'); col = g.mix(pud, col, '#2c3d8c')
    L.new(col, p.inputs['Base Color']); L.new(g.rng(pud, 0, 1, .80, .03), p.inputs['Roughness']); L.new(g.math('MULTIPLY', pud, .72), p.inputs['Metallic'])
    b = N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .06; L.new(g.math('MULTIPLY', g.math('SUBTRACT', 1.0, g.rng(a, .50, .535)), .6), b.inputs['Strength']); L.new(f, b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p); return g.m
CRY = [  # x, y, z, size, tilt x, tilt y, colour, kind
    (-3.15, 1.25, 0, 2.0, -14, -16, VIO, 0), (-3.9, 2.6, 0, 2.7, 6, 12, CYA, 1), (-2.55, .75, 0, 1.0, -20, 14, PNK, 2), (3.65, 1.2, 0, 2.4, -10, 14, CYA, 2), (3.1, .7, 0, 1.05, -24, -8, VIO, 3), (4.5, 2.7, 0, 2.9, 4, -10, PNK, 0),
    (-4.7, 5.4, 0, 3.1, 0, 14, VIO, 3), (-4.3, 8.0, 0, 2.4, 8, 10, PNK, 1), (5.0, 5.6, 0, 2.8, 0, -14, BLU, 1), (4.4, 8.2, 0, 2.2, 10, -10, VIO, 2), (-2.4, 10.8, 0, 1.7, 10, 14, CYA, 0), (2.9, 11.0, 0, 1.9, 12, -10, PNK, 3),
    (-1.7, .62, 3.10, 1.0, 150, -16, CYA, 1), (2.35, .62, 3.05, 1.1, 152, 18, VIO, 0), (.75, .62, 3.50, .80, 156, 6, PNK, 3), (-3.4, 3.2, 4.6, 1.9, 178, 14, BLU, 2), (3.8, 3.6, 4.7, 2.0, 180, -12, CYA, 0), (0, 4.6, 5.5, 1.7, 182, 0, VIO, 1), (-1.9, 7.6, 5.4, 2.0, 178, 8, PNK, 2), (2.4, 8.2, 5.3, 1.9, 184, -8, CYA, 3)]
def cave(stair=True, lamp=110.0, lights=('V', 'C', 'P'), power=1.0, clear=lambda x, y: False, F=60, motes=34):
    """Round crystal cave. Shell is camera only (never blocks the key light). H['cry'] = crystals with glow, H['clL'] = their lights."""
    S = cave_mat(); bm = bmesh.new(); n, m = 64, 60; g = [[bm.verts.new(shell_pt(-.06 + (math.pi + .12) * i / n, 2 * j / m)) for i in range(n + 1)] for j in range(m + 1)]
    for j in range(m):
        for i in range(n): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    W.camera_only(T.mesh_obj('CaveShell', bm, S, smooth=True))
    bm = bmesh.new(); nx, ny = 50, 60; q = [[bm.verts.new((-7.5 + 15 * i / nx, .13 + 14.6 * j / ny, 0)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx): bm.faces.new((q[j][i], q[j][i + 1], q[j + 1][i + 1], q[j + 1][i]))
    T.mesh_obj('CaveFloor', bm, floor_mat()); r = random.Random(5)
    # rim: rock lumps hugging the brick patch + rubble along the foot of the rock
    L = []
    for k in range(34):
        th = -.02 + (math.pi + .04) * k / 33 + r.uniform(-.03, .03); rr = R0 * r.uniform(1.02, 1.12); s = r.uniform(.26, .52); o = bpy.data.objects.new('r', W.K.rock_mesh(k % 3)); T.link(o); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(S); o.location = (.3 + math.cos(th) * rr, .10 + r.uniform(-.05, .08), max(.02, math.sin(th) * rr * 1.10)); o.scale = (s, s * .62, s * .9); o.rotation_euler = (0, r.uniform(0, 6), 0); L.append(o)
    for k in range(70):
        a = r.uniform(0, 6.28); x, y = .3 + math.cos(a) * r.uniform(2.9, 5.2), 6.4 + math.sin(a) * 5.6
        if clear(x, y) or y < .5 or (abs(x - .3) < 1.7 and y > 9.5): continue
        s = r.uniform(.05, .26); o = bpy.data.objects.new('r', W.K.rock_mesh(k % 3).copy()); T.link(o); o.data.materials.clear(); o.data.materials.append(S); o.location = (x, y, s * .3); o.scale = (s,) * 3; o.rotation_euler = (0, 0, r.uniform(0, 6)); L.append(o)
    [setattr(p, 'use_smooth', True) for o in L for p in o.data.polygons]; put(join(L, 'CaveRocks'), (0, 0, 0))
    H['cry'] = []
    for x, y, z, s, tx, ty, c, k in CRY:
        if clear(x, y) and z < 1: continue
        o = put(W.crystal(k), (x, y, z), (rad(tx), rad(ty), r.uniform(-.3, .3)), s, name='Cry'); o.color = (*B.lin(c), 1); H['cry'].append(o)
    for k in range(34):   # small shards everywhere near the walls
        a = r.uniform(0, 6.28); x, y = .3 + math.cos(a) * r.uniform(2.6, 4.6), 6.2 + math.sin(a) * r.uniform(3.6, 5.6)
        if clear(x, y) or y < .55 or (abs(x - .3) < 1.6 and y > 9): continue
        o = put(W.crystal(k), (x, y, 0), (r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(0, 6)), r.uniform(.22, .6), name='CryS'); o.color = (*B.lin(r.choice((VIO, CYA, PNK, BLU))), 1); H['cry'].append(o)
    H['clL'] = [light(f'Cl{k}', p, w * power, c, .5) for k, p, w, c in (('V', (-2.7, 2.3, 1.6), 230, VIO), ('C', (3.3, 2.6, 1.7), 230, CYA), ('P', (-3.4, 7.2, 1.7), 200, PNK), ('B', (3.6, 7.4, 1.7), 200, BLU)) if k in lights]
    if stair:
        St = W.two('DeepStep', '#8f7fc0', '#5f5296', .9, .8); o = [B.rbox('s', (2.7 + .02 * k, .60, .5), (.3, 10.42 + k * .42, .20 * (k + 1) - .25), St, None, .03) for k in range(11)]
        for sx in (-1, 1): o += [B.rbox('pw', (.34, .62, .62 + .2 * k), (.3 + sx * 1.52, 10.36 + k * .6, .10 * k + .22), S, None, .06, rot=(0, 0, r.uniform(-.06, .06))) for k in range(8)]
        for sx in (-1, 1): x = .3 + sx * 1.55; o += [B.rbox('lp', (.40, .40, 1.0), (x, 9.95, .5), S, None, .05), T.cyl('lc', .20, .26, .10, (x, 9.95, 1.05), W.Br(), seg=8), T.cyl('lg', .15, .19, .30, (x, 9.95, 1.25), B.glow('StLamp', '#ffb84a', 2.2), seg=8, smooth=False), T.cyl('lt', .28, .03, .20, (x, 9.95, 1.50), W.Br(), seg=8)]
        put(join(o, 'CaveStair'), (0, 0, 0)); bk = T.box('StairDark', (9, .2, 9), (.3, 14.9, 3.5), M_dark()); W.camera_only(bk)
        if lamp: light('StL', (-.95, 9.6, 1.35), lamp, '#ffae4a', .12)
    if motes:
        me = {c: join([T.sphere('mo', .009, (0, 0, 0), B.glow(f'Mote{c}', c, 1.1), seg=8, ring=6)], f'P_mote{c}') for c in ('#7fd8ff', '#ff9ae8')}
        for k in range(motes):
            o = put(me[r.choice(list(me))], (0, 0, 0), s=r.uniform(.6, 1.3), name='mote'); p = Vector((r.uniform(-3.4, 4.0), r.uniform(.9, 9.5), r.uniform(.3, 4.2))); a = r.uniform(0, 6.28)
            for f in range(-6, F + 13, 12): A.key_obj(o, f, p + Vector((math.sin(a + f * .05) * .16, math.cos(a * 2 + f * .04) * .12, f * .006)))
def M_dark(): return B.mat('StairDk', '#16246a', .9, emit=.34, haze=False)

# ==================================================================================== WALL
def in_punch(x, z, g=1.0): return ((x - PC[0]) / (.62 * g)) ** 2 + ((z - PC[1]) / (.45 * g)) ** 2 < 1
def _plug(name, test, th=.16):
    bm = bmesh.new(); vs = {}; s = .125; v = lambda a, b: vs.setdefault((round(a, 3), round(b, 3)), None) or vs.__setitem__((round(a, 3), round(b, 3)), bm.verts.new((a, 0, b))) or vs[(round(a, 3), round(b, 3))]
    for i in range(36):
        for j in range(26):
            a, b = -2.0 + i * s, j * s
            if W.in_hole(a + s / 2, b + s / 2, 1.10) and test(a + s / 2, b + s / 2): bm.faces.new((v(a, b), v(a + s, b), v(a + s, b + s), v(a, b + s)))
    for q in bm.verts:   # broken, not sawn: the edge of the small hole is chipped (same chips on both mortar pieces, so the whole wall has no slits)
        n = sum(punch_cell(q.co.x + dx * .06, q.co.z + dz * .06) for dx in (-1, 1) for dz in (-1, 1))
        if 0 < n < 4: r = random.Random(round(q.co.x * 8) * 100 + round(q.co.z * 8)); q.co.x += r.uniform(-.045, .045); q.co.z += r.uniform(-.045, .045)
    o = T.mesh_obj(name, bm, B._M['Mortar']); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = th; m.offset = 0; return o
def punch_cell(x, z):
    """Mortar cell that leaves with the 7 punched bricks (3 rows: 4 / 6 / 4 half bricks)."""
    row = math.floor(z / .25); return (row == 5 and -.5 < x < 1.0) or (row in (4, 6) and -.25 < x < .75)
def wall(state='whole'):
    """w: loose bricks split in w['pin'] (the 7 that get punched out) and w['ring'] (the rest of the big hole). whole / punched / open."""
    w = W.brick_wall(); w['plug'].hide_render = True;
    for o in (w['static'], w['mortar']):
        bm = bmesh.new(); me = o.data; bm.from_mesh(me); out = [f for f in bm.faces if (lambda c: ((c.x - .3) / (R0 * 1.10)) ** 2 + (c.z / (R0 * 1.18)) ** 2 > 1)(f.calc_center_median())]; bmesh.ops.delete(bm, geom=out, context='FACES'); bm.to_mesh(me); bm.free()   # no brick ends poking out of the rock
    w['pin'] = [(o, p) for o, p in w['loose'] if in_punch(p.x, p.z)]; w['ring'] = [(o, p) for o, p in w['loose'] if not in_punch(p.x, p.z)]
    if state != 'open': w['p_ring'] = _plug('PlugRing', lambda x, z: not punch_cell(x, z))
    if state == 'whole': w['p_in'] = _plug('PlugIn', punch_cell)
    if state != 'whole': [setattr(o, 'hide_render', True) for o, _ in (w['pin'] if state == 'punched' else w['loose'])]
    return w
STUB = [(-.40, 1.115, .42, -9), (.90, 1.135, .46, 7), (-.36, 1.63, .36, 12), (.86, 1.62, .34, -8), (.10, .985, .30, 4), (.58, 1.77, .28, -14), (-.56, 1.39, .22, 6), (1.05, 1.36, .20, -10)]
def stubs(f0=None):
    """Broken half bricks left in the edge of the small hole. f0 = frame they appear (the punch)."""
    o = []
    for k, (x, z, l, a) in enumerate(STUB):
        q = put(brick_c(k), (x, .012 * (-1) ** k, z), (rad(4 * (-1) ** k), rad(a), rad(3)), (l, .96, .92), name=f'stub{k}'); o.append(q)
        if f0: B.show(q, 1, False); B.show(q, f0, True)
    return o
def brick_c(k):
    """Brick with one rough broken end."""
    key = f'P_brkc{k % 4}'
    if key not in W._P:
        me = W.brick(k).copy(); r = random.Random(k)
        for v in me.vertices:
            if v.co.x > .15: v.co.x -= r.uniform(.0, .16); v.co.z *= r.uniform(.82, 1.0)
        W._P[key] = me
    return W._P[key]
def hits(w, hs, F=60, c=PC, only=None, skip_after=None):
    """Knocks from the other side: at each (frame, power) the bricks near c jump out (power = metres at the centre), shake and settle a little crooked."""
    r = random.Random(6)
    for i, (o, p) in enumerate(only or w['loose']):
        d = math.hypot(p.x - c[0], p.z - c[1]); k = math.exp(-(d / .85) ** 2); off = Vector(); rot = Vector(); A.key_obj(o, 1, p, (0, 0, 0))
        for f, a in hs:
            q = a * k * r.uniform(.55, 1.25); t = Vector((r.uniform(-1, 1) * 9, r.uniform(-1, 1) * 5, r.uniform(-1, 1) * 9)) * k * a / .05; dl = d * .55; f0 = f + dl
            if skip_after and f0 + 4 > skip_after: continue
            A.key_obj(o, f0 - .5, p + off, rot); A.key_obj(o, f0 + .7, p + off + Vector((0, q, 0)), rot + t); off = off + Vector((0, q * .22, -.002 * k)); rot = rot + t * .22
            A.key_obj(o, f0 + 1.9, p + off + Vector((0, q * .30, 0)), rot - t * .15); A.key_obj(o, f0 + 3.2, p + off, rot)
def grit(f0, n=22, c=PC, seed=1, F=60, spread=.9, out=1.0, y=.16):
    """Crumbs of mortar jump off the wall and roll on the floor."""
    r = random.Random(seed); mo = B._M['Mortar']; ps = []
    for j in range(3): b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.0); [setattr(v, 'co', v.co * r.uniform(.7, 1.2)) for v in b.verts]; q = T.mesh_obj('gr', b, mo if j else W.two('Brk0', *W.BRK[0], 5, .85)); ps.append(join([q], f'P_grit{seed}{j}'))
    for k in range(n):
        s = r.uniform(.010, .034); o = put(ps[k % 3], (0, 0, 0), s=s, name='grit'); p = Vector((c[0] + r.gauss(0, spread * .5), y, max(.2, c[1] + r.gauss(0, spread * .45)))); v = Vector((r.uniform(-.7, .7), r.uniform(.5, 2.0) * out, r.uniform(-.2, 1.4))); f = f0 + r.uniform(0, 1.4); B.show(o, 1, False); B.show(o, f, True); A.key_obj(o, f, p, (0, 0, 0)); ro = Vector(); wv = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 60
        while f < F + 2 and v.length > .02:
            for _ in range(4):
                h = 1 / 48; v.z -= 9.8 * h; p = p + v * h
                if p.z < s * .8 and v.z < 0: p.z = s * .8; v = Vector((v.x * .6, v.y * .6, -v.z * .3 if v.z < -.6 else 0)); wv *= .6
            ro += wv; f += 1; A.key_obj(o, f, p, ro)
            if p.z <= s * .81 and v.xy.length < .06: break
def soft_mat(name='SoftDust', c='#e8c6a8', a=.42, glow=.25):
    """See-through dust: solid in the middle, fades to nothing at the edge of each puff."""
    if name in B._M: return B._M[name]
    g = V.mk(name); N, L = g.N, g.L; lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; p = g.p; p.inputs['Base Color'].default_value = (*B.lin(c), 1); p.inputs['Roughness'].default_value = 1; p.inputs['Specular IOR Level'].default_value = 0; p.inputs['Emission Color'].default_value = (*B.lin(c), 1); p.inputs['Emission Strength'].default_value = glow * T.gain() * .5
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(g.math('MULTIPLY', g.math('POWER', g.math('SUBTRACT', 1.0, g.rng(lw.outputs['Facing'], .0, .62)), 2.2), a), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(p.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs['Surface']); return g.m
def _soft(k, m):
    key = f'P_soft{k % 3}{m.name}'
    if key not in W._P:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        for v in bm.verts: v.co *= 1 + .28 * noise.noise(v.co * 1.3 + Vector((k % 3 * 5.0, 0, 0)))
        o = T.mesh_obj(key, bm, m, smooth=True); o.visible_shadow = False; W._P[key] = join([o], key); W._P[key].shade_smooth()
    return W._P[key]
def dust_falls(f0, n=16, c=PC, seed=2, w=1.6, size=.21, m=None):
    """Thin mortar dust sifting down the bricks (see-through puffs that stretch as they fall)."""
    r = random.Random(seed); m = m or soft_mat()
    for k in range(n):
        p = Vector((c[0] + r.uniform(-.5, .5) * w, .24 + r.uniform(0, .14), c[1] + r.uniform(-.3, .7))); o = put(_soft(k, m), p, (0, 0, r.uniform(0, 6)), .001, None, 'df'); o.visible_shadow = False; g = r.uniform(0, 1.2); s = size * r.uniform(.6, 1.2)
        for t, dz, k_ in ((-.5, 0, .001), (1, -.04, .55), (4, -.32, 1.0), (8, -.80, 1.15), (13, -1.2, .001)): q = max(.001, s * k_); A.key_obj(o, f0 + g + t, p + Vector((r.uniform(-.03, .03), .05 + t * .014, max(dz, .10 - p.z))), None, (q, q * .8, q * 1.35))
def puffs(f0, loc, d=(0, 1, .2), n=14, reach=1.4, size=.30, seed=4, m=None, life=13, y=.3):
    """Soft see-through dust burst from loc along d."""
    r = random.Random(seed); m = m or soft_mat(); D = Vector(d)
    for k in range(n):
        v = (D + Vector((r.uniform(-1, 1) * .8, r.uniform(-.2, .6), r.uniform(-1, 1) * .6))) * reach * r.uniform(.4, 1); p = Vector(loc) + Vector((r.uniform(-.35, .35), r.uniform(0, .15), r.uniform(-.28, .28))); o = put(_soft(k, m), p, (r.uniform(0, 6),) * 3, .001, None, 'pf'); o.visible_shadow = False; s = size * r.uniform(.6, 1.2); g = r.uniform(0, 1)
        for t, u, k_ in ((-.3, 0, .001), (.8, .30, .6), (3, .65, 1.0), (7, .88, 1.15), (life, 1.05, .001)): A.key_obj(o, f0 + g + t, p + v * u, None, max(.001, s * k_))

def crack_mat(name, c, e):
    """Ribbon that grows: visible where attribute u < value node 'Grow'."""
    if name in B._M: return B._M[name]
    g = V.mk(name); N, L = g.N, g.L; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'u'; em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*B.lin(c), 1); em.inputs['Strength'].default_value = e * T.gain(); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(g.math('LESS_THAN', at.outputs['Fac'], g.val('Grow', 0.0)), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs['Surface']); return g.m
def _ribbon(name, lines, wd, y, m, inside=None):
    """lines = [(points, u0, u1)] jagged ribbons on the brick faces; inside = keep only the part (not) in the punched hole."""
    bm = bmesh.new(); lay = bm.verts.layers.float.new('u')
    for pts, u0, u1 in lines:
        n = len(pts); tot = sum((pts[k + 1] - pts[k]).length for k in range(n - 1)); a = 0; col = []
        for k, p in enumerate(pts):
            if k: a += (pts[k] - pts[k - 1]).length
            t = a / tot; d = (pts[min(n - 1, k + 1)] - pts[max(0, k - 1)]).normalized(); q = Vector((-d.y, d.x)); h = wd * (.35 + .65 * math.sin(math.pi * min(.98, .18 + t * .82))) * (.8 + .4 * ((k * 7) % 3) / 2); ab = []
            for sg in (-1, 1): v = bm.verts.new((p.x + q.x * h * sg, y, p.y + q.y * h * sg)); v[lay] = u0 + (u1 - u0) * t; ab.append(v)
            col.append((ab, p))
        for (a_, p), (b_, p2) in zip(col, col[1:]):
            mid = (p + p2) / 2
            if inside is None or punch_cell(mid.x, mid.y) == inside: bm.faces.new((a_[0], a_[1], b_[1], b_[0]))
    return T.mesh_obj(name, bm, m)
def jag(pts, step=.075, amp=.045, seed=1):
    r = random.Random(seed); P = [Vector(p) for p in pts]; o = []
    for a, b in zip(P, P[1:]):
        n = max(2, int((b - a).length / step)); d = (b - a).normalized(); q = Vector((-d.y, d.x)); o += [a.lerp(b, k / n) + q * (r.uniform(-1, 1) * amp if k else 0) for k in range(n)]
    return o + [P[-1]]
def crack(i, f0, pts, branches=(), seed=1, grow=3.0, y=.148, wd=.034):
    """Crack number i grows along pts (x, z) from f0. Returns (outside objects, inside objects): hide the inside ones at the punch."""
    ls = [(jag(pts, seed=seed), 0, .8)] + [(jag(b, seed=seed + 3 + k), u, min(1, u + .35)) for k, (u, b) in enumerate(branches)]; dk, hot = crack_mat(f'CrkD{i}', '#1c0a12', .5), crack_mat(f'CrkH{i}', '#ffb352', 2.4); o = {s: [_ribbon(f'cr{i}d{s}', ls, wd, y, dk, s), _ribbon(f'cr{i}h{s}', ls, wd * .27, y + .003, hot, s)] for s in (False, True)}
    for m in (dk, hot):
        for f, v in ((1, 0), (f0, 0), (f0 + grow, 1.02), (f0 + 60, 1.03)): V.key_val(m, 'Grow', f, v)
    return o[False], o[True]
def punch(w, f0, F, power=.75, inside=(), seed=3):
    """The 7 middle bricks and their mortar fly out at f0; crack parts there disappear with them."""
    for o in list(inside) + [w['p_in']]: B.show(o, 1, True); B.show(o, f0, False)
    W.burst(dict(plug=w['plug'], loose=w['pin']), f0, F, power, seed, hit=(PC[0], PC[1] + .30), edge=99, spread=2.6, crumbs=34, floor=0.0); [B.show(w['plug'], f, False) for f in (1, f0)]
def burst_done(w, avoid=(), **kw):
    """Hole already open, bricks lying where they fell (from kit_q1: W.burst with a past f0 keys the closed wall at frame 1, so drop those keys). avoid = [(x, y, r)] kept free."""
    W.burst(w, -40, 60, 1.0, edge=99, floor=0.0, **kw); w['plug'].animation_data_clear(); w['plug'].hide_render = True
    for o, _ in w['loose']:
        fr = max((k.co.x, k.co.y) for k in B._fcurves(o.animation_data.action)[0].keyframe_points if k.co.x < 1)[0]; v = {}
        for fc in B._fcurves(o.animation_data.action): v[(fc.data_path, fc.array_index)] = fc.evaluate(fr)
        o.animation_data_clear(); o.hide_render = False
        for (p, i), x in v.items(): getattr(o, p)[i] = x
        for ax, ay, ar in avoid:
            d = Vector((o.location.x - ax, o.location.y - ay))
            if d.length < ar: d = d.normalized() * ar; o.location.x, o.location.y = ax + d.x, ay + d.y
def warm_back(y=-1.3, name='WarmBack'):
    """Glowing haze behind the small hole: hot in the middle, burnt orange outside (hides my basement until shot 15)."""
    g = V.mk(name); N, L = g.N, g.L; d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; L.new(g.g.outputs['Position'], d.inputs[0]); d.inputs[1].default_value = (PC[0] - .15, y, PC[1] + .22); em = N.new('ShaderNodeEmission'); n = g.noise(g.g.outputs['Position'], 2.2, 3); L.new(g.ramp(g.math('ADD', d.outputs['Value'], g.math('MULTIPLY', n, .35)), [(.12, '#fff0c0'), (.32, '#ffbe5c'), (.60, '#e8762e'), (1, '#7a2c1c')]), em.inputs['Color']); em.inputs['Strength'].default_value = T.gain() * 1.05; L.new(em.outputs[0], N['Material Output'].inputs['Surface']); return T.box(name, (3.6, .05, 3.0), (PC[0], y, PC[1]), g.m)
def settle(w, avoid=(), seed=2, G=0.0):
    """Fallen bricks lie flat, side by side or squarely on one other brick: never tilted in the air, never through each other or a crystal."""
    r = random.Random(seed); done = []; av = list(avoid) + [(q.location.x, q.location.y, .30 + .30 * q.scale.x) for q in H['cry'] if q.location.z < .5]
    for o, _ in sorted(w['loose'], key=lambda q: -q[0].scale.x):
        s = o.scale.x; x, y = o.location.x, max(.42, o.location.y); z = G + .1075 * s
        for _ in range(80):
            m = False
            for ax, ay, ar in av:
                d = math.hypot(x - ax, y - ay)
                if d < ar: x += (x - ax) / max(d, .01) * (ar - d + .02); y += (y - ay) / max(d, .01) * (ar - d + .02) + .01; m = True
            if s > .5:
                for q in done:
                    d = math.hypot(x - q[0], y - q[1])
                    if d < .53: x += (x - q[0]) / max(d, .01) * (.54 - d) + r.uniform(-.02, .02); y += (y - q[1]) / max(d, .01) * (.54 - d); m = True
            if y < .40: y = .40 + r.uniform(0, .1); m = True
            if not m: break
        a = r.uniform(0, 3.14)
        if s > .5: done.append((x, y))
        o.location = (x, y, z); o.rotation_euler = (0, 0, a)
def close_gap():
    """world.py basement(): the walls stop at 3.1 but the ceiling starts at 3.27, cave light shows in the gap."""
    Pa = B._M['BasePaint']; [T.box('gap', s, p, Pa) for s, p in (((8.4, .15, .36), (-.4, -6.6, 3.24)), ((.15, 6.6, .36), (-4.57, -3.3, 3.24)), ((.15, 6.6, .36), (3.77, -3.3, 3.24)))]
def rubble(pts, seed=2):
    """Fallen bricks lying flat on the floor: pts = (x, y, yaw, flat z, tilt)."""
    for k, (x, y, yaw, z, t) in enumerate(pts): put(W.brick(k), (x, y, z), (rad(90) if t == 1 else rad(t if t else 0), 0, rad(yaw)), name=f'rub{k}')

# ==================================================================================== CAST / CAMERA
def hero(name='me', lan='L', power=300.0):
    m = W.me(name); e = W.lantern(m, lan, power, name + 'Lan') if lan else None
    if e: e.location.z = -.88 * m.U        # the wire handle sits inside the fist (at -1.02 U it pokes out of a bent hand)
    return m, e
def stride(c, f0, f1, a, b, rot=0, period=8, over=None, phase=0, sw=24, kn=42, expr=None, end=True):
    """Walk with the soles solved on the ground at every key."""
    a, b = Vector(a), Vector(b); q = period / 4; f = f0; i = phase
    while f <= f1 + .01:
        t = (f - f0) / max(.01, f1 - f0); s = [1, 0, -1, 0][i % 4]; d = dict(la=(-s * sw, 8), ra=(s * sw, 8), le=16, re=18, ll=(s * sw * .9, 0), rl=(-s * sw * .9, 0), lk=kn * (.2 if s > 0 else (.9 if s < 0 else .6 * (i % 4 == 3))), rk=kn * (.2 if s < 0 else (.9 if s > 0 else .6 * (i % 4 == 1))), body=(4, s * 4, 0), head=(-2, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        A.plant(c, f, a.lerp(b, t), rot, 'stand', expr if i == phase else None, None, **d); f += q; i += 1
def lamp_keys(e, F, swing=((0, 0, 0),), power=None, flick=.07, yaw=0, seed=2):
    """Lantern hangs straight, swings after each kick (frame, degrees, seconds-ish decay), light flickers a little."""
    def ex(f):
        x = 3 * math.sin(f * .42); y = 2.5 * math.sin(f * .33 + 1)
        for f0, a, dc in swing:
            if f > f0 and a: x += a * math.exp(-(f - f0) / dc) * math.sin((f - f0) * 1.05); y += .5 * a * math.exp(-(f - f0) / dc) * math.sin((f - f0) * .9)
        return x, y, yaw
    W.upright(e, range(1, F + 2), ex); l = next(o for o in e.children if o.type == 'LIGHT').data; v = l.energy; r = random.Random(seed)
    for f in range(1, F + 3, 2): l.energy = v * (1 + r.uniform(-flick, flick)); l.keyframe_insert('energy', frame=f)
    l.energy = v; return l
def camera(P, F):
    """P = [(frame, loc, target, lens)]: one smooth Catmull-Rom move keyed every frame."""
    cam = T.camera(P[0][1], P[0][2], P[0][3])
    def path(f):
        i = max(0, min(len(P) - 2, next((k for k in range(len(P) - 1) if P[k][0] <= f <= P[k + 1][0]), len(P) - 2))); f0, f1 = P[i][0], P[i + 1][0]; t = min(1, (f - f0) / (f1 - f0)); c = lambda k: P[max(0, min(len(P) - 1, k))]
        def g(j):
            q = [Vector(c(i + k)[j]) if j < 3 else Vector((c(i + k)[3], 0, 0)) for k in (-1, 0, 1, 2)]; ts = [c(i + k)[0] for k in (-1, 0, 1, 2)]
            m0 = (q[2] - q[0]) / max(1, ts[2] - ts[0]) * (f1 - f0); m1 = (q[3] - q[1]) / max(1, ts[3] - ts[1]) * (f1 - f0); return q[1] * (2 * t ** 3 - 3 * t * t + 1) + m0 * (t ** 3 - 2 * t * t + t) + q[2] * (3 * t * t - 2 * t ** 3) + m1 * (t ** 3 - t * t)
        return g(1), g(2), g(3)[0]
    for f in range(1, F + 3): T.cam_key(cam, f, *path(f)[:2], lens=path(f)[2])
    return cam
def flicker_crystals(hs, F):
    """Crystal lights dip and flare at each hit."""
    for o in H['clL']:
        v = o.data.energy; o.data.keyframe_insert('energy', frame=1)
        for f in hs:
            for df, k in ((-.5, 1), (.7, .30), (1.6, 1.25), (2.6, .55), (4.5, 1)): o.data.energy = v * k; o.data.keyframe_insert('energy', frame=f + df)
        o.data.energy = v
def shadow_spot(loc, tgt, w, energy=9000, c='#ffb060', size=46, r=.07):
    """Light that only falls on the wall, rocks and floor, so I throw a giant shadow without being burnt out."""
    l = bpy.data.lights.new('ShadowSpot', 'SPOT'); l.energy = energy; l.color = B.lin(c); l.spot_size = rad(size); l.spot_blend = .5; l.shadow_soft_size = r; o = bpy.data.objects.new('ShadowSpot', l); T.link(o); o.location = loc; T.aim(o, Vector(tgt)); k = bpy.data.collections.new('ShadowRecv')
    for q in [w['static'], w['mortar'], w['plug']] + [w[x] for x in ('p_ring', 'p_in') if x in w] + [b for b, _ in w['loose']] + [bpy.data.objects[n] for n in ('CaveRocks', 'CaveShell')]: k.objects.link(q)
    o.light_linking.receiver_collection = k; b = bpy.data.collections.new('ShadowBlock')
    for q in bpy.data.objects:
        if q.type == 'MESH' and q.name.startswith('me'): b.objects.link(q)
    o.light_linking.blocker_collection = b; return o
def args():
    import sys; a = sys.argv[sys.argv.index('--') + 1:]; return a[0], int(a[1]) if len(a) > 1 else 40, int(a[2]) if len(a) > 2 else 12
def done(s, mode, KEYF, file): W.finish(); A.render_block(s, mode, KEYF, file)
