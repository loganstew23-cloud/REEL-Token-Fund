"""Helpers of shots 08 + 09 (Lost Things).   import kit_q3 as Q
PALETTES golden / wintr (shot 8, W.state night = how wintry) and late (shot 9) are added to the shared kit on import: W.setup('seasons') / W.setup('late').
SEASONS  Q.season_mats(skip) puts snow and autumn into every set material; Q.season(f, aut, win) keys them.
         Q.tree(loc) big street tree: leaves green -> orange -> bare with snow -> pink blossom | Q.leaves / Q.flakes = things in the air | Q.snow_props | Q.flowers | Q.pumpkins | Q.bowl
POSES    Q.chin(c) both hands under the chin | Q.crouch(c, f, loc, rz, k) low on the right knee, left foot flat in front
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
import world as W, kit_q5 as Q5
import toolkit as T, blocky as B, blocky_act as A
rad, sm, M, two, put = W.rad, W.sm, W.M, W.two, W.put; N_ = W.N
N_.PAL['golden'] = ('#3f8fe0', '#9fd0ee', '#ffe2a0', '#ffd08a', '#b8c4ee', .74, (5.0, (1.0, .80, .50)), 27, 47, ('#ffe0b0', 120, 1800, .45), 0, '#fff2d8', .95)
N_.PAL['wintr'] = ('#5f86d8', '#b4c4f0', '#f4d8e4', '#e8d8ec', '#b4c6fa', .92, (3.5, (1.0, .84, .72)), 27, 47, ('#dfe2fa', 80, 1100, .55), 0, '#ffffff', 1.0)
N_.PAL['late'] = ('#2f7fd8', '#8cc4ee', '#ffdf9a', '#ffc27a', '#a8b8ee', .72, (5.2, (1.0, .78, .48)), 27, 38, ('#ffdcb0', 110, 2400, .42), 0, '#fff0d4', .95)
N_.LOOKS.update(seasons=('golden', 'wintr'), late=('late', 'night'))

# ------------------------------------------------------------------------------------------------ season state in every material
def _grp():
    g = bpy.data.node_groups.get('SeasonState')
    if g: return g
    g = bpy.data.node_groups.new('SeasonState', 'ShaderNodeTree'); o = g.nodes.new('NodeGroupOutput')
    for n in ('Aut', 'Win'):
        g.interface.new_socket(n, in_out='OUTPUT', socket_type='NodeSocketFloat'); q = g.nodes.new('ShaderNodeValue'); q.name = n; q.outputs[0].default_value = 0; g.links.new(q.outputs[0], o.inputs[n])
    return g
def season(f, aut=None, win=None):
    for n, v in (('Aut', aut), ('Win', win)):
        if v is None: continue
        s = _grp().nodes[n].outputs[0]; s.default_value = v; s.keyframe_insert('default_value', frame=f)
    if win is not None: W.state(f, night=win)
def season_mats(people=()):
    """Snow on every up-facing set surface (not under the porch roofs), orange in every leaf and grass material. people = object name starts that stay clean."""
    ms = set()
    for o in bpy.data.objects:
        if o.name.startswith(tuple(people)): continue
        ms |= {s.material for s in o.material_slots if s.material}
    for m in ms:
        nt = m.node_tree; N, L = nt.nodes, nt.links; p = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
        if not p or 'Porch' in m.name or 'Lamp' in m.name or m.name.startswith(('Snow', 'Blossom', 'Fall', 'Bowl')): continue
        def mt(op, a, b=None, c=None):
            n = N.new('ShaderNodeMath'); n.operation = op
            for i, x in enumerate((a, b, c)):
                if x is None: continue
                if isinstance(x, (int, float)): n.inputs[i].default_value = x
                else: L.new(x, n.inputs[i])
            return n.outputs[0]
        def mix(fac, a, b):
            n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L.new(fac, n.inputs[0])
            for i, x in ((6, a), (7, b)):
                if isinstance(x, tuple): n.inputs[i].default_value = x
                else: L.new(x, n.inputs[i])
            return n.outputs[2]
        ss = N.new('ShaderNodeGroup'); ss.node_tree = _grp(); ge = N.new('ShaderNodeNewGeometry'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'], sx.inputs[0]); ps = N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'], ps.inputs[0])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 3; L.new(ge.outputs['Position'], nz.inputs['Vector'])
        bi = p.inputs['Base Color']; base = bi.links[0].from_socket if bi.is_linked else tuple(bi.default_value); n = m.name
        if any(k in n for k in ('Leaf', 'Grass')): base = mix(ss.outputs['Aut'], base, (*B.lin('#ff8a1e' if 'Leaf' in n else '#c8b04a'), 1))
        up = mt('MULTIPLY', mt('SUBTRACT', sx.outputs['Z'], .25), 4.0); up.node.use_clamp = True
        gw = mt('MULTIPLY', mt('SUBTRACT', mt('MULTIPLY', ss.outputs['Win'], 1.45), mt('MULTIPLY', nz.outputs['Fac'], .9)), 4.0); gw.node.use_clamp = True
        ax = mt('ABSOLUTE', ps.outputs['X']); por = mt('MULTIPLY', mt('MULTIPLY', mt('GREATER_THAN', ax, 6.12), mt('LESS_THAN', ax, 8.3)), mt('LESS_THAN', ps.outputs['Z'], 3.3))   # dry under the porch roofs
        L.new(mix(mt('MULTIPLY', mt('MULTIPLY', up, gw), mt('SUBTRACT', 1.0, por)), base, (*B.lin('#f6f8ff'), 1)), bi)

# ------------------------------------------------------------------------------------------------ tree, air, ground things
def _k(o, f, s): o.scale = (s, s, s) if isinstance(s, (int, float)) else s; o.keyframe_insert('scale', frame=f)
def _clump(name, mat, core, r=.62, n=210, q=.13, seed=1):
    """Round tuft of little leaves over a soft core."""
    rn = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * .82); [setattr(v, 'co', v.co * (1 + .2 * noise.noise(v.co * 3))) for v in bm.verts]
    for f in bm.faces: f.material_index = 1
    for _ in range(n):
        d = Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized(); c = d * r * rn.uniform(.84, 1.12); a = d.orthogonal().normalized(); a.rotate(Matrix.Rotation(rn.uniform(0, 6.28), 3, d)); b = d.cross(a); d2 = d * .35; s = q * rn.uniform(.8, 1.3)
        vs = [bm.verts.new(c + a * x * s + b * y * s + d2 * z * s) for x, y, z in ((-1, 0, -.2), (-.3, .55, .3), (.6, .45, .3), (1.15, 0, 0), (.6, -.45, .3), (-.3, -.55, .3))]; f = bm.faces.new(vs); f.material_index = 0
    o = T.mesh_obj(name, bm, mat, False); o.data.materials.append(core); me = o.data; bpy.data.objects.remove(o); return me
def tree(loc, s=1.0, seed=4, aut=(27, 33), bare=(33, 37), snow=(35, 40), melt=(43, 46), bloom=(43, 48)):
    """Returns the branch tip points (world). Phases = (from, to) frames."""
    rn = random.Random(seed); root = B.empty('Tree', loc); root.scale = (s,) * 3; Bk = two('Bark8', '#8a5a3a', '#6a4028', 3, .9); Sn = M('SnowT', '#ffffff', .8); tips = []; caps = []
    def limb(a, d, ln, r, lv):
        d = d.normalized(); mid = a + d * ln * .5 + Vector((rn.uniform(-.1, .1), rn.uniform(-.1, .1), .05)) * ln; b = a + d * ln + Vector((0, 0, .10 * ln)); pts = [a, mid, b]; T.tube('br', pts, r, Bk).parent = root
        if lv > 0:
            c = T.tube('SnowBr', [q - a for q in pts], r * .8, Sn); c.location = a + Vector((0, 0, r * .75)); c.parent = root; caps.append(c)
        if lv >= 2: tips.append(b); (tips.append(mid) if rn.random() < .55 else None); return
        for i in range(4 if lv == 0 else 3):
            an = i * math.tau / (4 if lv == 0 else 3) + rn.uniform(-.4, .4) + lv; limb(b if i else mid.lerp(b, .7), Vector((math.cos(an), math.sin(an), rn.uniform(.45, .95))) * .9 + d * .35, ln * (.80 if lv == 0 else .62), r * .52, lv + 1)
    T.cyl('tr', .24, .17, 2.6, (0, 0, 1.3), Bk, seg=10).parent = root; limb(Vector((0, 0, 2.4)), Vector((.05, -.1, 1)), 1.75, .16, 0)
    G = [_clump(f'TreeL{i}', two('Leaf8a', '#3fae4a', '#8fd84a', 2, .8), two('Leaf8b', '#2f8a40', '#4fae48', 2, .9), seed=i) for i in range(2)]; P = [_clump(f'TreeP{i}', two('Blossom8a', '#ff9ac4', '#ffd8ea', 2, .8), M('Blossom8b', '#ffa8cc', .9), r=.55, n=230, q=.10, seed=9 + i) for i in range(2)]
    for i, t in enumerate(tips):
        o = put(G[i % 2], t, (rn.uniform(0, 6), rn.uniform(0, 6), rn.uniform(0, 6)), 1, root); g = rn.uniform(.95, 1.35); a = bare[0] + (bare[1] - bare[0]) * rn.random() * .6; _k(o, 1, g); _k(o, a, g); _k(o, a + 2.4, .001)
        o = put(P[i % 2], t, (rn.uniform(0, 6), rn.uniform(0, 6), rn.uniform(0, 6)), 1, root); a = bloom[0] + (bloom[1] - bloom[0]) * rn.random() * .6; _k(o, 1, .001); _k(o, a, .001); _k(o, a + 1.8, g * 1.1); _k(o, a + 3, g)
        c = T.sphere('SnowTip', .15, t + Vector((0, 0, .03)), Sn, (1.25, 1.2, .95), 10, 7); c.parent = root; caps.append(c)
    for c in caps:
        b = tuple(c.scale); a = snow[0] + rn.random() * 2; _k(c, 1, .001); _k(c, a, .001); _k(c, a + 3, b); _k(c, melt[0], b); _k(c, melt[1], .001)
    return [root.matrix_basis @ t for t in tips]
def air(kind, n, f0, f1, box, speed, wind=(0, 0), life=12, seed=1, src=None, floor=.03, size=1.0, clear=()):
    """Falling leaves / petals / snowflakes between f0 and f1: each lives `life` frames, sways and spins. src = start points (tree tips) or None = anywhere in box."""
    rn = random.Random(seed); ms = []
    if kind == 'snow': ms = [(lambda o: o.data)(T.sphere('SnowFl', .021, (0, 0, -50), M('SnowT', '#ffffff', .8), seg=7, ring=5))]
    else:
        for i, c in enumerate(('#ff8a24', '#ffb52e', '#e8502e') if kind == 'leaf' else ('#ffb0d0', '#ffd8ea')):
            bm = bmesh.new(); q = .095 if kind == 'leaf' else .06; bm.faces.new([bm.verts.new((x * q, y * q, z * q)) for x, y, z in ((-1.2, 0, 0), (-.3, .6, .25), (.6, .45, .25), (1.2, 0, 0), (.6, -.45, .25), (-.3, -.6, .25))]); o = T.mesh_obj('FallL', bm, M(f'Fall{kind}{i}', c, .8)); ms.append(o.data); bpy.data.objects.remove(o)
    for j in range(n):
        p = Vector(rn.choice(src)) + Vector((rn.uniform(-.6, .6), rn.uniform(-.6, .6), rn.uniform(-.4, .3))) if src else Vector([rn.uniform(box[i][0], box[i][1]) for i in range(3)])
        if any((p.xy - Vector(q).xy).length < 2.6 for q in clear): continue
        v = speed * rn.uniform(.8, 1.25); ph = rn.uniform(0, 6.28); g = size * rn.uniform(.75, 1.3); o = put(rn.choice(ms), p, (0, 0, 0), g); a = rn.uniform(f0, f1 - 2); rot = [rn.uniform(-.5, .5) for _ in range(3)]; e = min(f1 + 3, a + life); _k(o, 1, .001); _k(o, a - .5, .001); _k(o, a + .5, g); f = a; done = False; sw = .05 if kind == 'snow' else .22
        while f <= e and not done:
            t = f - a; q = p + Vector((wind[0] * t + sw * math.sin(ph + t * .7), wind[1] * t + sw * math.cos(ph * 2 + t * .6), -v * t))
            if q.z < floor: q.z = floor; done = True
            o.location = q; o.rotation_euler = [ph + r * t * (0 if done else 1) for r in rot]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); f += 1.5
        _k(o, max(f - 1.5, a + 1), g if not done else (g, g, g)); _k(o, max(f - 1.5, a + 1) + 1.5, .001)
def lay(kind, spots, f0, f1, g0, g1, seed=2):
    """Leaves or petals lying around: grow f0..f1, gone g0..g1."""
    rn = random.Random(seed); ms = [m for m in bpy.data.meshes if m.name.startswith('FallL') and m.materials and m.materials[0].name.startswith('Fall' + kind)]
    for p in spots:
        g = rn.uniform(.8, 1.25); o = put(rn.choice(ms), p, (rn.uniform(-.3, .3), rn.uniform(-.3, .3), rn.uniform(0, 6.28)), g); a = rn.uniform(f0, f1); _k(o, 1, .001); _k(o, a, .001); _k(o, a + 1.5, g)
        if g0: b = rn.uniform(g0, g1); _k(o, b, g); _k(o, b + 1.5, .001)
def drift(name, size, loc, rot=(0, 0, 0), f0=35, f1=40, g0=43, g1=46, parent=None, soft=.4):
    """Thick soft snow on something: grows up from its bottom, melts down again."""
    Sn = M('SnowT', '#ffffff', .8); e = B.empty(name + 'e', loc, parent, tuple(rad(a) for a in rot)); B.rbox(name, size, (0, 0, size[2] / 2), Sn, e, min(size) * soft); _k(e, 1, .001); _k(e, f0 - .1, .001); _k(e, f0, (.9, .9, .02)); _k(e, f1, 1); _k(e, g0, 1); _k(e, g1, (.92, .92, .02)); _k(e, g1 + .1, .001); return e
def mound(name, r, loc, f0=35, f1=40, g0=43, g1=46):
    """Soft snow heap r = (x, y, height) that grows and melts."""
    e = B.empty(name + 'e', loc); Sn = M('SnowT', '#ffffff', .8); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    for v in bm.verts: v.co *= 1 + .16 * noise.noise(v.co * 1.7 + Vector(loc))
    o = T.mesh_obj(name, bm, Sn, True); o.scale = r; o.parent = e
    for f, k in ((1, .001), (f0 - .1, .001), (f0, .05), (f1, 1), (g0, 1), (g1, .05), (g1 + .1, .001)): _k(e, f, (.8 + .2 * k, .8 + .2 * k, k) if k > .01 else .001)
def hopscotch(x, y, rz=0, s=.42):
    """Chalk squares with numbers on the road, going +Y."""
    import blocky_town as BT
    e = B.empty('Hop', (x, y, .012), None, (0, 0, rad(rz)))
    for f, z in ((1, .012), (37, .012), (39.5, -.02), (42.5, -.02), (44, .012)): e.location.z = z; e.keyframe_insert('location', frame=f)
    e.location.z = .012; cs = ['#fff6e0', '#ffd0dc', '#ffe48a', '#b8f0ff']
    for i, (u, v) in enumerate(((0, 0), (0, 1), (-.5, 2), (.5, 2), (0, 3), (-.5, 4), (.5, 4), (0, 5))):
        m = M(f'Chalk{i % 4}', cs[i % 4], .95)
        for a, b, w, h in ((0, -.47, .94, .05), (0, .47, .94, .05), (-.47, 0, .05, .94), (.47, 0, .05, .94)): T.box('ho', (w * s, h * s, .004), ((u + a) * s, (v + b) * s, 0), m).parent = e
        o = BT.text('hn', str(i + 1), (u * s, v * s, 0), (0, 0, 0), .62 * s, m, e, .002)
def bush(loc, s=1.0, k=0):
    """Leafy bush (goes orange and white with the seasons)."""
    me = bpy.data.meshes.get('TreeL%d' % (k % 2)); [put(me, Vector(loc) + Vector(q) * s, (k, k * 2, k * 3 + i), s * g) for i, (q, g) in enumerate((((0, 0, .3), .75), ((.1, .35, .22), .55), ((-.05, -.35, .24), .6)))]
def bowl(loc, s=1.0, rz=0):
    """Biscuit's empty dinner bowl: red with a cream bone on the side (local -Y)."""
    R, C = M('BowlR', W.RED, .3), M('BowlC', '#fff0d4', .5); e = B.empty('Bowl', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3
    for o in [T.cyl('b1', .17, .13, .11, (0, 0, .055), R, seg=28), T.cyl('b2', .175, .175, .02, (0, 0, .112), R, seg=28), T.cyl('b3', .135, .135, .012, (0, 0, .118), M('BowlIn', '#a81f2c', .5), seg=28), T.box('bn', (.09, .02, .028), (0, -.152, .06), C, rot=(rad(-18), 0, 0))] + [T.sphere('bk', .023, (x, -.152, z), C, (1, .6, 1), 8, 6) for x in (-.045, .045) for z in (.045, .075)]: o.parent = e
    return e
def flowers(spots, f0, f1, seed=3, cols=('#ff4f7a', '#ffd23f', '#ff8a3a', '#b070ff'), h=.42, gone=None, start=False):
    """Tulips that grow out of the ground f0..f1. start = already there at frame 1; gone = (from, to) wither away."""
    rn = random.Random(seed); G = M('SnowStem', '#4fb84a', .8)
    def mk(c):
        P = M('SnowPet' + c, c, .5); return [T.cyl('s', .014, .012, h, (0, 0, h / 2), G, seg=6), T.sphere('t', .06, (0, 0, h + .04), P, (1, 1, 1.25), 10, 7)] + [T.sphere('p', .04, (.035 * math.cos(q), .035 * math.sin(q), h + .085), P, (1, 1, 1.5), 7, 5) for q in (0, 2.1, 4.2)] + [T.sphere('l', .05, (x, 0, h * .33), G, (.35, .8, 3.0), 7, 5) for x in (-.04, .04)]
    for i, p in enumerate(spots):
        c = cols[i % len(cols)]; o = put(W._once(f'P_tul{c}{h}', lambda: mk(c)), p, (rn.uniform(-.15, .15), rn.uniform(-.15, .15), rn.uniform(0, 6)), 1); g = rn.uniform(.8, 1.2); a = rn.uniform(f0, f1)
        if start: _k(o, 1, g)
        else: _k(o, 1, .001); _k(o, a, .001); _k(o, a + 2, (g * .9, g * .9, g * 1.15)); _k(o, a + 3.2, g)
        if gone: b = rn.uniform(*gone); _k(o, b, g); _k(o, b + 2, .001)
def pumpkin(loc, s=1.0, f0=28, g0=36):
    O, G = two('SnowPump', '#ff8a24', '#f07016', 3, .6), M('SnowStem', '#4fb84a', .8); e = B.empty('Pump', loc)
    for q in range(8): T.sphere('pu', .12, (.085 * math.cos(q * math.pi / 4), .085 * math.sin(q * math.pi / 4), .12), O, (1, 1, 1.05), 12, 8).parent = e
    T.cyl('ps', .022, .015, .09, (0, 0, .27), G, seg=7).parent = e; _k(e, 1, .001); _k(e, f0, .001); _k(e, f0 + 2.4, s * 1.1); _k(e, f0 + 3.6, s); _k(e, g0, s); _k(e, g0 + 2.4, .001)

# ------------------------------------------------------------------------------------------------ poses
def arm_solve(c, side, target, bend=(10, 140), low=.12, n=700, seed=1, tw=(-20, 95), out=(-40, 80), fw=(-30, 175), prev=None):
    """Arm angles (fwd, out, twist), bend that bring the hand centre to `target` (world), with the body as posed now. low = how much a low elbow is preferred. Pure maths, fast."""
    from mathutils import Euler
    bpy.context.view_layer.update(); U = c.U * c.root.scale.x; sx = 1 if side == 'L' else -1; Pm = c.pelvis.matrix_world.to_3x3().normalized(); S0 = c.sh[side].matrix_world.translation.copy(); t = (Pm.inverted() @ (Vector(target) - S0)) / U; dn = Pm.inverted() @ Vector((0, 0, 1)); rn = random.Random(seed); bx = (fw, out, tw, bend)
    def cost(v):
        R_ = Euler((rad(-v[0]), rad(-sx * v[1]), rad(sx * v[2]))).to_matrix(); e = R_ @ Vector((0, 0, -.75)); h = e + R_ @ (Matrix.Rotation(rad(-v[3]), 3, 'X') @ Vector((0, 0, -.9))); return (h - t).length + low * .1 * (e.dot(dn) + .75) + .0002 * (abs(v[1]) + abs(v[2]))
    best = (cost(prev), list(prev)) if prev else min(((cost(v), v) for v in ([rn.uniform(*b) for b in bx] for _ in range(n))), key=lambda q: q[0]); st = 18.0
    while st > .3:
        got = False
        for i in range(4):
            for s_ in (-1, 1):
                v = list(best[1]); v[i] = max(bx[i][0], min(bx[i][1], v[i] + s_ * st)); k = cost(v)
                if k < best[0] - 1e-6: best = (k, v); got = True
        if not got: st *= .6
    v = best[1]; return tuple(v[:3]), v[3], best[0] * U
_CH = {}
def chin(c, lean=26, head=(6, 0, 0), sit=None, dx=.44, dy=-.60, dz=-.68):
    """Pose: sitting, elbows out front, both hands under the chin (solved for this head / lean)."""
    kw = dict(ll=(90 + lean, 7), rl=(90 + lean, 7), lk=90, rk=90, body=(lean, 0, 0)); kw.update(sit or {}); c.pose(head=head, **kw); bpy.context.view_layer.update(); U = c.U; bz = dict(fw=(10, 105), out=(-40, 45), tw=(-10, 70))
    l, lb, m1 = arm_solve(c, 'L', c.neck.matrix_world @ Vector((dx * U, dy * U, dz * U)), low=.6, prev=_CH.get(c.name), **bz); _CH[c.name] = (*l, lb); r, rb, m2 = arm_solve(c, 'R', c.neck.matrix_world @ Vector((-dx * U, dy * U, dz * U)), low=.6, prev=(*l, lb), **bz); print('chin', l, lb, round(m1, 3), round(m2, 3))
    return dict(kw, la=l, ra=r, le=lb, re=rb, head=head)
def low_z(c, sides='LR'):
    """Lowest world z of these legs' boxes."""
    bpy.context.view_layer.update(); z = 1e9
    for sd in sides:
        for o in [q for q in c.kn[sd].children if q.type == 'MESH' and any(k in q.name for k in ('lleg', 'shoe', 'sk'))]: z = min(z, min((o.matrix_world @ Vector(v)).z for v in o.bound_box))
    return z
def crouch(c, f, loc, rz, k=1.0, lean=8, expr=None, **over):
    """k = 0 standing .. 1 down low: right knee on the ground, sitting on that heel, left foot flat in front, left knee up. Ground = loc z."""
    d = dict(ll=(97 * k + lean, 4), lk=97 * k, rl=(66 * k + lean, 4), rk=170 * k, body=(lean, 0, 0)); d.update(over); c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.pose(**d); dz = loc[2] - low_z(c, 'R')
    lo, hi = 0.0, 130.0                                                    # left thigh angle with an upright shin, so that this foot stands on the ground too
    for _ in range(14):
        a = (lo + hi) / 2; d.update(ll=(a + lean, 4), lk=a); c.pose(**d); lo, hi = (lo, a) if low_z(c, 'L') + dz > loc[2] else (a, hi)
    c.pelvis.location.z += dz
    if f is not None: c.key(f)
    if expr: c.face(f, expr)

def trot(d, f0, f1, a, b, period=6.0, jaw=16, amp=26):
    """Dog trot (diagonal legs together), the lowest paw always on the ground."""
    a, b = Vector(a), Vector(b); v = b - a; rz = math.degrees(math.atan2(v.x, -v.y)); f = f0; s = math.sin; c = math.cos
    while f <= f1 + 1e-6:
        ph = (f - f0) / period * math.tau; d._at(a.lerp(b, (f - f0) / (f1 - f0)), rz)
        d.pose((amp * s(ph), -amp * s(ph), -amp * s(ph), amp * s(ph)), (42 * max(0, c(ph)), 42 * max(0, -c(ph)), 42 * max(0, -c(ph)), 42 * max(0, c(ph))), (0, 0, 0), 0, (0, 0, 0), (10 + 3 * s(2 * ph), 0, 0), (8 + 8 * s(2 * ph), 8 + 8 * s(2 * ph)), jaw); d.key(f); Q5.paws(d, f, .015 * abs(s(ph))); f += .5
def grounded(d):
    """From now on every d.stand / d.sit key of this dog puts its lowest paw on the ground."""
    for n in ('stand', 'sit'):
        def wrap(f, *a, _o=getattr(d, n), **k): _o(f, *a, **k); Q5.paws(d, f)
        setattr(d, n, wrap)

def render(s, mode, KEYF, file):
    """A.render_block, plus several stills from one build: mode '3,7,a'."""
    import os
    for m in mode.split(',') if mode != 'anim' else [mode]:
        if '.' in m:                                                      # odd half frames (what the 24 fps film shows between keys)
            s.frame_set(int(float(m)), subframe=float(m) % 1); D = os.path.dirname(os.path.dirname(os.path.abspath(file))); T.render(os.path.join(D, 'renders', 'tmp', f'shot{os.path.basename(file)[4:6]}-f{m}.jpg')); continue
        A.render_block(s, m, KEYF, file)
