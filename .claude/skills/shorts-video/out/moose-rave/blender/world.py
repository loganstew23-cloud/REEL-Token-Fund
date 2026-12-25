"""THE COLD ROOM: a fish market freezer turned rave. Floor z = 0, throne on a dais at y = 5, camera from -Y."""
from cast import *
VAL = {}; NEON = ['#ff1f8f', '#19d3ff', '#8b3dff', '#39ff88', '#ffb020']
class G:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.N, s.L = s.m.node_tree.nodes, s.m.node_tree.links; s.p = s.N['Principled BSDF']; s.out = s.N['Material Output']; s.m.cycles.emission_sampling = 'NONE'
    def n(s, t, **k): o = s.N.new('ShaderNode' + t); [setattr(o, a, b) for a, b in k.items()]; return o
    def put(s, i, v):
        if hasattr(v, 'links'): s.L.new(v, i)
        else: i.default_value = v
    def math(s, op, a, b=0., c=0.): o = s.n('Math', operation=op); s.put(o.inputs[0], a); s.put(o.inputs[1], b); s.put(o.inputs[2], c); return o.outputs[0]
    def val(s, k): o = s.n('Value'); VAL.setdefault(k, []).append(o.outputs[0]); return o.outputs[0]
    def xyz(s, v='Object'): t = s.n('TexCoord'); q = s.n('SeparateXYZ'); s.L.new(t.outputs[v], q.inputs[0]); return q.outputs
    def comb(s, *a): o = s.n('CombineXYZ'); [s.put(o.inputs[i], v) for i, v in enumerate(a)]; return o.outputs[0]
    def noise(s, v): o = s.n('TexWhiteNoise'); s.L.new(v, o.inputs['Vector']); return o.outputs['Value']
    def ramp(s, v, cs, mode='CONSTANT'):
        r = s.n('ValToRGB'); r.color_ramp.interpolation = mode; e = r.color_ramp.elements
        while len(e) < len(cs): e.new(.5)
        for i, c in enumerate(cs): e[i].position = i / len(cs); e[i].color = lin(c)
        s.L.new(v, r.inputs[0]); return r.outputs[0]
def setv(k, v): [setattr(o, 'default_value', v) for o in VAL.get(k, [])]
def light(name, kind, loc, e, c, size=.5, look=None, ang=40, blend=.4, parent=None):
    d = bpy.data.lights.new(name, kind); d.energy = e; d.color = lin(c)[:3]; o = obj(name, d, parent); o.location = loc
    if kind == 'AREA': d.size = size
    elif kind == 'SPOT': d.shadow_soft_size = size; d.spot_size = math.radians(ang); d.spot_blend = blend
    else: d.shadow_soft_size = size
    if look is not None: o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def beam_mat(name, c, L, k):
    g = G(name); e = g.n('Emission'); e.inputs[0].default_value = lin(c); t = g.n('BsdfTransparent'); a = g.n('AddShader'); lw = g.n('LayerWeight'); lw.inputs[0].default_value = .5; q = g.xyz(); z = g.math('DIVIDE', q['Z'], -L); f = g.math('POWER', g.math('SUBTRACT', 1., lw.outputs['Facing']), 2.2); s = g.math('MULTIPLY', g.math('MULTIPLY', f, g.math('POWER', g.math('SUBTRACT', 1., z), 1.6)), g.math('MULTIPLY', g.val(name), k)); lp = g.n('LightPath'); s = g.math('MULTIPLY', s, g.math('MAXIMUM', lp.outputs['Is Camera Ray'], g.math('MULTIPLY', lp.outputs['Is Glossy Ray'], .6)))
    g.L.new(s, e.inputs[1]); g.L.new(e.outputs[0], a.inputs[0]); g.L.new(t.outputs[0], a.inputs[1]); g.L.new(a.outputs[0], g.out.inputs[0]); return g.m
class World:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = s.sc = bpy.context.scene; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin('#2a1650'); w.node_tree.nodes['Background'].inputs[1].default_value = .35
        s.floor(); s.room(); s.throne(); s.lights(); s.wild(); cd = bpy.data.cameras.new('Cam'); s.cam = obj('Cam', cd); sc.camera = s.cam; cd.clip_end = 100; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    def floor(s):
        g = G('Floor'); q = g.xyz(); T = .9; fx, fy = g.math('DIVIDE', q['X'], T), g.math('DIVIDE', q['Y'], T); c = g.comb(g.math('FLOOR', fx), g.math('FLOOR', fy), g.val('beatint')); r = g.noise(c); col = g.ramp(r, ['#ff1f8f', '#19b8ff', '#7a2dff', '#ff5a1f', '#1fe0a0']); e = g.math('MAXIMUM', *[g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', f), .5)) for f in (fx, fy)]); ins = g.math('LESS_THAN', e, .465); on = g.math('GREATER_THAN', g.noise(g.comb(g.math('FLOOR', fx), g.math('FLOOR', fy), g.math('ADD', g.val('beatint'), 40.5))), .42)
        soft = g.math('SUBTRACT', 1.1, g.math('MULTIPLY', e, 1.3)); st = g.math('MULTIPLY', g.math('MULTIPLY', ins, soft), g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', on, .85), .12), g.val('floor'))); g.L.new(col, g.p.inputs['Emission Color']); g.L.new(st, g.p.inputs['Emission Strength']); g.p.inputs['Base Color'].default_value = lin('#15121f'); g.p.inputs['Metallic'].default_value = 0
        nz = g.n('TexNoise'); nz.inputs['Scale'].default_value = 1.3; nz.inputs['Detail'].default_value = 3; rr = g.n('MapRange'); g.L.new(nz.outputs[0], rr.inputs[0]); [setattr(rr.inputs[i], 'default_value', v) for i, v in ((1, .4), (2, .62), (3, .05), (4, .32))]; g.L.new(rr.outputs[0], g.p.inputs['Roughness']); prim('Floor', 'box', (18, 20, .1), (0, 2, -.05), g.m)
    def room(s):
        wall = mat('Wall', '#2b2350', .55, bump=('n', 3, .05)); dark = mat('Steel', '#3a3d55', .35, .7); prim('Back', 'box', (18, .3, 10), (0, 9, 5), wall); [prim(f'Side{q}', 'box', (.3, 20, 10), (q * 7.2, 0, 5), wall) for q in (-1, 1)]; prim('Top', 'box', (18, 20, .3), (0, 0, 9.4), wall)
        g = G('EQ'); q = g.xyz(); cx = g.math('DIVIDE', q['X'], .42); cz = g.math('DIVIDE', q['Z'], .24); col = g.math('FLOOR', cx); a, b = [g.noise(g.comb(col, g.math('ADD', g.val('beatint'), d), 3.3)) for d in (0., 1.)]; lev = g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', a, .8), .2), g.math('ADD', g.math('MULTIPLY', g.val('pulse'), .65), .35)); row = g.math('DIVIDE', g.math('FLOOR', cz), 17.); on = g.math('LESS_THAN', row, lev); ins = g.math('MULTIPLY', g.math('LESS_THAN', g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', cx), .5)), .41), g.math('LESS_THAN', g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', cz), .5)), .36)); g.L.new(g.ramp(row, ['#19d3ff', '#5a5dff', '#c02dff', '#ff1f8f', '#ff7a1f'], 'LINEAR'), g.p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', ins, 2.2), g.math('ADD', on, .03)), g.p.inputs['Emission Strength']); g.p.inputs['Base Color'].default_value = lin('#08060f'); g.p.inputs['Roughness'].default_value = .75; g.p.inputs['Specular IOR Level'].default_value = .15
        o = prim('EQ', 'box', (12.6, .1, 4.3), (0, 0, 2.15), g.m); o.data.transform(Matrix.Translation((0, 0, 2.15))); o.location = (0, 8.8, .9)
        # neon fish bones over the throne: scaled to nothing, they hid the sharks (1.2 = on)
        s.neon = []; f = empty('Neon'); f.location = (0, 7.7, 6.9); f.scale = (.001,) * 3; s.neon_o = f; mk = lambda n, c: s.neon.append(mat(n, c, .3, emit=6)) or s.neon[-1]; pk, cy = mk('NPink', '#ff2f9a'), mk('NCyan', '#2fdcff'); wire('spine', [(-1.05, 0, 0), (1.5, 0, 0)], .05, cy, f)
        [wire(f'rib{i}', [(x + .16, 0, h), (x - .02, 0, h * .4), (x - .04, 0, 0), (x - .02, 0, -h * .4), (x + .16, 0, -h)], .042, cy, f, smooth=True) for i, (x, h) in enumerate(((-.6, .62), (-.2, .66), (.2, .56), (.6, .42), (.95, .28)))]
        wire('nh', [(-1.05, 0, .62), (-1.62, 0, .5), (-2.15, 0, 0), (-1.62, 0, -.5), (-1.05, 0, -.62), (-.92, 0, 0)], .055, pk, f, True, True); wire('nt', [(1.5, 0, 0), (2.1, 0, .6), (1.88, 0, 0), (2.1, 0, -.6)], .055, pk, f, True); torus('ne', .13, .04, mk('NYel', '#ffd23f'), f, (-1.55, 0, .12), (90, 0, 0)); [wire(f'nc{q}', [(q, .0, .2), (q, 0, 2.2)], .012, dark, f) for q in (-1.2, 1.2)]
        # speaker towers, crates of ice
        cone = mat('Cone', '#15131c', .4, coat=.3); ringm = mat('SpkRing', '#ff2f9a', .3, emit=3.2); s.cones = []; box = mat('SpkBox', '#1b1826', .5)
        for q in (-1, 1):
            for k in range(3):
                z = .68 + k * 1.32; x = q * (3.35 + .0 * k); prim(f'Sp{q}{k}', 'box', (1.45, 1.1, 1.28), (x, 5.2, z), box, None, bevel=.05); c = prim(f'Sc{q}{k}', 'cyl', (.44, .44, .18), (x, 4.64, z - .08), cone, None, (90, 0, 0), .02, 32, .55); prim(f'Sd{q}{k}', 'ball', .17, (0, 0, .1), mat('ConeCap', '#cfd4ff', .2, .8), c); torus(f'Sr{q}{k}', .53, .035, ringm, None, (x, 4.63, z - .08), (90, 0, 0), n=36); s.cones.append(c)
        ice = mat('IceCube', '#c9f4ff', .06, 0, .12, 1.); wood = mat('Crate', '#3f7fd0', .45); rng = np.random.default_rng(4)
        for i, (x, y, r) in enumerate(((-3.3, 2.7, 14), (3.4, 2.5, -12), (-4.6, -.1, 30), (4.7, .2, -25))):
            e = empty(f'Cr{i}'); e.location = (x, y, 0); e.rotation_euler = (0, 0, math.radians(r)); [prim(f'Cs{i}{k}', 'box', z, l, wood, e, bevel=.02) for k, (z, l) in enumerate((((1.4, .06, .7), (0, -.45, .35)), ((1.4, .06, .7), (0, .45, .35)), ((.06, .9, .7), (-.7, 0, .35)), ((.06, .9, .7), (.7, 0, .35)), ((1.3, .84, .5), (0, 0, .27))))]
            [prim(f'Ic{i}{k}', 'box', float(rng.uniform(.13, .24)), (rng.uniform(-.58, .58), rng.uniform(-.34, .34), rng.uniform(.52, .74)), ice, e, tuple(rng.uniform(0, 90, 3)), .02) for k in range(34)]
        for y in (1.2, 5.2): [wire(f'Tr{y}{a}{b}', [(-7, y + a, 7.6 + b), (7, y + a, 7.6 + b)], .05, dark) for a in (0, .4) for b in (0, .4)]; wire(f'Tz{y}', [(-7 + i * .5, y + .4 * (i % 2), 7.6 + .4 * ((i // 2) % 2)) for i in range(29)], .025, dark)
        s.ball = empty('Disco'); s.ball.location = (0, 1.6, 7.0); m = G('Mirror'); m.p.inputs['Metallic'].default_value = 1; m.p.inputs['Roughness'].default_value = .08; m.p.inputs['Base Color'].default_value = lin('#e8f0ff'); b = prim('DBall', 'ball', .75, (0, 0, 0), m.m, s.ball, seg=30); [setattr(p, 'use_smooth', False) for p in b.data.polygons]; wire('DCord', [(0, 0, .7), (0, 0, 3)], .02, dark, s.ball)
    def throne(s):
        g = GOLD(); red = mat('Velvet', '#a30f2e', .7, bump=('n', 30, .01)); st = mat('Dais', '#352a62', .3, coat=.5); ed = mat('Edge', '#ffb020', .3, emit=4); t = s.th = empty('Throne'); t.location = (0, 3.9, 0)
        for k, (w, d) in enumerate(((5.0, 3.6), (4.1, 2.9), (3.2, 2.2))): prim(f'St{k}', 'box', (w, d, .3), (0, .1 + k * .1, .15 + .3 * k), st, t, bevel=.03); wire(f'Se{k}', [(-w / 2 + .05, .1 + k * .1 - d / 2 - .015, .25 + .3 * k), (w / 2 - .05, .1 + k * .1 - d / 2 - .015, .25 + .3 * k)], .022, ed, t)
        z = .9; prim('Seat', 'box', (1.25, 1.0, .5), (0, .25, z + .28), g, t, bevel=.06); prim('Cush', 'box', (1.08, .92, .2), (0, .18, z + .58), red, t, bevel=.09)
        pts = [(-.72, 0), (-.80, 1.3), (-1.05, 1.95), (-.62, 1.86), (-.42, 2.35), (0, 2.12), (.42, 2.35), (.62, 1.86), (1.05, 1.95), (.80, 1.3), (.72, 0)]; b = plate('BackG', pts, .07, .035, g, t); b.rotation_euler = (math.radians(84), 0, 0); b.location = (0, .82, z + .3); c = plate('BackR', [(x * .74, .32 + y * .78) for x, y in ((-.72, 0), (-.76, 1.3), (-.45, 1.9), (0, 2.1), (.45, 1.9), (.76, 1.3), (.72, 0))], .05, .05, red, t, True); c.rotation_euler = (math.radians(84), 0, 0); c.location = (0, .74, z + .3)
        [prim(f'Tuft{i}', 'ball', .035, (x, .655 + .1 * (h - 1) , z + .3 + h), g, t, seg=12) for i, (x, h) in enumerate(((-.3, .8), (.3, .8), (0, 1.1), (-.3, 1.4), (.3, 1.4), (0, 1.7)))]; [prim(f'Gem{i}', 'ball', r, (x, .92, z + .3 + h), mat('Ruby', '#ff1440', .08, coat=1, emit=.6), t) for i, (x, h, r) in enumerate(((0, 2.24, .1), (-.42, 2.46, .07), (.42, 2.46, .07), (-1.05, 2.0, .07), (1.05, 2.0, .07)))]
        for q in (-1, 1): prim(f'Arm{q}', 'box', (.2, .95, .14), (q * .70, .2, z + .98), g, t, bevel=.05); prim(f'ArmP{q}', 'box', (.15, .75, .06), (q * .70, .2, z + 1.06), red, t, bevel=.025); prim(f'ArmL{q}', 'cyl', (.08, .08, .72), (q * .70, -.2, z + .6), g, t); prim(f'ArmB{q}', 'ball', .13, (q * .70, -.27, z + .98), g, t); [prim(f'Ft{q}{k}', 'ball', .12, (q * .55, k, z + .08), g, t) for k in (-.15, .6)]
    def lights(s):
        s.key = light('Key', 'AREA', (-3.2, -5.5, 5.2), 420, '#ffd9c0', 1.6, (0, 1, 1)); light('RimC', 'AREA', (5.6, 3.8, 4.2), 520, '#19b8ff', 1.4, (0, 1, 1.2)); light('RimM', 'AREA', (-5.6, 3.8, 4.0), 520, '#ff1f8f', 1.4, (0, 1, 1.2)); s.spot = light('Spot', 'SPOT', (0, -2.5, 8.0), 1300, '#fff0d8', .25, (0, 3.6, 2), 24, .5); s.low = light('Low', 'AREA', (2.6, -4.6, .9), 90, '#b48aff', 1.2, (0, 2, 1.4))
        s.beams = []
        for i in range(8):
            q = i % 4; x = (-4.6, -1.7, 1.7, 4.6)[q]; y = 1.4 if i < 4 else 5.4; c = NEON[(i * 2 + (i > 3)) % 5]; n = f'beam{i}'; e = empty(n); e.location = (x, y, 7.5); L = 9.; o = prim(n + 'c', 'cyl', (.95, .95, L), (0, 0, -L / 2), beam_mat(n, c, L, 1.0), e, seg=32, r2=.06); o.data.transform(Matrix.Translation((0, 0, -L / 2))); o.location = (0, 0, 0); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(o.data); bm.free(); o.visible_shadow = False
            prim(n + 'h', 'cyl', (.2, .2, .42), (0, 0, .08), mat('Head', '#22222c', .3, .5), e, bevel=.03); prim(n + 'l', 'cyl', (.15, .15, .03), (0, 0, -.14), mat('HL' + c, c, .3, emit=12), e); s.beams.append((e, i, n))
        s.lasers = []
        for q in (-1, 1):
            e = empty(f'Las{q}'); e.location = (q * 5.6, 8.2, 5.6); s.lasers.append((e, q)); lm = mat('Laser', '#39ff88', .3, emit=2.6)
            for k in range(3): o = prim(f'La{q}{k}', 'cyl', (.011, .011, 14), (0, 0, 0), lm, e, seg=6); o.data.transform(Matrix.Translation((0, 0, -7))); o.rotation_euler = (math.radians(-96), 0, math.radians((k - 1) * 16)); o.visible_shadow = o.visible_diffuse = False
    def wild(s):
        """Shark tank over the LED wall, tunnel of neon hexagons round the throne, fire jets beside the dais."""
        g = G('Tank'); q = g.xyz(); t = g.val('time'); vo = g.n('TexVoronoi', voronoi_dimensions='4D', feature='SMOOTH_F1'); g.L.new(g.comb(g.math('MULTIPLY', q['X'], 1.1), 0., g.math('MULTIPLY', q['Z'], .8)), vo.inputs['Vector']); g.L.new(t, vo.inputs['W']); ca = g.math('POWER', vo.outputs['Distance'], 3.); h = g.math('DIVIDE', q['Z'], 4.1); g.L.new(g.ramp(h, ['#0f55c4', '#0f7fe0', '#19b4ee', '#5ff0ff'], 'LINEAR'), g.p.inputs['Emission Color']); g.L.new(g.math('ADD', g.math('MULTIPLY', ca, 1.5), g.math('ADD', .4, g.math('MULTIPLY', h, .35))), g.p.inputs['Emission Strength']); g.p.inputs['Base Color'].default_value = lin('#031030'); g.p.inputs['Roughness'].default_value = .8
        o = prim('Tank', 'box', (13.6, .06, 4.1), (0, 0, 0), g.m); o.data.transform(Matrix.Translation((0, 0, 2.05))); o.location = (0, 8.82, 5.25); fr = mat('Steel'); [prim(f'TkF{z}', 'box', (13.8, .5, .16), (0, 8.6, z), fr, bevel=.03) for z in (5.25, 9.25)]; [prim(f'TkV{x}', 'box', (.12, .4, 4.), (x, 8.62, 7.25), fr) for x in (-4.4, 4.4)]
        sh = mat('Shark', '#040c22', .6); s.sharks = [(Tube(f'Shark{i}', 26, 18, [sh]), [plate(f'ShF{i}{k}', p, .02, .015, sh, None) for k, p in enumerate(([(-.2, -.02), (-.05, .2), (.12, .34), (.2, .35), (.15, .2), (.17, -.02)], [(-.08, .03), (.12, .22), (.32, .5), (.38, .5), (.26, .2), (.2, 0), (.24, -.16), (.31, -.32), (.25, -.32), (.08, -.14), (-.08, -.03)], [(-.2, .02), (0, -.22), (.24, -.4), (.31, -.39), (.2, -.18), (.12, .02)]))], k, z, v, ph) for i, (k, z, v, ph) in enumerate(((2.1, 6.75, .33, -.35), (.95, 8.1, -.46, -1.2)))]
        bub = mat('Bubble', '#d8fbff', .1, emit=1.4); r = np.random.default_rng(8); s.bub = [(prim(f'Bu{i}', 'ball', float(r.uniform(.03, .08)), (0, 0, 0), bub, seg=10), r.uniform(-4, 4), r.uniform(0, 4), r.uniform(.5, 1.1)) for i in range(34)]
        s.hexes = []
        for i in range(5): m = mat(f'Hex{i}', NEON[(0, 1, 2, 1, 0)[i]], .3, emit=5); y = 3.0 + 1.25 * i; R = 3.25; o = wire(f'Hex{i}', [(R * math.sin(a), y, 3.6 + R * math.cos(a)) for a in np.arange(6) * math.tau / 6 + math.pi / 6], .045, m, closed=True); s.hexes.append(m)
        s.fire = []; dk = mat('Steel')
        for q in (-1, 1):
            for k in range(2):
                x, y = q * (2.15 + .5 * k), 2.7 - .5 * k; prim(f'Fj{q}{k}', 'cyl', (.13, .13, .22), (x, y, .11), dk, bevel=.02)
                for j, (c, rr, L, st) in enumerate((('#ff4a10', .36, 4.3, 3.2), ('#ffc43a', .19, 3.2, 4.5))):
                    n = f'fire{j}'; mt = s.__dict__.setdefault('fm', {}); mt[j] = mt.get(j) or beam_mat(n, c, L, st); e = empty(f'Fe{q}{k}{j}'); e.location = (x, y, .2); e.rotation_euler = (math.pi, 0, 0); o = prim(f'Fc{q}{k}{j}', 'cyl', (rr, rr, L), (0, 0, 0), mt[j], e, seg=24, r2=.25); o.data.transform(Matrix.Translation((0, 0, -L / 2))); o.visible_shadow = False
                    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bmesh.ops.subdivide_edges(bm, edges=[d for d in bm.edges if abs(d.verts[0].co.z - d.verts[1].co.z) > 1], cuts=16); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); s.fire.append((o.data, co.reshape(-1, 3), L, q * 3.1 + k * 1.7 + j, k, e))
        s.fl = [light(f'FireL{q}', 'POINT', (q * 2.4, 1.6, 1.3), 0, '#ff7a2a', .4) for q in (-1, 1)]
    def wild_beat(s, b, p):
        t = b * .45; setv('time', t)
        for tb, fins, k, z, v, ph in s.sharks:
            u = np.linspace(0, 1, 26); sg = 1 if v > 0 else -1; x0 = ((v * t * 2 + ph + 6) % 12) - 6; L = 2.1 * k; x = x0 - sg * (u - .4) * L; w = .10 * k * np.sin(u * 5 - t * 7) * u; c = np.stack([x, 8.45 + w, z + .12 * np.sin(t + ph) + 0 * u], 1); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; X, Y = axes(d, V(0, 0, 1)); r = np.interp(u, (0, .06, .3, .6, .9, 1), (.01, .1, .2, .15, .05, .03)) * k; tb.update(c, r, r * .75, X, Y)
            for f, (i, dz) in zip(fins, ((9, .15), (25, 0), (8, -.1))): frame(f, c[i] + V(0, 0, dz * k), V(-sg * k, 0, 0) + V(0, k * .5 * math.cos(5 * u[i] - t * 7) * u[i], 0), V(0, 0, k), V(0, sg * k, 0))
        for o, x, z0, v in s.bub: z = (z0 + v * t) % 3.8; o.location = (x + .08 * math.sin(z * 5 + x), 8.4, 5.4 + z)
        for i, m in enumerate(s.hexes): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .5 + 7 * math.exp(-((b * 5 - i) % 5) * .8)      # light runs down the tunnel once a beat
        f4 = b % 4; f2 = (b + 2) % 4; amp = [max(.12, min(1, f * 9) * math.exp(-max(0, f - .3) * 2.4)) for f in (f4, f2)]
        for me, co, L, sd, k, e in s.fire: a = amp[k]; h = -co[:, 2] / L; v = co.copy(); g = np.sin(np.pi * np.clip(h, 0, 1) ** .55) * 1.3 + .1; g *= 1 - .35 * np.sin(h * 9 - b * 14 + sd) * h; v[:, 0] = co[:, 0] / (.25 + .75 * h) * 0 + np.cos(np.arctan2(co[:, 1], co[:, 0])) * np.abs(co[:, :2]).max() * g + .12 * np.sin(h * 6 - b * 11 + sd) * h; v[:, 1] = np.sin(np.arctan2(co[:, 1], co[:, 0])) * np.abs(co[:, :2]).max() * g; v[:, 2] *= .15 + .85 * a; me.vertices.foreach_set('co', v.ravel()); me.update()
        setv('fire0', max(amp)); setv('fire1', max(amp)); [setattr(l.data, 'energy', 260 * max(amp)) for l in s.fl]
    def beat(s, b, hype=1.):
        s.wild_beat(b, 0)
        p = math.exp(-(b % 1) * 4.5); setv('beatint', math.floor(b) % 64); setv('pulse', p); setv('floor', (.55 + .75 * p) * hype); s.ball.rotation_euler = (0, 0, b * .35)
        for c in s.cones: c.scale = (1, 1, 1 + .5 * p); c.location.y = 4.64 - .07 * p
        for e, i, n in s.beams: a = b * math.pi / 4 + i * .8; e.rotation_euler = (.25 * math.sin(a) + (.3 if i > 3 else -.15), .22 * math.sin(a * .5 + i * 1.7) - (1 if i % 4 > 1 else -1) * (.42 if i % 4 in (1, 2) else .12), 0); setv(n, (.35 + .65 * (p if (math.floor(b) + i) % 2 else .25)) * hype * .8)
        for e, q in s.lasers: e.rotation_euler = (.12 * math.sin(b * math.pi / 2), 0, q * (-.55 + .25 * math.sin(b * math.pi / 4)))
        s.neon_o.rotation_euler = (0, math.radians(2.5) * tri_(b), 0)
        for m, k in zip(s.neon, (0, 1, .5)): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.2 + 4 * p
    def look(s, loc, at, lens=30, roll=0):
        s.cam.location = loc; s.cam.rotation_euler = ((Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'Z').to_quaternion()).to_euler(); s.cam.data.lens = lens
tri_ = lambda b: math.cos(b * math.pi)
def shot_setup(pct, spp):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    v = sc.view_settings; v.view_transform = 'Khronos PBR Neutral'; v.exposure = .15; r.image_settings.file_format = 'PNG'; r.use_motion_blur = False
