"""Kit q3 (shots 06, 07): arm solver, dinner with a loose chicken platter, watch, plane fleet with big lamps, moo rings.   import kit_q3 as Z"""
import math, bpy, bmesh, types
from mathutils import Vector, Matrix, Euler
import world as W
import toolkit as T, blocky as B
rad = math.radians; M = B.mat

# ==================================================================================== SHOT 06
def hand_ik(c, sd, target, bends=range(0, 131, 10), elbow_out=.0, f0=(-20, 170), o0=(-60, 90), tip=.86):
    """Arm angles (fwd, out), bend that bring the hand centre to world `target` for the body pose c has now. Pure maths, no scene updates."""
    bpy.context.view_layer.update(); U = c.U; P = c.sh[sd].parent.matrix_world.copy(); l0 = c.sh[sd].location.copy(); sx = 1 if sd == 'L' else -1; t = P.inverted() @ Vector(target)
    def pt(a, o, b):
        R = Euler((rad(-a), rad(-sx * o), 0)).to_matrix(); return l0 + R @ (Vector((0, 0, -.75 * U)) + Euler((rad(-b), 0, 0)).to_matrix() @ Vector((0, 0, -tip * U)))
    best = min(((pt(a, o, b) - t).length + elbow_out * abs(o) * 1e-4, a, o, b) for a in range(*f0, 6) for o in range(*o0, 6) for b in bends); st = 3.0
    while st > .2:
        n = min(((pt(best[1] + i * st, best[2] + j * st, best[3] + k * st) - t).length + elbow_out * abs(best[2] + j * st) * 1e-4, best[1] + i * st, best[2] + j * st, best[3] + k * st) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if best[3] + k * st >= 0)
        if n[0] < best[0] - 1e-6: best = n
        else: st /= 2
    return (best[1], best[2]), best[3], best[0]
def dinner_loose(loc):
    """W.dinner, but the chicken platter is its own object (returned; origin = middle of the plate on the table)."""
    j0 = W.join; box = {}; LO = {'pl', 'ch', 'tg', 'bn', 'bk', 'wn', 'lf'}
    def split(objs, name):
        if name != 'DinnerM': return j0(objs, name)
        a = [o for o in objs if o.name.split('.')[0] in LO]; b = [o for o in objs if o not in a]; [setattr(o, 'location', o.location + Vector((-1.38, -.02, 0))) for o in b if o.name.split('.')[0] in ('jg', 'jh')]; box['p'] = j0(a, 'PlatterM'); return j0(b, name)
    W.join = split
    try: W.dinner(None, loc)
    finally: W.join = j0
    e = B.empty('Platter', Vector(loc) + Vector((0, .10, .82))); q = W.put(box['p'], (0, -.10, -.82)); q.parent = e; q.data.set_sharp_from_angle(angle=rad(40)); return e
def watch(c, sd='L'):
    """Big gold wrist watch; the dial sits on the back of the wrist (shows when the forearm lies high across the chest)."""
    U = c.U; e = c.el[sd]; G = M('CrownG', '#ffb41c', .28, .8); Rd = M('WatchBand', '#e8264a', .5); B.rbox('wband', (1.0 * U, 1.0 * U, .20 * U), (0, 0, -.52 * U), Rd, e, .06 * U)
    d = B.empty('Dial', (0, .47 * U, -.52 * U), e, (0, 0, math.pi)); T.cyl('wc', .43 * U, .43 * U, .10 * U, (0, -.02 * U, 0), G, seg=36, rot=(rad(90), 0, 0)).parent = d; T.cyl('wf', .36 * U, .36 * U, .02 * U, (0, -.08 * U, 0), M('WatchF', '#ffffff', .3), seg=36, rot=(rad(90), 0, 0)).parent = d; Dk = M('PlD', '#2a3444', .5)
    for k in range(12): a = k * math.tau / 12; T.box('wt', (.025 * U, .02 * U, .05 * U), (math.sin(a) * .29 * U, -.09 * U, math.cos(a) * .29 * U), Dk, rot=(0, a, 0)).parent = d
    for L, a, w in ((.17, 120, .06), (.26, 0, .045)): h = B.empty('wh', (0, -.10 * U, 0), d, (0, rad(a), 0)); T.box('wn', (w * U, .015 * U, L * U), (0, 0, L * U / 2), Dk).parent = h
    return d

def brows(c, keys):
    """Thick silver eyebrows over the glasses (the painted ones are lost on dark skin). keys = [(f, strict 0..1)]."""
    U = c.U; m = M('BrowS', '#e4e0e8', .7)
    for s in (-1, 1):
        o = B.rbox('brow', (.40 * U, .11 * U, .10 * U), (0, 0, 0), m, c.head, .045 * U); o.rotation_mode = 'XYZ'
        for f, v in keys: o.location = (s * (B.LK.EX - .03 * v) * U, -c.hr - .12 * U, (B.LK.EZ + .27 - .12 * v) * U); o.rotation_euler = (0, rad(s * (8 - 30 * v)), rad(s * 14)); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

# ==================================================================================== SHOT 07 (and the tiny plane of 06)
def bodycol(src, name, c):
    m = src.copy(); m.name = name; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); i = p.inputs['Base Color']
    for l in list(i.links): m.node_tree.links.remove(l)
    h = c.lstrip('#'); i.default_value = [((int(h[k:k + 2], 16) / 255 + .055) / 1.055) ** 2.4 for k in (0, 2, 4)] + [1]; return m
def lampmat(name):
    """Warm red = waiting, bright green = has mooed ('On' 0..1)."""
    g = W.mk(name); v = g.val('On', 0.0); em = g.N.new('ShaderNodeEmission'); W_ = g.L.new; W_(g.mix(v, '#ff2a2a', '#1cff4e'), em.inputs['Color']); W_(g.rng(v, 0, 1, T.gain() * .8, T.gain() * 1.5), em.inputs['Strength']); W_(em.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def fleet(cols, s=1.0, lamp_s=2.2):
    """One mesh, many planes. cols = [(body, stripe PlC, stripe PlT) or None = the white one]. Lamps are bigger than on W.plane."""
    p0 = W.plane(s, 'Fl0'); src = next(o for o in p0.root.children if o.type == 'MESH' and len(o.data.vertices) > 2000); lb = next(o for o in p0.root.children if 'lb' in o.name); out = []
    for k, c in enumerate(cols):
        if k == 0: p = p0
        else:
            e = B.empty(f'Fl{k}'); e.scale = (s,) * 3; p = types.SimpleNamespace(root=e, s=s)
            for o in (src, p0.light, lb):
                q = o.copy(); q.parent = e; T.link(q)
                if o is p0.light: p.light = q; q.data = o.data.copy()
        p.lampmat = lampmat(f'FlLamp{k}'); p.light.data.materials.clear(); p.light.data.materials.append(p.lampmat); p.light.scale = [v * lamp_s for v in p0.light.scale] if k == 0 else p0.light.scale; p.light.location = (0, -1.0, 2.35 + .62 * lamp_s * .55); p.body = src if k == 0 else [o for o in e.children if o.data and len(o.data.vertices) > 2000][0]; out.append(p)
    for k, c in enumerate(cols):
        if not c: continue
        me = src.data.copy(); out[k].body.data = me
        for i, m in enumerate(me.materials):
            for nm, cc in zip(('PlW', 'PlC', 'PlT'), c):
                if m.name.split('.')[0] == nm and cc: me.materials[i] = bodycol(m, f'{nm}_{k}', cc)
    return out
def fly(p, f, pos, d, bank=0.0, pitch=None):
    """Key a plane at pos flying along d (nose = local -Y); bank deg, + = leans to its own right."""
    y = -Vector(d).normalized(); x = y.cross(Vector((0, 0, 1))).normalized(); z = x.cross(y); R = Matrix((x, y, z)).transposed() @ Matrix.Rotation(rad(bank), 3, 'Y'); o = p.root; o.location = pos; o.rotation_euler = R.to_euler('XYZ', o.rotation_euler); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def path_fly(p, pos, f0, f1, bank=lambda f: 0, step=1, d=None):
    f = f0
    while f <= f1: fly(p, f, pos(f), d(f) if d else pos(f + .5) - pos(f - .5), bank(f)); f += step
def glow(name, col, r, parent=None, loc=(0, 0, 0), k=1.0):
    """Soft halo ball: bright in the middle, gone at the rim. Visible to the camera only. Key o.scale."""
    g = W.mk(name); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; e = g.N.new('ShaderNodeEmission'); h = col.lstrip('#'); e.inputs['Color'].default_value = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]; e.inputs['Strength'].default_value = T.gain() * 1.3; t = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); g.L.new(g.math('MULTIPLY', g.math('POWER', g.math('SUBTRACT', 1.0, lw.outputs['Facing']), 2.2), .75 * k), mx.inputs[0]); g.L.new(t.outputs[0], mx.inputs[1]); g.L.new(e.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface'])
    o = T.sphere(name, r, loc, g.m, seg=32, ring=20); o.parent = parent; T.camera_only(o); return o
def moo_rings(parent, nose, f0, n=3, gap=1.3, r0=1.2, r1=8.0, go=12.0, life=5.0, side=5.0, rise=5.0):
    """Cartoon sound rings that leave the nose (local -Y) and grow: the moo you can see."""
    g = W.mk('MooRing'); e = g.N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (.02, .22, 1, 1); e.inputs['Strength'].default_value = T.gain() * 1.1; g.L.new(e.outputs[0], g.N['Material Output'].inputs['Surface']); bm = bmesh.new(); N, m = 48, 8; rg = [[bm.verts.new(((1 + .12 * math.cos(b)) * math.cos(a), .12 * math.sin(b), (1 + .12 * math.cos(b)) * math.sin(a))) for b in [j * math.tau / m for j in range(m)]] for a in [i * math.tau / N for i in range(N)]]
    [bm.faces.new((rg[i][j], rg[(i + 1) % N][j], rg[(i + 1) % N][(j + 1) % m], rg[i][(j + 1) % m])) for i in range(N) for j in range(m)]; o0 = T.mesh_obj('MooR0', bm, g.m, smooth=True)
    for i in range(n):
        o = o0 if i == 0 else o0.copy(); (i and (o.animation_data_clear(), T.link(o))); o.parent = parent; T.camera_only(o); f = f0 + i * gap
        for df, t, sc in ((-1, 0, .001), (0, 0, .5), (life * .45, .5, .78), (life, 1, .001)): r = (r0 + (r1 - r0) * min(1, df / life if df > 0 else 0)) if sc > .01 and df > 0 else (r0 * .6 if sc > .01 else .001); W.fkey(o, f + df, location=(nose[0] - side * t, nose[1] - go * t, nose[2] + rise * t), scale=(r, r * .8, r)); o.rotation_euler = (0, 0, rad(48))
def lawn_z(m, x, y):
    """Height of a meadow's lawn at world x, y (nearest cap vertex)."""
    o = m.root.location; s = m.s; X, Y = (x - o.x) / s, (y - o.y) / s; v = min(m.cap.data.vertices, key=lambda v: (v.co.x - X) ** 2 + (v.co.y - Y) ** 2); return o.z + s * (v.co.z - .02)
def hamlet(m, spots, s=1.5):
    """Tiny pastel houses, palms and bushes on a meadow (scale for the king). spots = [(x, y, rz, kind)]."""
    for i, (x, y, rz, kind) in enumerate(spots):
        z = lawn_z(m, x, y) - .4 * s
        if kind == 'h': W.put(W.casa(i + 1, veranda=False), (x, y, z), (0, 0, rad(rz)), s)
        elif kind == 'p': W.palm((x, y, z), 7.5 * s, i)
        else: W.bush((x, y, z), 2.2 * s, i)
def glints(k, z=.13):
    """The big eye glint of W.cow is cut by the lid at .72: move it below the lid edge."""
    for g, sc in k.gl[::2]: g.location = (-.30, -.955, z); g.rotation_euler = (0, 0, rad(-17))
