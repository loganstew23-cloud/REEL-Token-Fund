"""Quarter 3 kit: THE HALL OF STOLEN SKY and the giant door (shots 09, 10, 11).   import kit_q3 as Q
Axes: the hall runs along Y. Gate with the keyhole at y = Q.Y_GATE (-60), giant door at y = Q.Y_DOOR (72). Bays of 12 m: bay k = y 12k .. 12k+12, pillars at y = 12k.
      Carpet |x| < 2.9, polished floor to the shelves (front |x| 8.6, back 13), shelf boards at Q.LEV, arches to z 33, star vault above.
SET   Q.start(spp, pct, F, azim) -> scene | Q.hall(k0, k1, F, gaps={(side, k)}) | Q.gate() | Q.door(F) | Q.dust(F, box) | Q.key_dir(azim, elev, energy)
ITEMS Q.jar(loc, R, H) + Q.jar_stars(...) hero jar with free stars | Q.jar_far(loc, s, v) cheap | Q.comet(loc, F, c) | Q.bolt_bottle | Q.planet | Q.moon | Q.towels | Q.scrolls
      Q.aurora_rail(loc, F) | Q.cloud_leash(loc, F) | Q.Rainbow(loc, rz) .uncurl(f, 0..1) | Q.block(loc, s, k) | Q.crayon
Walls, vault and arches do not block light rays (soft violet ambient reaches the floor: never black)."""
import world as W
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
M, V, NT, mk, join, put, two = B.mat, W.V, W.NT, W.mk, W.join, W.put, W.two
rad, tau = math.radians, math.tau
Y_GATE, Y_DOOR, BAY = -60.0, 72.0, 12.0
LEV = (7.4, 14.0, 20.4, 26.4); XF, XB = 8.6, 13.2
_P = {}
CUB = ['#ff5fa8', '#3fb8ff', '#ffa63f', '#8f5cff', '#2fd6b8', '#ff6a5a', '#5f7bff', '#e05cff']
G = lambda: M('HallGold', '#ffc24a', .30, .40, .14)
Brs = lambda: M('HallBrass', '#f0ae3c', .3, .4, .12)

# ==================================================================================== scene
def start(spp, pct, F, azim=0, elev=52, e=1.2, c=(.86, .80, 1.0), amb=.55):
    _P.clear(); q = list(W.MODES['hall']); q[5] = amb; W.MODES['hall'] = tuple(q); s = W.setup('hall', spp, pct); T.anim_setup(F); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RTHREADS', '2')); s.cycles.transparent_max_bounces = 14
    key_dir(azim, elev, e, c); return s
def key_dir(azim, elev=52, e=1.2, c=(.86, .80, 1.0)):
    """Soft key light: azim 0 = from -Y (behind a walker to +Y), 180 = from +Y."""
    o = W.H['sun']; o.rotation_euler = (rad(90 - elev), 0, rad(azim)); o.data.energy = e; o.data.color = c; o.data.angle = rad(8)
def dim(k):
    """Turn down the self-glow of walls, floor, carpet and shelf backs (call before finish): the door light then rules."""
    for n, m in B._M.items():
        if n.startswith(('Hall', 'PlumWood', 'Storm', 'Cub', 'Gate', 'Door')) and n != 'HallGold':
            for q in m.node_tree.nodes:
                if q.type == 'BSDF_PRINCIPLED': q.inputs['Emission Strength'].default_value *= k
                elif q.type == 'EMISSION' and n in ('CubGlow', 'HallVault'):
                    if q.inputs['Strength'].is_linked: l = q.inputs['Strength'].links[0]; s = l.from_socket; x = m.node_tree.nodes.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = k; m.node_tree.links.new(s, x.inputs[0]); m.node_tree.links.new(x.outputs[0], q.inputs['Strength'])
def ghost(o, shadow=True):
    """Seen by camera and mirrors only: lets the soft ambient light through."""
    o.visible_diffuse = False; o.visible_shadow = not shadow; return o
def bob(o, F, amp=.2, per=30, ph=0.0, axis=2, step=3):
    b = o.location[axis]; f = -2
    while f <= F + 4: o.location[axis] = b + amp * math.sin(tau * f / per + ph); o.keyframe_insert('location', index=axis, frame=f); f += step
    o.location[axis] = b; return o
def spin(o, F, deg=60, axis=2):
    a = o.rotation_euler[axis]
    for k in range(5): f = -2 + (F + 6) * k / 4; o.rotation_euler[axis] = a + rad(deg) * k / 4; o.keyframe_insert('rotation_euler', index=axis, frame=f)
    return o
def lathe(name, prof, m, seg=40, smooth=True):
    bm = bmesh.new(); rows = []
    for r, z in prof: rows.append([bm.verts.new((max(r, 1e-4) * math.cos(tau * i / seg), max(r, 1e-4) * math.sin(tau * i / seg), z)) for i in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return T.mesh_obj(name, bm, m, smooth=smooth)
def proto(key, parts):
    """parts = function returning a list of objects at the origin -> one shared mesh."""
    if key not in _P: _P[key] = join(parts(), key)
    return _P[key]

# ==================================================================================== materials
def glow_c(c, k=1.15, core=.16):
    """Glow in colour c, whiter in the middle."""
    n = f'StarG{c}{k}{core}'
    if n in B._M: return B._M[n]
    g = mk(n); em = g.N.new('ShaderNodeEmission'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4; g.L.new(g.mix(g.rng(lw.outputs['Facing'], .6, .05, 0, core), c, '#ffffff'), em.inputs['Color']); em.inputs['Strength'].default_value = k * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def glass_mat(name='JarGlass', c='#cfeaff', edge='#ffffff'):
    """Cheap toy glass: clear in the middle, bright rim, painted window streaks. No refraction."""
    if name in B._M: return B._M[name]
    g = mk(name); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; fc = lw.outputs['Facing']; vt = g.N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'; g.L.new(g.g.outputs['Normal'], vt.inputs[0]); q = g.xyz(vt.outputs[0]); bf = g.g.outputs['Backfacing']; fr = g.math('SUBTRACT', 1.0, bf)
    band = lambda a, b, e=.03: g.math('MULTIPLY', g.rng(q['X'], a, a + e), g.rng(q['X'], b, b - e)); st = g.math('ADD', g.math('MULTIPLY', band(-.74, -.55), .55), g.math('MULTIPLY', band(.60, .68), .30)); st = g.math('MULTIPLY', st, g.math('MULTIPLY', fr, g.rng(g.math('ABSOLUTE', q['Y']), .55, .35)))
    rim = g.math('MULTIPLY', g.rng(fc, .66, 1.0), g.rng(bf, 0, 1, .85, .28)); a = g.math('MINIMUM', g.math('ADD', g.math('ADD', rim, st), .045), .95)
    em = g.N.new('ShaderNodeEmission'); g.L.new(g.mix(g.math('MINIMUM', g.math('MULTIPLY', st, 2.0), 1.0), c, edge), em.inputs['Color']); em.inputs['Strength'].default_value = .62 * T.gain(); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); g.L.new(a, mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def wood_mat(name='PlumWood', a='#6e2c78', b='#94429a', dark='#451c5c', scale=1.0, rough=.42, along=2):
    if name in B._M: return B._M[name]
    g = mk(name); p = g.p; mp = g.N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = tuple((.16 if i == along else 1.6) * scale for i in range(3)); g.L.new(g.tc.outputs['Object'], mp.inputs['Vector']); n = g.noise(mp.outputs[0], 1.3, 5, 1.2); c = g.ramp(n, [(.30, dark), (.46, a), (.62, b)]); g.L.new(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .17 * T.gain()
    b_ = g.N.new('ShaderNodeBump'); b_.inputs['Strength'].default_value = .25; b_.inputs['Distance'].default_value = .06; g.L.new(n, b_.inputs['Height']); g.L.new(b_.outputs[0], p.inputs['Normal']); T.add_haze(g.N, g.L, p); return g.m
def floor_mat():
    if 'HallFloor' in B._M: return B._M['HallFloor']
    g = mk('HallFloor'); p = g.p; P = g.g.outputs['Position']; q = g.xyz(P); bx = g.math('FLOOR', g.math('DIVIDE', q['X'], 1.1)); fx = g.math('FRACT', g.math('DIVIDE', q['X'], 1.1)); w = g.N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '1D'; g.L.new(bx, w.inputs['W']); fy = g.math('FRACT', g.math('ADD', g.math('DIVIDE', q['Y'], 7.0), w.outputs['Value']))
    mp = g.N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, .14, 1); g.L.new(P, mp.inputs['Vector']); n = g.noise(mp.outputs[0], 1.4, 5, 1.0); c = g.mix(w.outputs['Value'], g.ramp(n, [(.3, '#3b1a4e'), (.6, '#66306e')]), g.ramp(n, [(.3, '#33205a'), (.6, '#5a3a86')])); gap = g.math('MAXIMUM', g.math('MAXIMUM', g.rng(fx, .035, .015), g.rng(fx, .965, .985)), g.rng(fy, .008, .003)); g.L.new(g.mix(gap, c, '#1c0d30'), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .20; p.inputs['Coat Weight'].default_value = .5; p.inputs['Coat Roughness'].default_value = .06
    g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .06 * T.gain(); b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .05; g.L.new(g.math('SUBTRACT', 1.0, gap), b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(g.N, g.L, p); return g.m
def carpet_mat():
    """Crimson runner: gold border, teal edge stripe, diamonds with stars and moons, woven bump."""
    if 'HallCarpet' in B._M: return B._M['HallCarpet']
    g = mk('HallCarpet'); p = g.p; P = g.g.outputs['Position']; q = g.xyz(P); m = g.math; ax = m('ABSOLUTE', q['X']); inside = lambda v, a, b, e=.02: m('MULTIPLY', g.rng(v, a, a + e), g.rng(v, b, b - e))
    ty = m('SUBTRACT', m('FRACT', m('DIVIDE', q['Y'], 3.0)), .5); d = m('ADD', m('DIVIDE', ax, 1.75), m('MULTIPLY', m('ABSOLUTE', ty), 2.0))
    r = m('SQRT', m('ADD', m('MULTIPLY', q['X'], q['X']), m('POWER', m('MULTIPLY', ty, 3.0), 2.0))); an = m('ARCTAN2', q['X'], m('MULTIPLY', ty, 3.0)); th = m('MULTIPLY', m('ABSOLUTE', m('SUBTRACT', m('FRACT', m('ADD', m('DIVIDE', an, tau / 5), .5)), .5)), tau / 5); star = m('DIVIDE', .60 * .27 * math.sin(tau / 10), m('ADD', m('MULTIPLY', m('SINE', th), .60 - .27 * math.cos(tau / 10)), m('MULTIPLY', m('COSINE', th), .27 * math.sin(tau / 10)))); st = g.rng(m('SUBTRACT', star, r), -.012, .012)
    c = g.mix(g.rng(g.noise(P, 1.2, 4), .35, .65), '#c4184f', '#e0305e'); c = g.mix(g.rng(d, 1.03, 1.0), c, '#5b2fc0'); c = g.mix(inside(d, .90, .97), c, '#ffc24a'); c = g.mix(g.rng(m('ABSOLUTE', m('SUBTRACT', d, .74)), .035, .02), c, '#2fd0c0'); c = g.mix(st, c, '#ffd862')
    ty2 = m('SUBTRACT', m('FRACT', m('ADD', m('DIVIDE', q['Y'], 3.0), .5)), .5); r2 = m('SQRT', m('ADD', m('POWER', m('SUBTRACT', ax, 1.72), 2.0), m('POWER', m('MULTIPLY', ty2, 3.0), 2.0))); r3 = m('SQRT', m('ADD', m('POWER', m('SUBTRACT', ax, 1.86), 2.0), m('POWER', m('SUBTRACT', m('MULTIPLY', ty2, 3.0), .10), 2.0))); moon = m('MULTIPLY', g.rng(r2, .32, .30), g.rng(r3, .25, .27)); c = g.mix(moon, c, '#ffe9a8')
    c = g.mix(g.rng(ax, 2.20, 2.22), c, '#ffb93a'); c = g.mix(g.rng(ax, 2.32, 2.34), c, '#1e8fa8'); c = g.mix(m('MULTIPLY', g.rng(ax, 2.34, 2.36), g.rng(m('ABSOLUTE', m('SUBTRACT', m('FRACT', m('DIVIDE', q['Y'], .5)), .5)), .22, .18)), c, '#ff8fb8'); c = g.mix(g.rng(ax, 2.70, 2.72), c, '#ffc24a')
    g.L.new(c, p.inputs['Base Color']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .16 * T.gain(); p.inputs['Roughness'].default_value = .95; wv = m('ADD', m('SINE', m('MULTIPLY', q['X'], 90.0)), m('SINE', m('MULTIPLY', q['Y'], 90.0))); b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .012; b.inputs['Distance'].default_value = .02; g.L.new(wv, b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(g.N, g.L, p); return g.m
def cub_mat():
    """Back of a shelf cubby: its own glow colour (object colour), brightest in the middle, wallpaper dots."""
    if 'CubGlow' in B._M: return B._M['CubGlow']
    g = mk('CubGlow'); m = g.math; oi = g.N.new('ShaderNodeObjectInfo'); q = g.xyz(g.tc.outputs['Generated']); u, v = m('SUBTRACT', q['Y'], .5), m('SUBTRACT', q['Z'], .38); d = m('SQRT', m('ADD', m('MULTIPLY', m('MULTIPLY', u, u), 2.6), m('MULTIPLY', m('MULTIPLY', v, v), 2.2))); k = g.rng(d, .95, .05); pq = g.xyz(g.g.outputs['Position']); a, b = m('SUBTRACT', m('FRACT', m('DIVIDE', pq['Y'], 1.2)), .5), m('SUBTRACT', m('FRACT', m('DIVIDE', pq['Z'], 1.2)), .5); dot = g.rng(m('ADD', m('ABSOLUTE', a), m('ABSOLUTE', b)), .20, .16)
    c = g.mix(g.rng(k, 0, .9), '#341a5e', oi.outputs['Color']); c = g.mix(m('MULTIPLY', dot, .35), c, '#ffffff', 'SCREEN'); em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs['Color']); g.L.new(m('MULTIPLY', m('ADD', m('MULTIPLY', k, .62), .26), T.gain()), em.inputs['Strength']); T.add_haze(g.N, g.L, em); return g.m
def vault_mat():
    """Night-blue vault: gold star inlay, violet to blue."""
    if 'HallVault' in B._M: return B._M['HallVault']
    g = mk('HallVault'); m = g.math; P = g.g.outputs['Position']; q = g.xyz(P); vo = g.N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .42; g.L.new(P, vo.inputs['Vector']); r = g.xyz(vo.outputs['Color']); st = m('MULTIPLY', g.rng(vo.outputs['Distance'], .17, .12), g.rng(r['X'], .35, .40)); c = g.mix(g.rng(g.noise(P, .10, 3), .3, .7), '#2a2496', '#6a34b8'); c = g.mix(g.rng(q['Z'], 24, 34, .6, 0), c, '#c04fb4'); c = g.mix(st, c, '#ffd45a'); em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs['Color']); g.L.new(m('MULTIPLY', g.rng(st, 0, 1, .46, 1.2), T.gain()), em.inputs['Strength']); T.add_haze(g.N, g.L, em); return g.m
def storm_mat(name='StormSoft', top='#c8a8ff', side='#8a5ee0', deep='#5a3cc0', k=.30):
    if name in B._M: return B._M[name]
    g = mk(name); p = g.p; up = g.xyz(g.g.outputs['Normal'])['Z']; P = g.g.outputs['Position']; c = g.ramp(g.math('ADD', g.math('MULTIPLY', up, .5), g.math('MULTIPLY', g.noise(P, .5, 4), .5)), [(.10, deep), (.42, side), (.80, top)]); g.L.new(c, p.inputs['Base Color']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = k * T.gain(); p.inputs['Roughness'].default_value = .85; T.add_haze(g.N, g.L, p); return g.m
def planet_mat(k):
    S = [('#ff8a4a', '#ffd08a', '#e0523f', '#fff0c8'), ('#3fa8ff', '#9fe6ff', '#2f5fd8', '#e6fbff'), ('#ff6fb0', '#ffc0dc', '#b0409a', '#ffe6f4'), ('#5fd68a', '#d8ffb0', '#1f9a86', '#fff6b0'), ('#a87aff', '#e0c8ff', '#5f3fd0', '#ffb0f0'), ('#ffc93f', '#fff0a0', '#f08a2f', '#ffffff')][k % 6]; n = f'StarPlanet{k % 6}'
    if n in B._M: return B._M[n]
    g = mk(n); p = g.p; P = g.tc.outputs['Object']; q = g.xyz(P); w = g.noise(P, 1.1, 4, 1.5); t = g.math('FRACT', g.math('ADD', g.math('MULTIPLY', q['Z'], .95), g.math('MULTIPLY', w, .55))); c = g.ramp(t, [(0, S[0]), (.22, S[1]), (.42, S[0]), (.60, S[2]), (.78, S[3]), (1, S[0])]); g.L.new(c, p.inputs['Base Color']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .30 * T.gain(); p.inputs['Roughness'].default_value = .4; T.add_haze(g.N, g.L, p); return g.m
def fade_mat(name, stops, k=1.0, axis='Z', lo=0.0, hi=1.0, edge=None, soft=False):
    """Additive glow with a colour ramp along an object axis (comet tails, beams). stops: (pos, colour, alpha). edge = (axis, half width): soft sides."""
    if name in B._M: return B._M[name]
    g = mk(name); q = g.xyz(g.tc.outputs['Object']); t = g.N.new('ShaderNodeMapRange'); g.L.new(q[axis], t.inputs['Value']); t.inputs['From Min'].default_value = lo; t.inputs['From Max'].default_value = hi; c = g.ramp(t.outputs[0], [(a, b) for a, b, _ in stops]); al = g.ramp(t.outputs[0], [(a, '#%02x%02x%02x' % ((int(255 * x),) * 3)) for a, _, x in stops])
    em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs['Color']); s = g.math('MULTIPLY', g.math('MULTIPLY', al, g.val('Power', 1.0)), k * T.gain())
    if edge: s = g.math('MULTIPLY', s, g.rng(g.math('ABSOLUTE', q[edge[0]]), edge[1], 0.0))
    if soft: at = g.N.new('ShaderNodeAttribute'); at.attribute_name = 'soft'; s = g.math('MULTIPLY', s, g.rng(at.outputs['Fac'], 0, 1))
    g.L.new(s, em.inputs['Strength']); tr = g.N.new('ShaderNodeBsdfTransparent'); ad = g.N.new('ShaderNodeAddShader'); g.L.new(em.outputs[0], ad.inputs[0]); g.L.new(tr.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m

# ==================================================================================== hall
def _arch_pts(z0=23.0, top=32.6, x=8.3, n=22): return [(x * math.cos(math.pi * i / n), z0 + (top - z0) * math.sin(math.pi * i / n)) for i in range(n + 1)]
def _sweep(name, pts, wx, wy, m, y=0.0):
    """Square rib along an x-z curve."""
    bm = bmesh.new(); rows = []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized(); n = Vector((-d.y, d.x)); rows.append([bm.verts.new((x + n.x * s * wx / 2, y + t * wy / 2, z + n.y * s * wx / 2)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for p, q in zip(rows, rows[1:]):
        for k in range(4): bm.faces.new((p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return T.mesh_obj(name, bm, m)
def _bm(me): bm = bmesh.new(); bm.from_mesh(me); return bm
def star_obj(m, loc, rot=(0, 0, 0), s=1.0):
    """Star as an own object with material m (for join / proto)."""
    o = T.mesh_obj('st', _bm(W.star_mesh()), m, smooth=True); o.location = loc; o.rotation_euler = rot; o.scale = (s,) * 3 if isinstance(s, (int, float)) else s; return o
def _rib():
    Wd = wood_mat(); Lt = wood_mat('PlumWoodL', '#8a3f7c', '#a85490', '#5a2458'); g = G(); o = []
    for s in (-1, 1):
        o += [T.box('p', (1.3, 1.5, 23), (s * 8.45, 0, 11.5), Wd), T.box('p1', (1.9, 2.1, 1.4), (s * 8.3, 0, .7), Lt), T.box('p2', (2.0, 2.2, .22), (s * 8.3, 0, 1.5), g), T.box('p3', (1.9, 2.1, 1.2), (s * 8.3, 0, 22.6), Lt), T.box('p4', (2.0, 2.2, .24), (s * 8.3, 0, 21.9), g), T.box('p5', (.34, 1.56, 18), (s * 7.72, 0, 11.6), Lt), T.box('p6', (1.36, 1.56, .3), (s * 8.3, 0, 7.4), g), T.box('p7', (1.36, 1.56, .3), (s * 8.3, 0, 14.0), g)]
        o += [star_obj(g, (s * 8.3, t * .82, z), (0, 0, 0), (.55, .5, .55)) for z in (4.4, 10.7, 18.0) for t in (-1, 1)]
    return o + [_sweep('ar', _arch_pts(), 1.3, 1.5, Wd), _sweep('ar2', _arch_pts(23, 31.9, 7.6), .22, 1.62, g)]
def _shelf():
    """One 12 m bay of shelves on the +X side (front to -X), local y 0..12."""
    Wd = wood_mat('PlumWoodY', '#74307e', '#9a48a0', '#4c2064', along=1); g = G(); o = []
    for z in LEV: o += [T.sphere('bb', .13, (XF - .10, .95 + (BAY - 1.9) * i / 11, z - .66), glow_c('#ffd07a', 1.5, .5), seg=10, ring=6) for i in range(12)] + [T.box('b', (XB - XF, BAY - 1.3, .5), ((XF + XB) / 2, BAY / 2, z - .25), Wd), T.box('bg', (.16, BAY - 1.3, .62), (XF - .06, BAY / 2, z - .25), g)]
    return o + [T.box('u', (.34, .34, 26.4), (x, y, 13.2), Wd) for y in (.82, BAY - .82, BAY / 2) for x in ((XF + .25, XB - .4) if y != BAY / 2 else (XB - .3,))]
def hall(k0, k1, F, gaps=(), seed=1, stars=True, items=True):
    """Bays k0..k1 with full shelves both sides. gaps = {(side, k)}: open alcove (only the glowing wall) for big floor pieces."""
    y0, y1 = k0 * BAY, (k1 + 1) * BAY; r = random.Random(seed); L = y1 - y0; cy = (y0 + y1) / 2
    ghost(T.box('Floor', (30, L + 4, 1), (0, cy, -.5), floor_mat()), False); T.box('Carpet', (5.8, L + 4, .05), (0, cy, .025), carpet_mat())
    rib, sh = proto('Q_rib', _rib), proto('Q_shelf', _shelf)
    for k in range(k0, k1 + 2):
        if k * BAY < Y_DOOR - 1: ghost(put(rib, (0, k * BAY, 0)))
        if stars and k * BAY < Y_DOOR - 1:                                              # star chandelier under every arch
            e = B.empty(f'Chand{k}', (0, k * BAY, 31.6)); T.cyl('ch', .06, .06, 7.0, (0, 0, -3.5), Brs(), seg=6).parent = e; spin(put(star_mesh('#ffd04a', 1.35), (0, 0, -8.6), (0, 0, 0), 1.75, e), F, 80 + 20 * (k % 3)); T.tube('chr', [(math.cos(tau * j / 16) * 2.0, math.sin(tau * j / 16) * 2.0, -7.4) for j in range(17)], .07, Brs(), e)
            for j in range(3): a = tau * j / 3 + k; q = (math.cos(a) * 2.0, math.sin(a) * 2.0); T.cyl('ch2', .03, .03, 1.2, (*q, -8.0), Brs(), seg=5).parent = e; put(star_mesh(W.STAR_C[(k + j) % 6], 1.2), (*q, -9.1), (0, 0, a), .62, e)
            for j in range(4): a = tau * j / 4; q = T.tube('ch3', [(0, 0, -6.4), (math.cos(a) * 2, math.sin(a) * 2, -7.4)], .035, Brs(), e)
    for k in range(k0, k1 + 1):
        for s in (-1, 1):
            gap = (s, k) in gaps
            for li, (za, zb) in enumerate(zip((0,) + LEV, LEV + (31,))):                # glowing cubby backs
                bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((0, 0, 0), (0, BAY, 0), (0, BAY, zb - za), (0, 0, zb - za))]); q = ghost(T.mesh_obj('Cub', bm, cub_mat())); q.location = (s * XB, k * BAY, za); q.color = (*B.lin(CUB[(k * 3 + li * 5 + (s > 0) * 2 + 40) % 8]), 1)
            if not gap:
                put(sh, (0, k * BAY + (BAY if s < 0 else 0), 0), (0, 0, 0 if s > 0 else math.pi))
                if items: _fill(k, s, F, r)
            for j in range(3): q = put(W.puff(r.randrange(5), storm_mat()), (s * r.uniform(9.6, 12.5), (k + (j + .5) / 3) * BAY, r.uniform(28.2, 30.5)), (0, 0, r.uniform(0, 6))); q.scale = Vector((1, 1.15, .8)) * r.uniform(2.6, 3.8); ghost(q)      # storm cloud cornice
    n = 26; bm = bmesh.new(); rows = [[bm.verts.new((14.5 * math.cos(math.pi * i / n), y, 25 + 10.2 * math.sin(math.pi * i / n))) for i in range(n + 1)] for y in (y0 - 2, y1 + 2)]
    for i in range(n): bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    ghost(T.mesh_obj('Vault', bm, vault_mat(), smooth=True))
def _fill(k, s, F, r):
    """Things on the shelves of one bay: something different in every cubby."""
    y0 = k * BAY; kinds = ['jar', 'planet', 'moon', 'towels', 'bolt', 'scrolls', 'jar', 'planet', 'jar']; r.shuffle(kinds)
    for li, z in enumerate((0.0,) + LEV):
        room = (LEV + (31,))[li] - z - .6
        for j, dy in enumerate((3.3, 8.7)):
            kd = kinds[(li * 2 + j) % 9]; q = (s * (10.6 - r.uniform(.2, .8)), y0 + dy + r.uniform(-.3, .3), z); h = min(room - .4, r.uniform(4.6, 5.8)); v = k * 7 + li * 3 + j + (s > 0)
            if li == 0 and j == k % 2: kd = 'jar'
            if kd == 'jar': jar_far(q, h / 5.8, v, F)
            elif kd == 'planet': planet(q, 1.6 + .25 * (v % 2), v, F, ring=v % 3 != 0)
            elif kd == 'moon': moon(q, 1.7, s, v)
            elif kd == 'bolt': bolt_bottle(q, h / 5.8, F)
            elif kd == 'towels': towels(q, v)
            else: scrolls(q, v)
def wall_end(y):
    """Closing storm wall across the hall at y (behind gate / door)."""
    return ghost(T.box('EndWall', (32, 1.2, 38), (0, y, 18), storm_mat('StormWall', '#8a6ae0', '#5a3cb0', '#36208a', .22)))
def gate():
    """Far gate we came in through: gold studded, glowing keyhole."""
    y = Y_GATE; wall_end(y - 1.4); T.box('GateD', (13, .8, 24), (0, y, 12), wood_mat('GateWood', '#7a4a2a', '#9c6a3a', '#4f2c20', .4)); g = G()
    for z in (3, 12, 21): T.box('gb', (13.4, 1.0, .9), (0, y, z), g)
    for x in (-6.7, 0, 6.7): T.box('gv', (.7, 1.0, 24), (x, y, 12), g)
    T.cyl('gk', 2.0, 2.0, .4, (0, y + .7, 7.4), g, rot=(math.pi / 2, 0, 0)); T.cyl('gk2', .85, .85, .5, (0, y + .8, 7.9), glow_c('#9fe8ff', 1.6), rot=(math.pi / 2, 0, 0)); T.box('gk3', (.8, .5, 2.0), (0, y + .8, 6.7), glow_c('#9fe8ff', 1.6))
def dust(F, box, n=160, seed=3, keep=None, cols=('#fff0b8', '#ffd0ec', '#bff0ff'), s=(.014, .036)):
    """Floating star dust, slowly drifting up. box = (x0, x1, y0, y1, z0, z1)."""
    r = random.Random(seed)
    for i, c in enumerate(cols):
        bm = bmesh.new()
        for _ in range(n // len(cols)):
            q = Vector((r.uniform(*box[0:2]), r.uniform(*box[2:4]), r.uniform(*box[4:6])))
            if keep and keep(q): continue                                            # keep(point) True = too near the lens
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(q) @ Matrix.Scale(r.uniform(*s), 4))
        o = T.camera_only(T.mesh_obj(f'StarDust{i}', bm, glow_c(c, 1.5, .8)))
        for f, k in ((-2, 0), (F + 4, 1)): o.location = (.5 * k * (i - 1), .3 * k, (.5 + .25 * i) * k); o.keyframe_insert('location', frame=f)

# ==================================================================================== items
def star_mesh(c, k=1.15):
    key = f'Q_star{c}{k}'
    if key not in _P: me = W.star_mesh().copy(); me.materials.clear(); me.materials.append(glow_c(c, k)); _P[key] = me
    return _P[key]
JP = ((0, .02), (.80, .0), (.95, .02), (1, .07), (1, .70), (.95, .77), (.80, .835), (.72, .865), (.70, .90), (.74, .915), (.74, .935), (.69, .94))
def cork(): return two('HallCork', '#c98a4c', '#e8b478', 3.0, .9)
def _jar_parts(R, H):
    return lathe('gl', [(a * R, b * H) for a, b in JP], glass_mat(), 48), [T.cyl('ck', .66 * R, .72 * R, .15 * H, (0, 0, .99 * H), cork(), seg=32), T.cyl('ck2', .73 * R, .70 * R, .02 * H, (0, 0, 1.07 * H), M('HallCorkT', '#f0c48a', .9), seg=32), T.cyl('rg', .775 * R, .775 * R, .03 * H, (0, 0, .885 * H), G(), seg=40)]
def jar(loc, R=1.9, H=5.6, name='Jar'):
    """Hero jar (own objects): returns the root. Fill it with Q.jar_stars."""
    e = B.empty(name, loc); g, q = _jar_parts(R, H); g.parent = e; g.visible_shadow = False; g.visible_diffuse = False
    for o in q: o.parent = e
    return e
def jar_stars(e, R, H, n=16, F=60, s=(.24, .42), seed=2, pull=None, cols=W.STAR_C):
    """Free stars that float and bump in the jar. pull = (local point, f0, f1, how many, facing angle): those stars swim to that point."""
    r = random.Random(seed); out = []
    for i in range(n):
        z = (.10 + .62 * (i + .5) / n) * H; a = i * 2.4; rr = R * r.uniform(.15, .62); sz = r.uniform(*s); o = put(star_mesh(cols[i % len(cols)]), (0, 0, 0), (0, 0, 0), sz, e); w1, w2, w3 = r.uniform(.5, 1) * r.choice((-1, 1)), r.uniform(.7, 1.3), r.uniform(0, 6); tilt = r.uniform(-.5, .5); q3 = r.uniform(-1.5, 1.5); lag = r.uniform(0, 4); keep = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1.2))).normalized() * r.uniform(.25, 1.0); f = -2
        while f <= F + 4:
            t = f / 12; p = Vector((rr * math.cos(a + w1 * t), rr * math.sin(a + w1 * t), z + .22 * math.sin(w2 * t * 1.6 + w3))); k = 0
            if pull and i < pull[3]: k = W.sm(pull[1] + lag, pull[1] + lag + 9, f) * W.sm(pull[2] + lag + 8, pull[2] + lag, f); p = p.lerp(Vector(pull[0]) + keep * .62, k)
            d = math.hypot(p.x, p.y); q = min(1, (R * .97 - sz * .72) / max(d, 1e-3)); o.location = (p.x * q, p.y * q, p.z)
            o.rotation_euler = (tilt, .35 * math.sin(t * 1.7 + w3), (q3 + .8 * w1 * t) * (1 - k) + (pull[4] if pull else 0) * k); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); f += 3
        out.append(o)
    return out
JV = [['#ffd84a', '#ffb03a', '#fff0a0'], ['#5fe0ff', '#7fa8ff', '#c8f4ff'], ['#ff7ac8', '#ff9a4a', '#ffd84a'], ['#8fff9a', '#5fe0ff', '#fff0a0'], ['#b79bff', '#ff7ac8', '#5fe0ff'], W.STAR_C]
def jar_far(loc, s=1.0, v=0, F=60):
    """Cheap jar 5.8 m high with cork (scale s): shared shell + a slowly turning cluster of stars."""
    def shell(): g, q = _jar_parts(1.75, 5.4); return [g] + q
    def shell2(): R = 1.45; H = 5.4; return [lathe('gl', [(a * R * 1.12, b * H) for a, b in ((0, .02), (.85, 0), (1.0, .05), (1.18, .25), (1.2, .45), (1.05, .65), (.78, .80), (.62, .88), (.66, .91), (.60, .93))], glass_mat(), 40), T.sphere('sc', .66 * R, (0, 0, H * .97), cork(), (1, 1, .8), 24, 14), T.cyl('rg', .76 * R, .76 * R, .14, (0, 0, .885 * H), G(), seg=32)]
    o = put(proto('Q_jarA', shell) if v % 3 else proto('Q_jarB', shell2), loc, (0, 0, v), s); o.visible_shadow = False
    def clus(vv):
        r = random.Random(vv); L = []
        for i in range(13): a = i * 2.4; rr = r.uniform(.25, 1.0); L.append(star_obj(glow_c(JV[vv][i % len(JV[vv])]), (rr * math.cos(a), rr * math.sin(a), .55 + 3.2 * (i + .3) / 13), (r.uniform(-.4, .4), r.uniform(-.5, .5), r.uniform(0, 6)), r.uniform(.26, .46)))
        return L
    c = put(proto(f'Q_clus{v % 6}', lambda: clus(v % 6)), loc, (0, 0, v), s); spin(c, F, 70 if v % 2 else -60); c.location.z += .16 * s; bob(c, F, .16 * s, 34 + v % 5 * 3, v); return o
def bolt_mesh():
    def mkb():
        P = [(.10, 1.6), (-.62, .12), (-.12, .12), (-.42, -1.5), (.66, .42), (.10, .42), (.52, 1.6)]; bm = bmesh.new(); f = [bm.verts.new((x, -.17, z)) for x, z in P]; b = [bm.verts.new((x, .17, z)) for x, z in P]; bm.faces.new(f[::-1]); bm.faces.new(b)
        for i in range(7): j = (i + 1) % 7; bm.faces.new((f[i], f[j], b[j], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if 'StarBolt' not in B._M: g = mk('StarBolt'); em = g.N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*B.lin('#ffe03a'), 1); g.L.new(g.math('MULTIPLY', g.val('Zap', 1.0), 1.5 * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
        return [T.mesh_obj('bo', bm, B._M['StarBolt'])]
    return proto('Q_bolt', mkb)
def zap(F):
    """Flicker of all bolts (call once after the bolts exist)."""
    if 'StarBolt' in B._M:
        for i, f in enumerate(range(-2, F + 5, 3)): V.key_val(B._M['StarBolt'], 'Zap', f, (1.0, .55, 1.25, .9, .6, 1.35)[i % 6])
def bolt_bottle(loc, s=1.0, F=60, rz=None):
    """A piece of lightning, corked."""
    def sh(): return [lathe('gl', [(0, .02), (1.2, 0), (1.45, .08), (1.5, .3), (1.5, 2.6), (1.3, 3.2), (.62, 3.9), (.52, 4.2), (.52, 4.8), (.62, 4.86), (.60, 5.0), (.5, 5.0)], glass_mat(), 40), T.cyl('ck', .44, .52, .9, (0, 0, 5.15), cork(), seg=24), T.cyl('rg', .58, .58, .16, (0, 0, 4.3), G(), seg=32)]
    o = put(proto('Q_bottle', sh), loc, (0, 0, 0), s); o.visible_shadow = False; bob(put(bolt_mesh(), (loc[0], loc[1], loc[2] + 1.85 * s), (0, 0, rad((90 if abs(loc[0]) > 6 else 0) if rz is None else rz)), .95 * s), F, .12, 9, loc[1]); return o
def planet(loc, R=2.0, k=0, F=60, ring=True):
    """Planet like a ball on a brass stand; ringed ones tilt."""
    e = B.empty(f'pl{len(bpy.data.objects)}', (loc[0], loc[1], loc[2] + R + .30), None, (rad(16) * (1 if k % 2 else -1), rad(-14), 0)); spin(put(proto(f'Q_ball{k % 6}', lambda: [T.sphere('b', 1.0, (0, 0, 0), planet_mat(k), seg=36, ring=22)]), (0, 0, 0), (0, 0, k), R, e), F, 70)
    if ring:
        def rg():
            bm = bmesh.new(); N_ = 56
            for ra, rb, mi in ((1.32, 1.50, 0), (1.52, 1.72, 1), (1.76, 1.84, 0)):
                a, c = [[bm.verts.new((q * math.cos(tau * i / N_), q * math.sin(tau * i / N_), .02)) for i in range(N_)] for q in (ra, rb)]
                for i in range(N_): bm.faces.new((a[i], a[(i + 1) % N_], c[(i + 1) % N_], c[i])).material_index = mi
            o = T.mesh_obj('rg', bm, M('StarRing1', '#ffe2a0', .5, 0, .5)); o.data.materials.append(M('StarRing2', '#ff9ac0', .5, 0, .5)); return [o]
        put(proto('Q_ring', rg), (0, 0, 0), (0, 0, 0), R * .92, e)
    put(proto('Q_stand', lambda: [T.tube('t', [(.55 * math.cos(tau * i / 20), .55 * math.sin(tau * i / 20), .56) for i in range(21)], .07, Brs())] + [T.cyl('l', .07, .07, .6, (.58 * math.cos(tau * i / 3), .58 * math.sin(tau * i / 3), .3), Brs(), seg=6) for i in range(3)]), loc, (0, 0, 0), R * .75); return e
def moon(loc, R=1.9, s=1, k=0, rz=None):
    """Spare crescent moon lamp on a stand."""
    def cr():
        bm = bmesh.new(); N_ = 28; a0 = 48; ex, ey = math.cos(rad(a0)), math.sin(rad(a0)); cx = .42; ri = math.hypot(ex - cx, ey); b0 = math.degrees(math.atan2(ey, ex - cx))
        out = [(math.cos(rad(a0 + (360 - 2 * a0) * i / N_)), math.sin(rad(a0 + (360 - 2 * a0) * i / N_))) for i in range(N_ + 1)]; inn = [(cx + ri * math.cos(rad(b0 + (360 - 2 * b0) * i / N_)), ri * math.sin(rad(b0 + (360 - 2 * b0) * i / N_))) for i in range(N_ + 1)]
        V_ = [[[bm.verts.new((x, y, z)) for x, z in P] for P in (out, inn)] for y in (-.16, .16)]
        for i in range(N_):
            for y in (0, 1): bm.faces.new((V_[y][0][i], V_[y][0][i + 1], V_[y][1][i + 1], V_[y][1][i]))
            for q in (0, 1): bm.faces.new((V_[0][q][i], V_[0][q][i + 1], V_[1][q][i + 1], V_[1][q][i]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return [T.mesh_obj('m', bm, glow_c(['#fff0b8', '#cfe0ff'][k % 2], 1.05))]
    put(proto(f'Q_moon{k % 2}', cr), (loc[0], loc[1], loc[2] + R + .55), (0, rad(-12), rad(-90 * s if rz is None else rz)), R); put(proto('Q_mst', lambda: [T.cyl('a', .8, .6, .3, (0, 0, .15), Brs(), seg=20), T.cyl('b', .12, .12, .7, (0, 0, .5), Brs(), seg=8)]), loc)
def _apply(o):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new(o.name, me); T.link(q); q.location, q.rotation_euler, q.scale = o.location, o.rotation_euler, o.scale; bpy.data.objects.remove(o); return q
def towels(loc, k=0):
    """Folded sunsets: a stack of soft glowing blankets."""
    C = [['#ff6a3f', '#ff9a4a', '#ffc95f', '#ff7fa8', '#a86ae8'], ['#3f6af0', '#5fb8ff', '#a8f0e8', '#ffd0a0', '#ff8fa0'], ['#7a3fd0', '#d05cd0', '#ff7a9a', '#ffb06a', '#ffe08a']][k % 3]
    put(proto(f'Q_tow{k % 3}', lambda: [_apply(B.rbox('t', (3.0 - .1 * i, 3.6 - .12 * i, .62), (0, 0, .33 + i * .64), M(f'StarTowel{c}', c, .9, 0, .30), None, .28, seg=4)) for i, c in enumerate(C)]), loc, (0, 0, .12 * (k % 5 - 2)))
def scrolls(loc, k=0):
    """Rolled-up constellations in a brass basket."""
    def mk_():
        o = [lathe('bk', [(0, .05), (1.2, 0), (1.35, 1.9), (1.45, 2.0), (1.3, 2.0), (1.15, .1)], Brs(), 24)]
        for a, c in ((0, '#3f5af0'), (1.2, '#7a4ae0'), (2.5, '#2f9ad8'), (3.7, '#c04ac0'), (5.0, '#3f7af0')): x, y = .72 * math.cos(a), .72 * math.sin(a); r_ = (-.18 * math.sin(a), .18 * math.cos(a), 0); o += [T.cyl('s', .36, .36, 4.2, (x, y, 2.5), M(f'StarScroll{c}', c, .7, 0, .30), seg=20, rot=r_), T.cyl('s2', .39, .39, .22, (x * 1.12, y * 1.12, 3.1), G(), seg=20, rot=r_), star_obj(glow_c('#fff0b8', 1.2), (x * 1.75, y * 1.75, 3.9), (0, 0, a + math.pi / 2), .20)]
        return o
    put(proto('Q_scr', mk_), loc, (0, 0, k))
def _wave(o, F, disp, per=22, amp=1.0, ph=0.0):
    """Travelling wave by two shape keys (sin + cos). disp(co) -> (phase, vector)."""
    o.shape_key_add(name='B'); ks = [o.shape_key_add(name=x) for x in ('S', 'C')]
    for i, v in enumerate(o.data.vertices): p, d = disp(v.co); ks[0].data[i].co = v.co + d * math.cos(p); ks[1].data[i].co = v.co + d * math.sin(p)
    for kb, fn, sg in zip(ks, (math.sin, math.cos), (1, -1)):
        kb.slider_min = -2; kb.slider_max = 2
        for f in range(-2, F + 5, 3): kb.value = sg * amp * fn(tau * f / per + ph); kb.keyframe_insert('value', frame=f)
    return o
def comet(loc, F=60, c=0, s=1.0, side=1, L=5.4, hook=True):
    """Comet hung by its head on a brass hook, tail streaming down and waving. side = pillar side (+1 = +X)."""
    C = [('#eaffff', '#5fdcff', '#4f7aff', '#8a4aff'), ('#fff8e0', '#ffb84a', '#ff5f7a', '#b03fd8'), ('#f0fff0', '#7fffb0', '#2fc8d8', '#4a6aff')][c % 3]; e = B.empty(f'Comet{len(bpy.data.objects)}', loc); T.sphere('ch', .62 * s, (0, 0, 0), glow_c(C[1], 1.5, .85), seg=28, ring=18).parent = e
    m = fade_mat(f'CometTail{c % 3}', ((0, C[3], 0), (.35, C[3], .38), (.70, C[2], .75), (.92, C[1], 1.0), (1, C[0], 1.0)), 1.0, 'Z', -L, .3); N_ = 18
    for j in range(7):
        bm = bmesh.new(); a = tau * j / 7; ln = L * (1.0, .72, .88, .6, .95, .7, .8)[j]; rows = []
        for i in range(N_ + 1): t = i / N_; w = .34 * s * (1 - t) ** .75 * (1 + .6 * math.sin(math.pi * min(1, t * 1.5))); rr = .34 * s * (1 + .9 * t) * (1 - .25 * t); rows.append([bm.verts.new((math.cos(a) * rr - math.sin(a) * w * q, math.sin(a) * rr + math.cos(a) * w * q, .1 - t * ln)) for q in (-1, 0, 1)])
        for p, q in zip(rows, rows[1:]): bm.faces.new((p[0], p[1], q[1], q[0])); bm.faces.new((p[1], p[2], q[2], q[1]))
        o = T.camera_only(T.mesh_obj('ct', bm, m, smooth=True)); o.visible_glossy = True; o.parent = e; _wave(o, F, lambda co, a=a: (-co.z * 1.35 + a * .3, Vector((.55, .30, 0)) * min(1, max(0, -co.z / L)) ** 1.2), 20 + c * 3, 1.0, j * .25 + loc[1])
    for i in range(6): bob(put(star_mesh(C[1], 1.25), (.5 * math.cos(i * 2.1), .5 * math.sin(i * 2.1), -1.2 - .62 * i), (0, 0, i), .13 * s, e), F, .22, 17 + i, i)
    if hook:
        bx = side * 7.7 - loc[0]; T.tube('hk', [(0, 0, .55 * s), (-.20, 0, .85 * s), (0, 0, 1.12 * s)], .055, Brs(), e); T.cyl('hc', .045, .045, 1.0, (0, 0, 1.12 * s + .5), Brs(), seg=6).parent = e; T.tube('hb', [(0, 0, 1.12 * s + 1.0), (bx * .35, 0, 1.12 * s + 1.35), (bx * .75, 0, 1.12 * s + 1.25), (bx, 0, 1.12 * s + .5)], .10, Brs(), e); T.cyl('hp', .5, .5, .16, (bx, 0, 1.12 * s + .5), Brs(), rot=(0, math.pi / 2, 0), seg=20).parent = e
    return e
def aurora_rail(loc, F=60, L=6.5, h=5.4, rz=0.0):
    """Northern lights folded over a brass rail like a quilt, glowing and rippling. Rail along local Y."""
    e = B.empty('AurRail', loc, None, (0, 0, rad(rz))); m = Brs()
    for y in (-L / 2 - .5, L / 2 + .5): T.cyl('p', .13, .13, h + .3, (0, y, (h + .3) / 2), m, seg=12).parent = e; T.cyl('p2', .7, .5, .3, (0, y, .15), m, seg=20).parent = e; T.sphere('p3', .26, (0, y, h + .45), m, seg=16, ring=10).parent = e
    T.cyl('r', .11, .11, L + 1.0, (0, 0, h), m, seg=12, rot=(math.pi / 2, 0, 0)).parent = e
    if 'AurQuilt' not in B._M:
        g = mk('AurQuilt'); q = g.xyz(g.tc.outputs['Object']); cv = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('MULTIPLY', q['Y'], 3.2), cv.inputs[0]); g.L.new(g.math('MULTIPLY', q['Z'], .10), cv.inputs[1]); g.L.new(g.val('Drift', 0.0), cv.inputs[2]); ray = g.rng(g.noise(cv.outputs[0], 1.0, 3, .3), .30, .70, .45, 1.25); c = g.ramp(g.rng(q['Z'], .6, 5.5), [(0, '#8dffb8'), (.28, '#25e6a6'), (.52, '#2fb8f0'), (.76, '#9a6cff'), (1, '#ff6fd0')]); em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs['Color']); g.L.new(g.math('MULTIPLY', ray, .85 * T.gain()), em.inputs['Strength']); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); g.L.new(g.rng(q['Z'], .45, 1.5, .0, .94), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface']); [V.key_val(g.m, 'Drift', f, f * .03) for f in (-2, F + 4)]
    N1, N2 = 60, 22; bm = bmesh.new(); rows = []
    for i in range(N2 + 1):
        t = i / N2; row = []
        for j in range(N1 + 1):
            u = j / N1; fold = .20 * math.sin(u * 34) * (.25 + 1.5 * abs(t - .5))
            if t < .42: x, z = -.24, h - (.42 - t) / .42 * 4.6
            elif t < .58: a = math.pi * (t - .42) / .16; x, z = -.24 * math.cos(a), h + .24 * math.sin(a)
            else: x, z = .24, h - (t - .58) / .42 * 3.6
            row.append(bm.verts.new((x + fold * (-1 if t > .5 else 1), (u - .5) * L, z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for j in range(N1): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    o = T.mesh_obj('Quilt', bm, B._M['AurQuilt'], smooth=True); o.parent = e; o.visible_shadow = False; _wave(o, F, lambda co: (co.y * 1.6 + co.z * .8, Vector((.22, .05, .02)) * min(1, max(0, (h - co.z) / 3.5))), 26); return e
def _rain(q, x, y, p, F, per=14, drop=1.9):
    f = -2 - p * per
    while f < F + 5:
        for g, k in ((f, 0), (f + per - .1, 1)): q.location = (x, y, -.1 - drop * k); q.keyframe_insert('location', frame=g)
        f += per
def cloud_leash(loc, F=60, s=1.0, rz=0):
    """Small sleepy cloud on a red leash, tugging at a brass post, a little rain under it."""
    e = B.empty('Leash', loc, None, (0, 0, rad(rz))); m = Brs(); T.cyl('p', .12, .10, 1.5, (0, 0, .75), m, seg=12).parent = e; T.cyl('pb', .55, .42, .2, (0, 0, .1), m, seg=20).parent = e; T.sphere('pk', .2, (0, 0, 1.55), m, seg=14, ring=9).parent = e
    pv = B.empty('Lpv', (0, 0, 1.45), e); d = Vector((1.1, .3, 3.0)) * s
    for f in range(-2, F + 5, 4): t = f / 12; pv.rotation_euler = (rad(5 * math.sin(t * 1.5)), rad(6 * math.sin(t * 1.1 + 1)), 0); pv.keyframe_insert('rotation_euler', frame=f)
    T.tube('Lr', [(0, 0, 0), d * .5 + Vector((.18, 0, -.12)), d], .055, M('LeashRed', '#ff3f55', .6), pv); c = B.empty('Lc', d, pv); bob(c, F, .06, 18, 1)
    put(W.puff(3, storm_mat('CloudPet', '#ffffff', '#cfc0ff', '#a894f4', .50)), (0, 0, .75 * s), (0, 0, .6), Vector((1.45, 1.15, .85)) * s, c); T.tube('Lco', [(.42 * math.cos(tau * i / 16) * s, .42 * math.sin(tau * i / 16) * s, .06) for i in range(17)], .09, M('LeashRed', '#ff3f55', .6), c); put(star_mesh('#ffd04a', 1.2), (0, -.5 * s, -.12), (0, 0, 0), .2 * s, c); r = random.Random(4)
    for i in range(12): q = T.sphere('Lrain', .05, (0, 0, 0), glow_c('#8fe0ff', 1.1), (1, 1, 2.2), 8, 6); q.parent = c; _rain(q, r.uniform(-1, 1) * s, r.uniform(-.7, .7) * s, r.random(), F)
    return e
RB = ['#ff3b4a', '#ff8a2a', '#ffe13a', '#3fdc6a', '#35c4ff', '#4f6aff', '#b45cff']
class Rainbow:
    """Rolled-up rainbow: thick spiral roll with 7 colour bands along its length, 7 thin layers on the cut edge, loose end on the floor whose lip uncurls.
    Local frame: axis = X (spiral faces at x = +-hl), roll stands on z 0 over the origin, loose end runs to +Y. .uncurl(f, 0..1) .shine(f, v)"""
    def __init__(s, loc, rz=0.0, R=3.3, hl=2.8, flat=1.4, lip=5.2, turns=5.0):
        s.root = B.empty('Rainbow', loc, None, (0, 0, rad(rz))); t = .50; s.R = R; pitch = t + .035
        def curve(u):
            P = []; n = int(turns * 40)
            for i in range(n + 1): a = tau * turns * (1 - i / n); r = R - t / 2 - pitch * a / tau; P.append((-r * math.sin(a), R - r * math.cos(a)))      # ends at the bottom, heading +Y
            y, z, th = P[-1][0], P[-1][1], 0.0; ds = .1; L = 0; c0 = flat + lip * u * .55
            while L < flat + lip - 1e-6: th += (1 - u) ** .8 / .92 * W.sm(0, .6, L - c0) * ds; y += math.cos(th) * ds; z += math.sin(th) * ds; P.append((y, z)); L += ds
            return P
        def verts(u):
            P = curve(u); out = []
            for i, p in enumerate(P):
                a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized(); n = Vector((-d.y, d.x))
                for x in range(8):
                    for q in (range(8) if x in (0, 7) else (0, 7)): w = (q / 7 - .5) * t; out.append(((x / 7 * 2 - 1) * hl, p[0] + n.x * w, p[1] + n.y * w + .06))
            return out, len(P)
        v0, nP = verts(0.0); bm = bmesh.new(); vv = [bm.verts.new(p) for p in v0]; S = len(v0) // nP; ix = {}
        for x in range(8):
            for q in (range(8) if x in (0, 7) else (0, 7)): ix[(x, q)] = len(ix)
        def f4(a, b, c, d, mi): bm.faces.new((vv[a], vv[b], vv[c], vv[d])).material_index = mi
        for i in range(nP - 1):
            A0, B0 = i * S, (i + 1) * S
            for x in range(7):
                for q in (0, 7): f4(A0 + ix[(x, q)], A0 + ix[(x + 1, q)], B0 + ix[(x + 1, q)], B0 + ix[(x, q)], x)
            for x in (0, 7):
                for q in range(7): f4(A0 + ix[(x, q)], A0 + ix[(x, q + 1)], B0 + ix[(x, q + 1)], B0 + ix[(x, q)], q)
        for i in (0, nP - 1):
            for x in range(7):
                a = i * S; f4(a + ix[(x, 0)], a + ix[(x + 1, 0)], a + ix[(x + 1, 7)], a + ix[(x, 7)], x)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj('RainbowRoll', bm); s.o = o; o.parent = s.root
        for i, c in enumerate(RB): o.data.materials.append(s._mat(i, c))
        o.shape_key_add(name='B'); s.U = (.2, .4, .6, .8, .95); s.K = []
        for u in s.U:
            kb = o.shape_key_add(name=f'u{u}'); s.K.append(kb)
            for i, p in enumerate(verts(u)[0]): kb.data[i].co = p
    def _mat(s, i, c):
        n = f'StarRain{i}'
        if n in B._M: return B._M[n]
        g = mk(n); p = g.p; w = g.noise(g.g.outputs['Position'], 1.2, 3); col = g.mix(g.rng(w, .35, .75, 0, .16), c, '#ffffff'); g.L.new(col, p.inputs['Base Color']); g.L.new(col, p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.val('Shine', 1.0), .44 * T.gain()), p.inputs['Emission Strength']); p.inputs['Roughness'].default_value = .55; T.add_haze(g.N, g.L, p); return g.m
    def uncurl(s, f, u):
        x = [0.0, *s.U]
        for i, kb in enumerate(s.K):
            a, b = x[i], x[i + 1]; c = x[i + 2] if i + 2 < len(x) else None; v = 0.0
            if a < u <= b: v = (u - a) / (b - a)
            elif c and b < u < c: v = 1 - (u - b) / (c - b)
            elif c is None and u > b: v = 1.0
            kb.value = v; kb.keyframe_insert('value', frame=f)
    def shine(s, f, v): [V.key_val(B._M[f'StarRain{i}'], 'Shine', f, v) for i in range(7)]
def block(loc, s=2.4, k=0, rz=0.0, rx=0.0):
    """Giant pastel toy block with a raised star on each side (never a letter)."""
    c, d = [('#ff9fc0', '#fff0f6'), ('#8fd8ff', '#f0fbff'), ('#ffe08a', '#fff8e0'), ('#b8f0b0', '#f4fff0'), ('#c8b0ff', '#f6f0ff')][k % 5]; e = B.empty(f'Block{len(bpy.data.objects)}', loc, None, (rad(rx), 0, rad(rz))); B.rbox('b', (s,) * 3, (0, 0, s / 2), M(f'ToyBl{c}', c, .5, 0, .06), e, s * .09, seg=4)
    for n, rot in (((0, -1, 0), (0, 0, 0)), ((1, 0, 0), (0, 0, 90)), ((-1, 0, 0), (0, 0, 90)), ((0, 1, 0), (0, 0, 0)), ((0, 0, 1), (90, 0, 0))):
        q = Vector(n) * s * .5 + Vector((0, 0, s / 2)); r_ = tuple(rad(a) for a in rot); B.rbox('f', (s * .74, s * .03, s * .74), tuple(q), M(f'ToyBl{d}', d, .5, 0, .06), e, s * .012, r_); star_obj(M(f'ToyBS{c}', ['#ff4f8a', '#2f9af0', '#ffa81f', '#3fc060', '#8a5cf0'][k % 5], .4, 0, .10), q + Vector(n) * s * .02, r_, (s * .27, s * .16, s * .27)).parent = e
    return e
def crayon(loc, L=8.0, c='#ff7a2f', rz=30, r=.62):
    """Giant dropped crayon lying on the floor."""
    e = B.empty('Crayon', (loc[0], loc[1], loc[2] + r), None, (0, 0, rad(rz))); m = M(f'Crayon{c}', c, .5, 0, .08); X = (0, math.pi / 2, 0)
    for q in (T.cyl('c', r, r, L, (0, 0, 0), m, rot=X), T.cyl('c2', r * 1.03, r * 1.03, L * .72, (-.3, 0, 0), M('CrayonW', '#ffe9c8', .8), rot=X), T.cyl('c3', r * .92, r * .30, 1.3, (L / 2 + .65, 0, 0), m, rot=X), *[T.cyl('c4', r * 1.05, r * 1.05, .3, (L * x, 0, 0), M('CrayonK', '#4a2f8a', .6), rot=X) for x in (-.36, .30)]): q.parent = e
    return e

# ==================================================================================== the giant door
def door(y=Y_DOOR, gap=2.1, w=15.5, h=29.0):
    """Giant nursery door: blue planks, nailed gold stars, ring handle far too high, gold light under and round it."""
    D = wood_mat('DoorBlue', '#22409c', '#2f5cc4', '#162a6e', .5, .5); g = G(); wall_end(y + 1.6); n = 7; pw = w / n; r = random.Random(5)
    q = [_apply(B.rbox('d', (pw - .10, .9, h - gap), (-w / 2 + pw * (i + .5), y, gap + (h - gap) / 2), D, None, .10)) for i in range(n)]
    for z in (gap + 2.2, h * .52, h - 2.6): q += [_apply(B.rbox('db', (w - .6, 1.3, 1.5), (0, y, z), wood_mat('DoorBlueL', '#2f58c0', '#4478e0', '#1f3a90', .5, .5), None, .14))] + [T.cyl('dn', .20, .20, .1, (-w / 2 + pw * (i + .5), y - .68, z + zz), g, seg=14, rot=(math.pi / 2, 0, 0)) for i in range(n) for zz in (-.42, .42)]
    q += [star_obj(g, (x, y - .52, z), (0, rad(r.uniform(-18, 18)), 0), (s, s * .7, s)) for x, z, s in ((-5.4, 7.6, .95), (-1.5, 10.6, .7), (3.9, 7.0, 1.15), (6.0, 12.2, .7), (-4.6, 20.0, 1.3), (.4, 19.2, .8), (4.6, 21.8, 1.1), (-6.2, 24.2, .7), (1.6, 24.0, .75), (-2.7, 6.9, .6), (1.2, 7.4, .55))]
    q += [T.cyl('hp', 1.25, 1.25, .5, (-5.0, y - .7, 14.9), g, seg=32, rot=(math.pi / 2, 0, 0)), T.tube('hr', [(-5.0 + 1.35 * math.sin(tau * i / 28), y - 1.15 - .15 * math.cos(tau * i / 28), 13.5 + 1.35 * math.cos(tau * i / 28)) for i in range(29)], .26, g)]
    ghost(put(join(q, 'GDoor'), (0, 0, 0)), False); Fr = wood_mat('PlumWoodL', '#8a3f7c', '#a85490', '#5a2458')
    ghost(put(join([T.box('f', (2.0, 2.2, h + 1.6), (s * (w / 2 + 1.25), y + .2, (h + 1.6) / 2), Fr) for s in (-1, 1)] + [T.box('f2', (w + 5, 2.2, 2.2), (0, y + .2, h + 1.4), Fr)] + [T.box('f3', (.3, 2.4, h + 1), (s * (w / 2 + .42), y + .1, h / 2), g) for s in (-1, 1)], 'GFrame'), (0, 0, 0)), False)
    T.box('DGlow', (w + .5, .1, h), (0, y + .62, h / 2 + .1), glow_c('#ffb12e', 1.12, .12)).visible_shadow = False
def door_light(F, power=9000.0, keys=((1, 1.0),), rays=9, y=Y_DOOR, x=0.0, reach=26.0):
    """Gold sunlight through the gap: one real lamp behind the door (long shadows toward the lens), fan of light rays on the floor, glow over the gap. keys = (f, strength)."""
    l = W.light('GapSun', (x, y + 3.0, 1.55), power, '#ffb63c', .28); m = fade_mat('GapRay', ((0, '#ff8a2a', 0), (.30, '#ff9a34', .22), (.70, '#ffb84a', .50), (1, '#ffe08a', 1.0)), 1.15, 'Y', -reach, 0.0, None, True); r = random.Random(8); e = B.empty('Rays', (0, y - .45, 0))
    for i in range(rays):
        a = -1.05 + 2.1 * (i + .5) / rays + r.uniform(-.05, .05); w = r.uniform(.08, .16); L = reach * r.uniform(.7, 1.0); x0 = a * 6.4; bm = bmesh.new(); n = 14; rows = [[bm.verts.new((x0 + math.sin(a * .9 + q * w) * L * i2 / n + q * .5, -math.cos(a * .9 + q * w) * L * i2 / n, .085 + .004 * i)) for q in (-1, 0, 1)] for i2 in range(n + 1)]
        for p, q in zip(rows, rows[1:]): bm.faces.new((p[0], p[1], q[1], q[0])); bm.faces.new((p[1], p[2], q[2], q[1]))
        o = T.camera_only(T.mesh_obj('Ray', bm, m)); o.parent = e; at = o.data.attributes.new('soft', 'FLOAT', 'POINT'); [setattr(d, 'value', float(j % 3 == 1) * min(1.0, 1.6 * (1 - (j // 3) / n))) for j, d in enumerate(at.data)]
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-11, 0, 0), (11, 0, 0), (11, 0, 6.5), (-11, 0, 6.5))]); h = T.camera_only(T.mesh_obj('GapHaze', bm, fade_mat('GapHaze', ((0, '#ffb84a', .30), (.25, '#ffb04a', .36), (.6, '#ff8a4a', .12), (1, '#ff6a6a', 0)), .55, 'Z', 0, 6.5, ('X', 11)))); h.location = (0, y - 1.6, .02)
    for f, v in keys:
        l.data.energy = power * v; l.data.keyframe_insert('energy', frame=f); V.key_val(m, 'Power', f, v); V.key_val(B._M['GapHaze'], 'Power', f, v)
    return l

# ==================================================================================== my sun-stealing gear (shot 11)
def lens_mat():
    """Mirror-gold sunglass lens: sunset gradient, moving white glint (value 'Glint' -1..2)."""
    if 'StarLens' in B._M: return B._M['StarLens']
    g = mk('StarLens'); p = g.p; q = g.xyz(g.tc.outputs['Generated']); c = g.ramp(q['Z'], [(0, '#ff4f8a'), (.30, '#ff8a2a'), (.62, '#ffc832'), (.80, '#fff0a0'), (1, '#ffb02a')]); d = g.math('SUBTRACT', g.math('ADD', q['X'], g.math('MULTIPLY', q['Z'], .45)), g.val('Glint', -1.0)); gl = g.math('MULTIPLY', g.rng(g.math('ABSOLUTE', d), .16, .08), .9); c = g.mix(gl, c, '#ffffff'); g.L.new(c, p.inputs['Base Color']); g.L.new(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .50 * T.gain(); p.inputs['Metallic'].default_value = .5; p.inputs['Roughness'].default_value = .10; p.inputs['Coat Weight'].default_value = .6; return g.m
def shades(U, hr):
    """Big cool sunglasses, own root at the eye line (faces -Y like the head)."""
    e = B.empty('Shades'); K_ = M('ShadeFrame', '#1a1630', .25, .2); y = -hr - .13 * U
    for s in (-1, 1):
        B.rbox(f'sf{s}', (.60 * U, .10 * U, .46 * U), (s * .33 * U, y, 0), K_, e, .10 * U, (0, 0, rad(-9 * s))); B.rbox(f'sl{s}', (.50 * U, .06 * U, .36 * U), (s * .335 * U, y - .035 * U, 0), lens_mat(), e, .08 * U, (0, 0, rad(-9 * s))); B.rbox(f'sa{s}', (.07 * U, hr * 1.35, .10 * U), (s * (hr + .03 * U), y + hr * .70, .08 * U), K_, e, .02 * U)
    B.rbox('sb', (.16 * U, .08 * U, .09 * U), (0, y - .01 * U, .08 * U), K_, e, .03 * U); return e
def rope_mat(): return two('LeashRope', '#ffd48a', '#e09a4a', 16.0, .9)
def rope_loops(c, n=4):
    """Coils of rope from my right shoulder to my left hip. Returns the root (scale it to pull tight)."""
    U = c.U; e = B.empty('RopeCoil', (.24 * U, 0, 1.10 * U), c.pelvis); P1, P2 = Vector((-.60, 0, 2.16)) * U, Vector((1.12, 0, .16)) * U; ce = (P1 + P2) / 2; ax = (P1 - P2) / 2; pr = Vector((-ax.z, 0, ax.x)).normalized(); f = lambda v, p: math.copysign(abs(v) ** p, v)
    for k in range(n):
        o = (k - (n - 1) / 2) * .17 * U; pts = [ce + ax * f(math.cos(tau * i / 32), .75) * (1 + .03 * (k % 2)) + pr * o + Vector((0, (.60 + .05 * (k % 2)) * U * f(math.sin(tau * i / 32), .42), 0)) - e.location for i in range(33)]; T.tube(f'rl{k}', pts, .082 * U, rope_mat(), e)
    return e
def sled(name='Sled', L=1.12, w=.46):
    """Red wooden sled. Local: tail end at the origin, body along -Y, top side +Z; rotate about X to stand it on its tail."""
    e = B.empty(name); Rd = two('SledRed', '#ff3b4a', '#e02a3c', 5.0, .45); Wd = two('SledWood', '#e8b06a', '#cf9048', 6.0, .6); parts = []
    for i in range(3): parts.append(_apply(B.rbox('sp', (w / 3 - .012, L - .10, .035), ((i - 1) * w / 3, -L / 2, .19), Rd if i != 1 else Wd, None, .012)))
    for y in (-.16, -L * .5, -L + .20): parts.append(_apply(B.rbox('sc', (w + .03, .07, .035), (0, y, .155), Wd, None, .01)))
    for s in (-1, 1): parts += [T.tube('sr', [(s * w * .46, 0, .02), (s * w * .46, -L * .5, .02), (s * w * .46, -L * .84, .02), (s * w * .46, -L * .98, .07), (s * w * .46, -L * 1.03, .17), (s * w * .46, -L * .97, .235)], .021, G())] + [T.cyl('sq', .016, .016, .14, (s * w * .46, y, .09), G(), seg=8) for y in (-.16, -L * .5, -L + .20)]
    parts.append(T.tube('sc', [(-w * .30, -L + .06, .215), (-w * .22, -L - .10, .26), (0, -L - .16, .28), (w * .22, -L - .10, .26), (w * .30, -L + .06, .215)], .02, rope_mat())); put(join(parts, name + 'M'), (0, 0, 0), parent=e); return e
def tear_mat():
    if 'StarTear' in B._M: return B._M['StarTear']
    g = mk('StarTear'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; fc = lw.outputs['Facing']; vt = g.N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'; g.L.new(g.g.outputs['Normal'], vt.inputs[0]); q = g.xyz(vt.outputs[0]); hl = g.math('MULTIPLY', g.rng(g.math('ABSOLUTE', g.math('ADD', q['X'], .34)), .22, .15), g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', q['Y'], .60)), .14, .08))
    c = g.ramp(fc, [(0, '#bff0ff'), (.45, '#6fcbff'), (.80, '#3f8cf0'), (1, '#e8fbff')]); c = g.mix(hl, c, '#ffffff'); em = g.N.new('ShaderNodeEmission'); g.L.new(c, em.inputs['Color']); em.inputs['Strength'].default_value = .62 * T.gain(); tr = g.N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .93, 1, 1); mx = g.N.new('ShaderNodeMixShader'); g.L.new(g.math('MAXIMUM', g.rng(fc, .15, .95, .50, .95), hl), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def tear(F, w=.98, h=1.16):
    """A tear as big as a bathtub: round foot on the floor, soft tip on top trailing back (+Y). Returns the root at its foot centre."""
    e = B.empty('Tear'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=36, radius=1.0)
    def sh(p): z = max(-1.0, min(1.0, p.z)); th = math.acos(z); r = math.sin(th / 2) ** 1.25 * 1.22; t = (z + 1) / 2; return Vector((p.x * r * w / 2, p.y * r * w / 2 + .20 * h * t ** 2.5, max(.0, (t - .05) / .95) * h))
    for v in bm.verts: v.co = sh(v.co)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj('TearM', bm, tear_mat(), smooth=True); o.parent = e; o.visible_shadow = False; _wave(o, F, lambda co: (co.z * 4.0, Vector((.045 * (co.z / h) ** 1.5, 0, 0)) + Vector((co.x * .07, co.y * .07, 0))), 7)
    for d, r_ in (((.36, .82, .12), .055), ((.30, .62, .52), .035), ((-.62, .70, -.35), .032)): n = Vector(d).normalized(); q = T.sphere('TearGl', r_, sh(n) * 1.0, glow_c('#ffffff', .95), (1.0, .5, 1.5), 16, 10); q.parent = e; q.visible_shadow = False      # painted glints (door side = lens side)
    return e
