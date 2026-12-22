"""Helpers for shots 02-04 (agent q1).   import kit_q1 as K
cam_keys (one eased path every 2 frames), ease/ramp, follow (key a prop from a function of the frame), fall (gravity drop), crab / gull / shovel / chalice / bucket / rope post props,
flat_rim (gz without the 7 m sag before the shelf edge, with a low sand lip that hides the drop), far_shelf (endless seabed for shot 4), rim_mist, dust.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import world as W, blocky_act as A
from world import T, B, BT, M, sm, two, put, join, rad

def lerp(a, b, t): return a + (b - a) * t
def ramp(f, a, b): return sm(a, b, f)

def soft(t, k=.18):
    """0..1 -> 0..1 at constant speed with eased ends (k = share of the time spent easing each side)."""
    t = max(0.0, min(1.0, t)); v = 1 / (1 - k)
    if t < k: return v * t * t / (2 * k)
    if t > 1 - k: return 1 - v * (1 - t) ** 2 / (2 * k)
    return v * (t - k / 2)

def cam_keys(cam, path, frames):
    for f in list(range(1, frames + 1, 2)) + ([frames] if frames % 2 == 0 else []):
        loc, tgt, le = path(f); T.cam_key(cam, f, loc, tgt, lens=le)

def lane(path, frames, pad=1.4):
    """Clear circles under the camera path, for W.reef(clear=...)."""
    out = []
    for k in range(frames * 2):
        q = path(1 + k * .5)[0]; h = q.z - W.gz(q.x, max(q.y, W.edge_y(q.x)))
        if h < 7: out.append((q.x, q.y, pad))
    return out[::2]

def follow(o, fn, f0, f1, step=1):
    """Key o from fn(f) -> (loc, rot, scale|None) at every step frame, linear."""
    f = f0
    while f <= f1:
        loc, rot, sc = fn(f); o.location = loc; o.rotation_euler = rot; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        if sc is not None: o.scale = (sc,) * 3; o.keyframe_insert('scale', frame=f)
        f += step
    A.linear([o]); return o

def hand_at(c, side, f):
    bpy.context.scene.frame_set(int(f), subframe=f - int(f)); return c.hand_world(side)

# ---------------------------------------------------------------- ground variants (monkeypatch W only inside one shot script)
_gz = W.gz
def flat_rim(lip=.55):
    def gz(x, y):
        z = _gz(x, y)
        if y < -40: d = y - W.edge_y(x); z += 7.0 * sm(16, 0, d) + lip * math.exp(-((d - 3.2) / 3.0) ** 2)
        return z
    W.gz = gz

def far_shelf(y_end=-1400):
    """No shelf edge near: endless seabed, colour bands spread over the whole width."""
    W.edge_y = lambda x: y_end
    m = W.seabed_mat()
    for n in m.node_tree.nodes:
        if n.type == 'MAP_RANGE' and abs(n.inputs['From Min'].default_value + 175) < 1: return n

# ---------------------------------------------------------------- props
def crab(name, s=1.0, c='#ff4b3a'):
    """Dog-sized toy crab, walks sideways along local X, front -Y. Legs in W.H[name] (6 empties to wiggle), claws W.H[name+'_c']."""
    e = B.empty(name); m, d, k = two(f'Crab{c}', c, '#ff8a5a', 3., .4), M('CrabD', '#c72f2a', .5), M('FaceInk', '#1b1714', .35)
    T.sphere(name + 'b', .34, (0, 0, .34), m, (1.25, .85, .62), seg=20, ring=14).parent = e; T.sphere(name + 'u', .30, (0, 0, .24), M('CrabU', '#ffd9a8', .6), (1.15, .8, .5), seg=16, ring=10).parent = e
    for sx in (-1, 1):
        T.cyl(f'{name}s{sx}', .03, .03, .2, (sx * .12, -.2, .62), m, seg=8).parent = e; T.sphere(f'{name}w{sx}', .085, (sx * .12, -.21, .74), M('LgWhite', '#fdfdfb', .5), seg=12, ring=8).parent = e; T.sphere(f'{name}p{sx}', .045, (sx * .12, -.275, .75), k, seg=10, ring=8).parent = e
        for y in (-.1, .06, .2):
            q = B.empty(f'{name}l{sx}{y}', (sx * .34, y, .32), e); T.tube(f'{name}lt{sx}{y}', [(0, 0, 0), (sx * .22, 0, .12), (sx * .40, 0, -.30)], .038, d, q); W.H.setdefault(name, []).append(q)
        c_ = B.empty(f'{name}c{sx}', (sx * .34, -.2, .36), e); T.tube(f'{name}ca{sx}', [(0, 0, 0), (sx * .2, -.12, .1), (sx * .22, -.3, .22)], .05, d, c_); T.sphere(f'{name}cb{sx}', .15, (sx * .22, -.38, .30), m, (.8, 1.1, .75), seg=14, ring=10).parent = c_
        for z in (-1, 1): q = T.cyl(f'{name}cc{sx}{z}', .07, .01, .24, (sx * .22, -.56, .30 + z * .07), m, seg=8, rot=(rad(90 + z * 14), 0, 0)); q.parent = c_
        W.H.setdefault(name + '_c', []).append(c_)
    e.scale = (s,) * 3; return e

def crab_walk(name, f0, f1, amp=22, per=3):
    for i, q in enumerate(W.H[name]):
        f, k = f0, i
        while f <= f1:
            q.rotation_euler = (0, rad(amp * (1 if k % 2 else -1)), 0); q.keyframe_insert('rotation_euler', frame=f); f += per; k += 1

def gull(name, s=1.0):
    """White gull gliding toward -Y; wings W.H[name] (two empties, rotate y)."""
    e = B.empty(name); w, g, o = M('GullW', '#ffffff', .6), M('GullG', '#8fa3b8', .6), M('GullB', '#ffb02e', .5); T.sphere(name + 'b', .22, (0, 0, 0), w, (.75, 2.0, .75), seg=14, ring=10).parent = e; T.sphere(name + 'h', .14, (0, -.46, .08), w, seg=12, ring=8).parent = e; T.cyl(name + 'k', .045, .005, .18, (0, -.66, .06), o, seg=8, rot=(rad(90), 0, 0)).parent = e
    T.tri_obj(name + 't', [(-.05, .38, 0), (.05, .38, 0), (.16, .66, 0), (-.16, .66, 0)], [(0, 1, 2, 3)], w, e, solid=.02)
    for sx in (-1, 1):
        q = B.empty(f'{name}w{sx}', (sx * .1, 0, .06), e); T.tri_obj(f'{name}wa{sx}', [(0, -.2, 0), (sx * .7, -.26, .12), (sx * .7, .1, .12), (0, .2, 0)], [(0, 1, 2, 3)], w, q, solid=.03); T.tri_obj(f'{name}wt{sx}', [(sx * .7, -.26, .12), (sx * 1.35, .06, .04), (sx * .7, .1, .12)], [(0, 1, 2)], g, q, solid=.03); W.H.setdefault(name, []).append(q)
    e.scale = (s,) * 3; return e

def fly(name, e, pts, f0, f1, flap=5, amp=24):
    """Glide e through the points at constant speed with slow wing beats, nose along the path."""
    n = len(pts) - 1; pts = [Vector(p) for p in pts]
    for f in range(f0, f1 + 1, 3):
        t = (f - f0) / (f1 - f0) * n; i = min(n - 1, int(t)); p = pts[i].lerp(pts[i + 1], t - i); d = pts[i + 1] - pts[i]; e.location = p; e.rotation_euler = (0, rad(-10), math.atan2(d.x, -d.y)); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
    f, k = f0, 0
    while f <= f1 + flap:
        for sx, q in zip((-1, 1), W.H[name]): q.rotation_euler = (0, rad(-sx * (amp if k % 2 else -amp * .5)), 0); q.keyframe_insert('rotation_euler', frame=f)
        f += flap; k += 1

def bucket(name, c='#ff4b4b', s=1.0):
    """Kid's bucket, base at z 0, mouth up, with a white handle; hollow (dark inside)."""
    e = B.empty(name); bm = bmesh.new(); n = 24; R = [(.10, 0), (.15, .24), (.165, .24), (.165, .215), (.152, .215)]; rows = [[bm.verts.new((math.cos(k * math.tau / n) * r, math.sin(k * math.tau / n) * r, z)) for k in range(n)] for r, z in ((.10, 0), (.150, .215), (.165, .215), (.165, .24), (.142, .24), (.094, .015))]
    for a, b in zip(rows, rows[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])).material_index = 1 if a is rows[4] else 0
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]).material_index = 1; o = T.mesh_obj(name + 'o', bm, M(f'Bkt{c}', c, .35)); o.data.materials.append(M(f'BktI{c}', '#a8262c', .6)); o.parent = e
    for k in range(0, 24, 4): q = T.sphere(f'{name}d{k}', .022, (math.cos(k * math.tau / 24) * .128, math.sin(k * math.tau / 24) * .128, .11), M('BktY', '#ffe04a', .4), seg=10, ring=6); q.parent = e
    T.tube(name + 'h', [(math.cos(a) * .155, 0, .23 + math.sin(a) * .16) for a in [math.pi * k / 12 for k in range(13)]], .010, M('PoleW', '#ffffff'), e); e.scale = (s,) * 3; return e

def shovel(name, c='#2f7fe0', L=1.15):
    """Digging shovel along local Z: grip at the top (z = L), blade tip at z 0 (blade faces -Y)."""
    e = B.empty(name); wd, m = M('ShovW', '#d9974f', .7), M(f'Shov{c}', c, .35); T.cyl(name + 's', .022, .022, L - .25, (0, 0, .25 + (L - .25) / 2), wd, seg=8).parent = e; T.cyl(name + 'g', .024, .024, .2, (0, 0, L), wd, seg=8, rot=(0, rad(90), 0)).parent = e
    bm = bmesh.new(); pts = [(-.12, .02, .32), (.12, .02, .32), (.125, -.01, .12), (.05, -.03, 0), (-.05, -.03, 0), (-.125, -.01, .12)]; bm.faces.new([bm.verts.new(p) for p in pts]); o = T.mesh_obj(name + 'b', bm, m); o.modifiers.new('s', 'SOLIDIFY').thickness = .025; o.parent = e; return e

def chalice(name, s=1.0):
    e = B.empty(name); g = M('Gold', '#ffbf1f', .3, emit=.28); T.cyl(name + 'b', .11, .04, .05, (0, 0, .025), g, seg=18).parent = e; T.cyl(name + 's', .03, .03, .16, (0, 0, .12), g, seg=12).parent = e; T.cyl(name + 'c', .06, .12, .18, (0, 0, .28), g, seg=18).parent = e; T.sphere(name + 'k', .05, (0, 0, .13), g, seg=12, ring=8).parent = e
    for k in range(6): a = k * math.tau / 6; T.sphere(f'{name}g{k}', .024, (math.cos(a) * .10, math.sin(a) * .10, .29), M(f'Gem{k % 4}', ['#ff3d5a', '#2fd9ff', '#5dff8a', '#c46bff'][k % 4], .1, emit=.25), seg=8, ring=6).parent = e
    e.scale = (s,) * 3; return e

def shell(name, s=1.0, c='#ff9ac0'):
    """Small ribbed scallop shell lying flat."""
    bm = bmesh.new(); n = 18; c0 = bm.verts.new((0, .5, .06)); r = [bm.verts.new((math.sin(a) * .62 * (1 + .05 * (k % 2)), .5 - math.cos(a) * -.0 - (.95 * math.cos(a * .72)), .05 + .10 * (k % 2))) for k, a in enumerate([rad(-88 + 176 * i / n) for i in range(n + 1)])]; t = bm.verts.new((0, .1, .30))
    for a, b in zip(r, r[1:]): bm.faces.new((a, b, t))
    bm.faces.new((c0, r[0], t)); bm.faces.new((r[-1], c0, t)); o = T.mesh_obj(name, bm, two('ShellP', c, '#fff0e0', 5., .4)); o.modifiers.new('s', 'SOLIDIFY').thickness = .05; o.scale = (s,) * 3; return o

def spurt(name, pt, f, n=9, reach=.8, up=1.0, size=.06, seed=1, c='#f0c98a', life=6, d=(0, 0)):
    """Sand clods thrown up from pt at frame f (dig, kick), arcing down again."""
    r = random.Random(seed); m = two('Clod' + c, c, '#c98f5a', 6., .9); p0 = Vector(pt)
    for k in range(n):
        o = T.sphere(f'{name}{k}', size * r.uniform(.6, 1.4), p0, m, seg=7, ring=5); a = r.uniform(0, 6.28); v = Vector((math.cos(a) * r.uniform(.2, 1) + d[0], math.sin(a) * r.uniform(.2, 1) + d[1], 0)) * reach; h = up * r.uniform(.5, 1.1)
        for ff, t in ((1, 0), (f - .01, 0), (f, .02), (f + life * .25, .3), (f + life * .5, .55), (f + life * .8, .85), (f + life, 1.0)):
            if ff < 1: continue
            o.location = p0 + v * t + Vector((0, 0, 4 * h * t * (1 - t) - .05)); o.scale = (.001,) * 3 if t in (0, 1.0) else (1, 1, 1); o.keyframe_insert('location', frame=ff); o.keyframe_insert('scale', frame=ff)

def wisps(name, spots, drift=6, frames=50):
    """Flat cloud wisps floating INSIDE the drop: the clearest cue that we look down a very long way."""
    for i, (x, y, z, s) in enumerate(spots):
        e = B.cloud(f'{name}{i}', (x, y, z), s, seed=i * 5 + 2, n=9); e.scale = (1, 1, .55); e.keyframe_insert('location', frame=1); e.location.x += drift; e.keyframe_insert('location', frame=frames)

def side_sun(azim=-85, elev=42, energy=4.0, amb=.95):
    """Morning sun from the side: when the camera looks out to sea (south) the stock sun only lights the far sides."""
    if W.H.get('sun'): bpy.data.objects.remove(W.H['sun'])
    hz = list(T.HAZE); W.H['sun'] = B.sunny(elev=elev, azim=azim, energy=energy, top='#2f7fd6', mid='#6fb4ee', horizon='#cfe9fb', amb=amb, sun_color=(1.0, 0.92, 0.78), amb_color='#9cc6f2'); T.HAZE[:] = hz

def far_wall(mat, dist=1500, y0=-168, top=-75, half=2600, seed=0.0):
    """The other side of the empty ocean: a hazy terraced rainbow range that closes the horizon (a bare floor plane there reads as blue water)."""
    from world import _wall, _terr, n2
    def f(u, h):
        tp = top + 70 * n2(u, seed, 330., 6.) + 34 * n2(u, seed, 90., 3.); o = .16 * h + _terr(h + 9 * n2(u, seed, 120., 3.), 150, 34) + sm(0, 60, h) * (120 * abs(n2(u, h * .2, 260., 1. + seed)) + 34 * n2(u, h, 70., 2.) + 12 * n2(u, h, 26., 7.)); return (u, y0 - dist + o - 160 * (u / half) ** 2 * -1.5, tp - h)
    def cap(u, h): p = f(u, 0); return (u, p[1] - h, p[2] + 24 * n2(u, h, 90., 5.) * sm(0, 60, h) - .10 * h)
    us = [-half + 26 * k for k in range(int(2 * half / 26) + 1)]; _wall('FarW', f, us[::-1], [0, 6, 14] + [24 + 14 * k for k in range(90)], mat); _wall('FarC', cap, us, [30 * k for k in range(24)], mat)

def ledge_fn():
    """hit(x, y) -> (point, normal) of the cliff's topmost ledge there (own BVH, no scene refresh)."""
    from mathutils.bvhtree import BVHTree
    me = W.H['cliff'].data; bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    return lambda x, y: bvh.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))[:2]

def crisp_sand(near=30.0):
    """Extra close-up detail on the seabed material (fades out by `near` m from the lens): painted ripple lines, small coloured pebbles, grain. Call after W.terrain()."""
    m = W.seabed_mat(); nt = m.node_tree; N, L = nt.nodes, nt.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); src = p.inputs['Base Color'].links[0].from_socket
    if 'q1crisp' in N: return
    g = N.new('ShaderNodeNewGeometry'); g.name = 'q1crisp'; cd = N.new('ShaderNodeCameraData')
    def mr(v, a, b, lo=0., hi=1.):
        r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L.new(v, r.inputs['Value'])
        for k, x in (('From Min', a), ('From Max', b), ('To Min', lo), ('To Max', hi)): r.inputs[k].default_value = x
        return r.outputs[0]
    def mul(a, b):
        n = N.new('ShaderNodeMath'); n.operation = 'MULTIPLY'
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L.new(x, n.inputs[k])
        return n.outputs[0]
    def mix(f, a, b, mode='MIX'):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; L.new(f, x.inputs['Factor'])
        for i, c in ((6, a), (7, b)):
            if isinstance(c, str): x.inputs[i].default_value = (*B.lin(c), 1)
            else: L.new(c, x.inputs[i])
        return x.outputs[2]
    fade = mr(cd.outputs['View Distance'], near, near * .35)
    w = N.new('ShaderNodeTexWave'); w.bands_direction = 'Y'; w.inputs['Scale'].default_value = 1.55; w.inputs['Distortion'].default_value = 6.0; w.inputs['Detail'].default_value = 2.0; w.inputs['Detail Scale'].default_value = .5; L.new(g.outputs['Position'], w.inputs['Vector'])
    c = mix(mul(mr(w.outputs['Fac'], .42, .08), mul(fade, .34)), src, '#8a4a5c'); c = mix(mul(mr(w.outputs['Fac'], .72, .95), mul(fade, .30)), c, '#fff0cf')
    for sc, th, var in ((5.5, .13, '#ffe9d6'), (13.0, .16, '#7a4f78')):
        v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; L.new(g.outputs['Position'], v.inputs['Vector']); sp = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sp.inputs[0])
        f = mul(mul(mr(v.outputs['Distance'], th, th * .75), mr(sp.outputs[0], .55, .57)), fade); half = N.new('ShaderNodeValue'); half.outputs[0].default_value = .5; c = mix(f, c, mix(half.outputs[0], v.outputs['Color'], var))
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 26.; n.inputs['Detail'].default_value = 3.; L.new(g.outputs['Position'], n.inputs['Vector']); c = mix(mul(mr(n.outputs['Fac'], .56, .70), mul(fade, .35)), c, '#fff3da'); c = mix(mul(mr(n.outputs['Fac'], .44, .32), mul(fade, .30)), c, '#84485a')
    L.new(c, p.inputs['Base Color'])

def sheer_cliff(**kw):
    """W.cliff() with narrower terraces and flatter bulges, so that a camera ON the rim sees past the first ledge into the deep (the stock 15 m steps + 9 m bulges hide it)."""
    t0, n0 = W._terr, W.n2
    W._terr = lambda h, step=118.0, w=15.0: t0(h, step, w * .40 if step == 118.0 else w)
    W.n2 = lambda x, y, s_, k=0.0: n0(x, y, s_, k) * ({24.0: .25, 62.0: .55}.get(s_, 1.0) if k in (1.0, 2.0) else 1.0)
    try: return W.cliff(**kw)
    finally: W._terr, W.n2 = t0, n0

def walk(c, f0, f1, pos, rot=None, per=8, expr=None, over=None, run=False):
    """Walk or run along pos(f) -> (x, y): feet solved onto W.gz at every key, leg swing taken from the real speed (no sliding feet). rot(f) degrees, default = along the path."""
    q = per / 4; n = int(round((f1 - f0) / q)); last = None
    for i in range(n + 1):
        f = f0 + i * q; a, b = Vector(pos(max(f0, f - .5))), Vector(pos(min(f1, f + .5))); v = (b - a).length; ph = i % 4; s = [1, 0, -1, 0][ph]
        if rot: rz = rot(f)
        else:
            rz = last if v < 1e-4 else math.degrees(math.atan2(b.x - a.x, -(b.y - a.y))); rz = rz if last is None else last + ((rz - last + 180) % 360 - 180)
        last = rz; am = min(58 if run else 40, math.degrees(math.asin(min(.85, v * per / 2 / (4 * c.U))))); kn = 80 if run else 48; ar = am * (1.0 if run else .85); el = 80 if run else 18; x, y = pos(f)
        d = dict(la=(-s * ar, 8), ra=(s * ar, 8), le=el, re=el, ll=(s * am, 0), rl=(-s * am, 0), lk=kn * (.18 if s > 0 else (.55 if s < 0 else (.9 if ph == 3 else .12))), rk=kn * (.18 if s < 0 else (.55 if s > 0 else (.9 if ph == 1 else .12))), body=(12 if run else 3, s * 5, 0), head=(-4 if run else -1, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        A.plant(c, f, (x, y, W.gz(x, y)), rz, 'stand', None, **d)
    if expr: c.face(f0, expr)
    return c

def at(c, f, x, y, rz, pose, e=None, **k): return A.plant(c, f, (x, y, W.gz(x, y)), rz, pose, e, **k)

def to_col(root, name):
    """Move a built prop (empty + children) into a hidden collection so that it can be stamped cheaply with stamp()."""
    col = bpy.data.collections.new(name)
    for o in [root] + list(root.children_recursive):
        for u in list(o.users_collection): u.objects.unlink(o)
        col.objects.link(o)
    return col

def stamp(col, loc, rot=(0, 0, 0), s=1.0):
    e = bpy.data.objects.new(col.name + 'i', None); e.instance_type = 'COLLECTION'; e.instance_collection = col; e.location = loc; e.rotation_euler = rot; e.scale = (s,) * 3; T.link(e); return e

def coins(name, pt, f, n=16, seed=2):
    """Gold coins jump out of the chest at frame f and rain back."""
    r = random.Random(seed); go = M('Gold', '#ffbf1f', .3, emit=.28); p0 = Vector(pt)
    for k in range(n):
        o = T.cyl(f'{name}{k}', .075, .075, .025, p0, go, seg=12); a = r.uniform(0, 6.28); d = r.uniform(.15, .75); h = r.uniform(.5, 1.1); f0 = f + r.uniform(0, 1.5); sp = r.uniform(4, 9)
        for ff, t in ((1, 0), (f0 - .01, 0), (f0, .02), (f0 + 2, .28), (f0 + 4, .55), (f0 + 6, .82), (f0 + 7.4, 1.0)):
            o.location = p0 + Vector((math.cos(a) * d * t, math.sin(a) * d * t, 4 * h * t * (1 - t) - .55 * t)); o.rotation_euler = (sp * t, sp * .6 * t, 0); o.scale = (.001,) * 3 if t in (0, 1.0) else (1, 1, 1)
            for ch in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(ch, frame=ff)

def deep_glow(cam_pose, n=90, top=-330, seed=3, size=.0032):
    """Glowing sea gardens exactly where the lens looks into the dark: rays from the final camera pose (loc, look, lens) onto cliff, spires and floor; hits deeper than `top` get a small cluster of glowing dots."""
    from mathutils.bvhtree import BVHTree
    loc, look, le = cam_pose; loc = Vector(loc); M_ = (Vector(look) - loc).to_track_quat('-Z', 'Y').to_matrix(); trees = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.endswith('top') and o.name.startswith(('Cliff', 'Spire', 'AbyssFloor')): trees.append(BVHTree.FromPolygons([o.matrix_basis @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]))
    r = random.Random(seed); k = t = 0
    while k < n and t < n * 40:
        t += 1; u, v = r.uniform(-.5, .5), r.uniform(-.5, .5); d = (M_ @ Vector((u * 36 * 9 / 16 / le, v * 36 / le, -1))).normalized(); best = None
        for b in trees:
            h = b.ray_cast(loc, d)
            if h[0] and (best is None or h[3] < best[3]): best = h
        if not best or best[0].z > top or r.random() > .25 + .75 * sm(top, top - 450, best[0].z): continue
        c = ['#5ff5ff', '#ff6bd6', '#9dff7a', '#ffd76b'][r.randrange(4)]; R = best[3] * size
        for j in range(r.choice((1, 3, 5))): T.sphere(f'dgl{k}{j}', R * r.uniform(.35, 1.0) * (1 if j == 0 else .5), best[0] - d * R * 1.5 + Vector((r.gauss(0, 3), 0, r.gauss(0, 3))) * R * (1 if j else 0), B.glow(f'Bio{c}', c, 2.4), seg=8, ring=6)
        k += 1
    return k
