"""World for 'What Would You Do If Your Shadow Got Up and Left?' (Roblox-style; warm neon hill town by the water).   import world as W
Metres, Z up, keys in 12 fps units (rendered at 24 fps). Helpers come from the stolen-sun kit (W.S), volcano kit (W.V), ocean kit (W.K): reuse their CODE, never their places.

START  s = W.setup(look, spp, pct) -> sets -> cast -> T.anim_setup(F) -> keys -> camera -> W.finish() -> A.render_block(...)
LOOK   'evening' (1) | 'day' (4) | 'morning' (2, 15: indoor, sunny) | 'dinner' (3: day -> night) | 'night' (5-8) | 'bridge' (9-12: night with clear far view) | 'club' (7, 14: indoor dark) | 'sunrise' (13: night -> sunrise)
STATE  W.state(f, night=0..1, lit=0..1): night 0 = first palette, 1 = second (night) palette: sky, haze, ambient, sun lamp. lit = windows, lamps, lanterns on.
AXES   A Blocky faces -Y at rot_z 0; to +X = 90; to +Y = 180. STREET runs along Y, x = 0 its middle: wet road |x| < 4 (z 0), pavement |x| 4..6.4 (z .16), house fronts at |x| = 6.5. The hill + far town fill +Y.
SETS   W.street(F, y0, y1, seed, wet, rail) | W.hill(...) far lit town on a hill | W.bridge(F) giant bridge, W.cable(y, side) = point on the main cable, W.TOP = seat on the tower top
       W.hall(F) dance hall, glowing floor 12 x 12 m round (0, 0, 0), W.hall_beat(f, v) | W.bathroom() (mirror = hole with a second room behind it, W.MIRROR_Y) 
PROPS  W.neon(kind, loc, s, col, rot) kinds bowl fish moon star note cup heart cat arrow umbrella | W.lanterns(a, b, n) | W.vending W.lamp_post W.potplant W.bike W.scooter | W.rain(F, box, dry=) | W.umbrella(c) | W.car = S.car
CAST   W.me(coat=True, slippers=True) | W.shade(name, h, rim, hat, hatc) a SHADOW PERSON: jet black, no face, thin bright rim (a full Blocky: walk, act, at all work)
       W.lay(c, f, loc, rz, tilt, thick, size) shadow rig: tilt 0 = stands, 90 = lies flat on the floor away from its feet (toward its own back); thick .01 = flat, 1 = solid | W.rim(c, f, v) rim light 0..1
       W.face_light(loc, power) soft warm lamp near faces (always use one at night) | W.no_shadow(c) this person casts no shadow | W.folk(i) townsperson | W.crowd(spots, poses) cheap copies [(x, y, z, rz)]
"""
import bpy, bmesh, math, random, os, sys, importlib.util
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
import blocky_act as A
_sp = importlib.util.spec_from_file_location('sunkit', os.path.join(HERE, '..', '..', 'stolen-sun', 'blender', 'world.py')); S = importlib.util.module_from_spec(_sp); sys.modules['sunkit'] = S; _sp.loader.exec_module(S)
V, K = S.V, S.K; rad = math.radians; M = B.mat; two, join, put, sm, n2 = K.two, K.join, K.put, K.sm, K.n2; NT, mk, light, st, state, boxes = V.NT, V.mk, V.light, S.st, S.state, S._boxes
H = V.H; _P = V._P; car, tint_glow = S.car, S.tint_glow
NEON = ['#ff4f9a', '#33e6e0', '#ffb02e', '#8f6bff', '#ff6a3c', '#5dff9a']
WALLS = ['#e8845c', '#f2b45e', '#d9637a', '#5fa8a0', '#f0d9a8', '#8a6bb0', '#e06a4a', '#6f94c8', '#f4c4a0', '#b8566a']

# ==================================================================================== SKY + STATE
#  top, mid, horizon, low | ambient colour, amount | key (energy, colour), elev, azim | haze (colour, start, full, max) | stars | cloud colour, amount
PAL = dict(
    night=('#0c1038', '#2a2468', '#b0487e', '#5a2a5e', '#8f88e6', .55, (1.1, (.60, .68, 1.0)), 42, -30, ('#6a3a78', 60, 900, .62), 1.0, '#7a3f86', .55),
    evening=('#4a5cc0', '#c678b0', '#ffb070', '#ff9a78', '#a99be0', .62, (5.6, (1.0, .70, .42)), 17, 6, ('#ffb088', 60, 1300, .55), .15, '#ffd0b0', .9),
    day=('#2f86de', '#74bdf2', '#d8f0fb', '#cfe9fb', '#9cc6f2', .80, (5.4, (1.0, .93, .78)), 50, -14, ('#cfe6fb', 120, 2600, .52), 0, '#ffffff', .9),
    sunrise=('#3f7fd0', '#f0a0a8', '#ffd98a', '#ffb878', '#b8b0ec', .72, (5.2, (1.0, .74, .44)), 14, 8, ('#ffc49a', 120, 2200, .58), 0, '#ffe2b8', 1.0),
    bridge=('#0c1038', '#2a2468', '#b0487e', '#5a2a5e', '#8f88e6', .60, (1.5, (.60, .68, 1.0)), 42, -30, ('#6a3a78', 260, 3600, .62), 1.0, '#7a3f86', .55),
    club=('#150a30', '#2a1250', '#4a1a66', '#1a0c36', '#8f7ae8', .42, (.5, (.8, .7, 1.0)), 60, -30, ('#3a1c66', 18, 160, .45), 0, '#3a1c66', 0),
    morning=('#6fb8ee', '#a8dcf6', '#fdf0cf', '#f6e6c8', '#cfe0f4', .85, (2.4, (1.0, .92, .78)), 40, -30, ('#dcecf4', 40, 400, .3), 0, '#ffffff', .6))
LOOKS = dict(evening=('evening', 'night'), day=('day', 'night'), morning=('morning', 'morning'), dinner=('day', 'night'), night=('night', 'night'), bridge=('bridge', 'bridge'), club=('club', 'club'), sunrise=('sunrise', 'bridge'))
def _sky(a, b):
    p, n = PAL[a], PAL[b]; w = bpy.data.worlds.new('Sky'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); O = st(nt)
    g = NT.__new__(NT); g.N, g.L = nt.nodes, nt.links; N, L = g.N, g.L; tc = N.new('ShaderNodeTexCoord'); nr = N.new('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nr.inputs[0]); D = nr.outputs[0]; z = g.xyz(D)['Z']
    def grad(c): return g.ramp(g.rng(z, -.35, 1.0), [(.0, c[3]), (.31, c[2]), (.47, c[1]), (.80, c[0])], 'EASE')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 4.2); L.new(D, mp.inputs['Vector']); nz = g.noise(mp.outputs[0], 2.1, 5, .35); cl = g.math('MULTIPLY', g.rng(nz, .50, .64), g.rng(z, .01, .22))
    def one(c):
        x = grad(c); x = g.mix(g.math('MULTIPLY', cl, c[12]), x, g.mix(g.rng(nz, .52, .78), c[11], c[2]))
        if c[10]:
            vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 120; L.new(D, vo.inputs['Vector']); r = g.xyz(vo.outputs['Color']); s_ = g.math('MULTIPLY', g.rng(vo.outputs['Distance'], .13, .04), g.rng(r['X'], .5, .95)); x = g.mix(g.math('MULTIPLY', g.math('MULTIPLY', s_, g.math('SUBTRACT', 1.0, cl)), g.math('MULTIPLY', g.rng(z, .05, .35), c[10])), x, '#fff2d8', 'ADD')
        return x
    sky = g.mix(O['Night'], one(p), one(n)) if a != b else one(p); bg = N.new('ShaderNodeBackground'); L.new(sky, bg.inputs[0]); bg.inputs[1].default_value = T.gain() * .9
    am = N.new('ShaderNodeBackground'); L.new(g.mix(O['Night'], p[4], n[4]), am.inputs[0]); L.new(g.rng(O['Night'], 0, 1, p[5], n[5]), am.inputs[1]); lp = N.new('ShaderNodeLightPath'); ms = N.new('ShaderNodeMixShader')
    L.new(g.math('MAXIMUM', lp.outputs['Is Camera Ray'], g.math('MULTIPLY', lp.outputs['Is Glossy Ray'], .8)), ms.inputs[0]); L.new(am.outputs[0], ms.inputs[1]); L.new(bg.outputs[0], ms.inputs[2]); o = N.new('ShaderNodeOutputWorld'); L.new(ms.outputs[0], o.inputs[0])
    h = n[9]; T.HAZE[:] = [B.lin(h[0]), p[9][1], p[9][2], p[9][3]]; hm = bpy.data.node_groups['SunState'].nodes['HazeMix']; hm.inputs[6].default_value = (*B.lin(p[9][0]), 1); hm.inputs[7].default_value = (*B.lin(h[0]), 1)
    H['key'] = (p[6], n[6]); H['sun'] = T.sun(elev=p[7], azim=p[8], energy=p[6][0], color=p[6][1], angle=2.0)
def setup(look='night', spp=16, pct=100):
    s = K.setup('none', spp, pct, False); H.clear(); _P.clear(); _CR.clear(); s.render.use_motion_blur = False; s.cycles.transparent_max_bounces = 24; H['mode'] = look; S._state_group(); _sky(*LOOKS[look]); S._lit_mats()
    nt = 1.0 if look in ('night', 'club', 'bridge') else 0.0; state(None, nt, 0.0, 1.0 if look in ('night', 'club', 'bridge', 'evening', 'sunrise') else 0.0); return s
def finish():
    """Call last (instead of B.finish): haze follows the state, glowing meshes are not sampled as lamps (faster)."""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        N, L = m.node_tree.nodes, m.node_tree.links
        for e in [n for n in N if n.type == 'EMISSION' and any(l.to_node.type == 'MIX_SHADER' for l in n.outputs[0].links)]:
            if not e.inputs['Color'].is_linked and abs(e.inputs['Strength'].default_value - T.gain() * .9) < 1e-3: L.new(st(m.node_tree)['Haze'], e.inputs['Color'])
        m.cycles.emission_sampling = 'NONE'
    A.lean_paths(bpy.context.scene); B.finish()
    for o in H.get('linear', []):                                        # rain, cars, mirror ball: steady speed
        try: A.linear([o])
        except ReferenceError: pass                                      # the shot deleted this one

# ==================================================================================== MATERIALS
def wall_mat():
    """House fronts: plaster in the OBJECT colour, warm lit windows (1.9 m wide, 3 m floors) with frames and shutters; lit one by one with `lit`."""
    if 'TownWall' in B._M: return B._M['TownWall']
    g = mk('TownWall'); q = g.xyz(g.tc.outputs['Object']); nn = g.xyz(g.tc.outputs['Normal']); ax = g.math('GREATER_THAN', g.math('ABSOLUTE', nn['X']), .5); side = g.math('LESS_THAN', g.math('ABSOLUTE', nn['Z']), .5); oi = g.N.new('ShaderNodeObjectInfo')
    u = g.math('ADD', g.math('MULTIPLY', q['Y'], ax), g.math('MULTIPLY', q['X'], g.math('SUBTRACT', 1.0, ax))); U_ = g.math('DIVIDE', u, 1.9); V_ = g.math('DIVIDE', q['Z'], 3.0); fu, fv = g.math('FRACT', U_), g.math('FRACT', V_)
    def ins(f, a, b, e=.014): return g.math('MULTIPLY', g.rng(f, a, a + e), g.rng(f, b, b - e))
    win = g.math('MULTIPLY', g.math('MULTIPLY', ins(fu, .30, .70), ins(fv, .28, .80)), side); frame = g.math('MULTIPLY', g.math('MULTIPLY', ins(fu, .26, .74), ins(fv, .24, .84)), side); shut = g.math('MULTIPLY', g.math('MULTIPLY', g.math('ADD', ins(fu, .08, .25), ins(fu, .75, .92)), ins(fv, .25, .83)), side)
    bars = g.math('SUBTRACT', 1.0, g.math('MAXIMUM', ins(fu, .485, .515, .008), ins(fv, .55, .565, .006))); glass = g.math('MULTIPLY', win, bars)
    c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('FLOOR', U_), c.inputs[0]); g.L.new(g.math('FLOOR', V_), c.inputs[1]); g.L.new(g.math('ADD', g.math('MULTIPLY', oi.outputs['Random'], 91.0), g.math('MULTIPLY', ax, 7.0)), c.inputs[2]); w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector']); r = g.xyz(w.outputs['Color'])
    wall = g.mix(g.rng(g.noise(g.tc.outputs['Object'], .5, 5), .35, .70, 0, .30), oi.outputs['Color'], '#7a4a5a', 'MULTIPLY'); wall = g.mix(g.math('MULTIPLY', g.rng(fv, .035, .0), side), wall, '#fff0d0'); shc = g.ramp(oi.outputs['Random'], [(0, '#2f7f78'), (.3, '#7a3550'), (.55, '#335a9a'), (.8, '#8a5a2a')], 'CONSTANT')
    wall = g.mix(shut, wall, g.mix(g.math('LESS_THAN', g.math('FRACT', g.math('MULTIPLY', fv, 16.0)), .25), shc, '#20182c')); wall = g.mix(frame, wall, '#fff0d6'); g.L.new(g.mix(glass, wall, g.mix(r['X'], '#3a6fa8', '#9fdcff')), g.p.inputs['Base Color']); g.L.new(g.rng(glass, 0, 1, .75, .15), g.p.inputs['Roughness'])
    on = g.rng(g.math('SUBTRACT', st(g.m.node_tree)['Lit'], g.math('MULTIPLY', r['Z'], .72)), 0, .08); on = g.math('MULTIPLY', g.math('MULTIPLY', on, g.math('GREATER_THAN', g.math('FRACT', g.math('MULTIPLY', r['Z'], 13.7)), .36)), glass)
    hot = g.mix(g.rng(fv, .30, .78), '#ff9a3a', g.ramp(r['X'], [(0, '#ffd07a'), (.5, '#ffe2a0'), (.78, '#ffa870'), (.92, '#8fe6ff')], 'CONSTANT')); g.L.new(hot, g.p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', on, 1.5 * T.gain()), g.p.inputs['Emission Strength'])
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = .10; g.L.new(g.math('SUBTRACT', g.math('ADD', frame, shut), g.math('MULTIPLY', win, 1.8)), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def wet_road(wet=1.0):
    """Dark cobble road; wet = mirror puddles that catch the neon."""
    if 'WetRoad' in B._M: return B._M['WetRoad']
    g = mk('WetRoad'); P = g.g.outputs['Position']; pd = g.rng(g.noise(P, .42, 3, .4), .46, .60); vo = g.N.new('ShaderNodeTexBrick'); vo.inputs['Scale'].default_value = 1.0; vo.inputs['Brick Width'].default_value = .46; vo.inputs['Row Height'].default_value = .27; vo.inputs['Mortar Size'].default_value = .022; g.L.new(P, vo.inputs['Vector'])
    [setattr(vo.inputs[k], 'default_value', (*B.lin(c), 1)) for k, c in (('Color1', '#5c5478'), ('Color2', '#6c6086'), ('Mortar', '#352f4c'))]; g.L.new(g.mix(g.math('MULTIPLY', pd, .60 * wet), vo.outputs['Color'], '#231d3c'), g.p.inputs['Base Color']); g.L.new(g.rng(pd, 0, 1, .55 - .20 * wet, .55 - .50 * wet), g.p.inputs['Roughness'])
    try: g.p.inputs['Specular IOR Level'].default_value = .35 + .45 * wet
    except Exception: pass
    b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .03; g.L.new(g.rng(pd, 0, 1, .6, .6 - .55 * wet), b.inputs['Strength']); g.L.new(g.math('SUBTRACT', 1.0, vo.outputs['Fac']), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def tiles(name, a, b, grout, s=.2, rough=.18):
    """Shiny wall tiles, s metres, two mixed colours (any flat axis-aligned wall or floor)."""
    if name in B._M: return B._M[name]
    g = mk(name); q = g.xyz(g.tc.outputs['Object']); n = g.xyz(g.g.outputs['True Normal']); c = g.N.new('ShaderNodeCombineXYZ'); ed = None; w = g.N.new('ShaderNodeTexWhiteNoise')
    for i, k in enumerate('XYZ'):
        on = g.math('LESS_THAN', g.math('ABSOLUTE', n[k]), .5); f = g.math('MULTIPLY', g.math('DIVIDE', q[k], s), on); g.L.new(g.math('FLOOR', f), c.inputs[i]); fr = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', f), .5)); e = g.math('MULTIPLY', g.rng(fr, .455, .475), on); ed = e if ed is None else g.math('MAXIMUM', ed, e)
    g.L.new(c.outputs[0], w.inputs['Vector']); g.L.new(g.mix(ed, g.mix(g.rng(w.outputs['Value'], .2, .8), a, b), grout), g.p.inputs['Base Color']); g.L.new(g.rng(ed, 0, 1, rough, .8), g.p.inputs['Roughness']); bp = g.N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .01; g.L.new(g.math('SUBTRACT', 1.0, ed), bp.inputs['Height']); g.L.new(bp.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def wood(name='WoodWarm', a='#a8683a', b='#c98a50'): return two(name, a, b, 3.0, .6)
def _tint(o, c): o.color = (*B.lin(c), 1); return o

# ==================================================================================== NEON, LANTERNS, STREET PROPS
def _ngon(n, r, x=0, z=0, a0=0, a1=360): return [(x + r * math.cos(rad(a0 + (a1 - a0) * k / n)), z + r * math.sin(rad(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
def _star(n=5, r=.5, q=.22): return [((r if k % 2 == 0 else q) * math.sin(k * math.pi / n), (r if k % 2 == 0 else q) * math.cos(k * math.pi / n)) for k in range(2 * n + 1)]
GLYPH = dict(   # strokes in a 1 x 1 field, x z; second value = colour slot
    bowl=[(_ngon(14, .42, 0, .05, 180, 360) + [(-.46, .05), (.46, .05)], 0), ([(-.2, .16), (-.12, .28), (-.2, .40)], 1), ([(.05, .16), (.13, .28), (.05, .40)], 1), ([(.1, .10), (.48, .46)], 2)],
    fish=[([(-.45, 0), (-.2, .22), (.1, .22), (.3, 0), (.1, -.22), (-.2, -.22), (-.45, 0)], 0), ([(.3, 0), (.5, .2), (.5, -.2), (.3, 0)], 0), (_ngon(8, .04, -.22, .06), 1)],
    moon=[(_ngon(18, .42, 0, 0, 60, 300) + _ngon(12, .34, .16, 0, 285, 75)[::1] + [(.21, .364)], 0), (_star(5, .16, .07), 1)],
    star=[(_star(), 0)], note=[(_ngon(10, .12, -.2, -.3), 0), (_ngon(10, .12, .24, -.22), 0), ([(-.08, -.3), (-.08, .32), (.36, .42), (.36, -.22)], 0), ([(-.08, .16), (.36, .26)], 1)],
    cup=[([(-.3, .15), (-.24, -.35), (.18, -.35), (.24, .15), (-.3, .15)], 0), (_ngon(10, .14, .28, -.08, 90, -90), 0), ([(-.12, .24), (-.05, .34), (-.12, .46)], 1), ([(.06, .24), (.13, .34), (.06, .46)], 1)],
    heart=[([(.5 * .062 * 16 * math.sin(t) ** 3, .031 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [k * math.tau / 26 for k in range(27)]], 0)],
    cat=[([(-.34, -.1), (-.36, .40), (-.14, .22), (.14, .22), (.36, .40), (.34, -.1)] + _ngon(10, .34, 0, -.1, 0, -180), 0), (_ngon(8, .04, -.13, .0), 1), (_ngon(8, .04, .13, .0), 1), ([(-.1, -.2), (0, -.26), (.1, -.2)], 1)],
    arrow=[([(-.1, .45), (-.1, 0), (-.32, 0), (0, -.45), (.32, 0), (.1, 0), (.1, .45), (-.1, .45)], 0)],
    umbrella=[(_ngon(14, .44, 0, .02, 0, 180) + [(.44, .02)], 0), ([(0, .02), (0, -.36)] + _ngon(6, .08, .08, -.36, 180, 360), 1)])
def neon(kind, loc, s=1.0, col='#ff4f9a', rot=(0, 0, 0), col2='#fff0b0', board=True, parent=None, power=0, r=.030):
    """Neon sign, front to -Y, s metres high; rot in degrees. Dark round board behind it. power > 0 adds a real light in front."""
    e = B.empty(f'Neon{len(bpy.data.objects)}', loc, parent, tuple(rad(a) for a in rot)); m = tint_glow('NeonTube', 2.3, '#ffffff', .35)
    for pts, k in GLYPH[kind]:
        cu = bpy.data.curves.new('nt', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r * s; cu.bevel_resolution = 2; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); [setattr(p, 'co', (x * s, 0, z * s, 1)) for p, (x, z) in zip(sp.points, pts)]; cu.materials.append(m); o = bpy.data.objects.new('nt', cu); T.link(o); o.parent = e; _tint(o, (col, col2, '#ff9a3c')[k])
    if board: B.rbox('nb', (1.16 * s, .10 * s, 1.16 * s), (0, .10 * s, 0), M('NeonBoard', '#2a1a40', .4), e, .05 * s)
    if power: light('nl', (0, -.5 * s, 0), power, col, .3 * s, e)
    return e
def lantern_mesh():
    if 'P_plant' not in _P:
        g = mk('LanternPaper'); q = g.xyz(g.tc.outputs['Object']); oi = g.N.new('ShaderNodeObjectInfo'); rb = g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', q['Z'], 11.0)), .5)), .36, .5); c = g.mix(rb, oi.outputs['Color'], '#7a2a1c', 'MULTIPLY'); g.L.new(c, g.p.inputs['Base Color']); g.L.new(g.mix(g.rng(q['Z'], -.25, .25), g.mix(.45, c, '#ffd070'), c), g.p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', st(g.m.node_tree)['Lit'], 1.25 * T.gain()), g.p.inputs['Emission Strength'])
        k = M('LanternCap', '#3a2030', .5); _P['P_plant'] = join([T.sphere('a', .27, (0, 0, 0), g.m, (1, 1, 1.12), 18, 12), T.cyl('b', .12, .12, .07, (0, 0, .30), k, seg=12), T.cyl('c', .12, .12, .07, (0, 0, -.30), k, seg=12), T.cyl('d', .03, .012, .24, (0, 0, -.45), M('LanternTail', '#ffc23a', .6), seg=6)], 'P_plant')
    return _P['P_plant']
def lanterns(a, b, n=7, sag=.8, cols=('#ff5a3c', '#ffb02e', '#ff5a8a'), s=1.0):
    """String of paper lanterns from a to b."""
    a, b = Vector(a), Vector(b); q = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); T.tube('lw', [q(k / 12) for k in range(13)], .014, M('Wire', '#2a2038', .7)); me = lantern_mesh()
    return [_tint(put(me, q((k + .5) / n) - Vector((0, 0, .36 * s)), (0, 0, k), s), cols[k % len(cols)]) for k in range(n)]
def _once(key, make):
    if key not in _P: _P[key] = join(make(), key)
    return _P[key]
def lamp_post(x, y, z=.16, rz=0):
    G = B._M['LampBall']; S_ = M('PostTeal', '#1f5a5e', .4, .3); return put(_once('P_lpost', lambda: [T.cyl('a', .16, .10, .5, (0, 0, .25), S_, seg=10), T.cyl('b', .055, .045, 3.3, (0, 0, 1.9), S_, seg=10), T.tube('c', [(0, 0, 3.5), (0, -.1, 3.75), (0, -.4, 3.8), (0, -.55, 3.62)], .035, S_), T.sphere('g', .19, (0, -.55, 3.42), G, seg=16, ring=10), T.cyl('h', .24, .06, .14, (0, -.55, 3.58), S_, seg=16)]), (x, y, z), (0, 0, rad(rz)))
def potplant(x, y, z=.16, s=1.0, k=0):
    L_ = two('TownLeaf', '#2f9a58', '#7fd05a', 2.2, .8); r = random.Random(k); fl = M('TownFlower' + str(k % 3), ['#ff5a8a', '#ffd23f', '#ff8a3c'][k % 3], .7)
    return put(_once(f'P_pot{k % 3}', lambda: [T.cyl('p', .16, .22, .34, (0, 0, .17), M('PotClay' + str(k % 3), ['#d8643c', '#3f8fb0', '#f0e0c0'][k % 3], .7), seg=14)] + [T.sphere('l', r.uniform(.13, .20), (r.uniform(-.16, .16), r.uniform(-.16, .16), .42 + r.uniform(0, .30)), L_, seg=10, ring=7) for _ in range(8)] + [T.sphere('f', .05, (r.uniform(-.24, .24), r.uniform(-.24, .24), .55 + r.uniform(0, .28)), fl, seg=8, ring=6) for _ in range(6)]), (x, y, z), (0, 0, k * 1.3), s)
def vending(x, y, z=.16, rz=0, c='#ff4f5e'):
    """Drinks machine, lit front to -Y, rows of coloured cans."""
    def mk_():
        o = [B.rbox('v', (1.0, .72, 1.9), (0, 0, .98), M('Vend' + c, c, .35), None, .05), T.box('w', (.84, .04, 1.06), (0, -.36, 1.28), M('VendGlow', '#e8fbff', .3, emit=.85)), T.box('s', (.7, .05, .2), (0, -.37, .42), M('VendDark', '#2a2038', .4))]
        return o + [T.cyl('c', .045, .045, .17, (-.33 + i * .11, -.41, 1.62 - j * .32), M(f'Can{(i + j) % 5}', NEON[(i + j) % 5], .3), seg=10) for i in range(7) for j in range(3)]
    o = _once('P_vend' + c, mk_); return put(o, (x, y, z), (0, 0, rad(rz)))
def scooter(x, y, z=.16, rz=0, c='#33c6c0'):
    m = M('Scoot' + c, c, .3); D = M('Tyre', '#222222'); C = M('Chrome', '#dfe6ee', .2, .8)
    return put(_once('P_scoot' + c, lambda: [T.cyl('w', .23, .23, .12, (0, q, .23), D, seg=18, rot=(0, rad(90), 0)) for q in (-.62, .55)] + [B.rbox('b', (.36, .75, .40), (0, .42, .52), m, None, .12), B.rbox('f', (.36, .5, .08), (0, -.1, .30), m, None, .03), B.rbox('h', (.36, .10, .62), (0, -.42, .62), m, None, .05, (rad(-14), 0, 0)), B.rbox('s', (.30, .66, .12), (0, .40, .78), M('Seat', '#5a3324', .6), None, .05), T.tube('hb', [(-.3, -.42, 1.02), (0, -.5, .98), (.3, -.42, 1.02)], .022, C), T.sphere('l', .10, (0, -.52, .88), B._M['LampBall'], seg=12, ring=8)]), (x, y, z), (0, 0, rad(rz)))
def umbrella(c=None, side='R', col='#ff4f6d', col2='#fff0d8', s=1.0, name='Umb'):
    """Open umbrella; c = held in that fist (upright when the forearm is level: le/re about 90), else a free empty at the handle."""
    e = B.empty(name + str(len(bpy.data.objects))); bm = bmesh.new(); n = 8; R, h = .62, .26; rows = [[bm.verts.new((R * math.sin(t * 1.35) / math.sin(1.35) * math.cos(a) * (1 - .05 * (t == 1)), R * math.sin(t * 1.35) / math.sin(1.35) * math.sin(a), h * (math.cos(t * 1.35) - math.cos(1.35)) / (1 - math.cos(1.35)))) for a in [k * math.tau / 32 for k in range(32)]] for t in [i / 6 for i in range(1, 7)]]; top = bm.verts.new((0, 0, h))
    for k in range(32):
        q = bm.faces.new((top, rows[0][k], rows[0][(k + 1) % 32])); q.material_index = (k // 4) % 2
        for a, b in zip(rows, rows[1:]): q = bm.faces.new((a[k], b[k], b[(k + 1) % 32], a[(k + 1) % 32])); q.material_index = (k // 4) % 2
    o = T.mesh_obj('u', bm, M('Umb' + col, col, .6), True); o.data.materials.append(M('Umb' + col2, col2, .6)); o.parent = e; o.location = (0, 0, .72); T.cyl('us', .014, .014, 1.02, (0, 0, .48), M('Chrome', '#dfe6ee', .2, .8), seg=8).parent = e; T.sphere('ut', .025, (0, 0, 1.0), M('Chrome', '#dfe6ee', .2, .8), seg=8, ring=6).parent = e; e.scale = (s,) * 3
    if c: BT.hold(c, e, side, (0, 0, -.90), (rad(90), 0, 0))
    return e

# ==================================================================================== HOUSES, STREET, HILL
def _roof(w, d, z, kind, c, parts):
    m = _tilem(c)
    if kind == 0:                                                        # gable, ridge along x
        parts += [T.box('r', (w + .9, d * .60, .16), (0, s_ * d * .265, z + d * .165), m, rot=(rad(-32 * s_), 0, 0)) for s_ in (-1, 1)]
        bm = bmesh.new(); 
        for s_ in (-1, 1): bm.faces.new([bm.verts.new(p) for p in ((s_ * w / 2, -d / 2, z), (s_ * w / 2, d / 2, z), (s_ * w / 2, 0, z + d * .32))])
        parts.append(T.mesh_obj('g', bm, M('GableW', '#f2dcb4', .8)))
    else: parts += [T.box('r', (w + .3, d + .3, .3), (0, 0, z + .15), M('RoofEdge', '#fff0d6', .7)), T.box('r2', (w - .3, d - .3, .1), (0, 0, z + .32), M('RoofTop', '#7a5a72', .9))]
def _tilem(c):
    n = 'Tile' + c
    if n in B._M: return B._M[n]
    g = mk(n); q = g.xyz(g.tc.outputs['Object']); f = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', q['X'], 3.2)), .5)); r = g.math('FRACT', g.math('MULTIPLY', q['Y'], 2.6)); g.L.new(g.mix(g.math('MULTIPLY', g.rng(f, .25, .5), .6), g.mix(g.math('MULTIPLY', g.rng(r, .85, 1.0), .5), c, '#201028'), '#201028'), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .45
    b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .06; g.L.new(g.math('SUBTRACT', 1.0, f), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
ROOF = ['#c8503c', '#2f7a80', '#7a4a9a', '#d8783c']
def shophouse(x, y, side, w=7.0, d=8.0, floors=4, k=0, neon_=True):
    """Narrow house with a lit shop on the ground floor. side -1 = left row (front to +X), +1 = right row (front to -X). x = front line."""
    r = random.Random(k * 77 + 5); h = floors * 3.0 + .8; e = B.empty(f'sh{k}{side}', (x, y, 0), None, (0, 0, rad(90 if side < 0 else -90))); col = WALLS[(k * 3 + (side > 0) * 4) % 10]; ac = NEON[(k * 2 + (side > 0)) % 6]
    b = _tint(T.box('b', (w - .15, d, h - 3.4), (0, d / 2, 0), wall_mat()), col); [setattr(v.co, 'z', v.co.z + (h - 3.4) / 2) for v in b.data.vertices]; b.location.z = 3.4; b.parent = e; Tm = M('ShopTrim', '#fff0d6', .6); Wd = wood(); P_ = []
    P_ += [T.box('g0', (w - .15, .3, .7), (0, .1, .35), Wd), T.box('g1', (w - .15, .3, .5), (0, .1, 3.15), Wd), T.box('back', (w - .3, .2, 3.4), (0, 2.6, 1.7), M(f'ShopWall{k % 4}', ['#ffcf80', '#ff9f80', '#9fe0d0', '#ffb0c8'][k % 4], .8, emit=.42)), T.box('fl', (w - .3, 2.6, .1), (0, 1.3, .2), Wd), T.box('ce', (w - .3, 2.6, .1), (0, 1.3, 3.0), M('ShopCeil', '#fff0d0', .8, emit=.6))]
    P_ += [T.box('p', (.28, .36, 3.4), (s_ * (w / 2 - .22), .08, 1.7), Tm) for s_ in (-1, 1)] + [T.box('m', (.08, .1, 2.3), (q * w / 4, .1, 1.8), Tm) for q in (-1, 0, 1)]
    P_ += [T.box('shelf', (w * .8, .4, .06), (0, 2.3, z), Wd) for z in (1.0, 1.6, 2.2)] + [T.box('it', (r.uniform(.12, .3), .2, r.uniform(.16, .4)), (r.uniform(-.38, .38) * w, 2.25, z + .2), M(f'Item{q % 6}', NEON[q % 6], .5)) for q, z in enumerate([1.0, 1.6, 2.2] * 7)]
    A1, A2 = M('Awn' + ac, ac, .7), M('AwnW', '#fff4e0', .7); n = int(w / .5); P_ += [T.box('aw', (w / n, 1.5, .05), (-w / 2 + (q + .5) * w / n, -.72, 2.95), A1 if q % 2 else A2, rot=(rad(20), 0, 0)) for q in range(n)] + [T.box('av', (w / n, .04, .22), (-w / 2 + (q + .5) * w / n, -1.42, 2.60), A1 if q % 2 else A2) for q in range(n)]
    for f in range(1, floors):                                           # balconies with rails, plants, washing
        if r.random() < .62:
            z = f * 3.0 + .75; bw = w * r.choice((.45, .7, .9)); bx = r.uniform(-.5, .5) * (w - bw - .4); P_ += [T.box('bf', (bw, .95, .12), (bx, -.42, z), Tm), T.box('br', (bw, .05, .06), (bx, -.88, z + .85), M('Rail', '#2f4a5a', .4, .4))] + [T.box('bb', (.035, .035, .85), (bx - bw / 2 + q * .28, -.88, z + .45), M('Rail', '#2f4a5a', .4, .4)) for q in range(int(bw / .28) + 1)]
            P_ += [T.sphere('pl', r.uniform(.14, .24), (bx + r.uniform(-.45, .45) * bw, -.74, z + .28), two('TownLeaf', '#2f9a58', '#7fd05a', 2.2, .8), seg=9, ring=6) for _ in range(5)]
    _roof(w, d, h, r.choice((0, 0, 1)), ROOF[k % 4], []) if False else None
    rf = []; _roof(w, d, h, (k + (side > 0)) % 3 % 2, ROOF[k % 4], rf); [setattr(o, 'location', Vector(o.location) + Vector((0, d / 2, 0))) for o in rf]; P_ += rf
    put(join(P_, f'shm{k}{side}'), (0, 0, 0), parent=e)
    if neon_: neon(list(GLYPH)[(k * 3 + (side > 0) * 5) % 10], (w * (.36 if k % 2 else -.36), -.95, 5.3 + (k % 3) * .8), 1.5 + .3 * (k % 2), ac, (0, 0, -90 if (side < 0) else 90), NEON[(k + 3) % 6], parent=e)
    return e
def hz(x, y): return 60 * sm(20, 420, y + .15 * abs(x)) + 26 * sm(90, 360, abs(x)) + 7 * n2(x, y, 90.0, 3.0) * sm(0, 90, y)
def house_mesh(k):
    key = f'P_hill{k}'
    if key not in _P:
        w, d, f = ((8, 7, 2), (7, 8, 3), (10, 7, 2), (6.5, 6.5, 4), (9, 9, 3))[k]; o = T.box('b', (w, d, f * 3 + 3), (0, 0, 0), wall_mat()); [setattr(v.co, 'z', v.co.z + (f * 3 + 3) / 2 - 3) for v in o.data.vertices]; q = [o]; _roof(w, d, f * 3, 0 if k % 3 else 1, ROOF[k % 4], q); _P[key] = join(q, key)
    return _P[key]
def hill(x=(-260, 260), y=(70, 520), n=520, seed=1, base=0.0, h=hz, keep=lambda x, y: True, ground='#3f7a5a', s=1.0):
    """Far town: houses climbing a hill, every window its own light. keep(x, y) False = left free."""
    r = random.Random(seed); bm = bmesh.new(); nx, ny = 60, 60; g_ = [[bm.verts.new((px := x[0] + (x[1] - x[0]) * i / nx, py := y[0] + (y[1] - y[0]) * j / ny, base + h(px, py) - .4)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny): bm.faces.new((g_[i][j], g_[i + 1][j], g_[i + 1][j + 1], g_[i][j + 1]))
    T.mesh_obj('HillG', bm, two('HillGrass' + ground, ground, '#5fa060', .05, .9), True); pts = []
    for _ in range(n * 6):
        px, py = r.uniform(*x), r.uniform(*y)
        if len(pts) >= n: break
        if not keep(px, py) or any((px - a) ** 2 + (py - b_) ** 2 < 110 * s * s for a, b_ in pts[-160:]): continue
        pts.append((px, py))
    for px, py in pts: _tint(put(house_mesh(r.randrange(5)), (px, py, base + h(px, py)), (0, 0, rad(r.choice((0, 0, 90, 20, -20, 180)))), r.uniform(.85, 1.25) * s), r.choice(WALLS))
    L_ = two('TownLeaf', '#2f9a58', '#7fd05a', 2.2, .8); tr = _once('P_htree', lambda: [T.cyl('t', .3, .2, 3, (0, 0, 1.5), wood('Bark', '#6a452c', '#7a5236'), seg=6), T.sphere('l', 2.2, (0, 0, 4.2), L_, (1, 1, 1.15), 10, 7), T.sphere('l', 1.5, (1.2, .4, 3.4), L_, seg=9, ring=6)])
    for _ in range(n // 2):
        px, py = r.uniform(*x), r.uniform(*y)
        if keep(px, py): put(tr, (px, py, base + h(px, py)), (0, 0, px), r.uniform(.7, 1.3))
def street(F=60, y0=-14, y1=90, seed=1, wet=1.0, hill_=True, skip=(), props=True, strings=True, lights=True, cross=None):
    """Narrow shopping street along Y. skip = {(side, index)} houses left out (index counts from y0, 7 m each). cross = y of a side street crossing (zebra + gap in both rows)."""
    L_ = y1 - y0; T.box('road', (8.0, L_ + 60, .2), (0, (y0 + y1) / 2, -.1), wet_road(wet)); Wk = BT.tex_mat('TownPave', '#d8b8a8', '#c8a49c', '#8a6a78', scale=1.6, msize=.03, rough=.35 if wet > .5 else .8)
    [T.box('pave', (2.6, L_ + 60, .16), (s_ * 5.3, (y0 + y1) / 2, .08), Wk) for s_ in (-1, 1)]; [T.box('kerb', (.16, L_ + 60, .20), (s_ * 4.02, (y0 + y1) / 2, .09), M('Kerb', '#ffe8c8', .6)) for s_ in (-1, 1)]; r = random.Random(seed)
    for i in range(int(L_ / 7)):
        y = y0 + 3.5 + i * 7
        for s_ in (-1, 1):
            if (s_, i) in skip or (cross is not None and abs(y - cross) < 6.6): continue
            shophouse(s_ * 6.5, y, s_, 7.0, 8.0, r.choice((3, 4, 4, 5)), i + seed)
        if props and not (cross is not None and abs(y - cross) < 9):
            lamp_post(-4.45, y, rz=90); lamp_post(4.45, y + 3.5, rz=-90); potplant(-6.0, y + 2.2, k=i); potplant(6.0, y - 1.6, k=i + 1, s=1.2); potplant(-6.05, y + 2.7, k=i + 2, s=.8)
            if i % 3 == 0: vending(6.0, y + 1.6, rz=-90, c=('#ff4f5e', '#33a6e0')[i // 3 % 2])
            if i % 3 == 1: scooter(-4.9, y - 1.0, rz=12, c=('#33c6c0', '#ffb02e', '#ff6a9a')[i // 3 % 3])
        if strings and i % 2 == 0 and not (cross is not None and abs(y - cross) < 8): lanterns((-6.4, y, 7.4), (6.4, y + 1.5, 7.0), 8, .9)
    if cross is not None:
        T.box('xroad', (240, 9.0, .2), (0, cross, -.095), wet_road(wet)); Z_ = M('Zebra', '#fff6e4', .6); put(boxes('zebra', [((.55, 3.4, .02), (-3.5 + k * 1.0, cross + s_ * 6.3, .012), Z_) for k in range(8) for s_ in (-1, 1)] + [((3.4, .55, .02), (s_ * 6.0, cross - 3.5 + k * 1.0, .013), Z_) for k in range(8) for s_ in (-1, 1)]), (0, 0, 0))
    if cross is not None:                                                # the side street goes on: house rows + green hills at both ends
        for s_ in (-1, 1): [shophouse(s_ * (22 + k * 7.2), cross + q * 6.5, s_, 7.0, 8.0, 3 + k % 2, 20 + k + (q > 0) * 5).__setattr__('rotation_euler', (0, 0, 0 if q > 0 else math.pi)) for k in range(4) for q in (-1, 1)]; hill((s_ * 60, s_ * 230) if s_ > 0 else (-230, -60), (cross - 110, cross + 120), 150, 5 + s_, 0, lambda x, y: 34 * sm(70, 220, abs(x)) + 3 * n2(x, y, 40.0, 1.0) * sm(60, 100, abs(x)), lambda x, y: abs(y - cross) > 9 or abs(x) > 80)
    T.box('under', (900, 1400, .2), (0, 300, -.42), two('HillGrass#3f7a5a', '#3f7a5a', '#5fa060', .05, .9))
    if hill_: hill(y=(y1 - 4, y1 + 460), h=lambda x, y: hz(x, y - y1 + 60), keep=lambda x, y: True)
    if lights:
        for k, (x, y, c) in enumerate(((-4.6, y0 + 16, '#ffb060'), (4.6, y0 + 24, '#ff6a9a'), (-4.6, y0 + 34, '#40d8e0'))): light(f'StL{k}', (x, y, 3.2), 260, c, .5)

# ==================================================================================== RAIN
def rain(F, box=(-9, 9, -8, 20), dry=lambda x, y: False, n=420, h=13.0, speed=1.15, seed=2, wind=.05):
    """Falling streaks, bright and thin. box = x0, x1, y0, y1; dry(x, y) True = under a roof, no rain there."""
    r = random.Random(seed); bm = bmesh.new(); Z = h + speed * (F + 6)
    for _ in range(int(n * Z / h)):
        x, y = r.uniform(box[0], box[1]), r.uniform(box[2], box[3])
        if dry(x, y): continue
        z = r.uniform(0, Z); l = r.uniform(.28, .60); a = r.uniform(0, 3.14); q = Vector((math.cos(a), math.sin(a), 0)) * .0055; x += wind * z; bm.faces.new([bm.verts.new(p) for p in (Vector((x, y, z)) - q, Vector((x, y, z)) + q, Vector((x + wind * l, y, z + l)) + q, Vector((x + wind * l, y, z + l)) - q)])
    o = T.mesh_obj('Rain', bm, B.glow('RainDrop', '#cfe6ff', .75)); o.visible_shadow = False
    for f in (-1, F + 4): o.location = (-wind * speed * f, 0, -speed * f); o.keyframe_insert('location', frame=f)
    B_ = [o]; H.setdefault('linear', []).append(o)
    R = B.glow('RainRing', '#bcd8ff', .5); rg = _once('P_rring', lambda: [T.mesh_obj('rr', _ringbm(), R)])
    for k in range(60):                                                  # rings where drops land
        x, y = r.uniform(max(box[0], -4), min(box[1], 4)), r.uniform(box[2], box[3])
        if dry(x, y): continue
        q = put(rg, (x, y, .012)); q.visible_shadow = False; t = r.uniform(-6, 6)
        while t < F + 4:
            for f, v in ((t, .001), (t + .05, .05), (t + 3, .22), (t + 3.1, .001)): q.scale = (v, v, 1); q.keyframe_insert('scale', frame=f)
            t += r.uniform(6, 12)
    return o
def _ringbm():
    bm = bmesh.new(); a = [[bm.verts.new((q * math.cos(t), q * math.sin(t), 0)) for t in [k * math.tau / 20 for k in range(20)]] for q in (.86, 1.0)]; [bm.faces.new((a[0][k], a[1][k], a[1][(k + 1) % 20], a[0][(k + 1) % 20])) for k in range(20)]; return bm

# ==================================================================================== GIANT BRIDGE
DECK, TOPZ, TY, CX = 62.0, 190.0, 150.0, 8.0          # deck height, tower top, towers at y = +-TY, cable planes at x = +-CX
TOP = Vector((0, -TY, TOPZ + 2.4))                    # top of the near tower's cross beam: sit here, look to -Y / +-X over the city
def cable(y, side=1):
    """Middle of the main cable at y (radius .62). Between the towers it sags to 6 m over the deck; outside it runs down to the banks."""
    if abs(y) <= TY: z = DECK + 6 + (TOPZ - DECK - 6) * (y / TY) ** 2
    else: z = TOPZ - (abs(y) - TY) * .80
    return Vector((side * CX, y, z + 1.2))
def bridge(F=60, bulbs=True, town=True, cars=True):
    """Coral-red giant. Water z 0. Lamps on the cables (bulbs), lit deck, city hills on both banks."""
    R = two('BrRed', '#e8503c', '#f2683f', .35, .45); Dk = M('BrDark', '#8a2f3a', .6); Tm = M('BrTrim', '#ffcf80', .5); P_ = []
    def leg(a, b, w): d = Vector(b) - Vector(a); P_.append(T.box('l', (w, w, d.length), (Vector(a) + Vector(b)) / 2, R, rot=d.to_track_quat('Z', 'Y').to_euler()))
    for s_ in (-1, 1):
        y = s_ * TY
        for sx in (-1, 1): leg((sx * (CX + 3), y, -4), (sx * CX, y, TOPZ), 4.2); P_ += [T.box('cap', (5.4, 6.4, 1.6), (sx * CX, y, TOPZ + .4), Tm), T.box('foot', (12, 14, 8), (sx * (CX + 3), y, 2), M('BrStone', '#c8a890', .9))]
        P_ += [T.box('x', (2 * CX + 3, 3.4, 4.4), (0, y, z), R) for z in (DECK - 6, 104, 146)] + [T.box('xt', (2 * CX + 3, 3.6, 2.4), (0, y, TOPZ + 1.2), R)]
        for z0, z1 in ((DECK + 2, 102), (106, 144), (148, TOPZ)):
            for q in (-1, 1): leg((-q * CX, y, z0), (q * CX, y, z1), 1.3)
    P_ += [T.box('deck', (18, 620, 2.2), (0, 0, DECK - 1.1), Dk), T.box('road', (13, 620, .1), (0, 0, DECK + .06), wet_road(1.0))] + [T.box('edge', (.5, 620, 1.2), (s_ * 8.8, 0, DECK + .5), R) for s_ in (-1, 1)]
    put(join(P_, 'BridgeM'), (0, 0, 0)); hg = []; C_ = two('BrCable', '#e85a3c', '#ff7a4a', 1.4, .45)
    for s_ in (-1, 1):
        T.tube('mc', [cable(-300 + k * 6, s_) for k in range(101)], .62, C_)
        hg += [((.10, .10, cable(y, s_).z - DECK), (s_ * CX, y, (cable(y, s_).z + DECK) / 2), Tm) for y in range(-144, 145, 6) if abs(y) != TY]
    put(boxes('hangers', hg), (0, 0, 0))
    if bulbs:
        bl = _once('P_bulb', lambda: [T.sphere('b', .30, (0, 0, .95), B.glow('BrBulb', '#ffd070', 2.4), seg=12, ring=8), T.cyl('c', .10, .10, .4, (0, 0, .62), Dk, seg=8)])
        for s_ in (-1, 1):
            for k in range(-49, 50): p = cable(k * 6 + 3, s_); put(bl, p + Vector((s_ * .45, 0, 0)))
        for k in range(-30, 31): [put(bl, (s_ * 8.8, k * 10, DECK + .6), (0, 0, 0), 1.2) for s_ in (-1, 1)]
    r = random.Random(4)
    if cars:
        for k in range(26): y = -290 + k * 23 + r.uniform(-6, 6); s_ = r.choice((-1, 1)); c = car(s_ * 3.2, y, 0 if s_ < 0 else 180, k, DECK + .1); [(setattr(c, 'location', (s_ * 3.2, y + s_ * .55 * f, DECK + .1)), c.keyframe_insert('location', frame=f)) for f in (-1, F + 4)]; H.setdefault('linear', []).append(c)
    if town:
        bk = lambda x, y: 3 + 70 * sm(330, 900, abs(y)) + 14 * sm(0, 300, abs(x)) * sm(300, 420, abs(y)) + 6 * n2(x, y, 80, 2)
        for s_ in (-1, 1): hill((-520, 520), (270, 900) if s_ > 0 else (-900, -270), 640, 7 + s_, 0, bk, lambda x, y: abs(x) > 22, s=1.7)
        water(F)
    light('BrUp0', (0, -TY - 26, 90), 60000, '#ff9a50', 4); light('BrUp1', (0, TY - 26, 90), 60000, '#ff9a50', 4)
def water(F=60, z=0.0):
    """Dark teal bay with long wavering reflections of the lights."""
    g = mk('BayWater'); P = g.g.outputs['Position']; lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .3; c = g.mix(g.rng(g.noise(P, .010, 4), .35, .65), '#143a78', '#1f7a94'); g.L.new(g.mix(g.math('MULTIPLY', lw.outputs['Facing'], .35), c, st(g.m.node_tree)['Haze']), g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .10; t = g.val('BayT', 0.0); q = g.xyz(P); cv = g.N.new('ShaderNodeCombineXYZ'); g.L.new(q['X'], cv.inputs[0]); g.L.new(g.math('ADD', q['Y'], t), cv.inputs[1]); g.L.new(g.math('MULTIPLY', t, .6), cv.inputs[2])
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .9; g.L.new(g.math('ADD', g.noise(cv.outputs[0], .16, 3), g.math('MULTIPLY', g.noise(cv.outputs[0], .8, 3), .3)), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p)
    for f in (-1, F + 4): V.key_val(g.m, 'BayT', f, f * .2)
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, z)) for x, y in ((-6000, -6000), (6000, -6000), (6000, 6000), (-6000, 6000))]); return T.mesh_obj('Bay', bm, g.m)

# ==================================================================================== DANCE HALL
def hall_beat(f, v): n = bpy.data.materials['DanceFloor'].node_tree.nodes['Beat'].outputs[0]; n.default_value = v; n.keyframe_insert('default_value', frame=f)
def hall(F=73, W_=18.0, D_=20.0, Hh=9.5, beat=6):
    """Big round-cornered dance hall: glowing tile floor (12 x 12 m, colours jump every `beat` frames), stepped side stands, neon arches, mirror ball at (0, 0, 7)."""
    g = mk('DanceFloor'); q = g.xyz(g.tc.outputs['Object']); bt = g.val('Beat', 0.0); c = g.N.new('ShaderNodeCombineXYZ'); fx, fy = g.math('DIVIDE', q['X'], 1.2), g.math('DIVIDE', q['Y'], 1.2); g.L.new(g.math('FLOOR', fx), c.inputs[0]); g.L.new(g.math('FLOOR', fy), c.inputs[1]); g.L.new(g.math('FLOOR', bt), c.inputs[2]); w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector']); r = g.xyz(w.outputs['Color'])
    col = g.ramp(r['X'], [(0, '#ff3f8a'), (.2, '#ff9a2e'), (.4, '#ffe04a'), (.58, '#2fe0c8'), (.78, '#4a7aff'), (.9, '#b45aff')], 'CONSTANT'); e = [g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', f), .5)) for f in (fx, fy)]; ed = g.rng(g.math('MAXIMUM', e[0], e[1]), .455, .475); mid = g.rng(g.math('MAXIMUM', e[0], e[1]), .5, .0, .55, 1.0)
    g.L.new(g.mix(ed, col, '#1a1030'), g.p.inputs['Base Color']); g.L.new(col, g.p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', g.math('SUBTRACT', 1.0, ed), mid), g.rng(r['Y'], 0, 1, .55 * T.gain(), 1.25 * T.gain())), g.p.inputs['Emission Strength']); g.p.inputs['Roughness'].default_value = .12
    T.box('dfloor', (12, 12, .12), (0, 0, -.06), g.m); T.box('hfloor', (W_ + 8, D_ + 8, .1), (0, 0, -.12), M('HallDark', '#3a2260', .35)); Wl = two('HallWall', '#4a2470', '#5a2c80', .6, .7); T.box('wN', (W_, .3, Hh), (0, D_ / 2, Hh / 2), Wl); [T.box('wS', (.3, D_, Hh), (s_ * W_ / 2, 0, Hh / 2), Wl) for s_ in (-1, 1)]; T.box('wT', (W_, D_, .3), (0, 0, Hh), M('HallCeil', '#2c1650', .8))
    for f in range(-beat, F + 8, beat): hall_beat(f, f // beat + .5)
    for nn in ('Beat',):
        ad = g.m.node_tree.animation_data
        if ad: [setattr(k, 'interpolation', 'CONSTANT') for fc in B._fcurves(ad.action) for k in fc.keyframe_points]
    St = M('HallStep', '#6a3a9a', .5); Go = M('HallGold', '#ffc24a', .3, .5); Nt = tint_glow('NeonTube', 2.3, '#ffffff', .35)
    for s_ in (-1, 1):                                                   # stands with a glowing nose on every step
        for k in range(3): B.rbox('st', (1.0, D_ - 3, .45 * (k + 1)), (s_ * (6.7 + k * 1.0 - .2), .5, .225 * (k + 1)), St, None, .04); _tint(T.tube('sn', [(s_ * (6.0 + k * 1.0), -D_ / 2 + 2.2, .45 * (k + 1)), (s_ * (6.0 + k * 1.0), D_ / 2 - 1.2, .45 * (k + 1))], .025, Nt), NEON[k])
    for k in range(5):                                                   # neon arches down the hall
        y = -6 + k * 3.8; pts = [((W_ / 2 - .5) * math.cos(t), y, 1.6 + (Hh - 2.1) * math.sin(t) ** .7) for t in [math.pi * i / 24 for i in range(25)]]; _tint(T.tube('ar', pts, .07, Nt), NEON[k % 6]); _tint(T.tube('ar2', [(p[0] * .93, p[1], p[2] * .95) for p in pts], .035, Nt), NEON[(k + 2) % 6])
    y = D_ / 2 - .25; [_tint(T.tube('bk', [(q * math.cos(t), y, 4.6 + q * math.sin(t)) for t in [math.tau * i / 40 for i in range(41)]], .07, Nt), NEON[k % 6]) for k, q in enumerate((3.4, 2.7, 2.0))]; neon('note', (0, y - .1, 4.6), 2.6, '#ffe04a', board=False)
    B.rbox('stage', (9, 2.6, .8), (0, D_ / 2 - 1.5, .4), St, None, .08); B.rbox('desk', (2.6, .8, 1.0), (0, D_ / 2 - 1.7, 1.3), M('HallDesk', '#ff5a8a', .4), None, .08)
    for s_ in (-1, 1):                                                   # speaker towers
        for k in range(3): B.rbox('sp', (1.4, 1.1, 1.2), (s_ * 3.4, D_ / 2 - 1.5, 1.42 + k * 1.24), M('SpkBox', '#221438', .5), None, .06); [T.cyl('cn', .42, .30, .14, (s_ * 3.4, D_ / 2 - 2.08, 1.42 + k * 1.24), Go if q else M('SpkCone', '#8f6bff', .4), seg=24, rot=(rad(90), 0, 0)) for q in (0,)]; T.cyl('cr', .46, .46, .06, (s_ * 3.4, D_ / 2 - 2.06, 1.42 + k * 1.24), Go, seg=24, rot=(rad(90), 0, 0))
    b = B.empty('Ball', (0, 0, 7.0)); g2 = mk('MirrorBall'); q = g2.xyz(g2.tc.outputs['Object']); az = g2.math('FLOOR', g2.math('MULTIPLY', g2.math('ARCTAN2', q['X'], q['Y']), 5.1)); el = g2.math('FLOOR', g2.math('MULTIPLY', q['Z'], 9.0)); cc = g2.N.new('ShaderNodeCombineXYZ'); g2.L.new(az, cc.inputs[0]); g2.L.new(el, cc.inputs[1]); wn = g2.N.new('ShaderNodeTexWhiteNoise'); g2.L.new(cc.outputs[0], wn.inputs['Vector']); v = wn.outputs['Value']; g2.L.new(g2.ramp(v, [(0, '#8f6bff'), (.3, '#ff8ac8'), (.55, '#dff6ff'), (.8, '#ffe8a0')], 'CONSTANT'), g2.p.inputs['Base Color']); g2.p.inputs['Metallic'].default_value = .7; g2.p.inputs['Roughness'].default_value = .2; g2.L.new(g2.ramp(v, [(0, '#8f6bff'), (.3, '#ff8ac8'), (.55, '#dff6ff'), (.8, '#ffe8a0')], 'CONSTANT'), g2.p.inputs['Emission Color']); g2.L.new(g2.rng(v, .5, 1.0, .05, 1.3 * T.gain()), g2.p.inputs['Emission Strength'])
    T.sphere('ball', 1.0, (0, 0, 0), g2.m, seg=32, ring=18).parent = b; T.cyl('bs', .04, .04, 2.0, (0, 0, 1.9), Go, seg=8).parent = b; [(setattr(b, 'rotation_euler', (0, 0, f * .06)), b.keyframe_insert('rotation_euler', frame=f)) for f in (-1, F + 4)]; H.setdefault('linear', []).append(b)
    light('HaA', (-4.5, -3, 6.2), 420, '#ff5aa8', .6); light('HaB', (4.5, -2, 6.2), 420, '#46d8ff', .6); light('HaC', (0, -1, 5.6), 380, '#ffd9a0', .8); light('HaF', (0, 1, .9), 90, '#ff9ad0', 2.0); return b

# ==================================================================================== BATHROOM (shots 2 and 15: the SAME frame)
MIRROR_Y = 1.5; BATH_CAM = (Vector((-.22, -2.62, 1.55)), Vector((.03, 1.5, 1.33)), 24)       # start frame for both shots
MIR = (.10, 1.40, 1.02, 2.42)                          # mirror hole: x0, x1, z0, z1
def bathroom(mirror_room=True):
    """3.4 m wide. Back wall y = 1.5: free tiles on the left (the shadow lives there, x -1.6..0), basin + mirror on the right (stand at (.72, .62), rz about 180). Camera from -Y."""
    Tl = tiles('BathTile', '#8fe0cf', '#a4ead8', '#f4fff8', .20); T2 = tiles('BathTile2', '#ff9a86', '#ffb09a', '#fff4e8', .20); Fl = tiles('BathFloor', '#fff2dc', '#ffd9a8', '#c88a6a', .30, .25); Cr = M('Chrome', '#dfe6ee', .2, .8); Wh = M('Enamel', '#fffaf0', .15); Pk = M('BathPink', '#ff7a9a', .3); x0, x1, z0, z1 = MIR; Y = MIRROR_Y
    def shell(y0, y1, holes, tag):
        lo, hi = min(y0, y1), max(y0, y1); T.box('bf' + tag, (3.6, hi - lo, .1), (0, (lo + hi) / 2, -.05), Fl); T.box('bc' + tag, (3.6, hi - lo, .1), (0, (lo + hi) / 2, 2.95), M('BathCeil', '#fff6e4', .8))
        for s_ in (-1, 1): T.box('bs' + tag, (.1, hi - lo, 1.2), (s_ * 1.75, (lo + hi) / 2, .6), T2); T.box('bs2' + tag, (.1, hi - lo, 1.7), (s_ * 1.75, (lo + hi) / 2, 2.05), Tl)
    shell(-4.6, Y, True, 'a'); d = .05
    for a, b, lo, hi, m in ((-1.75, x0, 1.2, 2.9, Tl), (x1, 1.75, 1.2, 2.9, Tl), (x0, x1, z1, 2.9, Tl), (-1.75, 1.75, 0, z0, T2), (-1.75, x0, z0, 1.2, T2), (x1, 1.75, z0, 1.2, T2)): T.box('bw', (b - a, .1, hi - lo), ((a + b) / 2, Y + d, (lo + hi) / 2), m)
    T.box('border', (3.5, .03, .07), (0, Y - .012, 1.2), M('BathBorder', '#ffd23f', .3)) if False else None
    Fr = M('MirFrame', '#ffc24a', .3, .4); [B.rbox('fr', sz, lc, Fr, None, .02) for sz, lc in (((x1 - x0 + .16, .10, .08), ((x0 + x1) / 2, Y - .02, z1 + .04)), ((x1 - x0 + .16, .10, .08), ((x0 + x1) / 2, Y - .02, z0 - .04)), ((.08, .10, z1 - z0), (x0 - .04, Y - .02, (z0 + z1) / 2)), ((.08, .10, z1 - z0), (x1 + .04, Y - .02, (z0 + z1) / 2)))]
    [T.sphere('blb', .045, (x0 + .1 + k * (x1 - x0 - .2) / 5, Y - .09, z1 + .04), B.glow('BathBulb', '#ffe6b0', 2.0), seg=14, ring=9) for k in range(6)]
    g = mk('MirGlass'); tr = g.N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.93, .98, .97, 1); em = g.N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 1, 1, 1); q = g.xyz(g.tc.outputs['Object']); s_ = g.math('ADD', q['X'], g.math('MULTIPLY', q['Z'], .55)); g.L.new(g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', g.rng(s_, .28, .30), g.rng(s_, .46, .44)), g.math('MULTIPLY', g.rng(s_, .52, .54), g.rng(s_, .60, .58))), .10 * T.gain()), em.inputs['Strength']); ad = g.N.new('ShaderNodeAddShader'); g.L.new(tr.outputs[0], ad.inputs[0]); g.L.new(em.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface']); o = T.box('mglass', (x1 - x0, .01, z1 - z0), ((x0 + x1) / 2, Y - .01, (z0 + z1) / 2), g.m); o.visible_shadow = False
    def basin(sg):                                                       # sg 1 = real, -1 = its mirror twin
        fy = lambda y: Y - (Y - y) * sg; B.rbox('ba', (1.02, .50, .16), (.75, fy(1.24), .84), Wh, None, .06); T.cyl('bo', .20, .15, .03, (.75, fy(1.18), .93), M('BasinIn', '#c8ecec', .1), seg=28); B.rbox('cb', (.92, .42, .72), (.75, fy(1.27), .38), M('BathCab', '#3f8fb0', .5), None, .03); [T.sphere('kn', .028, (.75 + s2 * .08, fy(1.05), .46), Fr, seg=12, ring=8) for s2 in (-1, 1)]
        T.tube('tap', [(.75, fy(1.42), .90), (.75, fy(1.42), 1.08), (.75, fy(1.36), 1.13), (.75, fy(1.26), 1.10)], .020, Cr); T.cyl('cup', .042, .036, .11, (1.14, fy(1.30), .975), Pk, seg=18); T.tube('br2', [(1.14, fy(1.30), .95), (1.17, fy(1.30), 1.14)], .008, M('BrushY', '#ffd23f', .4)); B.rbox('soap', (.11, .07, .035), (.36, fy(1.22), .94), M('Soap', '#c8a0ff', .4), None, .015); T.cyl('btl', .035, .035, .15, (.30, fy(1.38), .995), M('Bottle', '#ff8a3c', .3), seg=14); T.sphere('duck', .055, (1.10, fy(1.12), .965), M('Duck', '#ffd23f', .4), seg=16, ring=10); T.sphere('duckh', .035, (1.08, fy(1.09), 1.025), M('Duck', '#ffd23f', .4), seg=14, ring=9)
    basin(1); B.rbox('mat', (1.0, .62, .03), (.72, .60, .015), two('BathMat', '#ff6a8a', '#ff8aa4', 14, .95), None, .015); T.cyl('bin', .14, .16, .34, (-1.45, 1.22, .17), M('BathBin', '#ffd23f', .4), seg=20); potplant(-1.40, .55, 0, 1.0, 1)
    B.rbox('tw', (.05, .50, .75), (1.67, .55, 1.35), two('Towel', '#ffd9a0', '#ffc070', 10, .95), None, .02); T.cyl('twb', .015, .015, .66, (1.66, .55, 1.74), Cr, seg=10, rot=(rad(90), 0, 0)); B.rbox('shl', (.70, .18, .035), (-1.18, 1.40, 2.32), wood(), None, .01); [T.cyl('sb', .045, .045, .16, (-1.42 + k * .15, 1.40, 2.42), M(f'Btl{k}', NEON[k], .3), seg=14) for k in range(3)]; potplant(-.93, 1.40, 2.33, .42, 2)
    W0 = M('WinFrame', '#fffaf0', .5); T.box('win', (.02, .80, .90), (-1.69, .35, 1.95), M('WinDay', '#c8ecff', .3, emit=1.0)); [T.box('wf', sz, lc, W0) for sz, lc in (((.05, .90, .06), (-1.68, .35, 2.42)), ((.05, .90, .06), (-1.68, .35, 1.48)), ((.05, .06, 1.0), (-1.68, -.08, 1.95)), ((.05, .06, 1.0), (-1.68, .78, 1.95)), ((.05, .04, .90), (-1.68, .35, 1.95)))]
    Bk = two('Basket', '#c98a50', '#a8683a', 30, .9); T.cyl('bsk', .25, .29, .44, (-1.02, -.28, .22), Bk, seg=24); [B.rbox(f'cl{k}', (.34, .26, .12), (-1.06 + k * .07, -.28 + k * .03, .46 + k * .05), M(f'Cloth{k}', ('#5fb4f0', '#ff5a7a', '#ffd23f')[k], .95), None, .05, (.2 * k, .3 - .3 * k, .5 * k)) for k in range(3)]
    B.rbox('stool', (.44, .34, .05), (1.24, -.42, .34), wood(), None, .02); [T.box('sl', (.05, .05, .33), (1.24 + a * .17, -.42 + b * .12, .165), wood()) for a in (-1, 1) for b in (-1, 1)]; [T.cyl('tp', .055, .055, .10, (1.16 + k * .13, -.42, .415 + (k == 2) * .0), M('Paper', '#fffaf0', .9), seg=20) for k in range(2)]
    T.cyl('lc', .012, .012, .5, (-.25, .35, 2.65), M('Wire', '#2a2038', .7), seg=8); T.sphere('lb', .17, (-.25, .35, 2.36), B.glow('BathLamp', '#ffeec0', 1.5), seg=24, ring=16); T.cyl('lh', .10, .15, .12, (-.25, .35, 2.50), Pk, seg=24)
    if mirror_room:
        shell(Y + .1, 2 * Y + 4.6, False, 'm'); T.box('mback', (3.6, .1, 2.9), (0, 6.2, 1.45), Tl); basin(-1); B.rbox('door', (.95, .08, 2.1), (.35, 6.1, 1.05), M('BathDoor', '#ff8a5a', .5), None, .02); T.sphere('dk', .05, (.70, 6.03, 1.02), Fr, seg=12, ring=8); B.rbox('tw2', (.05, .50, .75), (1.67, 2.45, 1.35), B._M['Towel'], None, .02); BT.area('MirL', (.5, 3.4, 2.85), 75, 1.2, (1.0, .93, .82))
    BT.area('BathL', (-.2, -.9, 2.85), 110, 1.5, (1.0, .93, .82)); BT.area('BathF', (-.6, -3.6, 2.0), 45, 1.4, (1.0, .90, .80), (rad(78), 0, 0)); H['sun'].data.energy = .001; H['key'] = ((.001, H['key'][0][1]),) * 2
def wall_shadow(c, f, x=-.78, y=None, size=1.0, tilt=0.0, z=.02):
    """Put a shadow person flat ON the bathroom tiles (a black cut-out, thin): x = its middle, facing the camera."""
    lay(c, f, (x, (MIRROR_Y - .03) if y is None else y, z), 0, tilt, .012, size)

# ==================================================================================== CAST
def me(name='me', coat=True, slippers=True):
    """NARRATOR: 1.64 m, dark curly hair, white + sky-blue striped pyjamas, PINK BUNNY SLIPPERS (nobody else has them), yellow raincoat outdoors (coat=True)."""
    c = B.Blocky(name, 1.64, shirt='#ffc61f' if coat else '#f6fbff', sleeves='#ffc61f' if coat else '#f6fbff', accent='#5fb4f0', pants='#5fb4f0', skin='#e8b48a', shoes='#ff86b4', hair='#33211c', hair_style='messy', eyes='#5a3a20', outfit='jacket' if coat else 'stripe'); U = c.U; Wh = M('PyjW', '#f6fbff', .9)
    for sd in 'LR':                                                      # pyjama stripes round the legs, bunny ears + face on the slippers
        for z in (-.30, -.62): B.rbox(f'{name}ps{sd}{z}', (1.0 * U, 1.0 * U, .13 * U), (0, 0, z * U), Wh, c.hip[sd], .03 * U)
        B.rbox(f'{name}pk{sd}', (.985 * U, .985 * U, .13 * U), (0, 0, -.25 * U), Wh, c.kn[sd], .03 * U)
        if slippers:
            P_ = M('Bunny', '#ff86b4', .95); I_ = M('BunnyIn', '#ffd6e4', .9); k = c.kn[sd]; T.sphere(f'{name}bh{sd}', .50 * U, (0, -.42 * U, -.80 * U), P_, (1, 1.05, .56), 20, 12).parent = k
            for s_ in (-1, 1): B.rbox(f'{name}be{sd}{s_}', (.20 * U, .13 * U, .62 * U), (s_ * .20 * U, -.16 * U, -.38 * U), P_, k, .08 * U, (rad(-22), rad(s_ * 12), 0)); B.rbox(f'{name}bi{sd}{s_}', (.10 * U, .05 * U, .44 * U), (s_ * .20 * U, -.235 * U, -.37 * U), I_, k, .03 * U, (rad(-22), rad(s_ * 12), 0)); T.sphere(f'{name}by{sd}{s_}', .055 * U, (s_ * .19 * U, -.86 * U, -.74 * U), M('BunnyEye', '#2a1a28', .3), seg=10, ring=7).parent = k
            T.sphere(f'{name}bn{sd}', .065 * U, (0, -.93 * U, -.80 * U), M('BunnyNose', '#ff4f86', .4), seg=10, ring=7).parent = k
    if coat: B.rbox(name + 'hood', (1.5 * U, .5 * U, .55 * U), (0, .60 * U, 1.86 * U), M('CoatHood', '#f0a800', .7), c.pelvis, .18 * U); B.rbox(name + 'skirt', (2.12 * U, 1.12 * U, .42 * U), (0, 0, -.12 * U), M('CoatS', '#ffc61f', .7), c.pelvis, .06 * U)
    return c
def _ink():
    if 'ShadeInk' in B._M: return B._M['ShadeInk']
    g = mk('ShadeInk'); g.p.inputs['Base Color'].default_value = (.0015, .0012, .003, 1); g.p.inputs['Roughness'].default_value = .85; g.p.inputs['Specular IOR Level'].default_value = .06; return g.m
def shade(name='shadow', h=1.64, rim_='#a8f0ff', hat='fedora', hatc='#ff4f3c', hair=None, hair_style='messy', t=.020):
    """SHADOW PERSON (see the docstring on top). hat: 'fedora' | None | any blocky hat. The hat is c.hat (an empty on the head): key its scale / location to put it on. rim width t * U*3."""
    c = B.Blocky(name, h, shirt='#101014', sleeves='#101015', pants='#101016', skin='#101017', shoes='#101018', hair=hair, hair_style=hair_style, hat=hat if hat not in (None, 'fedora') else None); U = c.U; c._alive = True
    for grp in list(c.faces.values()):
        for o in [*grp.children_recursive, grp]:
            if o.name in bpy.data.objects: bpy.data.objects.remove(o)
    c.faces = {}; c.face = lambda *a, **k: None; c.gaze = lambda *a, **k: None; c.set_face = lambda *a, **k: None; ink = _ink()
    for o in [o for o in c.root.children_recursive if o.type == 'MESH' and any(q in o.name for q in ('.trim', '.cuff', '.hem', '.sole', '.nose', '.ear', '.lip', '.band'))]: bpy.data.objects.remove(o)
    g = mk(name + '_rim'); bf = g.g.outputs['Backfacing']; lp = g.N.new('ShaderNodeLightPath'); em = g.N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*B.lin(rim_), 1); em.inputs[1].default_value = 1.7 * T.gain(); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', bf, lp.outputs['Is Camera Ray']), g.val('Rim', 1.0)), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface']); c.rimmat = g.m
    if hat == 'fedora':
        e = B.empty(name + '.hatE', (0, 0, c.hh + .02 * U), c.head); hr = c.hr; q = T.cyl(name + '.hb', hr * 1.75, hr * 1.70, .10 * U, (0, 0, 0), ink, seg=40); q.parent = e; q = T.cyl(name + '.hc', hr * 1.06, hr * .86, .74 * U, (0, 0, .40 * U), ink, seg=36); q.parent = e; q = T.cyl(name + '.hatband', hr * 1.09, hr * 1.05, .20 * U, (0, 0, .15 * U), B.mat(name + '_band', hatc, .5, emit=.5, haze=False), seg=36); q.parent = e; c.hat = e
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); obs = [o for o in c.root.children_recursive if o.type in ('MESH', 'CURVE')]; jobs = []
    for o in obs:
        if 'hatband' not in o.name: o.data.materials.clear(); o.data.materials.append(ink)
        jobs.append((o, bpy.data.meshes.new_from_object(o.evaluated_get(dg))))
    for o, me_ in jobs:                                                  # inside-out shell: only its far side glows = a thin outline
        bm = bmesh.new(); bm.from_mesh(me_); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update(); nr = [v.normal.copy() for v in bm.verts]
        for v, n in zip(bm.verts, nr): v.co += n * t * 3 * U / max(.2, abs(o.scale.x))
        bm.to_mesh(me_); bm.free(); me_.materials.clear(); me_.materials.append(g.m); r = bpy.data.objects.new(o.name + '.rim', me_); T.link(r); r.parent = o; r.visible_shadow = r.visible_diffuse = r.visible_glossy = False
    c.rig = B.empty(name + '.rig'); c.root.parent = c.rig; return c
def lay(c, f, loc=None, rz=0.0, tilt=0.0, thick=1.0, size=1.0, width=None):
    """Key the shadow's rig: the root must sit at (0, 0, 0) then (c.at without loc). tilt 90 = flat on the floor, head away on its back side (+Y at rz 0). width = its own sideways size (a long thin evening shadow: size 6, width 1.6)."""
    r = c.rig
    if loc is not None: r.location = loc
    r.rotation_euler = (rad(-tilt), 0, rad(rz)); r.scale = (width or size, size * thick, size); [r.keyframe_insert(p, frame=f) for p in ('location', 'rotation_euler', 'scale')]
def face_light(loc, power=60, c='#ffd9b0', r=.5, name='FaceL'): return light(name, loc, power, c, r)
def rim(c, f, v): V.key_val(c.rimmat, 'Rim', f, v)
def no_shadow(c):
    for o in [c.root, *c.root.children_recursive]: o.visible_shadow = False
def folk(i, name=None, h=None, **kw): return B.person(i, name, h, **kw)
_CR = {}
def crowd(spots, poses=('stand', 'idle', 'cheer', 'point'), faces=('smile', 'open'), seed=1, kinds=8):
    """Cheap instanced townspeople: spots = [(x, y, z, rz)]. They do not move by themselves (key the returned empties to bounce them)."""
    r = random.Random(seed); key = (tuple(poses), tuple(faces))
    if key not in _CR:
        _CR[key] = []
        for i in range(kinds):
            c = B.person(i + 11, f'cr{len(_CR)}_{i}'); c._alive = True; c.P(poses[i % len(poses)]); c.set_face(*c.EXPR[faces[i % len(faces)]], key=False); col = bpy.data.collections.new(f'crowdC{len(_CR)}_{i}')
            for o in [c.root] + list(c.root.children_recursive): [u.objects.unlink(o) for u in list(o.users_collection)]; col.objects.link(o)
            _CR[key].append(col)
    out = []
    for k, (x, y, z, rz) in enumerate(spots): e = bpy.data.objects.new(f'crowd{k}', None); e.instance_type = 'COLLECTION'; e.instance_collection = r.choice(_CR[key]); e.location = (x, y, z); e.rotation_euler = (0, 0, rad(rz)); T.link(e); out.append(e)
    return out
