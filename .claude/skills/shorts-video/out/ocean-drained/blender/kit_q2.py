"""Helpers for shots 05-08 (agent q2): thin-air acting, the family wagon + loaded convoy, air ribbons, abyss fog, light wave, jellies.
Vehicles face -Y (like D.truck / BT.car). Everything uses W.put / plain meshes, no bpy.ops."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise
import world as W, blocky_act as A
from world import T, B, BT, M, H, sm, n2, two, put, rad
E = B.empty

def threads(s):
    """Stills also honour RTHREADS (the shared render_block only does so for anim)."""
    if os.environ.get('RTHREADS'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['RTHREADS'])

def me(name='me'):
    """W.me() with the mask pushed a little higher, and the fringe lifted, so they never cut into the big round eyes (it read as an angry brow)."""
    c = W.me(name); c.mask.location.z += .17 * c.U; c.mask.location.y += .06 * c.U; bpy.data.objects[f'{name}.fringe'].location.z += .17 * c.U; return c

def linear_all(o):
    ad = o.animation_data
    if ad and ad.action:
        for fc in B._fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def key(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)

def set_sun(elev, azim, energy=None, color=None):
    """Re-aim the scene sun (azim: 0 = light comes from -Y, 180 = from +Y)."""
    s = H['sun']; e, a = rad(elev), rad(azim); d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))); s.rotation_euler = (d).to_track_quat('Z', 'Y').to_euler()
    if energy: s.data.energy = energy
    if color: s.data.color = color

# ==================================================================================== ACTING
POSE = {
    'choke':  dict(la=(66, -26), ra=(66, -26), le=122, re=122, head=(-16, 0, 0), body=(-4, 0, 0)),                      # both hands at the throat, chin up
    'choke2': dict(la=(62, -26), ra=(62, -26), le=122, re=122, head=(-6, 0, 8), body=(4, 0, 4)),
    'knees':  dict(la=(48, -4), ra=(48, -4), le=8, re=8, ll=(52, 4), rl=(52, 4), lk=26, rk=26, body=(44, 0, 0), head=(-30, 0, 0)),   # bent over, hands on the knees
    'knees2': dict(la=(48, -4), ra=(48, -4), le=8, re=8, ll=(60, 4), rl=(60, 4), lk=30, rk=30, body=(52, 0, 0), head=(-8, 0, 0)),
    'fan':    dict(la=(0, 6), ra=(88, -12), re=70, head=(-14, 0, 6)),
    'reach':  dict(la=(100, 6), ra=(100, 6), le=10, re=10, body=(12, 0, 0), head=(-8, 0, 0)),
}
def act(c, x, y, rz, keys, gz=None):
    """keys = [(f, pose, expr, overrides)]; feet planted on gz(x, y)."""
    z = (gz or W.gz)(x, y)
    for k in keys:
        f, p, e = k[:3]; ov = dict(POSE.get(p, {})); ov.update(k[3] if len(k) > 3 else {}); xx, yy, r = ov.pop('x', x), ov.pop('y', y), ov.pop('rz', rz)
        A.plant(c, f, (xx, yy, z if (xx, yy) == (x, y) else (gz or W.gz)(xx, yy)), r, p if p in B.POSES else 'stand', e, **ov)
    return c

_TC = []
def tired_crowd(spots, seed=2, name='tc', parent=None, poses=(('knees', 'tired'), ('choke', 'shock'), ('knees2', 'sleep'), ('choke2', 'worried'), ('fan', 'open'), ('knees', 'open'), ('choke', 'scream'), ('fan', 'worried'))):
    """Instanced gasping people: spots = [(x, y, z, rot)]."""
    r = random.Random(seed)
    if not _TC or _TC[0].name not in bpy.data.collections:
        _TC.clear()
        for i, (p, e) in enumerate(poses):
            c = W.beach_folk(i, f'tcT{i}'); A.plant(c, 1, (0, 0, 0), 0, 'stand', None, **POSE[p]); c.set_face(*c.EXPR[e], key=False); col = bpy.data.collections.new(f'tcC{i}')
            for o in [c.root] + list(c.root.children_recursive):
                o.animation_data_clear()
                for u in list(o.users_collection): u.objects.unlink(o)
                col.objects.link(o)
            _TC.append(col)
    for k, (x, y, z, rz) in enumerate(spots):
        e = bpy.data.objects.new(f'{name}{k}', None); e.instance_type = 'COLLECTION'; e.instance_collection = _TC[(k + r.randrange(2)) % len(_TC)]; T.link(e); e.location = (x, y, z); e.rotation_euler = (0, 0, rad(rz)); e.parent = parent

# ==================================================================================== VEHICLES
LUG = ['#ff5a4a', '#ffc53d', '#2fb5a8', '#3f7fe0', '#ff8a3d', '#f28fb8', '#8f5fd0', '#46b85a']
def suitcase(name, size, loc, c, parent, rz=0):
    g = E(name, loc, parent, (0, 0, rad(rz))); x, y, z = size; B.rbox(name + 'b', size, (0, 0, z / 2), M(f'Lug{c}', c, .5), g, .05)
    for s in (-.28, .28): T.box(f'{name}s{s}', (.07, y * 1.02, z * 1.02), (s * x, 0, z / 2), M('LugStrap', '#6b4226', .7)).parent = g
    T.box(name + 'h', (.26, .05, .06), (0, -y / 2 - .04, z * .6), M('LugStrap', '#6b4226', .7)).parent = g
    for sx in (-1, 1): T.box(f'{name}c{sx}', (.1, .1, .1), (sx * (x / 2 - .04), -y / 2 + .04, z - .04), M('Gold', '#ffbf1f', .3)).parent = g
    return g

def chair(name, loc, c, parent, rot=(0, 0, 0), s=1.0):
    g = E(name, loc, parent, rot); g.scale = (s,) * 3; m, w = M(f'Lug{c}', c, .5), M('LgWhite', '#fdfdfb', .5); B.rbox(name + 's', (.6, .6, .1), (0, 0, .5), m, g, .03); B.rbox(name + 'b', (.6, .1, .7), (0, .28, .85), m, g, .03)
    for x in (-.25, .25):
        for y in (-.25, .25): T.box(f'{name}l{x}{y}', (.07, .07, .5), (x, y, .25), w).parent = g
    return g

def rolled_umb(name, loc, c, parent, rot):
    g = E(name, loc, parent, rot); T.cyl(name + 'p', .035, .035, 2.6, (0, 0, 0), M('PoleW', '#ffffff'), seg=8).parent = g; T.cyl(name + 'c', .13, .05, 1.5, (0, 0, .45), M(f'Umb{c}', c, .6), seg=10).parent = g; return g

def luggage(name, parent, z, w=1.6, y0=-.9, y1=1.3, seed=0, layers=2, extra=True):
    """A roped heap of holiday stuff on a roof / truck bed (local z)."""
    r = random.Random(seed); k = 0; top = z
    for l in range(layers):
        y = y0; h = r.uniform(.30, .42)
        while y < y1 - .3:
            d = r.uniform(.55, .85); x = -w / 2 * (1 - .16 * l)
            while x < w / 2 * (1 - .16 * l) - .3:
                a = min(r.uniform(.55, 1.0), w / 2 * (1 - .16 * l) - x)
                if a > .3: suitcase(f'{name}l{k}', (a - .04, d - .05, h * r.uniform(.8, 1.0)), (x + a / 2, y + d / 2, top), LUG[r.randrange(8)], parent, r.uniform(-4, 4)); k += 1
                x += a
            y += d
        top += h * .97
    if extra:
        q = seed % 4; ym = (y0 + y1) / 2
        if q == 0: W.floatie(name + 'fl', (0, ym, top + .16), W.CORAL[seed % 8], (rad(8), rad(6), 0), .46, .16, parent); W.ball(name + 'ba', (.0, ym, top + .28), .26).parent = parent
        elif q == 1: chair(name + 'ch', (0, ym, top + .62), LUG[(seed + 2) % 8], parent, (rad(180), 0, rad(20)), .9)
        elif q == 2: put(W.coral_mesh('tubes', seed), (0, ym, top + .30), (0, 0, 1), .55, parent); T.cyl(name + 'pt', .42, .5, .4, (0, ym, top + .2), M('Pot0', '#ff8a3d', .6), seg=14).parent = parent
        else: W.surfboard(name + 'sf', (.2, ym + .1, top + .09), (rad(90), rad(90) * 0, rad(8)), W.CORAL[seed % 8], 2.3).parent = parent; rolled_umb(name + 'ru', (-.42, ym, top + .14), W.CORAL[(seed + 3) % 8], parent, (rad(90), 0, 0))
    for y in (y0 + .35, y1 - .35):
        T.tube(f'{name}rp{y:.1f}', [(-w / 2 - .06, y, z - .1), (-w / 2 - .02, y, z + .3), (-w * .36, y, top + .03), (w * .36, y, top + .03), (w / 2 + .02, y, z + .3), (w / 2 + .06, y, z - .1)], .03, M('Rope', '#fff0c9', .8), parent)
    return top

def wheels(name, root, xs, ys, r=.42, w=.34):
    out = []
    for x in xs:
        for y in ys:
            e = E(f'{name}wh{x}{y}', (x, y, r), root); T.cyl(f'{name}w{x}{y}', r, r, w, (0, 0, 0), M('Tyre', '#26262b', .8), seg=20, rot=(0, rad(90), 0)).parent = e; s = 1 if x > 0 else -1
            T.cyl(f'{name}hb{x}{y}', r * .58, r * .58, .06, (s * w / 2, 0, 0), M('LgWhite', '#fdfdfb', .5), seg=14, rot=(0, rad(90), 0)).parent = e
            for k in range(3): T.box(f'{name}sp{x}{y}{k}', (.08, r * 1.0, .07), (s * w / 2, 0, 0), M('HubR', '#ff5a4a', .4), rot=(k * math.pi / 3, 0, 0)).parent = e
            out.append(e)
    return out

def wagon(name='wagon', c='#19c8c0'):
    """THE FAMILY WAGON (shots 6-8): turquoise beach wagon, white roof + stripe, round headlights, open windows (driver visible), roof rack.
    Origin on the road. Roof top z 1.98; rack bars z 2.10; free seat for me at the front of the roof (y -1.0)."""
    root = E(name); C, Wh, Dk = M(f'Car{c}', c, .28), M('LgWhite', '#fdfdfb', .5), M('CarIn', '#3a2b4a', .8); g = E(name + '_b', (0, 0, 0), root)
    B.rbox(name + 'lo', (2.04, 4.7, .72), (0, 0, .80), C, g, .2); B.rbox(name + 'st', (2.07, 4.3, .16), (0, 0, .84), Wh, g, .05); T.box(name + 'fl', (1.8, 2.9, .06), (0, .35, 1.14), Dk).parent = g
    B.rbox(name + 'rf', (1.96, 3.1, .14), (0, .35, 1.91), Wh, g, .06)
    for sx in (-1, 1):
        for y, t in ((-1.12, 14), (.10, 0), (1.05, 0), (1.84, -4)): T.box(f'{name}pl{sx}{y}', (.09, .12, .80), (sx * .92, y, 1.52), C, rot=(rad(t), 0, 0)).parent = g
        B.rbox(f'{name}mr{sx}', (.26, .14, .2), (sx * 1.13, -1.0, 1.32), C, g, .05); T.cyl(f'{name}hl{sx}', .21, .21, .08, (sx * .68, -2.36, .90), B.glow('HeadL', '#fff3c4', 2.5), seg=18, rot=(rad(90), 0, 0)).parent = g; T.cyl(f'{name}hr{sx}', .27, .27, .06, (sx * .68, -2.34, .90), Wh, seg=18, rot=(rad(90), 0, 0)).parent = g
        T.box(f'{name}tl{sx}', (.3, .06, .2), (sx * .76, 2.36, .92), M('TailR', '#ff2f3a', .4, emit=.7)).parent = g
        T.box(f'{name}rr{sx}', (.07, 2.9, .07), (sx * .88, .35, 2.14), M('RackG', '#5a6478', .4, .5)).parent = g
        for y in (-.9, .35, 1.6): T.box(f'{name}rp{sx}{y}', (.07, .07, .16), (sx * .88, y, 2.05), M('RackG', '#5a6478', .4, .5)).parent = g
    T.box(name + 'gr', (.86, .06, .24), (0, -2.36, .90), M('LhDark', '#2b3a5a', .5)).parent = g
    for k in range(4): T.box(f'{name}gl{k}', (.05, .08, .24), (-.30 + k * .2, -2.37, .90), Wh).parent = g
    for y in (-2.42, 2.42): B.rbox(f'{name}bp{y}', (2.0, .2, .22), (0, y, .54), M('Chrome', '#dfe6ee', .25, .3), g, .07)
    T.box(name + 'np', (.5, .04, .16), (0, -2.54, .55), M('Lug#ffc53d', '#ffc53d', .5)).parent = g
    H[name + '_wh'] = wheels(name, root, (-.88, .88), (-1.45, 1.45)); H[name + '_g'] = g; return root

def car(name, c, seed=0, load=True, people=None):
    """BT.car + headlights, bumpers, tail lights, luggage on the roof."""
    root = BT.car(name, (0, 0, 0), 0, c); Wh = M('LgWhite', '#fdfdfb', .5)
    for sx in (-1, 1): T.box(f'{name}hl{sx}', (.36, .06, .22), (sx * .66, -2.1, .86), B.glow('HeadL', '#fff3c4', 2.5)).parent = root; T.box(f'{name}tl{sx}', (.3, .06, .18), (sx * .7, 2.1, .88), M('TailR', '#ff2f3a', .4, emit=.7)).parent = root
    for y in (-2.1, 2.1): B.rbox(f'{name}bp{y}', (1.94, .2, .2), (0, y, .5), Wh, root, .06)
    B.rbox(name + 'rf', (1.62, 2.1, .1), (0, .2, 1.82), M(f'Car{c}', c, .3), root, .04)
    if load: luggage(name + 'L', root, 1.88, 1.5, -.75, 1.15, seed, 1 + seed % 2)
    return root

def rider(i, parent, seat, rz=0, name=None, pose='sit', expr='smile', h=None, **over):
    """A static seated person on a vehicle (seat = local top surface)."""
    c = W.beach_folk(i, name or f'rd{i}{parent.name}', h); c.root.parent = parent; c.sit_at(seat, rz, pose, None, None, **over); c.set_face(*c.EXPR[expr], key=False); return c

def small_house(name, parent, z, c='#ffd166', rf='#ef476f'):
    """Whole little beach house, 5.2 long (y) x 3.6 (x), sits on a truck bed. Long side faces -X and +X."""
    g = E(name, (0, 2.7, z), parent); Wl, Wh, R = M(f'Bld{c}', c, .65), M('LgWhite', '#fdfdfb', .5), M(f'Rf{rf}', rf, .6); B.rbox(name + 'b', (3.6, 5.6, 2.9), (0, 0, 1.45), Wl, g, .06); B.rbox(name + 'bs', (3.75, 5.75, .25), (0, 0, .12), Wh, g, .04)
    r = BT.gable(name + 'g', -2.8, 2.8, -1.8, 1.8, 2.9, 1.7, R, .4); e = E(name + 'ge', (0, 0, 0), g, (0, 0, rad(90))); r.parent = e
    for k, y in enumerate((-2.8, 2.8)): T.tri_obj(f'{name}t{k}', [(-1.8, y, 2.88), (1.8, y, 2.88), (0, y, 4.5)], [(0, 1, 2)], Wl, g, solid=.1)
    for sx in (-1, 1):
        for y in (-1.9, 1.9): T.box(f'{name}f{sx}{y}', (.1, 1.3, 1.3), (sx * 1.82, y, 1.65), Wh).parent = g; T.box(f'{name}w{sx}{y}', (.1, 1.05, 1.05), (sx * 1.86, y, 1.65), M('WinWarm', '#ffd98a', .5, emit=1.1)).parent = g; T.box(f'{name}m{sx}{y}', (.12, .07, 1.05), (sx * 1.87, y, 1.65), Wh).parent = g; T.box(f'{name}sh{sx}{y}', (.1, 1.5, .1), (sx * 1.9, y, .92), R).parent = g; put(W.coral_mesh('anemone', int(y * 3) % 8), (sx * 1.98, y, .95), (0, 0, 0), .35, g)
        B.rbox(f'{name}d{sx}', (.12, .95, 2.0), (sx * 1.82, 0, 1.05), M('LhDoor', '#2f7fe0', .5), g, .04); T.sphere(f'{name}k{sx}', .07, (sx * 1.92, .3, 1.05), M('Gold', '#ffbf1f', .3), seg=8, ring=6).parent = g
    T.box(name + 'fw', (1.1, .1, 1.1), (0, -2.84, 1.6), M('WinWarm', '#ffd98a', .5, emit=1.1)).parent = g; B.rbox(name + 'ch', (.6, .6, 1.5), (.9, 1.4, 4.2), M('Chim', '#c9583f', .8), g, .04); return g

def loaded_truck(name, kind, c, seed=0):
    import deep as D
    root = D.truck(name, c, 8.0); z = 1.24
    if kind == 'house': small_house(name + 'h', root, z, *(('#ffd166', '#ef476f'), ('#9be8d8', '#ff8a3d'), ('#ffb3a7', '#2f7fe0'))[seed % 3])
    elif kind == 'guard': g = E(name + 'e', (0, 2.6, z), root); g.scale = (.88,) * 3; W.lifeguard(name + 'lg', (0, 0, 0), 0).parent = g
    elif kind == 'palm':
        for k, y in enumerate((.4, 2.6, 4.9)): T.cyl(f'{name}p{k}', .9, 1.05, .9, (0, y, z + .45), M(f'Pot{k % 3}', ['#ff8a3d', '#2fb5a8', '#f28fb8'][k % 3], .6), seg=16).parent = root; W.palm(f'{name}pl{k}', (0, y, z + .7), 5.6 + .7 * (k % 2), k + seed).parent = root
    elif kind == 'wheel': g = E(name + 'e', (0, 2.6, z - .1), root, (0, 0, rad(90))); g.scale = (.72,) * 3; h0, c0 = H.get('wheel'), H.get('cabins'); W.wheel(name + 'wl', (0, 0, 0), 9, 10).parent = g; H['cwheel'], H['ccab'] = H['wheel'], H['cabins']
    elif kind == 'hotel': g = E(name + 'e', (-1.4, 2.7, z), root, (0, 0, rad(-90))); W.building(name + 'bd', 0, 0, 7.0, 3.0, 3, *(('#7bdff2', '#ffffff', '#ff8a3d'), ('#ff9eb5', '#ffffff', '#2f7fe0'))[seed % 2], z0=0).parent = g
    elif kind == 'boat': b = W.sailboat(name + 'sb', '#ff5d8f', .92); b.parent = root; b.location = (0, 2.4, z + .75)
    elif kind == 'cabins':
        for k in range(4): B.rbox(f'{name}cb{k}', (1.7, 1.6, 1.5), (0, -.2 + k * 1.85, z + .8), M(f'Cab{W.CORAL[(k + seed) % 8]}', W.CORAL[(k + seed) % 8], .4), root, .2); T.box(f'{name}cw{k}', (1.75, 1.0, .6), (0, -.2 + k * 1.85, z + 1.05), BT.glass_win()).parent = root
    else: luggage(name + 'lg', root, z, 2.3, -.9, 6.0, seed, 3)
    return root

# ==================================================================================== AIR (shot 5)
def air_mat(name, tint, alpha=.75, scale=(.03, 2.2), width_fade=True):
    """Soft white flowing streaks. UV.x = metres along the ribbon, UV.y = 0..1 across. H[name] = (offset node, front node): key offset (flow) and front (how far the air has got)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new('ShaderNodeOutputMaterial'); uv = N.new('ShaderNodeUVMap'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], sp.inputs[0])
    def mth(op, a, b=0., c=0.):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a, b, c)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L.new(x, n.inputs[k])
        return n.outputs[0]
    off, front = N.new('ShaderNodeValue'), N.new('ShaderNodeValue'); off.name = 'OFF'; front.name = 'FRONT'; front.outputs[0].default_value = 9999
    cb = N.new('ShaderNodeCombineXYZ'); L.new(mth('MULTIPLY', mth('SUBTRACT', sp.outputs['X'], off.outputs[0]), scale[0]), cb.inputs[0]); L.new(mth('MULTIPLY', sp.outputs['Y'], scale[1]), cb.inputs[1])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3; nz.inputs['Distortion'].default_value = .5; L.new(cb.outputs[0], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(nz.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = .36; mr.inputs['From Max'].default_value = .60; mr.inputs['To Min'].default_value = .22
    y = sp.outputs['Y']; edge = mth('POWER', mth('MULTIPLY', mth('MULTIPLY', y, mth('SUBTRACT', 1., y)), 4.), .8); fr = N.new('ShaderNodeMapRange'); fr.interpolation_type = 'SMOOTHSTEP'; L.new(mth('SUBTRACT', front.outputs[0], sp.outputs['X']), fr.inputs['Value']); fr.inputs['From Min'].default_value = 0; fr.inputs['From Max'].default_value = 26
    st = N.new('ShaderNodeMapRange'); st.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['X'], st.inputs['Value']); st.inputs['From Max'].default_value = 10; dp = N.new('ShaderNodeMapRange'); dp.interpolation_type = 'SMOOTHSTEP'; L.new(sp.outputs['X'], dp.inputs['Value']); dp.inputs['From Min'].default_value = 70; dp.inputs['From Max'].default_value = 270; dp.inputs['To Min'].default_value = 1; dp.inputs['To Max'].default_value = .30
    a = mth('MULTIPLY', mth('MULTIPLY', mth('MULTIPLY', mr.outputs[0], edge), mth('MULTIPLY', mth('MULTIPLY', fr.outputs[0], dp.outputs[0]), st.outputs[0])), alpha); e = N.new('ShaderNodeEmission'); cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; L.new(dp.outputs[0], cm.inputs[0]); cm.inputs[6].default_value = (*B.lin('#4fb4f5'), 1); cm.inputs[7].default_value = (*B.lin(tint), 1); L.new(cm.outputs[2], e.inputs[0]); e.inputs[1].default_value = T.gain() * .95; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(a, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; H[name] = m; return m

def ribbon(name, pts, width, m, side=None, arch=.25, u0=0.0):
    """Curved strip through pts (Vectors). width = metres or fn(t). side = fixed side vector (default: horizontal, across the path)."""
    P = [Vector(p) for p in pts]; n = len(P); vs = []; uvs = []; u = u0; K = 8
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s = Vector(side) if side else d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > .05 else Vector((1, 0, 0)); nn = s.cross(d).normalized(); w = width(i / (n - 1)) if callable(width) else width
        if i: u += (p - P[i - 1]).length
        for k in range(K + 1): v = k / K; q = (v - .5) * w; vs.append(p + s * q + nn * (arch * w * (1 - (2 * v - 1) ** 2))); uvs.append((u, v))
    fs = [(i * (K + 1) + k, i * (K + 1) + k + 1, (i + 1) * (K + 1) + k + 1, (i + 1) * (K + 1) + k) for i in range(n - 1) for k in range(K)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [x for lp in me.loops for x in uvs[lp.vertex_index]]); me.shade_smooth(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); T.link(o); T.camera_only(o); return o, u

def key_val(m, node, f, v, lin=True):
    s = m.node_tree.nodes[node].outputs[0]; s.default_value = v; s.keyframe_insert('default_value', frame=f)
    if lin:
        for fc in B._fcurves(m.node_tree.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def smooth_path(pts, n=60):
    """Catmull-Rom resample."""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []; m = len(P) - 3
    for i in range(n + 1):
        t = i / n * m; k = min(int(t), m - 1); u = t - k; a, b, c, d = P[k:k + 4]; out.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return out

# ==================================================================================== ABYSS FOG + LIGHT WAVE + JELLY
def fog_layer(z, size=5000, c='#1b2a8f', a=.35, loc=(0, 0), k=0):
    """One see-through blue sheet far below: stacked sheets make a drop melt into the dark."""
    m = bpy.data.materials.new(f'Fog{k}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*B.lin(c), 1); e.inputs[1].default_value = T.gain() * .8; t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = a; L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    q = T.box(f'fog{k}', (size, size, .1), (*loc, z), m); T.camera_only(q); return q

def light_wave(mats, f0, f1, r1=70.0, soft=5.0, low=.0, centre=(0, 0)):
    """Lamps / windows switch on in a ring that runs outward from the centre between f0 and f1 (multiplies every emission strength)."""
    for m in mats:
        nt = m.node_tree; N, L = nt.nodes, nt.links; g = N.new('ShaderNodeNewGeometry'); sb = N.new('ShaderNodeVectorMath'); sb.operation = 'MULTIPLY_ADD'; L.new(g.outputs['Position'], sb.inputs[0]); sb.inputs[1].default_value = (1, 1, 0); sb.inputs[2].default_value = (-centre[0], -centre[1], 0); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(sb.outputs[0], ln.inputs[0])
        v = N.new('ShaderNodeValue'); v.name = 'WAVE'; d = N.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; L.new(v.outputs[0], d.inputs[0]); L.new(ln.outputs['Value'], d.inputs[1]); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(d.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = soft; mr.inputs['To Min'].default_value = low
        for n in list(N):
            i = n.inputs.get('Emission Strength') if n.type == 'BSDF_PRINCIPLED' else (n.inputs.get('Strength') if n.type == 'EMISSION' else None)
            if i is None or i.is_linked or i.default_value <= 0: continue
            if n.type == 'EMISSION' and any(k.to_node.type == 'MIX_SHADER' for k in n.outputs[0].links): continue        # haze
            u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = i.default_value; L.new(mr.outputs[0], u.inputs[0]); L.new(u.outputs[0], i)
        key_val(m, 'WAVE', 1, -soft); key_val(m, 'WAVE', f0, -soft); key_val(m, 'WAVE', f1, r1)

def jelly(name, c, s=1.0):
    """Glowing toy jellyfish: dome + frill + tentacles. Returns the root."""
    root = E(name); root.scale = (s,) * 3; key_ = f'P_jl{c}'
    if key_ not in W._P:
        g, w = B.glow(f'Jel{c}', c, 1.5), B.glow('JelW', '#ffffff', 1.6); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1)
        for v in bm.verts:
            if v.co.z < 0: v.co.z *= .18; a = math.atan2(v.co.y, v.co.x); v.co.z += .07 * math.sin(a * 8)
        o = [T.mesh_obj('jd', bm, g, smooth=True)] + [T.sphere('js', .13, (math.cos(a) * .62, math.sin(a) * .62, .74), w, seg=8, ring=6) for a in [k * 1.05 for k in range(6)]]
        for k in range(8):
            a = k * math.tau / 8; o.append(T.tube('jt', [(math.cos(a) * (.55 + .10 * math.sin(j * 1.4 + k)), math.sin(a) * (.55 + .10 * math.sin(j * 1.4 + k)), -.1 - j * .42) for j in range(7 - k % 2 * 2)], .055, g if k % 2 else w))
        W._P[key_] = W.join(o, key_)
    o = put(W._P[key_], (0, 0, 0), parent=root)
    if o: o.visible_shadow = False                                                                      # glowing things throw no dark blob on the road
    return root

# ==================================================================================== CANYON (shot 8): narrows far away into a bright slit, so the depth reads in every frame
def big_bands(m, period=250.0, wob=130.0):
    """Wider rock layers: the shared 88 m bands turn into moire when a wall is seen from a kilometre away."""
    for n in m.node_tree.nodes:
        if n.type == 'MATH' and n.operation == 'DIVIDE': n.inputs[1].default_value = period
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 42) < .1: n.inputs[1].default_value = wob
        if n.type == 'TEX_NOISE' and abs(n.inputs['Scale'].default_value - .016) < 1e-4: n.inputs['Scale'].default_value = .007
        if n.type == 'BUMP': n.inputs['Distance'].default_value = 4.0
        if n.type == 'TEX_NOISE' and abs(n.inputs['Scale'].default_value - .3) < 1e-4: n.inputs['Scale'].default_value = .06
    return m

def canyon(top=2300.0, y0=-700, y1=1700, coral=170, glow=200, seed=5):
    import deep as D
    from mathutils.bvhtree import BVHTree
    hz = list(T.HAZE); T.HAZE[1:4] = [500, 4600, .5]; m = big_bands(D.rock_mat('CanyonHi', -250, 1250)); T.HAZE[:] = hz; r = random.Random(seed)
    def hw(u): return D.WX - 205 * sm(250, 1500, u) + 26 * n2(u, 5, 210., 3.)
    def cx(u): return 60 * sm(300, 1300, u) * math.sin((u - 300) / 420)
    for s in (-1, 1):
        def f(u, h, s=s):
            o = .10 * h + 1.5 * W._terr(h + 22 * n2(u, s, 90., 3.), 210, 30) + sm(0, 60, h) * (70 * abs(n2(u, h * .15, 150., s)) + 22 * n2(u, h * .6, 52., s + 2)); return (cx(u) + s * (hw(u) + o * .50 - 10), u, 18 + h if h else -8)
        us = [y0 + 14 * k for k in range(int((y1 - y0) / 14) + 1)]; ob = W._wall(f'Cany{s}', f, us if s > 0 else us[::-1], [0] + [2 + 13 * k for k in range(60)] + [780 + 26 * k for k in range(int((top - 780) / 26))], m)
        bv = BVHTree.FromPolygons([v.co for v in ob.data.vertices], [tuple(q.vertices) for q in ob.data.polygons])
        for k in range((coral + glow) // 2):
            y = r.uniform(-60, 1000); z = 20 + 700 * r.random() ** 1.5; loc, nn, _, _ = bv.ray_cast(Vector((0, y, z)), Vector((s, 0, 0)))
            if loc is None: continue
            if nn.x * s > 0: nn = -nn
            if k < glow // 2: c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][k % 4]; T.sphere(f'cg{s}{k}', r.uniform(1.1, 2.6), loc + nn, B.glow(f'Bio{c}', c, 2.4), seg=18, ring=11)
            else: put(W.coral_mesh(r.choice(['branch', 'brain', 'tubes', 'table', 'fan']), r.randrange(8)), loc, (nn + Vector((0, 0, .9))).normalized().to_track_quat('Z', 'Y').to_euler(), r.uniform(9, 24))

def light_beam(parent, L=170.0, r0=1.1, r1=13.0, c='#ffe9a0', a=.42, z=20.6):
    """Two soft lighthouse beams (opposite sides). Returns the empty: rotate z, scale 0 -> 1 to switch on."""
    m = bpy.data.materials.new('BeamQ2'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, Ln = nt.nodes, nt.links; o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeUVMap'); sp = N.new('ShaderNodeSeparateXYZ'); Ln.new(tc.outputs[0], sp.inputs[0]); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
    def mth(op, a_, b_):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a_, b_)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: Ln.new(x, n.inputs[k])
        return n.outputs[0]
    fall = mth('POWER', mth('SUBTRACT', 1., sp.outputs['X']), 1.6); rim = mth('SUBTRACT', 1., lw.outputs['Facing']); al = mth('MULTIPLY', mth('MULTIPLY', fall, mth('POWER', rim, 1.5)), a); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*B.lin(c), 1); e.inputs[1].default_value = T.gain() * 1.2; t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); Ln.new(al, mx.inputs[0]); Ln.new(t.outputs[0], mx.inputs[1]); Ln.new(e.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    root = E('beamroot', (0, 0, z), parent)
    for sd in (1, -1):
        vs, uv, n = [], [], 40
        for i in range(9):
            t_ = i / 8; r = r0 + (r1 - r0) * t_
            for k in range(n + 1): an = k * math.tau / n; vs.append((sd * (1.0 + L * t_), math.cos(an) * r, math.sin(an) * r * .8)); uv.append((t_, k / n))
        fs = [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(8) for k in range(n)]; me_ = bpy.data.meshes.new('beam'); me_.from_pydata(vs, [], fs); l = me_.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [x for lp in me_.loops for x in uv[lp.vertex_index]]); me_.shade_smooth(); me_.materials.append(m); q = bpy.data.objects.new(f'beam{sd}', me_); T.link(q); q.parent = root; T.camera_only(q)
    return root

def drop_in(o, f, h=14.0, n=5):
    """A piece falls from h above its place, lands at f+n with a small squash + bounce. Hidden before f."""
    L = o.location.copy(); S = o.scale.copy()
    for ff, dz, sc in ((1, h, (0, 0, 0)), (f - .05, h, (0, 0, 0)), (f, h, (1, 1, 1)), (f + n * .6, h * .42, (.96, .96, 1.1)), (f + n, 0, (1.07, 1.07, .84)), (f + n + 1.5, .5, (.98, .98, 1.05)), (f + n + 3, 0, (1, 1, 1))):
        if ff < 1: continue
        o.location = L + Vector((0, 0, dz)); o.scale = [max(a * b, .0005) for a, b in zip(S, sc)]; o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)
    o.location = L; o.scale = S

def big_rock():
    """Chimney rock, warm violet with painted mottling."""
    return two('ChimRock', '#8a5fd0', '#d9789a', .35, .85)

# ==================================================================================== THINGS THE AIR CARRIES (shot 5). Origin = middle of the thing.
def flyer(kind, name, k=0):
    e = E(name); c = W.CORAL[k % 8]
    if kind == 'floatie': W.floatie(name + 'f', (0, 0, 0), c, parent=e)
    elif kind == 'ball': W.ball(name + 'b', (0, 0, 0), .3).parent = e
    elif kind == 'umb': W.umbrella(name + 'u', (0, 0, -1.4), c, '#ffffff').parent = e
    elif kind == 'hat': T.cyl(name + 'a', .48, .48, .05, (0, 0, 0), M('Straw', '#f3d27a', .8), seg=20).parent = e; T.cyl(name + 'b', .25, .21, .24, (0, 0, .13), M('Straw', '#f3d27a', .8), seg=18).parent = e; T.cyl(name + 'c', .255, .25, .07, (0, 0, .06), M(f'Umb{c}', c, .6), seg=18).parent = e
    elif kind == 'towel': W.towel(name + 't', (0, 0, 0), 0, c).parent = e
    elif kind == 'kite':
        for i, q in enumerate(([(0, 0, .8), (.55, 0, .1), (0, -.08, .1)], [(0, 0, .8), (0, -.08, .1), (-.55, 0, .1)], [(0, -.08, .1), (.55, 0, .1), (0, 0, -.9)], [(0, -.08, .1), (0, 0, -.9), (-.55, 0, .1)])): T.tri_obj(f'{name}{i}', q, [(0, 1, 2)], M(f'Umb{[c, "#ffd23f"][i in (0, 3)]}', [c, '#ffd23f'][i in (0, 3)], .6), e, solid=.02)
        T.tube(name + 'tl', [(.16 * math.sin(j * 1.3), .1 * j, -.9 - .28 * j) for j in range(9)], .025, M('PoleW', '#ffffff'), e)
        for j in range(4): T.box(f'{name}b{j}', (.26, .03, .12), (.16 * math.sin(j * 2.6 + 1.3), .1 * (2 * j + 1), -1.18 - .56 * j), M(f'Umb{W.CORAL[(k + j) % 8]}', W.CORAL[(k + j) % 8], .6)).parent = e
    else:
        bm = bmesh.new(); L_ = .85; rows = [[bm.verts.new((sx * .17 * math.sin(math.pi * min(1, .08 + t * .95)), (t - .5) * L_, .14 * math.sin(math.pi * t) + abs(sx) * .05)) for sx in (-1, 0, 1)] for t in [i / 6 for i in range(7)]]
        for p, q in zip(rows, rows[1:]): bm.faces.new((p[0], q[0], q[1], p[1])); bm.faces.new((p[1], q[1], q[2], p[2]))
        T.mesh_obj(name + 'l', bm, two(f'PalmLf{k % 2}', ['#2fa84a', '#49c257'][k % 2], ['#5fd05a', '#8fdc4e'][k % 2], 1.2, .5)).parent = e
    return e

def plume(name, loc, h=17.0, r0=.8, r1=4.2, k=0, lean=(5, 2), parent=None):
    """One soft lumpy smoke column (single smooth mesh), glowing at the throat, lilac at the top."""
    m = B._M.get('PlumeQ2')
    if m is None:
        m = bpy.data.materials.new('PlumeQ2'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = 1; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'ht'; r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e.new(.5)
        for q, (a, c) in zip(e, ((0, '#ff9a4a'), (.3, '#f07fb0'), (1, '#b9a4f5'))): q.position = a; q.color = (*B.lin(c), 1)
        L.new(at.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); L.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .16 * T.gain(); T.add_haze(N, L, p); m.cycles.emission_sampling = 'NONE'; B._M['PlumeQ2'] = m
    nr, na = 44, 26; vs, ht = [], []
    for i in range(nr + 1):
        t = i / nr; R = (r0 + (r1 - r0) * t ** .8) * (1 + .20 * math.sin(t * 24 + k)) * (1 if t < .90 else math.sqrt(max(0, 1 - ((t - .90) / .10) ** 2)) * .98 + .02); cx, cy = lean[0] * t * t + .7 * math.sin(t * 7 + k), lean[1] * t * t + .5 * math.cos(t * 6 + k)
        for j in range(na):
            a = j * math.tau / na; q = Vector((math.cos(a), math.sin(a), 0)); g = 1 + .42 * noise.noise(Vector((q.x * 1.5 + k, q.y * 1.5, t * 8))) + .16 * noise.noise(Vector((q.x * 3.4 + k, q.y * 3.4, t * 18))); vs.append((cx + q.x * R * g, cy + q.y * R * g, h * t)); ht.append(t)
    fs = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr) for j in range(na)]; me_ = bpy.data.meshes.new(name); me_.from_pydata(vs, [], fs); me_.shade_smooth(); me_.attributes.new('ht', 'FLOAT', 'POINT').data.foreach_set('value', ht); me_.materials.append(m); o = bpy.data.objects.new(name, me_); T.link(o); o.location = loc; o.parent = parent; return o

def lean():
    """Haze mixes emission into every material, so Cycles treats every mesh as a lamp. Only the sun and real lamps need light sampling here."""
    if os.environ.get('NOLEAN'): return
    for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
