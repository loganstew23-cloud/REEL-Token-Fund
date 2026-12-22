"""World for 'If Someone Stole the Sun, How Would You Steal It Back?' (Roblox-style; dark but never muddy).   import world as W
Metres, Z up, keys in 12 fps units (rendered at 24 fps). Reuses the ocean kit as W.K (beach town) and the volcano kit as W.V (puffs, garlands, ropes).

AXES   CITY (the town of the story): island of tall bright towers. Main avenue along x = 0 (street z 0, pavement z .18, |x| 10..16 = pavement, towers from |x| 16), cross streets at y = k * 74.
       The SUN hangs over the far end of the avenue (+Y): W.SUN. Harbour water all round at z -3 (city edge + 20 m). NOT a beach: the user wants a place we never used.
       CLOUD LAND: W.cloudland() frozen cloud ground, height W.cz(x, y), flat walking lane along the Y axis (|x| < 5), castle side = +Y.
       A Blocky faces -Y at rot_z 0; looking to +X = rot_z 90, to +Y = rot_z 180.
STATE  One node group drives the whole scene: W.state(f, night=, frost=, lit=) keys sky, haze, ambient, sun lamp, frost on every top face, window + lamp light.
       night 0 = sunny noon, 1 = Sun gone (indigo sky, stars, northern lights). frost 0..1 = ice and snow on up-facing sides. lit 0..1 = warm windows.
MODES  W.setup(mode): 'town' | 'cloud' above the clouds, stars + northern lights | 'castle' storm violet | 'hall' inside, plum dark + star colours | 'nursery' inside, sun gold + lilac.
SETS   W.city(F, i=, j=, eye=, skip=, folk_=) | W.tower W.car W.street_lamp W.street_tree W.beam W.blimp W.warm_lights | W.cloudland() | W.cloud_tower(...) big frozen cumulus | W.ceiling-less interiors are built by the shot agents.
PROPS  W.sun(loc, R) returns root (halo always faces cam: pass cam_loc) | h = W.hand(name, R, ...) giant hand: h.grip(f, 0 open..1 closed); a ball of radius R sits at local (0, 0, -1.55 R)
       W.star(col) glowing 5-point star mesh | W.star_lamp(c) MY small star night light (belt or hand) | W.icicles(...)
CAST   W.me(scarf, lamp) mint hoodie, purple trousers, ginger hair, red scarf, star lamp on the belt | W.giant(name, h, kind) 'guard' or 'baby' (lilac skin) | W.folk(i, warm)
END    W.finish(), then A.render_block(...).
"""
import bpy, bmesh, math, random, os, sys, importlib.util
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, SK)
import toolkit as T
import blocky as B
import blocky_town as BT
import blocky_act as A
_sp = importlib.util.spec_from_file_location('volckit', os.path.join(HERE, '..', '..', 'every-volcano', 'blender', 'world.py')); V = importlib.util.module_from_spec(_sp); sys.modules['volckit'] = V; _sp.loader.exec_module(V)
K = V.K; rad = math.radians; M = B.mat; two, join, put, sm, n2 = K.two, K.join, K.put, K.sm, K.n2; NT, mk, light = V.NT, V.mk, V.light
H = V.H; _P = V._P; gz = K.gz
SUN = Vector((24, 800, 452)); SUN_R = 96.0
STAR_C = ['#ffd84a', '#5fe0ff', '#ff7ac8', '#8fff9a', '#b79bff', '#ff9a4a']

# ==================================================================================== STATE (night / frost / lit): one node group for everything
def _state_group():
    g = bpy.data.node_groups.new('SunState', 'ShaderNodeTree'); N, L = g.nodes, g.links; o = N.new('NodeGroupOutput')
    for n, v in (('Night', 0.0), ('Frost', 0.0), ('Lit', 0.0)):
        g.interface.new_socket(n, in_out='OUTPUT', socket_type='NodeSocketFloat'); q = N.new('ShaderNodeValue'); q.name = n; q.outputs[0].default_value = v; L.new(q.outputs[0], o.inputs[n])
    g.interface.new_socket('Haze', in_out='OUTPUT', socket_type='NodeSocketColor'); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.name = 'HazeMix'; L.new(N['Night'].outputs[0], x.inputs['Factor']); L.new(x.outputs[2], o.inputs['Haze'])
    return g
def st(nt):
    """The state group inside a material / world node tree."""
    n = nt.nodes.get('SunState') or nt.nodes.new('ShaderNodeGroup'); n.name = 'SunState'; n.node_tree = bpy.data.node_groups['SunState']; return n.outputs
def state(f=None, night=None, frost=None, lit=None):
    """Key (f given) or set the state. The sun lamp follows `night` (W.DAY_E -> W.NIGHT_E, warm -> moon blue)."""
    N = bpy.data.node_groups['SunState'].nodes
    for n, v in (('Night', night), ('Frost', frost), ('Lit', lit)):
        if v is None: continue
        s = N[n].outputs[0]; s.default_value = v
        if f is not None: s.keyframe_insert('default_value', frame=f)
    if night is not None and H.get('sun'):
        d = H['sun'].data; a, b = H['key']; d.energy = a[0] * (1 - night) + b[0] * night; d.color = [p * (1 - night) + q * night for p, q in zip(a[1], b[1])]
        if f is not None: d.keyframe_insert('energy', frame=f); d.keyframe_insert('color', frame=f)

# ==================================================================================== SKY
MODES = dict(   # night colours: top, mid, horizon, low | ambient colour, amount | key (energy, colour), elev, azim | haze (colour, start, full, max) | stars, northern lights
    city=('#0a1440', '#1d2f7c', '#5a4a9e', '#2a3a7a', '#7f9cf0', .62, (1.5, (.62, .74, 1.0)), 40, -24, ('#3a4a94', 110, 2400, .60), 1.0, 1.0),
    cloud=('#070d33', '#182a78', '#7a4aa8', '#3a3f96', '#93a4f6', .62, (2.3, (.72, .82, 1.0)), 44, -40, ('#5a55b0', 70, 1500, .70), 1.2, 1.15),
    castle=('#0c0a2e', '#2a1f66', '#8a4a96', '#3a2a6e', '#9a90ee', .55, (2.0, (.76, .76, 1.0)), 50, -40, ('#4a3a8c', 60, 900, .72), 1.0, .55),
    hall=('#120a2c', '#2a1650', '#5a2a78', '#1a0e36', '#9c86ea', .55, (1.5, (.80, .76, 1.0)), 60, -35, ('#3c2470', 25, 260, .70), 0, 0),
    nursery=('#1c1240', '#43286e', '#a8628a', '#2a1a4c', '#c0a4ee', .60, (1.7, (1.0, .84, .72)), 55, -40, ('#6a4288', 80, 900, .60), 0, 0))
DAY = ('#2f7fd6', '#6fb4ee', '#ffe9c8', '#cfe9fb', '#93bdf2', .74, (4.1, (1.0, .90, .70)), None, None, ('#cfe4fb', 300, 5200, .50))
def _sky(mode):
    n = MODES[mode]; day = DAY if mode == 'city' else n; w = bpy.data.worlds.new('Sky'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; S = st(nt)
    def new(t, **k):
        q = N.new(t); [setattr(q, a, b) for a, b in k.items()]; return q
    def m(op, a, b=0.0, c=0.0):
        q = new('ShaderNodeMath', operation=op)
        for i, x in enumerate((a, b, c)):
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: L.new(x, q.inputs[i])
        return q.outputs[0]
    def rng(v, a, b, lo=0.0, hi=1.0):
        r = new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); L.new(v, r.inputs['Value']); [setattr(r.inputs[k], 'default_value', x) for k, x in (('From Min', a), ('From Max', b), ('To Min', lo), ('To Max', hi))]; return r.outputs[0]
    def mix(f, a, b, mode='MIX'):
        x = new('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        if isinstance(f, (int, float)): x.inputs['Factor'].default_value = f
        else: L.new(f, x.inputs['Factor'])
        for i, c in ((6, a), (7, b)):
            if isinstance(c, str): x.inputs[i].default_value = (*B.lin(c), 1)
            else: L.new(c, x.inputs[i])
        return x.outputs[2]
    def noise_(vec, scale, det=3.0, dist=0.0):
        q = new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = det; q.inputs['Distortion'].default_value = dist; L.new(vec, q.inputs['Vector']); return q.outputs['Fac']
    def comb(x, y, z):
        q = new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    def grad(c, z, wob):
        r = new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .20; e[0].color = (*B.lin(c[3]), 1); e[1].position = .95; e[1].color = (*B.lin(c[0]), 1)
        for p, h in ((.37, c[2]), (.60, c[1])): q = e.new(p); q.color = (*B.lin(h), 1)
        L.new(m('MULTIPLY_ADD', wob, .13, rng(z, -.35, 1.0)), r.inputs[0]); return r.outputs[0]
    tc = new('ShaderNodeTexCoord'); nr = new('ShaderNodeVectorMath', operation='NORMALIZE'); L.new(tc.outputs['Generated'], nr.inputs[0]); D = nr.outputs[0]; sp = new('ShaderNodeSeparateXYZ'); L.new(D, sp.inputs[0]); x, y, z = sp.outputs
    mp = new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, 7); L.new(D, mp.inputs['Vector']); wob = noise_(mp.outputs[0], 2.2, 4)
    sky_n = grad(n, z, wob)
    if n[11]:   # northern lights: tall curtains that wander round the sky, green at the foot, violet-pink at the top
        az = m('ARCTAN2', x, y); el = m('ARCSINE', z); T_ = N.new('ShaderNodeValue'); T_.name = 'AuroraT'; T_.outputs[0].default_value = 0.0
        w1 = noise_(comb(m('MULTIPLY', az, 1.3), m('MULTIPLY', T_.outputs[0], .5), 0), 1.6, 2); foot = m('MULTIPLY_ADD', w1, .62, -.06); rel = m('SUBTRACT', el, foot)
        rays = rng(noise_(comb(m('MULTIPLY', az, 26.0), T_.outputs[0], m('MULTIPLY', el, .6)), 1.0, 3, .3), .30, .72, .25, 1.0); body = m('MULTIPLY', rng(rel, -.02, .03), rng(rel, .62, .05)); part = rng(noise_(comb(m('MULTIPLY', az, 1.1), 3.0, 0), 1.3, 1), .36, .58, .15, 1.0)
        amt = m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', body, rays), part), n[11]); r = new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*B.lin('#7dffb0'), 1); e[1].position = 1; e[1].color = (*B.lin('#ff5fc8'), 1)
        for p, h in ((.22, '#25e6a6'), (.50, '#2fb8e8'), (.74, '#9a6cff')): q = e.new(p); q.color = (*B.lin(h), 1)
        L.new(rng(rel, 0, .52), r.inputs[0]); sky_n = mix(m('MULTIPLY', amt, .85), sky_n, r.outputs[0]); sky_n = mix(m('MULTIPLY', amt, .42), sky_n, r.outputs[0], 'ADD')
    if n[10]:
        for sc, th, k in ((150.0, .13, 1.0), (62.0, .085, 1.8)):
            vo = new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = sc; L.new(D, vo.inputs['Vector']); c = new('ShaderNodeSeparateXYZ'); L.new(vo.outputs['Color'], c.inputs[0]); s_ = m('MULTIPLY', rng(vo.outputs['Distance'], th, th * .35), rng(c.outputs[0], .55, .95)); sky_n = mix(m('MULTIPLY', m('MULTIPLY', s_, rng(z, -.02, .12)), n[10] * k), sky_n, mix(c.outputs[1], '#ffffff', '#bfe0ff'), 'ADD')
    if mode == 'city':
        cir = m('MULTIPLY', m('MULTIPLY', rng(wob, .52, .72), rng(z, .05, .32)), .45); sky_d = mix(cir, grad(day, z, wob), '#ffffff'); sd = new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); L.new(D, sd.inputs[0]); sd.inputs[1].default_value = (SUN - Vector((0, -6, 170))).normalized(); dp = m('MAXIMUM', sd.outputs['Value'], 0.0)
        gl = m('ADD', m('MULTIPLY', m('POWER', dp, 14.0), .55), m('MULTIPLY', m('POWER', dp, 90.0), .8)); sky = mix(S['Night'], mix(gl, sky_d, '#ffe08a'), sky_n)
    else: sky = sky_n
    bg = new('ShaderNodeBackground'); L.new(sky, bg.inputs[0]); bg.inputs[1].default_value = T.gain() * .88; am = new('ShaderNodeBackground'); L.new(mix(S['Night'], day[4], n[4]), am.inputs[0]); L.new(m('ADD', m('MULTIPLY', m('SUBTRACT', 1.0, S['Night']), day[5]), m('MULTIPLY', S['Night'], n[5])), am.inputs[1])
    lp = new('ShaderNodeLightPath'); ms = new('ShaderNodeMixShader'); L.new(m('MAXIMUM', lp.outputs['Is Camera Ray'], m('MULTIPLY', lp.outputs['Is Glossy Ray'], .7)), ms.inputs[0]); L.new(am.outputs[0], ms.inputs[1]); L.new(bg.outputs[0], ms.inputs[2]); o = new('ShaderNodeOutputWorld'); L.new(ms.outputs[0], o.inputs[0])
    hz = n[9]; T.HAZE[:] = [B.lin(hz[0]), *hz[1:]]; hm = bpy.data.node_groups['SunState'].nodes['HazeMix']; hm.inputs[6].default_value = (*B.lin(day[9][0]), 1); hm.inputs[7].default_value = (*B.lin(hz[0]), 1)
    H['key'] = (day[6], n[6]); H['sun'] = T.sun(elev=n[7], azim=n[8], energy=n[6][0], color=n[6][1], angle=5.0)
def aurora(F, speed=.030):
    """Northern lights drift for the whole shot."""
    n = bpy.context.scene.world.node_tree.nodes.get('AuroraT')
    if n:
        for f in (-1, F + 4): n.outputs[0].default_value = f * speed; n.outputs[0].keyframe_insert('default_value', frame=f)
def setup(mode='city', spp=16, pct=100):
    s = K.setup('none', spp, pct, False); H.clear(); _P.clear(); s.render.use_motion_blur = False; H['mode'] = mode; _state_group(); _sky(mode)
    if mode == 'city': _lit_mats()
    state(None, 1.0, 1.0 if mode != 'city' else 0.0, 1.0); return s
def finish(lamps=(), noFrost=()):
    """Call last (instead of B.finish). Adds frost (town), links haze to the state, keeps emissive meshes from being sampled as lamps."""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; N, L = nt.nodes, nt.links
        if H['mode'] == 'city':
            for e in [n for n in N if n.type == 'EMISSION' and any(l.to_node.type == 'MIX_SHADER' for l in n.outputs[0].links)]:
                if not e.inputs['Color'].is_linked and abs(e.inputs['Strength'].default_value - T.gain() * .9) < 1e-3: L.new(st(nt)['Haze'], e.inputs['Color'])
            p = N.get('Principled BSDF'); nm = m.name
            if p and not any(k in nm for k in ('skin', 'Face', 'Mouth', 'hair', 'Hair', 'shoe', '_', 'Ice', 'Sea', 'Lamp', 'WinGlass', 'Cloud', 'Star', 'Giant', 'Scarf', 'Hood') + tuple(noFrost)):
                g = NT.__new__(NT); g.m, g.N, g.L, g.p = m, N, L, p; ge = N.new('ShaderNodeNewGeometry'); up = g.xyz(ge.outputs['Normal'])['Z']; nz = g.noise(ge.outputs['Position'], .9, 4); k = g.math('MULTIPLY', st(nt)['Frost'], g.rng(g.math('ADD', up, g.math('MULTIPLY', nz, .5)), .50, .95, .16, .92)); b = p.inputs['Base Color']
                old = b.links[0].from_socket if b.is_linked else None; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(k, x.inputs['Factor']); L.new(g.mix(g.rng(g.noise(ge.outputs['Position'], .35, 4), .40, .62), '#a9cdff', '#e4f1ff'), x.inputs[7])
                if old: L.new(old, x.inputs[6])
                else: x.inputs[6].default_value = b.default_value
                L.new(x.outputs[2], b)
        if m.name.startswith('CloudSoft') and H['mode'] == 'city':      # white by day, violet with a teal foot by night
            p = N['Principled BSDF']; g = NT.__new__(NT); g.m, g.N, g.L, g.p = m, N, L, p; nn = st(nt)['Night']; b = p.inputs['Base Color']; old = b.links[0].from_socket; tc = N.new('ShaderNodeTexCoord'); z = g.xyz(tc.outputs['Generated'])['Z']; L.new(g.mix(nn, old, g.mix(g.rng(z, .05, .8), '#3f7fb8', '#7a68c4')), b); L.new(g.rng(nn, 0, 1, .22 * T.gain(), .035 * T.gain()), p.inputs['Emission Strength'])
        if m.name not in lamps: m.cycles.emission_sampling = 'NONE'
    A.lean_paths(bpy.context.scene); B.finish()

# ==================================================================================== MATERIALS
def _lit_mats():
    """Town windows and lamp globes that switch on with `lit` (each window a little later than the next)."""
    for name, base, hot, k in (('WinGlass', '#7fb8e0', '#ffc46a', 1.5), ('LampBall', '#fff6d8', '#ffd98a', 3.2)):
        g = mk(name); p = g.p; p.inputs['Base Color'].default_value = (*B.lin(base), 1); p.inputs['Roughness'].default_value = .1; oi = g.N.new('ShaderNodeObjectInfo'); r = oi.outputs['Random']; on = g.rng(g.math('SUBTRACT', st(g.m.node_tree)['Lit'], g.math('MULTIPLY', r, .72)), 0, .10)
        if name == 'WinGlass': on = g.math('MULTIPLY', on, g.rng(g.math('FRACT', g.math('MULTIPLY', r, 17.3)), .20, .26, .10, 1))
        p.inputs['Emission Color'].default_value = (*B.lin(hot), 1); g.L.new(g.math('MULTIPLY', on, k * T.gain()), p.inputs['Emission Strength']); T.add_haze(g.N, g.L, p)
def tint_glow(name='TintGlow', strength=1.5, core='#ffffff', mix=.35):
    """Emission in the OBJECT colour (o.color), whiter in the middle: one mesh, any colour."""
    if name in B._M: return B._M[name]
    g = mk(name); oi = g.N.new('ShaderNodeObjectInfo'); em = g.N.new('ShaderNodeEmission'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4; c = g.mix(g.rng(lw.outputs['Facing'], .55, .05, 0, mix), oi.outputs['Color'], core); g.L.new(c, em.inputs['Color']); em.inputs['Strength'].default_value = strength * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def sun_mat():
    if 'SunFire' in B._M: return B._M['SunFire']
    g = mk('SunFire'); em = g.N.new('ShaderNodeEmission'); P = g.tc.outputs['Object']; w = g.noise(P, 1.5, 4, 1.6); v = g.noise(P, 4.2, 3, .8); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .45; q = g.math('ADD', g.math('MULTIPLY', w, .75), g.math('MULTIPLY', v, .25))
    c = g.ramp(q, [(.30, '#ff8a1c'), (.44, '#ffb92a'), (.56, '#ffd94a'), (.70, '#fff2a0')]); c = g.mix(g.rng(lw.outputs['Facing'], .35, .95), c, '#ff9420'); g.L.new(c, em.inputs['Color']); s = g.val('SunPower', 1.0); g.L.new(g.math('MULTIPLY', s, 1.55 * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def _halo_mat(name='SunHalo', c='#ffc24a', k=.85, pw=2.8):
    if name in B._M: return B._M[name]
    g = mk(name); em = g.N.new('ShaderNodeEmission'); tr = g.N.new('ShaderNodeBsdfTransparent'); ad = g.N.new('ShaderNodeAddShader'); q = g.xyz(g.tc.outputs['Object']); d = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Y'], q['Y']))); a = g.math('POWER', g.math('MAXIMUM', g.math('SUBTRACT', 1.0, d), 0.0), pw)
    em.inputs['Color'].default_value = (*B.lin(c), 1); g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', a, g.val('SunPower', 1.0)), k * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], ad.inputs[0]); g.L.new(tr.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def cloud_ice(name='CloudIce', top='#f4f1ff', side='#a9b8ff', deep='#5f6fe0', crack='#8ff4ff'):
    """Frozen cloud: white tops, blue-lilac flanks, glowing cyan cracks low down, glitter. W.cloud_ice('StormIce', '#8d86c8', '#5a4f9e', '#2f2a6e', '#ffd27a') = storm cloud."""
    if name in B._M: return B._M[name]
    g = mk(name); p = g.p; P = g.g.outputs['Position']; up = g.xyz(g.g.outputs['Normal'])['Z']; nz = g.noise(P, .16, 4); fine = g.noise(P, 1.1, 5); c = g.mix(g.rng(g.math('ADD', up, g.math('MULTIPLY', nz, .5)), -.15, .80), side, top); ao = g.N.new('ShaderNodeAmbientOcclusion'); ao.samples = 3; ao.inputs['Distance'].default_value = 3.0; c = g.mix(g.rng(ao.outputs['AO'], .85, .35), c, deep); c = g.mix(g.rng(fine, .56, .74, 0, .45), c, side); g.L.new(c, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .46; p.inputs['Coat Weight'].default_value = .30; p.inputs['Coat Roughness'].default_value = .12
    vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = .22; wv = g.N.new('ShaderNodeVectorMath'); wv.operation = 'ADD'; nn = g.N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .35; g.L.new(P, nn.inputs['Vector']); sc = g.N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = 3.0; g.L.new(nn.outputs['Color'], sc.inputs[0]); g.L.new(P, wv.inputs[0]); g.L.new(sc.outputs[0], wv.inputs[1]); g.L.new(wv.outputs[0], vo.inputs['Vector'])
    cr = g.math('MULTIPLY', g.rng(vo.outputs['Distance'], .035, .010), g.math('MULTIPLY', g.rng(g.noise(P, .07, 2), .50, .62), g.rng(up, .55, .85, .12, 1.0))); v2 = g.N.new('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = 5.0; g.L.new(P, v2.inputs['Vector']); r = g.xyz(v2.outputs['Color']); gl = g.math('MULTIPLY', g.rng(v2.outputs['Distance'], .16, .05), g.rng(r['X'], .80, .97))
    g.L.new(g.mix(g.rng(gl, 0, .5), crack, '#ffffff'), p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', cr, .75), g.math('MULTIPLY', gl, 1.1)), T.gain()), p.inputs['Emission Strength'])
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .22; b.inputs['Distance'].default_value = .25; g.L.new(fine, b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(g.N, g.L, p); return g.m
def ice_mat(name='IceClear', a='#bfeaff', b='#4fa8f0'):
    if name in B._M: return B._M[name]
    g = mk(name); p = g.p; lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4; g.L.new(g.mix(lw.outputs['Facing'], b, a), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .12; g.L.new(g.mix(lw.outputs['Facing'], b, a), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .16 * T.gain(); p.inputs['Coat Weight'].default_value = .6; T.add_haze(g.N, g.L, p); return g.m
Br = lambda: M('Brass', '#f2b53c', .28, .55)
Wh = lambda: M('TrimC', '#fff3dc', .6)

# ==================================================================================== CITY
TOWER_C = ['#ff8a5c', '#ffd05a', '#4fc7c0', '#ff7f9e', '#7fb2f5', '#f6ead2', '#b48cf0', '#8fd672', '#f2604f', '#5a86e0', '#ffb3c4', '#e8a45a']
PX, PY, ST = 74.0, 74.0, 20.0        # block pitch and street width; avenues are centred on x = k * PX, cross streets on y = k * PY
def _facade_mat():
    """All tower walls in one material: wall = OBJECT colour, window grid in metres (3.1 wide, 3.6 high), blinds, sky glint; lit at night one by one."""
    if 'CityWall' in B._M: return B._M['CityWall']
    g = mk('CityWall'); p = g.p; q = g.xyz(g.tc.outputs['Object']); nn = g.xyz(g.tc.outputs['Normal']); ax = g.math('GREATER_THAN', g.math('ABSOLUTE', nn['X']), .5); side = g.math('LESS_THAN', g.math('ABSOLUTE', nn['Z']), .5); oi = g.N.new('ShaderNodeObjectInfo')
    u = g.math('ADD', g.math('MULTIPLY', q['Y'], ax), g.math('MULTIPLY', q['X'], g.math('SUBTRACT', 1.0, ax))); U_ = g.math('DIVIDE', u, 3.1); V_ = g.math('DIVIDE', q['Z'], 3.6); fu, fv = g.math('FRACT', U_), g.math('FRACT', V_)
    def inside(f, a, b, e=.012): return g.math('MULTIPLY', g.rng(f, a, a + e), g.rng(f, b, b - e))
    win = g.math('MULTIPLY', g.math('MULTIPLY', inside(fu, .20, .80), inside(fv, .24, .82)), side); frame = g.math('MULTIPLY', g.math('MULTIPLY', inside(fu, .14, .86), inside(fv, .16, .88)), side); bar = g.math('MULTIPLY', g.math('SUBTRACT', 1.0, inside(fu, .485, .515, .006)), win)
    c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('FLOOR', U_), c.inputs[0]); g.L.new(g.math('FLOOR', V_), c.inputs[1]); g.L.new(g.math('ADD', g.math('MULTIPLY', oi.outputs['Random'], 91.0), g.math('MULTIPLY', ax, 7.0)), c.inputs[2]); w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector']); r = g.xyz(w.outputs['Color'])
    wall = g.mix(g.rng(g.noise(g.tc.outputs['Object'], .16, 4), .3, .7, 0, .22), oi.outputs['Color'], '#ffffff', 'MULTIPLY'); wall = g.mix(g.math('MULTIPLY', g.math('MULTIPLY', g.rng(fv, .05, .0), side), .45), wall, '#3a3560'); wall = g.mix(g.math('MULTIPLY', g.math('SUBTRACT', 1.0, side), .45), wall, '#c9c2d8'); wall = g.mix(frame, wall, '#fff6e8')
    glass = g.mix(r['X'], '#2f7fc4', '#9fdcff'); glass = g.mix(g.rng(fv, .25, .80, 0, .55), glass, '#e6f8ff'); blind = g.math('MULTIPLY', g.math('GREATER_THAN', r['Y'], .62), g.math('GREATER_THAN', fv, .58)); glass = g.mix(blind, glass, '#ffe9c0')
    g.L.new(g.mix(bar, wall, glass), p.inputs['Base Color']); g.L.new(g.rng(win, 0, 1, .7, .12), p.inputs['Roughness'])
    on = g.rng(g.math('SUBTRACT', st(g.m.node_tree)['Lit'], g.math('MULTIPLY', r['Z'], .72)), 0, .08); on = g.math('MULTIPLY', g.math('MULTIPLY', on, g.math('GREATER_THAN', g.math('FRACT', g.math('MULTIPLY', r['Z'], 13.7)), .50)), bar); g.L.new(g.ramp(r['X'], [(0, '#ffb04a'), (.55, '#ffd27a'), (.8, '#ff8f5a'), (.93, '#7fd8ff')], 'CONSTANT'), p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', on, 1.35 * T.gain()), p.inputs['Emission Strength'])
    b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = .25; g.L.new(g.math('SUBTRACT', frame, g.math('MULTIPLY', win, 1.6)), b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(g.N, g.L, p); return g.m
def _tm(): return M('CityTrim', '#fff3dc', .6)
def tower(x, y, w, d, h, c, kind=0, detail=True, z=0.0, rz=0.0):
    """One tower, front to -Y. kind 0 flat + water tank, 1 stepped crown + spire, 2 slab with roof garden, 3 round cap, 4 stripes + helipad. h = roof height. Returns root."""
    n = f'tw{len(bpy.data.objects)}'; e = B.empty(n, (x, y, z), None, (0, 0, rad(rz))); W_ = _facade_mat(); Tr = _tm(); parts = []; col = (*B.lin(c), 1)
    def body(bw, bd, z0, z1):
        o = T.box(n + 'b', (bw, bd, z1 - z0), (0, 0, z0 + (z1 - z0) / 2), W_); me = o.data; 
        for v in me.vertices: v.co = Vector((v.co.x * (1 if abs(o.scale.x - 1) < 1e-6 else o.scale.x), v.co.y * (1 if abs(o.scale.y - 1) < 1e-6 else o.scale.y), v.co.z * (1 if abs(o.scale.z - 1) < 1e-6 else o.scale.z)))
        o.scale = (1, 1, 1); o.color = col; o.parent = e
    def trim(bw, bd, zz, t=.9, o=.9): parts.append(T.box('t', (bw + o * 2, bd + o * 2, t), (0, 0, zz), Tr))
    f = 3.6; H_ = round(h / f) * f
    if kind == 1:
        a, b2, c3 = round(H_ * .62 / f) * f, round(H_ * .82 / f) * f, round(H_ * .93 / f) * f; body(w, d, 0, a); trim(w, d, a); body(w * .76, d * .76, a, b2); trim(w * .76, d * .76, b2); body(w * .52, d * .52, b2, c3); trim(w * .52, d * .52, c3); parts += [T.cyl('s', w * .24, w * .10, H_ - c3, (0, 0, (H_ + c3) / 2), M('CityGold', '#ffc84a', .3, .5), seg=8), T.cyl('s2', .5, .06, h * .14, (0, 0, H_ + h * .07), M('CityGold', '#ffc84a', .3, .5), seg=8)]
        for sx in (-1, 1):
            for sy in (-1, 1): parts.append(T.cyl('p', .9, .2, 6, (sx * w * .44, sy * d * .44, a + 3), Tr, seg=6))
    else:
        body(w, d, 0, H_); trim(w, d, H_ + .3, 1.6, .5)
        for k in range(1, int(H_ // 28.8)): trim(w, d, k * 28.8, .7, .35)
        R = M('CityRoof', '#8f8aa8', .9); parts.append(T.box('r', (w - 1, d - 1, .2), (0, 0, H_ + .9), R))
        if kind == 0:
            Wd = two('CityTank', '#b0713c', '#8d5528', 1.0, .85); zt = H_ + 1
            for sx in (-1, 1): parts += [T.box('l', (.3, .3, 4), (w * .18 + sx * 1.6, sy * 1.6, zt + 2), M('CitySteel', '#5a6380', .5)) for sy in (-1, 1)]
            parts += [T.cyl('tk', 2.9, 2.7, 5.4, (w * .18, 0, zt + 6.7), Wd, seg=20), T.cyl('tc', 3.2, .1, 2.0, (w * .18, 0, zt + 10.4), M('CityTankR', '#d8503f', .7), seg=20), T.box('ac', (5, 4, 2.6), (-w * .22, d * .15, zt + 1.3), M('CityAC', '#d9dfe8', .5)), T.box('ac2', (3, 3, 2), (-w * .22, -d * .25, zt + 1), M('CityAC', '#d9dfe8', .5)), T.cyl('an', .14, .05, 14, (-w * .3, d * .3, zt + 7), M('CitySteel', '#5a6380', .5), seg=6)]
        elif kind == 2:
            G = two('CityGreen', '#4fb04a', '#8fd65a', .4, .9); parts.append(T.box('g', (w - 2.4, d - 2.4, .5), (0, 0, H_ + 1.2), G)); r = random.Random(int(x * 3 + y)); parts.append(T.box('pool', (w * .34, d * .3, .3), (w * .2, -d * .18, H_ + 1.45), M('CityPool', '#38d0f0', .1)))
            for k in range(9): tx, ty = r.uniform(-.42, .42) * w, r.uniform(-.42, .42) * d; s_ = r.uniform(1.3, 2.3); parts += [T.cyl('tt', .22, .18, 2.4, (tx, ty, H_ + 2.6), M('CityBark', '#7a5233', .9), seg=6), T.sphere('tl', s_, (tx, ty, H_ + 3.6 + s_ * .5), two('CityLeaf', '#3f9f44', '#7fcf4f', 1.0, .9), (1, 1, 1.1), 10, 7)]
        elif kind == 3: parts += [T.cyl('c1', w * .42, w * .42, 6, (0, 0, H_ + 4), Tr, seg=28), T.sphere('c2', w * .40, (0, 0, H_ + 7), M('CityDome', '#36b8a8', .35, .2), (1, 1, .75), 28, 14), T.cyl('c3', .4, .05, 12, (0, 0, H_ + 12 + w * .2), M('CityGold', '#ffc84a', .3, .5), seg=8)]
        else: parts += [T.cyl('h', min(w, d) * .38, min(w, d) * .38, 1.0, (0, 0, H_ + 1.9), M('CityHeli', '#4a5a8a', .8), seg=32), T.cyl('h1', min(w, d) * .30, min(w, d) * .30, .1, (0, 0, H_ + 2.45), M('CityYel', '#ffd23f', .6), seg=32), T.cyl('h2', min(w, d) * .25, min(w, d) * .25, .12, (0, 0, H_ + 2.48), M('CityHeli', '#4a5a8a', .8), seg=32)]
    if detail:                                                           # street front: awnings, doors, balconies
        A_ = M('CityAwn' + TOWER_C[int(abs(x + y)) % 12], TOWER_C[int(abs(x + y)) % 12], .6); Wt = M('CityAwnW', '#ffffff', .6)
        for sx in (-1, 1):
            for k in range(int(d // 1.6)): parts.append(T.box('aw', (2.2, 1.6, .12), (sx * (w / 2 + 1.0), -d / 2 + .8 + k * 1.6, 4.0), A_ if k % 2 else Wt, rot=(0, rad(22 * sx), 0)))
        for k in range(int(w // 1.6)): parts.append(T.box('aw', (1.6, 2.2, .12), (-w / 2 + .8 + k * 1.6, -d / 2 - 1.0, 4.0), A_ if k % 2 else Wt, rot=(rad(22), 0, 0)))
    put(join(parts, n + 'm'), (0, 0, 0), parent=e); return e
def _proto(key, make):
    if key not in _P:
        e = make(); obs = [o for o in [e, *e.children_recursive] if o.type in ('MESH', 'CURVE')]; bpy.context.view_layer.update(); inv = e.matrix_world.inverted()
        for o in obs: mx = inv @ o.matrix_world; o.parent = None; o.location, o.rotation_euler, o.scale = mx.to_translation(), mx.to_euler(), mx.to_scale()
        _P[key] = join(obs, key)
        for o in [e, *e.children_recursive]:
            if o.name in bpy.data.objects: bpy.data.objects.remove(o)
    return _P[key]
CAR_C = ['#ffc81f', '#ffc81f', '#ff5a5f', '#3f8fe8', '#ffffff', '#5fcf62', '#ff7ac8', '#ffc81f']
def car(x, y, rz=0, k=0, z=0.0):
    """Cheap street car (yellow taxis are common), nose to -Y at rz 0. Head and tail lights glow with `lit`."""
    c = CAR_C[k % 8]
    def mkc():
        e = BT.car('cp' + c, (0, 0, 0), 0, c); q = [T.box('hl', (.42, .08, .22), (s_ * .62, -2.12, .85), B._M['LampBall']) for s_ in (-1, 1)] + [T.box('tl', (.42, .08, .22), (s_ * .62, 2.12, .85), M('CityTail', '#ff3a3a', .4, emit=.6)) for s_ in (-1, 1)] + ([B.rbox('tx', (.8, .35, .28), (0, .2, 1.95), B._M['LampBall'], None, .05)] if c == '#ffc81f' else []); [setattr(o, 'parent', e) for o in q]; return e
    return put(_proto('P_car' + c, mkc), (x, y, z), (0, 0, rad(rz)))
def street_lamp(x, y, rz=0, z=.18):
    """Two-globe avenue lamp; globes light with `lit`."""
    if 'P_slamp' not in _P: S = M('LampPost', '#35406a', .4, .4); _P['P_slamp'] = join([T.cyl('a', .22, .12, .8, (0, 0, .4), S, seg=10), T.cyl('b', .08, .06, 5.2, (0, 0, 2.9), S, seg=10), T.box('c', (1.7, .1, .1), (0, 0, 5.2), S)] + [T.sphere('g', .30, (s_ * .8, 0, 5.55), B._M['LampBall'], seg=16, ring=10) for s_ in (-1, 1)], 'P_slamp')
    return put(_P['P_slamp'], (x, y, z), (0, 0, rad(rz)))
def street_tree(x, y, s=1.0, z=.18):
    if 'P_stree' not in _P: _P['P_stree'] = join([T.cyl('t', .17, .12, 2.6, (0, 0, 1.3), M('CityBark', '#7a5233', .9), seg=8), T.box('pl', (1.5, 1.5, .5), (0, 0, .25), M('CityPlant', '#e8dcc4', .8))] + [T.sphere('l', r_, q, two('CityLeaf', '#3f9f44', '#7fcf4f', 1.0, .9), (1, 1, 1), 14, 9) for r_, q in ((1.3, (0, 0, 3.5)), (1.0, (.7, .3, 3.0)), (.95, (-.6, -.4, 3.1)), (.8, (.1, .2, 4.5)))], 'P_stree')
    return put(_P['P_stree'], (x, y, z), (0, 0, x * 3 + y), s)
def height(i, j, eye=None, room=11.0, seed=3):
    """Tower height for block (i, j). eye = (x, y, z): keep roofs under `room` degrees above that eye so the sky stays open."""
    r = random.Random(i * 131 + j * 977 + seed); h = r.choice((62, 84, 110, 128, 150, 176, 205, 236)) * r.uniform(.9, 1.1); x, y = (i + .5) * PX, (j + .5) * PY; h *= sm(560, 330, math.hypot(x, y - 260)) * .62 + .38
    if eye: d = math.hypot(x - eye[0], y - eye[1]); h = min(h, eye[2] + max(20, d - 30) * math.tan(rad(room * r.uniform(.25, 1.0))) - (18 if d < 130 else 0))
    return max(38, h)
def city(F=60, i=(-6, 5), j=(-1, 9), eye=None, room=11.0, skip=(), cars=True, detail=2, seed=3, water=True, folk_=0):
    """Island city. Blocks (i, j) fill x = i*PX..(i+1)*PX, y = j*PY..; the main avenue runs along x = 0. skip = blocks left empty. detail = blocks this near the avenue foot get street fronts, trees, lamps."""
    r = random.Random(seed); X0, X1, Y0, Y1 = i[0] * PX, (i[1] + 1) * PX, j[0] * PY, (j[1] + 1) * PY; Rd = two('CityRoad', '#4b4f68', '#565b76', .25, .8); Wk = tex_walk(); Ln = M('CityLine', '#fff3dc', .7); ye = M('CityYel', '#ffd23f', .6)
    T.box('island', (X1 - X0 + 40, Y1 - Y0 + 40, 6), ((X0 + X1) / 2, (Y0 + Y1) / 2, -3), Rd); T.box('quay', (X1 - X0 + 46, Y1 - Y0 + 46, 5), ((X0 + X1) / 2, (Y0 + Y1) / 2, -3.2), M('CityQuay', '#d8c8b0', .8))
    blocks = [(a, b) for a in range(i[0], i[1] + 1) for b in range(j[0], j[1] + 1)]; L_ = []
    for a in range(i[0], i[1] + 2):
        for y in range(int(Y0), int(Y1), 7): L_.append(((.22, 3.2, .02), (a * PX, y, .02), ye))
    for b in range(j[0], j[1] + 2):
        for x in range(int(X0), int(X1), 7): L_.append(((3.2, .22, .02), (x, b * PY, .02), ye))
    for a in range(i[0], i[1] + 2):
        for b in range(j[0], j[1] + 2):
            if abs(a) <= 1:
                for k in range(-4, 5):
                    for s_ in (-1, 1): L_.append(((1.0, 3.0, .02), (a * PX + k * 1.7, b * PY + s_ * 11.5, .022), Ln)); L_.append(((3.0, 1.0, .02), (a * PX + s_ * 11.5, b * PY + k * 1.7, .022), Ln))
    K.put(_boxes('lanes', L_), (0, 0, 0))
    for a, b in blocks:
        cx, cy = (a + .5) * PX, (b + .5) * PY; bw = PX - ST; T.box('walk', (bw, bw, .18), (cx, cy, .09), Wk)
        if (a, b) in skip: continue
        rr = random.Random(a * 57 + b * 211 + seed); near = max(abs(a + .5), abs(b)) <= detail + .5; h = height(a, b, eye, room, seed); c = TOWER_C[(a * 5 + b * 3 + seed) % 12]; kd = rr.choice((0, 0, 1, 1, 2, 3, 4))
        if rr.random() < .45 and h < 150:                                 # two slimmer towers on one block
            for s_ in (-1, 1): tower(cx + s_ * bw * .245, cy, bw * .43, bw * rr.uniform(.74, .86), h * (1 if s_ > 0 else rr.uniform(.62, .9)), TOWER_C[(a * 5 + b * 3 + seed + (s_ > 0) * 4) % 12], rr.choice((0, 0, 1, 2)), near)
        else: tower(cx, cy, bw * rr.uniform(.72, .84), bw * rr.uniform(.72, .84), h, c, kd, near)
        if near:
            for k in range(5):
                q = -bw / 2 + 5 + k * (bw - 10) / 4
                for sx in (-1, 1): (street_tree if k % 2 else street_lamp)(cx + sx * (bw / 2 - 1.6), cy + q); (street_lamp if k % 2 else street_tree)(cx + q, cy + sx * (bw / 2 - 1.6))
    if cars:
        for a in range(i[0], i[1] + 2):
            y = Y0
            while y < Y1:
                y += r.uniform(9, 26)
                if min(y % PY, PY - y % PY) > 13: s_ = r.choice((-1, 1)); car(a * PX + s_ * r.choice((2.8, 6.4)), y, 0 if s_ < 0 else 180, r.randrange(8))
        for b in range(max(j[0], -2), min(j[1] + 2, 5)):
            x = X0
            while x < X1:
                x += r.uniform(12, 34)
                if min(x % PX, PX - x % PX) > 13: s_ = r.choice((-1, 1)); car(x, b * PY + s_ * r.choice((2.8, 6.4)), 90 if s_ < 0 else -90, r.randrange(8))
    if folk_:
        sp = []
        for _ in range(folk_): s_ = r.choice((-1, 1)); sp.append((s_ * r.uniform(11, 14.5), r.uniform(-60, 200), .18, r.uniform(0, 360)))
        crowd(sp, seed)
    if water: sea(F)
def crowd(spots, seed=1): return K.crowd(spots, seed)
def tex_walk(): return BT.tex_mat('CityWalk', '#e6dccb', '#d9cdbb', '#b9ab9a', scale=.5, msize=.02, rough=.8)
def _boxes(name, L_):
    """Many plain boxes [(size, loc, mat)] in one mesh, fast."""
    bm = bmesh.new(); mats = []
    for sz, lc, m in L_:
        if m not in mats: mats.append(m)
        v = [bm.verts.new((lc[0] + sx * sz[0] / 2, lc[1] + sy * sz[1] / 2, lc[2] + sz_ * sz[2] / 2)) for sx in (-1, 1) for sy in (-1, 1) for sz_ in (-1, 1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([v[k] for k in f]).material_index = mats.index(m)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; return me
def beam(a, b, s=.62, c='#ff5a3c'):
    """Riveted I-beam from a to b (steel frame)."""
    a, b = Vector(a), Vector(b); L = (b - a).length; m = two('CityBeam' + c, c, '#e2492f', 1.5, .5); Rv = M('CityRivet', '#ffb39a', .4, .3); t = s * .14
    o = [T.box('f1', (s, L, t), (0, 0, s / 2 - t / 2), m), T.box('f2', (s, L, t), (0, 0, -s / 2 + t / 2), m), T.box('w', (t, L, s), (0, 0, 0), m)] + ([T.cyl('r', .035, .035, .02, (sx * s * .33, -L / 2 + .3 + k * .6, s / 2 + .008), Rv, seg=8) for k in range(int(L / .6)) for sx in (-1, 1)] if L < 45 else [])
    q = put(join(o, f'beam{len(bpy.data.objects)}'), (a + b) / 2, (b - a).to_track_quat('Y', 'Z').to_euler()); return q
def _sea_mat():
    g = mk('SeaWater'); p = g.p; P = g.g.outputs['Position']; lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; nz = g.noise(P, .012, 4)
    water = g.mix(g.rng(nz, .35, .65), '#1477c8', '#2fc3d6'); water = g.mix(g.math('MULTIPLY', lw.outputs['Facing'], .5), water, '#bfefff')
    vo = g.N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = .13; wn = g.N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = .16; wn.inputs['Detail'].default_value = 4; g.L.new(P, wn.inputs['Vector']); ws = g.N.new('ShaderNodeVectorMath'); ws.operation = 'SCALE'; ws.inputs['Scale'].default_value = 9.0; g.L.new(wn.outputs['Color'], ws.inputs[0]); wa = g.N.new('ShaderNodeVectorMath'); g.L.new(P, wa.inputs[0]); g.L.new(ws.outputs[0], wa.inputs[1]); g.L.new(wa.outputs[0], vo.inputs['Vector']); f = st(g.m.node_tree)['Frost']; ice = g.mix(g.rng(nz, .35, .65), '#5fa8f0', '#c4e8ff'); ice = g.mix(g.rng(vo.outputs['Distance'], .028, .004), ice, '#f2fbff'); k = g.rng(g.math('ADD', f, g.math('MULTIPLY', nz, .5)), .62, .86); g.L.new(g.mix(k, water, ice), p.inputs['Base Color']); g.L.new(g.rng(f, 0, 1, .10, .20), p.inputs['Roughness'])
    tm = g.val('SeaT', 0.0); mp = g.N.new('ShaderNodeCombineXYZ'); q = g.xyz(P); g.L.new(q['X'], mp.inputs[0]); g.L.new(g.math('ADD', q['Y'], tm), mp.inputs[1]); g.L.new(g.math('MULTIPLY', tm, .6), mp.inputs[2]); h = g.math('ADD', g.noise(mp.outputs[0], .30, 3), g.math('MULTIPLY', g.noise(mp.outputs[0], 1.4, 3), .35)); b = g.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .8; g.L.new(g.rng(f, 0, 1, .55, .10), b.inputs['Strength']); g.L.new(h, b.inputs['Height']); g.L.new(b.outputs[0], p.inputs['Normal'])
    T.add_haze(g.N, g.L, p); return g.m
def sea(F=60, z=-3.0):
    """Harbour water round the whole island, to the horizon; turns to ice with `frost`."""
    bm = bmesh.new(); L_ = 9000; v = [bm.verts.new((x, y, z)) for x, y in ((-L_, -L_), (L_, -L_), (L_, L_), (-L_, L_))]; bm.faces.new(v); m = _sea_mat(); o = T.mesh_obj('SeaTop', bm, m)
    for f in (-1, F + 4): V.key_val(m, 'SeaT', f, f * .16)
    return o
def warm_lights(pts, f0=None, f1=None, power=900.0, c='#ffb45a'):
    """Warm pools of light (street lamps, stalls) that come on between f0 and f1. pts = [(x, y, z)]. Keep to 5 or fewer."""
    for k, q in enumerate(pts):
        l = light(f'Warm{k}', q, power, c, .4)
        if f0 is not None:
            for f, v in ((f0 + k, 0), (f0 + k + 2, 1.25), (f0 + k + 4, 1), ((f1 or f0 + 40), 1)): l.data.energy = power * v; l.data.keyframe_insert('energy', frame=f)
def blimp(loc, c='#ff5d8f', s=1.0, rz=0):
    """Fat striped airship, nose to -Y."""
    e = B.empty('Blimp', loc, None, (0, 0, rad(rz))); a = T.sphere('bl', 1.0, (0, 0, 0), M('CityBlimpW', '#fff6e8', .4), (7, 19, 7), 40, 24); a.parent = e
    for k in range(5):                                                   # clean bands round the long axis
        y0 = -.86 + k * .37; bm = bmesh.new(); rows = [[bm.verts.new((7.12 * math.sqrt(1 - y * y) * math.cos(t), 19 * y, 7.12 * math.sqrt(1 - y * y) * math.sin(t))) for t in [q * math.tau / 40 for q in range(40)]] for y in [y0 + .185 * i / 6 for i in range(7)]]
        for u in range(6):
            for w in range(40): bm.faces.new((rows[u][w], rows[u][(w + 1) % 40], rows[u + 1][(w + 1) % 40], rows[u + 1][w]))
        T.mesh_obj('bls', bm, M('CityBlimp' + c, c, .4), smooth=True).parent = e
    B.rbox('blg', (3, 8, 2.4), (0, -1, -8), M('CityBlimp' + c, c, .4), e, .5); [setattr(T.box('blf', sz, (0, 16.5, 0), M('CityBlimp' + c, c, .4)), 'parent', e) for sz in ((14, 5, .5), (.5, 5, 14))]; T.sphere('bln', 1.2, (0, -19, 0), M('CityGold', '#ffc84a', .3, .5), seg=16, ring=10).parent = e; e.scale = (s,) * 3; return e

# ==================================================================================== SUN, HAND
def key_power(f, v):
    """SunPower of ball + halo (1 = shining)."""
    for n in ('SunFire', 'SunHalo'):
        if n in B._M: V.key_val(B._M[n], 'SunPower', f, v)
def sun(loc=None, R=None, cam_loc=(0, 0, 0), halo=3.3, parent=None):
    """The Sun as a solid glowing ball. Child 'halo' is a soft glow disc turned to cam_loc."""
    R = R or SUN_R; e = B.empty('TheSun', loc if loc is not None else SUN, parent); o = T.sphere('SunBall', 1.0, (0, 0, 0), sun_mat(), seg=64, ring=40); o.scale = (R,) * 3; o.parent = e; o.visible_shadow = False
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0); h = T.mesh_obj('SunHaloDisc', bm, _halo_mat()); h.scale = (R * halo,) * 3; h.parent = e; d = Vector(cam_loc) - Vector(e.location); h.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); h.location = -d.normalized() * R * .2; T.camera_only(h); H['halo'] = h; H['sunball'] = o; return e
GIANT_SKIN = '#a988ff'
class Hand:
    """Giant hand hanging from above, C-shaped grip. Local frame: palm centre at 0, fingers on -X, thumb on +X, arm goes up +Z. Ball radius R at (0, 0, -1.55 R)."""
    OPEN, SHUT = (64, 34, 10), (27, -9, -47)
    def __init__(s, name='Hand', R=74.0, skin=GIANT_SKIN, sleeve='#3a2a9c', cuff='#ffb92e', stripe=None, parent=None, chubby=1.0):
        s.R = R; s.root = B.empty(name, (0, 0, 0), parent); Sk = M('GiantSkin' + skin, skin, .6); Na = M('GiantNail', '#e6dcff', .4); s.j = []; w = chubby
        def bx(n, size, loc, m, p, bev): return B.rbox(f'{name}{n}', tuple(q * R for q in size), tuple(q * R for q in loc), m, p, bev * R, seg=5)
        bx('palm', (1.75, 2.0 * w, .78), (0, 0, -.12), Sk, s.root, .28); bx('arm', (1.12 * w, 1.25 * w, 3.4), (0, 0, 1.6), Sk, s.root, .30)
        Sl = M('GiantSleeve' + sleeve, sleeve, .8); Cu = M('GiantCuff' + cuff, cuff, .6); bx('cuff', (1.85 * w, 2.0 * w, .62), (0, 0, 1.55), Cu, s.root, .2); bx('slv', (1.65 * w, 1.8 * w, 9.0), (0, 0, 6.2), Sl, s.root, .3)
        if stripe:
            for k in range(6): bx(f'str{k}', (1.70 * w, 1.85 * w, .55), (0, 0, 2.7 + k * 1.3), M('GiantStr' + stripe, stripe, .8), s.root, .2)
        for k, (y, l) in enumerate(((-.72, .90), (-.25, 1.02), (.23, 1.0), (.70, .84))): s._digit(f'{name}f{k}', (-.78, y * w, -.22), -1, (.92 * l, .78 * l, .62 * l), .40 * w, Sk, Na)
        s._digit(f'{name}t', (.80, -.10, -.20), 1, (.98, .86, .60), .50 * w, Sk, Na)
        s.grip(None, 0)
    def _digit(s, n, base, sx, Ls, w, m, nail):
        R = s.R; p = s.root; loc = Vector(base) * R; js = []
        for i, l in enumerate(Ls):
            e = B.empty(f'{n}j{i}', loc, p); t = w * (1 - .07 * i); B.rbox(f'{n}s{i}', (t * R, t * 1.05 * R, (l + t * .55) * R), (0, 0, -l * R / 2), m, e, t * .36 * R, seg=5)
            if i == 2: B.rbox(f'{n}n', (.07 * R, t * .66 * R, .24 * R), (sx * t * .50 * R, 0, -l * .78 * R), nail, e, .05 * R, seg=3)
            js.append(e); p = e; loc = Vector((0, 0, -l * R))
        s.j.append((sx, js))
    def grip(s, f, g):
        """0 = wide open, 1 = closed round the ball."""
        for d, (sx, js) in enumerate(s.j):
            prev = 0.0; gg = max(0, min(1.1, g * (1 + .05 * (d - 2))))
            for i, e in enumerate(js):
                a = s.OPEN[i] + (s.SHUT[i] - s.OPEN[i]) * gg; e.rotation_euler = (0, rad((a - prev) * (-sx)), 0); prev = a
                if f is not None: e.keyframe_insert('rotation_euler', frame=f)
    def at(s, f, loc, rz=0.0, tilt=(0, 0)):
        """Place the hand so that its BALL centre is at loc."""
        r = Euler((rad(tilt[0]), rad(tilt[1]), rad(rz))); s.root.rotation_euler = r; s.root.location = Vector(loc) - r.to_matrix() @ Vector((0, 0, -1.55 * s.R))
        if f is not None: s.root.keyframe_insert('location', frame=f); s.root.keyframe_insert('rotation_euler', frame=f)
hand = Hand

# ==================================================================================== CLOUD LAND
_CELL = 13.0
def cz(x, y, lane=5.0, amp=1.0):
    """Height of the frozen cloud ground: soft round domes, flat along the walking lane x = 0."""
    ci, cj = math.floor(x / _CELL), math.floor(y / _CELL); h = 0.0
    for i in range(ci - 1, ci + 2):
        for j in range(cj - 1, cj + 2):
            r = random.Random(i * 7919 + j * 104729); px, py = (i + r.uniform(.2, .8)) * _CELL, (j + r.uniform(.2, .8)) * _CELL; R = _CELL * r.uniform(.62, .98); d2 = (x - px) ** 2 + (y - py) ** 2
            if d2 < R * R: h = max(h, math.sqrt(R * R - d2) * r.uniform(.42, .72))
    h += 1.0 * n2(x, y, 40.0) + .25 * n2(x, y, 6.0, 3.0); k = sm(lane, lane + 13, abs(x)); return amp * h * k + .10 * n2(x, y, 3.0, 1.0) - .05
def cloudland(x=(-420, 420), y=(-60, 700), fine=1.1, near=(-34, 34, -30, 60), towers=26, seed=2, hole=None):
    """Frozen cloud ground + big cumulus round the horizon. hole = (x, y, r): a round opening down to the dark (town lights below)."""
    bm = bmesh.new(); xs = K._lines(x[0], x[1], near[0], near[1], fine, 1.13, 9.0); ys = K._lines(y[0], y[1], near[2], near[3], fine, 1.13, 9.0); rows = []
    for v in ys:
        row = []
        for u in xs:
            z = cz(u, v)
            if hole:
                d = math.hypot(u - hole[0], v - hole[1]); z += .5 * sm(hole[2] * 2.0, hole[2] * 1.15, d) - 26 * sm(hole[2] * 1.12, hole[2] * .80, d)
            row.append(bm.verts.new((u, v, z)))
        rows.append(row)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            if hole and math.hypot((xs[i] + xs[i + 1]) / 2 - hole[0], (ys[j] + ys[j + 1]) / 2 - hole[1]) < hole[2] * .82: continue
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    o = T.mesh_obj('CloudGround', bm, cloud_ice(), smooth=True); r = random.Random(seed)
    for k in range(210):                                                 # half-sunk puffs beside the lane: reads as CLOUD, not as a lake
        u, v = r.choice((-1, 1)) * (lane_ := r.uniform(5.2, 46)), r.uniform(-26, 130); sz = r.uniform(.5, 1.5) + lane_ * .055
        if hole and math.hypot(u - hole[0], v - hole[1]) < hole[2] * 1.3 + sz: continue
        q = put(puff(k, cloud_ice()), (u, v, cz(u, v) + sz * .12), (0, 0, r.uniform(0, 6))); q.scale = (sz * 1.25, sz * 1.1, sz * .8)
    for k in range(towers):
        a = rad(r.uniform(-88, 88)); d = r.uniform(170, 620); cloud_tower((math.sin(a) * d, math.cos(a) * d, -8), r.uniform(22, 60) * (d / 330) ** .5, k)
    return o
def puff(k, m):
    """Round cotton cloud lump (radius ~1) made of smooth lobes. 5 shapes, shared meshes."""
    key = f'P_cot{k % 5}{m.name}'
    if key not in _P:
        r = random.Random(k % 5 + 11); L_ = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.15, 1))).normalized(), r.uniform(.42, .72)) for _ in range(26)]; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        for v in bm.verts:
            d = v.co.normalized(); b = max(math.sqrt(max(0.0, 1 - (d.angle(q) / w) ** 2)) * w for q, w in L_); v.co = d * (.70 + .52 * b)
        o = T.mesh_obj(key, bm, m, smooth=True); _P[key] = join([o], key); _P[key].shade_smooth()
    return _P[key]
def cloud_tower(loc, s=40.0, seed=0, m=None, n=9, tall=1.5):
    """One big frozen cumulus: a pile of round puffs, widest at the foot. Returns the root."""
    r = random.Random(seed * 13 + 5); e = B.empty(f'CT{seed}', loc); m = m or cloud_ice()
    for k in range(n):
        t = k / max(1, n - 1); w = (1 - t) ** .7; q = put(puff(r.randrange(4), m), (r.uniform(-1, 1) * s * .75 * w, r.uniform(-.6, .6) * s * w, s * (.15 + t * tall)), (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 6)), 1, e); q.scale = Vector((1, 1, .88)) * s * (.62 - .30 * t) * r.uniform(.85, 1.15)
    return e
def icicles(pts, up=False, m=None):
    """pts = [(x, y, z, length, radius)] hanging (or standing) ice spikes in one mesh."""
    m = m or ice_mat(); return put(join([T.cyl('i', q[4], .01, q[3], (q[0], q[1], q[2] + (q[3] / 2 if up else -q[3] / 2)), m, seg=8, rot=(0 if up else math.pi, 0, 0)) for q in pts], f'Icicles{len(bpy.data.objects)}'), (0, 0, 0))
def star_mesh(depth=.34):
    if 'P_star' not in _P:
        bm = bmesh.new(); pts = [(math.sin(k * math.pi / 5) * (1 if k % 2 == 0 else .50), math.cos(k * math.pi / 5) * (1 if k % 2 == 0 else .50)) for k in range(10)]; f = [bm.verts.new((x, -.10, z)) for x, z in pts]; b = [bm.verts.new((x, .10, z)) for x, z in pts]; cf, cb = bm.verts.new((0, -depth, 0)), bm.verts.new((0, depth, 0))
        for k in range(10): j = (k + 1) % 10; bm.faces.new((cf, f[j], f[k])); bm.faces.new((cb, b[k], b[j])); bm.faces.new((f[k], f[j], b[j], b[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = T.mesh_obj('st', bm, tint_glow('StarGlow', 1.35, '#ffffff', .30)); w = o.modifiers.new('b', 'BEVEL'); w.width = .09; w.segments = 3; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.shade_smooth(); _P['P_star'] = me
    return _P['P_star']
def star(loc, s=1.0, c=None, rot=(0, 0, 0), parent=None):
    """Chunky glowing 5-point star standing in the XZ plane (points up)."""
    o = put(star_mesh(), loc, rot, s, parent); o.color = (*B.lin(c or STAR_C[len(bpy.data.objects) % 6]), 1); return o

# ==================================================================================== CAST
def star_lamp(c=None, where='belt', power=26.0, name='StarLamp', s=1.0):
    """MY night light: a palm-size warm star with a brass ring. where = 'belt' (left hip) | 'L' / 'R' (in the fist) | None (free empty)."""
    e = B.empty(name); star((0, 0, 0), .15 * s, '#ffd04a', parent=e); q = T.tube(name + 'r', [(math.cos(k * math.tau / 14) * .05 * s, 0, .20 * s + math.sin(k * math.tau / 14) * .05 * s) for k in range(15)], .011 * s, Br()); q.parent = e; H['lamp'] = light(name + 'L', (0, -.16 * s, 0), power, '#ffc65a', .10, e)
    if c and where == 'belt': e.parent = c.pelvis; e.location = (.62 * c.U, -.66 * c.U, .06 * c.U); e.scale = (.85,) * 3
    elif c and where: BT.hold(c, e, where, (0, -.06, -1.05 * c.U))
    return e
def scarf(c, col='#ff3f55', tail=True):
    U = c.U; m = two('Scarf' + col, col, col, 9, .9); q = B.rbox(c.name + 'sc', (1.55 * U, 1.35 * U, .34 * U), (0, 0, 2.03 * U), m, c.pelvis, .15 * U)
    if tail: B.rbox(c.name + 'sct', (.40 * U, .16 * U, 1.05 * U), (.42 * U, -.66 * U, 1.42 * U), m, c.pelvis, .06 * U); [B.rbox(f'{c.name}scs{k}', (.42 * U, .18 * U, .12 * U), (.42 * U, -.66 * U, (1.12 + .3 * k) * U), M('ScarfW', '#fff3dc', .9), c.pelvis, .03 * U) for k in range(2)]
    return q
def me(name='me', scarf_=True, lamp=True):
    """NARRATOR: teen 1.62 m, mint hoodie, purple trousers, white shoes, ginger messy hair; red scarf and star lamp once the Sun is gone."""
    c = B.Blocky(name, 1.62, shirt='#27d3a2', pants='#5b3fc4', skin='#f0c49a', shoes='#ffffff', sleeves='#27d3a2', hair='#d9601f', hair_style='messy'); U = c.U; O = M('HoodM', '#179a7c', .75)
    B.rbox(name + 'pk', (1.2 * U, .1 * U, .55 * U), (0, -.53 * U, .45 * U), O, c.pelvis, .05 * U); B.rbox(name + 'hd', (1.5 * U, .5 * U, .5 * U), (0, .62 * U, 1.85 * U), O, c.pelvis, .18 * U); T.box(name + 'bl', (2.06 * U, 1.06 * U, .16 * U), (0, 0, .06 * U), M('HoodBelt', '#ffd25a', .5)).parent = c.pelvis
    for s in (-1, 1): T.tube(f'{name}st{s}', [(s * .2 * U, -.53 * U, 1.8 * U), (s * .23 * U, -.57 * U, 1.35 * U)], .03 * U, Wh(), c.pelvis); T.box(f'{name}so{s}', (1.0 * U, 1.14 * U, .08 * U), (0, -.06 * U, -.97 * U), M('HoodSole', '#ff5d8f', .7)).parent = c.kn['L' if s > 0 else 'R']
    if scarf_: scarf(c)
    if lamp: star_lamp(c, 'belt')
    return c
def folk(i, name=None, warm=False, h=None):
    """Townsperson; warm = coat + scarf for the frozen shots."""
    c = K.beach_folk(i, name, h) if not warm else B.Blocky(name or f'wf{i}', h or [1.8, 1.7, 1.2, 1.74, 1.66, 1.86][i % 6], shirt=(q := ['#ff5a5f', '#ffb02e', '#3f8fe8', '#ff7ac8', '#5fcf62', '#8a5cf0', '#ff8a3d'][i % 7]), sleeves=q, pants=['#2b3a67', '#5a3a72', '#2f6f6a'][i % 3], skin=['#f2c9a0', '#8d5a3a', '#f5d3b0', '#c98d5e'][i % 4], shoes='#3a2a24', hair=['#2b1a10', '#e8b84a', '#6b3b1d', '#c4512a'][i % 4], hair_style=['short', 'long', 'messy', 'bun'][i % 4])
    if warm: scarf(c, ['#ffe066', '#ff4f6d', '#5fe0ff', '#ffffff'][i % 4])
    return c
def striped(c, side, a='#ff4f6d', b='#ffffff', n=5):
    """Striped sock on a giant's lower leg and foot (the clue: only ONE)."""
    U = c.U
    for k in range(n): B.rbox(f'{c.name}sk{side}{k}', (1.03 * U, 1.03 * U, .82 * U / n), (0, 0, (-.02 - (k + .5) * .78 / n) * U), M('GiantSock' + (b if k % 2 else a), b if k % 2 else a, .9), c.kn[side], .05 * U)
    B.rbox(f'{c.name}skf{side}', (1.05 * U, 1.18 * U, .30 * U), (0, -.06 * U, -.87 * U), M('GiantSock' + a, a, .9), c.kn[side], .1 * U)
def giant(name='guard', h=34.0, kind='guard', i=0):
    """Sky giant, lilac skin. 'guard': steel tunic, pot helmet, beard. 'baby': sky-blue sleepsuit, huge head, one curl, dummy, ONE striped sock (the other one is shot 5's)."""
    if kind == 'baby':
        c = B.Blocky(name, h, shirt='#7fd4ff', sleeves='#7fd4ff', pants='#7fd4ff', skin=GIANT_SKIN, shoes=GIANT_SKIN, belly=.35); U = c.U; c.neck.scale = (1.55,) * 3; striped(c, 'L'); C = M('GiantCurl', '#ffb84a', .7); T.tube(name + 'curl', [(math.cos(t * 1.1) * (.26 - t * .022) * U, -.22 * U + t * .01 * U, 1.30 * U + .05 * U * t + math.sin(t * 1.1) * .12 * U) for t in [k * .5 for k in range(18)]], .085 * U, C, c.head)
        for k in range(3): T.sphere(f'{name}bt{k}', .11 * U, (0, -.70 * U, (.45 + .55 * k) * U), M('GiantBtn', '#ffd25a', .4), seg=16, ring=10).parent = c.pelvis
        for s in (-1, 1): q = T.sphere(f'{name}ck{s}', .16 * U, (s * .44 * U, -.50 * U, .52 * U), M('GiantCheek', '#ff9ad0', .8), (1, .35, .7), 16, 10); q.parent = c.head
        return c
    col = ['#6a7ae0', '#c06ac8'][i % 2]; c = B.Blocky(name, h, shirt=col, sleeves=GIANT_SKIN, pants='#4a52a0', skin=GIANT_SKIN, shoes='#6a4a3a', belly=.25); U = c.U; S = M('GiantSteel', '#9fb2dc', .3, .6); G = M('GiantGold', '#ffc84a', .35, .4)
    T.cyl(name + 'hm', .74 * U, .60 * U, .55 * U, (0, 0, 1.28 * U), S, seg=32).parent = c.head; T.cyl(name + 'hb', .80 * U, .80 * U, .14 * U, (0, 0, 1.02 * U), G, seg=32).parent = c.head; T.sphere(name + 'hk', .13 * U, (0, 0, 1.64 * U), G, seg=16, ring=10).parent = c.head
    Bd = M('GiantBeard', ['#ffa24a', '#e9e4ff'][i % 2], .9)
    for k in range(7): a = (k - 3) / 3; q = T.sphere(f'{name}bd{k}', .24 * U, (a * .56 * U, -(.62 - .20 * a * a) * U, (.12 - .12 * (1 - a * a)) * U), Bd, (1, .8, 1.15), 16, 10); q.parent = c.head
    B.rbox(name + 'bt', (2.35 * U, 1.25 * U, .24 * U), (0, 0, .12 * U), M('GiantBelt', '#5a3a2a', .7), c.pelvis, .05 * U); B.rbox(name + 'bk', (.5 * U, .12 * U, .36 * U), (0, -.66 * U, .12 * U), G, c.pelvis, .04 * U)
    for s in (-1, 1): q = T.sphere(f'{name}sp{s}', .62 * U, (0, 0, .22 * U), S, (1.05, 1.05, .55), 24, 14); q.parent = c.sh['L' if s > 0 else 'R']
    return c
