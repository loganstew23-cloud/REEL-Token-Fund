"""Helpers of shots 12 + 13 (Lost Things).   import kit_q5 as Q
Q.street(seed) lane + mountain + kerb heaps + loose things (same in both shots) | Q.dark_houses(keys) windows of each house go out by themselves
Q.shutters(side, i, f) slam a near house's window shutters | Q.door(side, i, f) open lit door that slams | Q.at_house(side, i, x, y, z) house space -> world
Q.halo(col) big soft light behind the mountain, Q.halo_key(f, v) | Q.back_sun(col) low sun from behind it (mountain casts no shadow)
Q.bolt(c, ...) person runs from the lane over the steps through a door | Q.mushroom(c, ...) man squats under an umbrella | Q.trunk(...) big case with a hinged lid"""
import world as W, bpy, math, random, colorsys
from mathutils import Vector
import toolkit as T, blocky as B, blocky_act as A, blocky_town as BT
rad, sm, M = math.radians, W.sm, W.M

def street(y1=62):
    W.lane(-24, y1, far=False, trees=False); p = W.pile((0, 112, 4), 52, 80, n=1500, s=6.5, face=-90)
    for o in [p['fill'], p['cap'], *p['items']]:
        if o: o.visible_shadow = False
    _hook_lights(); r = random.Random(9); n = 0
    for y in range(6, 58, 4):
        for s in (-1, 1):
            yy = y + (1.6 if s > 0 else 0)
            if 11.5 < yy < 15.5 and s < 0 or 16 < yy < 19.5 and s > 0 or 20 < yy < 23.5 and s < 0 or 24 < yy < 27.5 and s > 0: continue     # steps stay free
            heap((s * (3.5 if yy < 14 else 3.3) + r.uniform(-.2, .2), yy, W.lz(yy)), r.uniform(1.0, 1.45) * (1 if yy < 12 else 1.25), r.uniform(1.0, 1.5) * (1 if yy < 12 else 1.4), n); n += 1
    return p
def heap(loc, R, Hh, seed):
    """Heap of lost things at the kerb (dome, so nothing pokes far into the road)."""
    r = random.Random(100 + seed); bm = W.bmesh.new(); W.bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=1.0); o = T.mesh_obj('HeapKerb', bm, W._heap_mat(), True); o.location = loc; o.scale = (R * .74, R * .74, Hh * .72)
    for k in range(84):
        a = r.uniform(0, math.tau); t = math.acos(r.uniform(.0, 1)); d = Vector((math.sin(t) * math.cos(a) * R, math.sin(t) * math.sin(a) * R, math.cos(t) * Hh)) * (.72 + .22 * (k % 3) / 2); kd = r.choice(W.BIG)
        if kd in ('bike', 'guitar', 'chair') and r.random() < .6: kd = 'ball'
        W.item(kd, Vector(loc) + d, (r.uniform(-45, 45), r.uniform(-45, 45), r.uniform(0, 360)), .82 * W.ENL.get(kd, 1) * r.uniform(.85, 1.15), r.randrange(9))

# ------------------------------------------------------------------------------------------------ houses
def houses(): return [o for o in bpy.data.objects if o.data and o.data.name.startswith('P_row')]
def lamps(): return [o for o in bpy.data.objects if o.data and o.data.name.startswith('P_rlamp')]
def _hook_lights():
    """Window light = object colour R (each window has its own threshold), porch bulb = G."""
    nt = B._M['RowWin'].node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']; src = p.inputs['Emission Strength'].links[0].from_socket
    wn = next(n for n in N if n.type == 'TEX_WHITE_NOISE'); oi = N.new('ShaderNodeObjectInfo'); sc = N.new('ShaderNodeSeparateColor'); L.new(oi.outputs['Color'], sc.inputs[0]); sw = N.new('ShaderNodeSeparateColor'); L.new(wn.outputs['Color'], sw.inputs[0])
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(sw.outputs[2], a.inputs[0]); a.inputs[1].default_value = .8; a.inputs[2].default_value = .1
    g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; L.new(sc.outputs[0], g.inputs[0]); L.new(a.outputs[0], g.inputs[1]); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L.new(src, m.inputs[0]); L.new(g.outputs[0], m.inputs[1]); L.new(m.outputs[0], p.inputs['Emission Strength'])
    m2 = B._M['PorchBulb']; nt = m2.node_tree; e = next(n for n in nt.nodes if n.type == 'EMISSION'); oi = nt.nodes.new('ShaderNodeObjectInfo'); sc = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(oi.outputs['Color'], sc.inputs[0]); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = e.inputs['Strength'].default_value; nt.links.new(sc.outputs[1], q.inputs[0]); nt.links.new(q.outputs[0], e.inputs['Strength'])
def tint(o, f, c):
    o.color = (*c, 1)
    if f is not None: o.keyframe_insert('color', frame=f)
def _i(side, i): return min(houses(), key=lambda o: (o.location.x - side * 8) ** 2 + (o.location.y - i * 7.8) ** 2)
def house_world(side, i, x, y, z):
    """House space (front = -y, floor .8) -> world."""
    return Vector((-side * -8 * 1.0, i * 7.8, W.lz(i * 7.8))) + (Vector((-y, x, z)) if side < 0 else Vector((y, -x, z)))
def _frame(side, i): e = B.empty(f'hs{side}{i}', house_world(side, i, 0, 0, 0)); e.rotation_euler = (0, 0, rad(90 if side < 0 else -90)); return e
def _k(o, f, z): o.rotation_euler = (0, 0, rad(z)); o.keyframe_insert('rotation_euler', frame=f)
def _dc(side, i):
    m = _i(side, i).data.name; k = int(m.split('P_row')[1][0]); return k, W.HOUSE[k][1]
def shutters(side, i, f, step=1.3, seed=0):
    """Every front window of that house gets two hinged shutters that slam shut one window after another from frame f."""
    k, dc = _dc(side, i); m, m2 = M('RowDoor' + dc, dc, .35), M('RowShut' + dc, W.B.LK.mixc(dc, '#ffffff', .25), .5); fl = (2, 3, 2, 3, 2, 3, 3, 2)[k]; e = _frame(side, i); wins = [(1.75, 2.55, 1.9, 1.7)] + [(x, .8 + 3.1 * q + 1.55, 1.15, 1.65) for q in range(1, fl) for x in (-2.0, 1.9)]
    r = random.Random(seed + i * 3 + side); r.shuffle(wins)
    for j, (x, z, ww, hh) in enumerate(wins):
        w = ww / 2 + .13; f0 = f + j * step
        for s in (-1, 1):
            h = B.empty(f'sh{side}{i}{j}{s}', (x + s * w, -.21, z), e); B.rbox('shp', (w - .01, .06, hh + .22), (-s * w / 2, 0, 0), m, h, .015); [T.box('shs', (w - .16, .03, .06), (-s * w / 2, -.04, -hh / 2 + .08 + q * (hh - .16) / 5), m2).__setattr__('parent', h) for q in range(6)]
            _k(h, f0 - .5, s * 176); _k(h, f0 + 1.1, s * 0); _k(h, f0 + 1.7, s * 13); _k(h, f0 + 2.4, 0)
def door(side, i, f, warm='#ffc060'):
    """Lit open doorway with a leaf that slams on frame f."""
    k, dc = _dc(side, i); e = _frame(side, i); g = T.box('dgl', (1.14, .05, 2.28), (-1.6, -.17, 1.96), B.glow('DoorWarm', warm, 1.25)); g.parent = e; h = B.empty(f'dh{side}{i}', (-2.18, -.23, 1.95), e)
    [B.show(g, a_, b_) for a_, b_ in ((-4, True), (f + 1, False))]
    B.rbox('dl', (1.16, .07, 2.3), (.58, 0, 0), M('RowDoor' + dc, dc, .35), h, .02); T.box('dp', (.8, .03, .8), (.58, -.045, -.5), M('RowTrim', '#fffaf0', .5)).parent = h; T.sphere('dk', .06, (1.02, -.09, -.1), M('Brass', '#ffc24a', .25, .7), seg=10, ring=6).parent = h
    _k(h, f - 3, -112); _k(h, f - 1.2, -100); _k(h, f, 0); _k(h, f + .8, -7); _k(h, f + 1.6, 0)
def bolt(c, side, i, start, f0, f1, f2, f3, expr='scream'):
    """Run: start (x, y) -> foot of the steps f1 -> porch f2 -> through the door f3."""
    P = lambda x, y, z: house_world(side, i, x, y, z); a = Vector((start[0], start[1], W.lz(start[1]))); s0 = P(-2.05, -3.3, 0); s0.z = W.lz(s0.y) + .12; s1 = P(-2.0, -1.9, .82); s2 = P(-1.6, 1.0, .82)
    B.run(c, f0, f1, a, s0, period=7, expr=expr); B.run(c, f1, f2, s0, s1, period=7); B.run(c, f2, f3, s1, s2, period=7)
def dark_houses(f0=2, per=1.0, on=0.0, keep=()):
    """All houses go dark up the hill: house row i starts at f0 + i * per. keep = {(side, i)} stay lit."""
    for o in houses():
        i = round(o.location.y / 7.8); s = -1 if o.location.x < 0 else 1
        if (s, i) in keep: tint(o, None, (1, 1, 1)); continue
        t = f0 + max(0, i) * per + (.6 if s > 0 else 0); [tint(o, f, c) for f, c in ((t, (1, 1, 1)), (t + 3.2, (on, 0, 1)))]

# ------------------------------------------------------------------------------------------------ light behind the mountain
def halo(col='#ffc050', col2='#ff8a4a', loc=(0, 185, 62), size=(150, 120), k=1.0):
    g = W.mk('HillHalo'); em = g.N.new('ShaderNodeEmission'); tr = g.N.new('ShaderNodeBsdfTransparent'); ad = g.N.new('ShaderNodeAddShader'); q = g.xyz(g.tc.outputs['Object']); d = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', q['X'], q['X']), g.math('MULTIPLY', q['Y'], q['Y']))); a = g.math('POWER', g.math('MAXIMUM', g.math('SUBTRACT', 1.0, d), 0.0), 1.9)
    g.L.new(g.ramp(d, [(0, '#ffe9b0'), (.35, col), (.9, col2)]), em.inputs['Color']); v = g.val('HaloAmt', 0.0); g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', a, v), 1.7 * k * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], ad.inputs[0]); g.L.new(tr.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface'])
    bm = W.bmesh.new(); v_ = [bm.verts.new(p) for p in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]; bm.faces.new(v_); o = T.mesh_obj('HillHalo', bm, g.m); o.location = loc; o.scale = (*size, 1); o.rotation_euler = (rad(90), 0, 0); T.camera_only(o); return o
def halo_key(f, v): W.V.key_val(B._M['HillHalo'], 'HaloAmt', f, v)
def back_sun(col='#ffb050', elev=24, turn=0):
    d = bpy.data.lights.new('BackSun', 'SUN'); d.color = B.lin(col); d.angle = rad(5); d.energy = 0; o = bpy.data.objects.new('BackSun', d); T.link(o); v = Vector((math.sin(rad(turn)) * math.cos(rad(elev)), -math.cos(rad(turn)) * math.cos(rad(elev)), -math.sin(rad(elev)))); o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); return o
def power(o, f, e): o.data.energy = e; o.data.keyframe_insert('energy', frame=f)

# ------------------------------------------------------------------------------------------------ hiding places
SQ = dict(ll=(96, 16), rl=(96, 16), lk=128, rk=128, body=(16, 0, 0), la=(62, -8), ra=(62, -8), le=98, re=98)
def mushroom(c, loc, rz, col='#ff4f6d', col2='#ffe9a8'):
    """Man with an open umbrella: returns it. Key with mush(c, f, down 0..1)."""
    return W.N.umbrella(c, 'R', col, col2, 1.5, 'MushU')
def trunk(loc, rz, s=1.0, c='#33c6d0'):
    """Big old travel trunk 1.15 x .75 x .70 without a floor, lid hinged at the back. Returns (root, lid)."""
    e = B.empty('Trunk', loc, None, (0, 0, rad(rz))); e.scale = (s,) * 3; m, st, br = M('TrunkC', c, .5), W.N.wood('TrunkW', '#8a4f2a', '#a8683a'), M('Brass', '#ffc24a', .25, .7); w, d, h = 1.2, .84, .66
    for a, b in (((w, .06, h), (0, -d / 2, h / 2)), ((w, .06, h), (0, d / 2, h / 2)), ((.06, d, h), (-w / 2, 0, h / 2)), ((.06, d, h), (w / 2, 0, h / 2))): B.rbox('tk', a, b, m, e, .02)
    for x in (-.36, .36): T.box('ts', (.10, .04, h), (x, -d / 2 - .03, h / 2), st).parent = e
    [B.rbox('tc', (.12, .12, .12), (sx * w / 2, -d / 2, z), br, e, .03) for sx in (-1, 1) for z in (.06, h - .06)]
    lid = B.empty('TrunkLid', (0, d / 2, h), e); B.rbox('tl', (w + .06, d + .06, .20), (0, -d / 2, .10), m, lid, .07); [T.box('tl2', (.10, d + .10, .215), (x, -d / 2, .10), st).__setattr__('parent', lid) for x in (-.36, .36)]; B.rbox('tlk', (.16, .05, .16), (0, -d - .04, .02), br, lid, .02); return e, lid
def lid_key(l, f, a): l.rotation_euler = (rad(-a), 0, 0); l.keyframe_insert('rotation_euler', frame=f)
def mush(c, f, loc, rz, down, expr=None, shake=0, **kw):
    """down 0 = stands with the umbrella over him, 1 = squats under it like a mushroom."""
    if down: p = dict(SQ); p['head'] = (-6, 3 * shake, 2 * shake); p['body'] = (16, 0, 1.5 * shake)
    else: p = dict(la=(8, 14), ra=(70, 10), le=30, re=20)
    p.update(kw); A.plant(c, f, loc, rz, 'stand', expr, **p)
def gown_tails(c, col='#6f48d8'):
    """Two back flaps of the dressing gown that fly up when I run. Hidden (scale 0) until flap() opens them."""
    U = c.U; m = M('RobeM', col, .95); out = []
    for s in (-1, 1):
        h = B.empty(f'{c.name}gt{s}', (s * .52 * U, .52 * U, -.30 * U), c.pelvis); j = B.empty(f'{c.name}gu{s}', (0, 0, -.62 * U), h); B.rbox('gta', (.96 * U, .13 * U, .74 * U), (0, 0, -.32 * U), m, h, .04 * U); B.rbox('gtb', (1.0 * U, .12 * U, .72 * U), (0, 0, -.30 * U), m, j, .04 * U); out.append((h, j, s))
    return out
def flap(tails, f0, f1, amp=1.0, per=7.0):
    """Closed before f0, then streaming behind and flapping in the step of the run until f1."""
    for h, j, s in tails:
        for f in (1, f0 - 1): h.scale = (.6, .3, .05); h.rotation_euler = j.rotation_euler = (0, 0, 0); h.keyframe_insert('scale', frame=f); h.keyframe_insert('rotation_euler', frame=f); j.keyframe_insert('rotation_euler', frame=f)
        h.scale = (1, 1, 1); h.keyframe_insert('scale', frame=f0 + 1.5); f = f0 + 1.5
        while f <= f1: q = (f - f0) / per * math.tau * 2 + (s > 0) * 1.3; h.rotation_euler = (rad(62 + 13 * amp * math.sin(q)), rad(4 * s * math.sin(q * .5)), rad(7 * s)); j.rotation_euler = (rad(10 + 26 * amp * math.sin(q - 1.3)), 0, 0); h.keyframe_insert('rotation_euler', frame=f); j.keyframe_insert('rotation_euler', frame=f); f += .5
def hand_on(c, f, loc, rz, target, expr=None, side='L', fw=range(40, 126, 6), **kw):
    """plant() with one hand on a world point (feet stay). Prints the miss when it is over 4 cm."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); miss, a, o, b = A.reach_grid(c, side, target, fw, range(-50, 76, 6), (0, 15, 30, 45, 60, 80), **kw)
    if miss > .04: print(f'hand_on f{f}: miss {miss:.3f}')
    A.plant(c, f, loc, rz, 'stand', expr, **{**kw, 'la' if side == 'L' else 'ra': (a, o), 'le' if side == 'L' else 're': b})
# ------------------------------------------------------------------------------------------------ Biscuit with his paws on the ground (W.Dog.run / .stand let them float or sink)
def paws(d, f, hop=0.0, ground=None, keyed=True):
    """After any d.stand / d.pose: move the body so the lowest paw is `hop` above the ground, then key it."""
    bpy.context.view_layer.update(); z = min((d.shin[k].matrix_world @ Vector((0, y, -.18))).z for k in d.shin for y in (-.08, .045)); g = d.root.location.z if ground is None else ground
    d.body.location.z += (g + hop - z) / d.s
    if keyed: d.body.keyframe_insert('location', frame=f)
def gallop(d, f0, f1, a, b, period=4.6, hop=.10, amp=44, jaw=18, z=None):
    """Bounding run, paws touching the ground in every stride: both fronts reach, both backs push, one short flight."""
    a, b = Vector(a), Vector(b); v = b - a; rz = math.degrees(math.atan2(v.x, -v.y)); rz = d.rz + (rz - d.rz + 180) % 360 - 180; f = f0; r0 = d.rz
    while f <= f1 + 1e-6:
        t = (f - f0) / (f1 - f0); p = a.lerp(b, t); p.z = z(p.x, p.y) if z else p.z; ph = (f - f0) / period * math.tau; s = math.sin; k = sm(0, 2, f - f0); d._at(p, r0 + (rz - r0) * k)
        d.pose((amp * s(ph) + 6, amp * s(ph - .45) + 6, amp * s(ph + 2.5), amp * s(ph + 2.1)), tuple(max(0, 60 * math.cos(ph + q)) for q in (0, -.45, 2.5, 2.1)), (10 * s(ph + .9), 0, 2 * s(ph)), 0, (-14, 0, 0), (8 - 7 * s(ph), 0, 0), (22 + 24 * s(ph - .6), 22 + 24 * s(ph - .8)), jaw); d.key(f); paws(d, f, hop * max(0, s(ph + 1.2)) ** 1.5); f += .5
