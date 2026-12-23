"""Kit of build agent q2 (shots 05-08).   import kit_q2 as Q
dance(c, f0, hero_f)  the shadow's dance: keys ONLY the pose + LOCAL root of a figure (c.root), so it works standing (put c.rig where you want it) and flat (W.lay(..., tilt=90): all moves read in the figure's x-z plane).
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
import world as W, toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians

# ==================================================================================== DANCE
def _low(c):
    """Lowest point of soles and knees under the root (root-local z), pure maths: works for a rig that lies flat."""
    U = c.U; P = Matrix.Translation(c.pelvis.location) @ c.pelvis.rotation_euler.to_matrix().to_4x4(); z = 9e9; out = {}
    for sd, sx in (('L', 1), ('R', -1)):
        h = P @ Matrix.Translation((sx * .5 * U, 0, 0)) @ c.hip[sd].rotation_euler.to_matrix().to_4x4(); k = h @ Matrix.Translation((0, 0, -U)) @ c.kn[sd].rotation_euler.to_matrix().to_4x4()
        pts = [k @ Vector((x * U, y * U, -U)) for x in (-.46, .46) for y in (-.56, .44)] + [k @ Vector((x * U, y * U, 0)) for x in (-.4, .4) for y in (-.5,)]
        out[sd] = k @ Vector((0, 0, -U)); z = min([z] + [p.z for p in pts])
    return z, out
def move(c, f, x=0, y=0, rz=0, ll=(0, 5), rl=(0, 5), lk=0, rk=0, body=(0, 0, 0), la=(0, 8), ra=(0, 8), le=0, re=0, lo=0, ro=0, head=(0, 0, 0), up=0, pin=None, loc0=(0, 0, 0)):
    """One dance key. Leg angles are given against the FLOOR (the body lean is taken out). le/re = elbow bend forward, lo/ro = elbow bend in the frontal plane (+ = on outward / upward). up = height over the floor. pin = ('L'|'R', x, y): that foot stands on this local spot."""
    l = (ll[0] + body[0], ll[1] + body[2]); r = (rl[0] + body[0], rl[1] - body[2]); c.pose(la=la, ra=ra, le=le, re=re, ll=l, rl=r, lk=lk, rk=rk, head=head, body=body)
    c.el['L'].rotation_euler.y = rad(-lo); c.el['R'].rotation_euler.y = rad(ro); z, ft = _low(c); c.pelvis.location.z += up - z; c.root.rotation_euler = (0, 0, rad(rz))
    if pin: q = Matrix.Rotation(rad(rz), 3, 'Z') @ ft[pin[0]]; x, y = pin[1] - q.x, pin[2] - q.y
    c.root.location = Vector(loc0) + Vector((x, y, 0)); c.key(f); return c
HAT_L = dict(la=(14, 132), lo=88); HAT_R = dict(ra=(14, 132), ro=88)                    # hand at the hat brim
HIP_L = dict(la=(0, 52), lo=-104); HIP_R = dict(ra=(0, 52), ro=-104)                    # hand on the hip
STEPS = [   # (frames before the hero pose, key)
    (-42, dict(x=0, ll=(0, 12), rl=(0, 12), **HIP_L, **HAT_R, head=(10, 0, 6), body=(0, 0, -4))),
    (-39, dict(x=.05, ll=(14, 14), lk=26, rl=(0, 12), **HIP_L, **HAT_R, head=(14, 0, 8), body=(0, 0, -8))),
    (-36, dict(x=0, ll=(0, 12), rl=(0, 12), **HIP_L, **HAT_R, head=(8, 0, 4), body=(0, 0, 5))),
    (-33, dict(x=-.15, ll=(6, 26), lk=20, rl=(6, 6), rk=10, la=(0, 60), lo=-60, ra=(0, 60), ro=60, body=(0, 0, 8), head=(0, 0, -8), up=.03)),
    (-30, dict(x=-.55, ll=(0, 40), rl=(30, 24), rk=52, la=(0, 100), ra=(0, 60), ro=-112, body=(0, 0, 10), head=(4, 30, 0))),                         # side lunge, arm shoots out
    (-27, dict(x=-.20, ll=(6, 10), rl=(6, 26), rk=20, lk=10, la=(0, 60), lo=60, ra=(0, 60), ro=-60, body=(0, 0, -6), head=(0, 0, 6), up=.03)),
    (-24, dict(x=.45, rl=(0, 42), ll=(30, 24), lk=52, ra=(0, 100), la=(0, 60), lo=-112, body=(0, 0, -12), head=(4, -30, 0))),                          # other side
    (-21, dict(x=.35, ll=(10, 6), rl=(10, 8), lk=24, rk=24, la=(20, 30), ra=(20, 30), lo=-60, ro=-60, body=(8, 0, 0), head=(16, 0, 0))),
    (-18, dict(x=-.75, ll=(0, 52), rl=(38, 20), rk=74, la=(0, 122), **HAT_R, body=(0, 0, 16), head=(6, 24, 6))),                                       # HIT: long low slide, hat held, arm up
    (-16.5, dict(x=-.60, rz=40, ll=(0, 20), rl=(12, 6), rk=30, la=(20, 60), lo=-70, **HAT_R, body=(0, 0, 4), head=(8, 0, 0))),
    (-15, dict(x=-.45, rz=190, ll=(24, 4), lk=72, rl=(0, 3), la=(40, 0), le=70, **HAT_R, head=(8, 0, 0), up=.02)),                                     # spin on one foot, hat held
    (-13.5, dict(x=-.40, rz=370, ll=(30, 4), lk=80, rl=(0, 3), la=(40, 0), le=70, **HAT_R, head=(8, 0, 0))),
    (-12, dict(x=-.35, rz=430, ll=(120, 0), lk=0, rl=(-10, 4), rk=6, la=(-50, 14), ra=(100, 0), body=(-26, 0, 0), head=(14, 0, 0))),                     # HIT: high kick
    (-10.6, dict(x=-.30, rz=446, ll=(36, 3), lk=0, rl=(8, 3), rk=60, la=(-52, 8), le=20, ra=(52, 8), re=50, body=(18, 0, 0), head=(-2, 0, 0))),
    (-9.2, dict(x=-.68, rz=450, rl=(36, 3), rk=0, ll=(8, 3), lk=60, ra=(-52, 8), re=20, la=(52, 8), le=50, body=(18, 0, 0), head=(6, 0, 0))),          # moonwalk: faces +x, glides to -x
    (-7.8, dict(x=-1.02, rz=450, ll=(36, 3), lk=0, rl=(8, 3), rk=60, la=(-52, 8), le=20, ra=(52, 8), re=50, body=(18, 0, 0), head=(-2, 0, 0))),
    (-6.8, dict(x=-.80, rz=400, ll=(30, 10), rl=(10, 10), lk=70, rk=70, la=(20, 40), ra=(20, 40), body=(6, 0, 0), head=(0, 0, 0))),
    (-6, dict(x=-.40, y=-.25, rz=378, ll=(8, 24), rl=(8, 24), lk=98, rk=98, la=(0, 104), ra=(0, 104), body=(-14, 0, 0), head=(-16, 0, 0))),             # HIT: knee slide, arms wide
    (-4, dict(x=.05, y=-.55, rz=365, ll=(16, 26), rl=(16, 26), lk=106, rk=106, la=(0, 128), ra=(0, 128), body=(-24, 0, 0), head=(-22, 0, 0))),
    (-3, dict(x=.08, y=-.55, rz=410, ll=(20, 6), rl=(20, 6), lk=46, rk=46, la=(50, -14), ra=(50, -14), le=80, re=80, body=(4, 0, 0), head=(6, 0, 0))),
    (-2, dict(x=.06, y=-.55, rz=540, ll=(4, 2), rl=(20, 2), rk=60, la=(56, -20), ra=(56, -20), le=92, re=92, head=(0, 0, 0), up=.05)),                  # full spin, arms in
    (-1, dict(x=.04, y=-.55, rz=664, ll=(4, 4), rl=(20, 6), rk=50, la=(50, -4), ra=(50, 20), le=80, re=60, head=(0, 0, 0), up=.03)),
    (0, dict(x=0, y=-.55, rz=720, rl=(0, 42), ll=(34, 18), lk=62, la=(0, 166), **HIP_R, body=(0, 0, 15), head=(10, 28, 10))),                        # HERO: legs wide, one arm up to the sky, hand on the hip
    (2, dict(x=0, y=-.55, rz=720, rl=(0, 38), ll=(32, 17), lk=56, la=(0, 160), **HIP_R, body=(0, 0, 12), head=(12, 24, 7))),
    (6, dict(x=0, y=-.55, rz=720, rl=(0, 41), ll=(34, 18), lk=61, la=(0, 166), **HIP_R, body=(0, 0, 15), head=(10, 28, 10))),
    (12, dict(x=0, y=-.55, rz=720, rl=(0, 39), ll=(32, 17), lk=57, la=(0, 163), **HIP_R, body=(0, 0, 13), head=(11, 26, 8)))]
def dance(c, f0, hero_f, loc=(0, 0, 0)):
    """Key the dance on figure c (a W.shade) from f0 on; the hero pose lands on hero_f and is held 12 frames. Hits fall on hero_f - 30, -24, -18, -12, -6, 0 (the 6-frame beat).
    f0 earlier than hero_f - 42: it stands cool and taps on the beat until then. loc = offset of the local root. Travel: x -1.0 .. +.5, y -.55 .. 0 (metres at 1.64 m height)."""
    t0 = f0 - hero_f; cool = dict(STEPS[0][1])
    if t0 < -42:
        t = -42 - 6 * math.ceil((-42 - t0) / 6)
        while t < -42:
            for d, k in ((0, 0), (3, 1)): move(c, hero_f + t + d, loc0=loc, **STEPS[k][1])
            t += 6
    elif t0 > -42: move(c, f0, loc0=loc, **cool)
    for t, k in STEPS:
        if t >= t0 + (2 if t0 > -42 else 0): move(c, hero_f + t, loc0=loc, **k)
    return c

# ==================================================================================== CROWD / HALL
def bounce(es, F, beat=6, amp=.10, seed=3, hit=None, hits_on=15):
    """Bounce crowd empties: on the ground on the beat (frames hits_on + n * beat), up between, a small lean from side to side. hit = frame of a big jump."""
    r = random.Random(seed); p0 = (hits_on % beat) - beat
    for i, e in enumerate(es):
        z, rz = e.location.z, e.rotation_euler.z; a = amp * r.uniform(.6, 1.2); k = i % 2; f = p0
        while f <= F + beat:
            big = hit is not None and hit - .1 <= f; s_ = 1 if k % 2 else -1
            for d, h, t in ((0, 0, .06 * s_), (beat / 2, a * (2.2 if big else 1), 0)): e.location.z = z + h; e.rotation_euler = (0, t, rz + .10 * s_ * (d == 0)); e.keyframe_insert('location', frame=f + d); e.keyframe_insert('rotation_euler', frame=f + d)
            f += beat; k += 1
def swap(old, new, f):
    """Crowd set old turns into new (same people, other pose) at frame f."""
    for a, b in zip(old, new):
        for e, s0, s1 in ((a, 1, .0001), (b, .0001, 1)):
            for ff, v in ((f - .25, s0), (f, s1)): e.scale = (v,) * 3; e.keyframe_insert('scale', frame=ff)
def tile_rings(x, y, f0, z=.006, gap=4.5, n=2, col="#ffe9a0"):
    """Dance floor tiles flash outward from (x, y) in rings, starting at f0."""
    g = W.mk('TileRing'); q = g.xyz(g.g.outputs['Position']); T_ = 1.2; cx = lambda a, o: g.math('SUBTRACT', g.math('MULTIPLY', g.math('ADD', g.math('FLOOR', g.math('DIVIDE', a, T_)), .5), T_), o); dx, dy = cx(q['X'], x), cx(q['Y'], y)
    d = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', dx, dx), g.math('MULTIPLY', dy, dy))); R = g.val('R', -2.0); tot = None
    for k in range(n): e = g.math('ABSOLUTE', g.math('SUBTRACT', d, g.math('SUBTRACT', R, k * 2.6))); on = g.math('MULTIPLY', g.rng(e, .95, .45), 1 - .22 * k); tot = on if tot is None else g.math('MAXIMUM', tot, on)
    ed = g.rng(g.math('MAXIMUM', *[g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('DIVIDE', q[a], T_)), .5)) for a in 'XY']), .475, .45)
    em = g.N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*B.lin(col), 1); em.inputs[1].default_value = 1.15 * T.gain(); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); g.L.new(g.math('MULTIPLY', tot, ed), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface'])
    for f, v in ((f0 - 1, -1.0), (f0, .3), (f0 + 3, 2.8), (f0 + 6, 5.2), (f0 + 10, 7.8), (f0 + 14, 9.6)): W.V.key_val(g.m, 'R', f, v)
    o = T.box('rings', (12, 12, .002), (0, 0, z), g.m); o.visible_shadow = False; return o
def speaker(x, y, n=2, rz=0, F=60, s=1.0, hits_on=15, beat=6):
    """Tower of n big speaker boxes, cones punch on the beat, front to -Y at rz 0. Returns its empty (top at 1.24 n s)."""
    e = B.empty('SpkE', (x, y, 0), None, (0, 0, rad(rz))); e.scale = (s,) * 3; Bx = W.M('SpkBox2', '#3a2270', .45); Go = B._M.get('HallGold') or W.M('HallGold', '#ffc24a', .3, .5); C = W.M('SpkCone2', '#ff5aa8', .4)
    for k in range(n):
        B.rbox('spb', (1.35, .95, 1.2), (0, 0, .62 + 1.24 * k), Bx, e, .07)
        for q, r, dz in ((0, .40, -.14), (1, .17, .40)):
            o = T.cyl('spr', r * 1.14, r * 1.14, .05, (0, -.49, .62 + 1.24 * k + dz), Go, seg=32, rot=(rad(90), 0, 0)); o.parent = e; o = T.cyl('spc', r * .35, r, .12, (0, -.50, .62 + 1.24 * k + dz), C, seg=32, rot=(rad(90), 0, 0)); o.parent = e
            for f in range(hits_on % beat - beat, F + beat, beat):
                for d, v in ((-1, 1), (0, 1.12), (3, 1)): o.scale = (v, v, 1 + (v - 1) * 4); o.keyframe_insert('scale', frame=f + d)
    return e
def confetti(x, y, f0, F, n=110, rx=2.6, ry=3.0, top=6.8, seed=5):
    """Paper bits that come down from above the frame, first ones pass head height about 8 frames after f0."""
    r = random.Random(seed)
    for i in range(n):
        o = W.put(W._once(f'P_conf{i % 6}', lambda: [T.box('cf', (.07, .045, .004), (0, 0, 0), B.glow(f'Conf{i % 6}', W.NEON[i % 6], .8))]), (0, 0, -9)); o.visible_shadow = False; px, py = x + r.uniform(-rx, rx), y + r.uniform(-ry, ry); z = top + r.uniform(0, 5); v = r.uniform(.42, .62); a = [r.uniform(-3, 3) for _ in range(3)]
        if (px - x) ** 2 + (py - y) ** 2 < .8: px += 1.4
        for f in range(int(f0), F + 5, 4): t = f - f0; o.location = (px + .12 * math.sin(t * .7 + i), py, max(.012, z - v * t)); o.rotation_euler = [q + t * .35 * (1 if q > 0 else -1) for q in a]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

# ==================================================================================== PROPS
def suitcase(c=None, side='R', s=1.0, col='#c8643a'):
    """Small leather case with gold corners; hangs from that fist (arm down). Returns its empty (handle at the origin)."""
    e = B.empty('Case' + str(len(bpy.data.objects))); m = W.two('CaseLea', col, '#a84a2c', 9, .5); G = W.M('CaseGold', '#ffc24a', .3, .5); D = W.M('CaseBand', '#5a2438', .6)
    q = [B.rbox('cs', (.17, .46, .32), (0, 0, -.22), m, None, .035)] + [B.rbox('cb', (.18, .05, .33), (0, y, -.22), D, None, .01) for y in (-.13, .13)] + [B.rbox('cc', (.182, .06, .06), (0, y, z), G, None, .015) for y in (-.21, .21) for z in (-.09, -.35)] + [T.tube('ch', [(0, -.07, -.06), (0, -.06, 0), (0, .06, 0), (0, .07, -.06)], .013, D)]
    o = W.put(W.join(q, 'CaseM' + str(len(bpy.data.objects))), (0, 0, 0), parent=e); e.scale = (s,) * 3
    if c: BT.hold(c, e, side, (0, 0, -.98), (0, 0, 0)); e.location = (0, 0, -.98 * c.U)
    return e
def beam_mat(name='Beam', col='#fff0c0', k=.42):
    g = W.mk(name); q = g.xyz(g.tc.outputs['Object']); em = g.N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*B.lin(col), 1); em.inputs[1].default_value = 1.0 * T.gain(); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    g.L.new(g.math('MULTIPLY', g.math('MULTIPLY', g.rng(q['Z'], -2.6, -.1, 0, 1), g.math('SUBTRACT', 1.0, lw.outputs['Facing'])), k), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def flashlight(c, side='R', power=60, L=2.6):
    """Flashlight in that fist, shining along the forearm; soft visible beam + a real spot."""
    e = B.empty('Flash', (0, 0, -.98 * c.U), c.el[side]); Bk = W.M('FlashR', '#ff4f5e', .35); G = W.M('CaseGold', '#ffc24a', .3, .5); T.cyl('f1', .030, .030, .22, (0, 0, .0), Bk, seg=16).parent = e; T.cyl('f2', .058, .034, .09, (0, 0, -.14), G, seg=20).parent = e; T.cyl('f3', .050, .050, .02, (0, 0, -.19), B.glow('FlashLens', '#fff6d0', 2.6), seg=20).parent = e
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=28, radius1=L * .30, radius2=.05, depth=L); o = T.mesh_obj('beam', bm, beam_mat(), True); [setattr(v.co, 'z', v.co.z - L / 2) for v in o.data.vertices]; o.parent = e; o.location = (0, 0, -.2); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    ld = bpy.data.lights.new('FlashS', 'SPOT'); ld.energy = power * T.gain(); ld.spot_size = rad(46); ld.spot_blend = .6; ld.color = (1, .92, .70); ld.shadow_soft_size = .04; q = bpy.data.objects.new('FlashS', ld); T.link(q); q.parent = e; q.location = (0, 0, -.24); return e
def bench(x, y, z=0, rz=0, back=True):
    Wd = W.wood(); I = W.M('BenchIron', '#1f6a6e', .4, .3); q = [B.rbox('b', (1.7, .13, .05), (0, d, .47), Wd, None, .015) for d in (-.16, 0, .16)] + [B.rbox('b', (1.7, .04, .12), (0, .27, h), Wd, None, .012) for h in (.68, .85) if back] + [T.box('i', (.05, .05, .47), (sx, d, .235), I) for sx in (-.72, .72) for d in (-.18, .24)] + [T.box('i', (.05, .05, .5), (sx, .30, .70), I) for sx in (-.72, .72) if back] + [T.box('i', (.05, .46, .05), (sx, .03, .43), I) for sx in (-.72, .72)]
    return W.put(W.join(q, 'BenchM'), (x, y, z), (0, 0, rad(rz)))

# ==================================================================================== STATION + TRAIN (shot 05)
def clock(x, y, z, r=1.3, F=51, post=1.4):
    """Glowing round clock facing -Y, hands move."""
    e = B.empty('Clock', (x, y, z)); G = W.M('HallGold2', '#ffb93a', .3, .4); D = W.M('ClkInk', '#4a2350', .5); T.cyl('c1', r * 1.12, r * 1.12, .22, (0, .06, 0), G, seg=56, rot=(rad(90), 0, 0)).parent = e; T.cyl('c2', r, r, .05, (0, -.08, 0), B.glow('ClkFace', '#ffe7a6', 1.05), seg=56, rot=(rad(90), 0, 0)).parent = e
    for k in range(12): a = k * math.tau / 12; q = T.box('ct', (.10 if k % 3 == 0 else .055, .03, .26 if k % 3 == 0 else .16), (r * .82 * math.sin(a), -.12, r * .82 * math.cos(a)), D, rot=(0, a, 0)); q.parent = e
    for L, w_, a0, v in ((.46, .11, 205, .35), (.70, .07, 262, 4.2)):
        h = B.empty('hand', (0, -.14, 0), e); T.box('hh', (w_, .03, L * r), (0, 0, L * r / 2), D).parent = h
        for f in range(-3, F + 6, 6): h.rotation_euler = (0, rad(a0 + v * (f // 6)), 0); h.keyframe_insert('rotation_euler', frame=f); h.keyframe_insert('rotation_euler', frame=f + 5)
    if post: B.rbox('cp', (.22, .22, post), (0, .08, -r - post / 2), G, e, .03)
    return e
def station(y=5.2, z=5.2, x0=-7.5, x1=7.5, d=2.7, gap=(-1.0, 1.4)):
    """Elevated platform across the street (front edge at y, floor at z, d deep), teal steel legs, warm lamps under a roof, track behind it (rail top z - .75, middle y + d + 1.7)."""
    St = W.two('StaSteel', '#1f7a80', '#2a8f92', 1.2, .45); Tm = W.M('StaCream', '#ffe6b8', .5); Go = W.M('HallGold2', '#ffb93a', .3, .4); Wd = W.wood(); L = x1 - x0; P = []
    P += [T.box('d', (L, d, .22), (0, y + d / 2, z - .11), Wd), T.box('e', (L, .14, .55), (0, y - .02, z - .28), St), T.box('e2', (L, .05, .10), (0, y - .10, z - .06), Go), T.box('y', (L, .28, .012), (0, y + .22, z + .004), Go)]
    for x in (-4.9, 4.9):
        P += [T.box('l', (.42, .42, z), (x, y + q, z / 2), St) for q in (.5, d + 3.0)] + [T.box('lb', (.8, .8, .4), (x, y + q, .2), Tm) for q in (.5, d + 3.0)]; s_ = -1 if x < 0 else 1
        P += [T.box('br', (.22, .22, 2.1), (x - s_ * .75, y + .5, z - 1.05), St, rot=(0, rad(s_ * 45), 0))]
    P += [T.box('g', (L, .24, .5), (0, y + q, z - 1.0), St) for q in (d + .9, d + 2.6)] + [T.box('rl', (60, .08, .12), (0, y + q, z - .72), W.M('Chrome', '#dfe6ee', .2, .8)) for q in (d + 1.0, d + 2.5)] + [T.box('sl', (.22, 2.2, .1), (x0 + k * .55, y + d + 1.75, z - .80), Wd) for k in range(int(L / .55))]
    for a, b in ((x0, gap[0]), (gap[1], x1)): P += [T.box('r', (b - a, .06, .07), ((a + b) / 2, y + .02, z + h), St) for h in (.95, .5)] + [T.box('rb', (.05, .05, .95), (a + (b - a) * k / max(1, int((b - a) / .34)), y + .02, z + .47), St) for k in range(int((b - a) / .34) + 1)]
    R = z + 3.35; P += [T.box('ro', (L, d + .9, .12), (0, y + d / 2 - .1, R + .1), W._tilem('#c8503c'), rot=(rad(6), 0, 0)), T.box('re', (L, .10, .26), (0, y - .55, R - .05), Tm)] + [T.box('rp', (.16, .16, 3.3), (x, y + d - .3, z + 1.65), St) for x in (-5.4, -2.8, 3.2, 5.6)] + [T.box('sc', (.28, .02, .22), (x0 + (k + .5) * .5, y - .60, R - .26), Tm if k % 2 else W.M('StaRed', '#ff5a4a', .5)) for k in range(int(L / .5))]
    for x in (-5.0, -2.9, 3.0, 5.2): P += [T.cyl('lc', .012, .012, .5, (x, y + .7, R - .3), St, seg=6), T.sphere('lg', .17, (x, y + .7, R - .62), B._M['LampBall'], seg=16, ring=10), T.cyl('lh', .22, .07, .12, (x, y + .7, R - .47), Go, seg=16)]
    return W.put(W.join(P, 'StationM'), (0, 0, 0))
def train(y, z, n=3, L=9.0):
    """Side view of a warm night train, front to +X, first nose at local x = 0. z = rail top. Returns its empty."""
    e = B.empty('Train', (0, y, z)); Bd = W.two('TrRed', '#d8443e', '#e85a48', .8, .35); Cr = W.M('TrCream', '#ffe6b8', .4); Go = W.M('HallGold2', '#ffb93a', .3, .4); Rf = W.M('TrRoof', '#5a3a7a', .5); Gl = B.glow('TrWin', '#ffd98a', 1.25); Dk = W.M('TrDark', '#2a1c40', .5); r = random.Random(3); P = []
    for k in range(n):
        x = -L / 2 - k * (L + .35); P += [B.rbox('b', (L, 2.4, 1.15), (x, 0, .95), Bd, None, .08), B.rbox('b2', (L, 2.38, 1.35), (x, 0, 2.05), Cr, None, .08), T.box('st', (L - .1, 2.46, .10), (x, 0, 1.50), Go), B.rbox('rf', (L + .1, 2.3, .34), (x, 0, 2.86), Rf, None, .14), T.box('un', (L - .8, 1.9, .3), (x, 0, .25), Dk)]
        P += [T.cyl('wh', .30, .30, .14, (x + q, -.95, .28), Dk, seg=18, rot=(rad(90), 0, 0)) for q in (-3.3, -2.5, 2.5, 3.3)]
        for i in range(6):
            wx = x - L / 2 + .95 + i * 1.42; P += [T.box('w', (1.08, 2.44, .86), (wx, 0, 2.12), Gl), T.box('wm', (.05, 2.46, .86), (wx, 0, 2.12), Cr)]
            if r.random() < .7: h = r.uniform(-.25, .25); P += [T.cyl('ph', .13, .13, .24, (wx + h, -1.23, 2.15), W.M('TrPeo%d' % (i % 3), ['#7a3a6a', '#2f5a8a', '#a8503a'][i % 3], .8), seg=14), B.rbox('pb', (.40, .02, .28), (wx + h, -1.23, 1.84), W.M('TrPeo%d' % (i % 3), '#7a3a6a', .8), None, .008)]
    P += [T.sphere('hl', .16, (.02, q, 1.0), B.glow('TrLamp', '#fff2c0', 3.0), seg=14, ring=10) for q in (-.7, .7)] + [T.box('fw', (.06, 1.7, .8), (0, 0, 2.1), Gl)]
    W.put(W.join(P, 'TrainM'), (0, 0, 0), parent=e); return e

# ==================================================================================== CARRIAGE (shot 06)
def rush_mat(name='Rush'):
    """City lights rushing past as long streaks (moves to -X). Key value 'T' = metres travelled."""
    g = W.mk(name); q = g.xyz(g.g.outputs['Position']); t = g.val('T', 0.0); z = q['Z']; tot = None
    base = g.ramp(g.rng(z, -2.5, 5.5), [(0, '#241448'), (.42, '#5a2a78'), (.56, '#b0487e'), (.66, '#4a2c80'), (1, '#10143e')], 'EASE')
    def cell(dx, dz, sp, sx, sz, dens, seed, z0, z1):
        u = g.math('DIVIDE', g.math('ADD', q['X'], g.math('MULTIPLY', t, sp)), dx); v = g.math('DIVIDE', z, dz); row = g.math('FLOOR', v); rn = g.N.new('ShaderNodeTexWhiteNoise'); rn.noise_dimensions = '1D'; g.L.new(g.math('ADD', row, seed), rn.inputs['W']); u = g.math('ADD', u, g.math('MULTIPLY', rn.outputs['Value'], 7.0))
        c = g.N.new('ShaderNodeCombineXYZ'); g.L.new(g.math('FLOOR', u), c.inputs[0]); g.L.new(row, c.inputs[1]); c.inputs[2].default_value = seed; w = g.N.new('ShaderNodeTexWhiteNoise'); g.L.new(c.outputs[0], w.inputs['Vector']); r = g.xyz(w.outputs['Color'])
        fu, fv = g.math('FRACT', u), g.math('FRACT', v); on = g.math('MULTIPLY', g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', fu, .5)), sx, sx * .55), g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', fv, .5)), sz, sz * .6)); on = g.math('MULTIPLY', on, g.math('LESS_THAN', r['Y'], dens)); return g.math('MULTIPLY', on, g.math('MULTIPLY', g.rng(z, z0, z0 + .3), g.rng(z, z1, z1 - .6))), r
    x = base
    for k, (dx, dz, sp, sx, sz, de, z0, z1) in enumerate(((.55, .42, .25, .30, .26, .42, .4, 3.3), (3.2, .30, 1.0, .46, .10, .30, -.8, 3.6), (6.0, .55, 2.0, .47, .09, .34, -1.6, 4.4))):
        on, r = cell(dx, dz, sp, sx, sz, de, 3.0 + k * 11, z0, z1); col = g.ramp(r['X'], [(0, '#ffc45a'), (.34, '#ffe6a8'), (.5, '#ff5a9a'), (.66, '#3ce0e6'), (.82, '#ff8a3c'), (.93, '#a07aff')], 'CONSTANT'); x = g.mix(on, x, col)
    em = g.N.new('ShaderNodeEmission'); g.L.new(x, em.inputs[0]); em.inputs[1].default_value = 1.15 * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def seat(x, y, rz=90, col='#1fa39a'):
    """One padded train seat (0.62 wide, top z .46); faces like a person at rz."""
    Tl = W.two('SeatTeal', col, '#2abfae', 16, .85); Br = W.M('Brass', '#ffb93a', .25, .6); Wd = W.wood()
    return W.put(W._once('P_seat', lambda: [B.rbox('a', (.62, .52, .13), (0, 0, .395), Tl, None, .05), B.rbox('b', (.62, .13, .72), (0, .28, .80), Tl, None, .05, (rad(-6), 0, 0)), B.rbox('c', (.66, .05, .76), (0, .36, .78), Wd, None, .02, (rad(-6), 0, 0)), B.rbox('u', (.50, .40, .30), (0, .02, .17), Wd, None, .02), T.tube('h', [(-.30, .36, 1.13), (-.26, .37, 1.24), (.26, .37, 1.24), (.30, .36, 1.13)], .018, Br)] + [T.box('q', (.02, .05, .02), (dx, -.265, .40), Br) for dx in (-.2, 0, .2)]), (x, y, 0), (0, 0, rad(rz)))
def carriage(F=54, x0=-7.0, x1=5.0, big=(1.15, 2.3), Hh=2.55):
    """Warm wood + brass night-train carriage along X, cut open on the -Y side. Far wall y = 1.4 with windows; big = (x, width) of the large window. Strap swing + rushing city are keyed."""
    Wd = W.wood(); W2 = W.wood('WoodDk', '#7a4226', '#93552f'); Cr = W.M('TrCream2', '#ffe9c4', .6); Br = W.M('Brass', '#ffb93a', .25, .6); Y = 1.4; L = x1 - x0; P = []; wz0, wz1 = .98, 2.08
    wins = [(big[0], big[1])] + [(x, 1.25) for x in (big[0] - big[1] / 2 - .95, big[0] - big[1] / 2 - 2.6, big[0] - big[1] / 2 - 4.25, big[0] + big[1] / 2 + .95)]; b0 = .74                      # the big one goes lower
    P += [T.box('w0', (L, .10, b0), ((x0 + x1) / 2, Y + .05, b0 / 2), Wd), T.box('w1', (L, .10, Hh - wz1), ((x0 + x1) / 2, Y + .05, (Hh + wz1) / 2), Cr)]
    ed = sorted([(x - w / 2, x + w / 2) for x, w in wins]); cur = x0
    for a, b in ed + [(x1, x1)]:
        if a > cur: P.append(T.box('wp', (a - cur, .10, wz1 - b0), ((a + cur) / 2, Y + .05, (wz1 + b0) / 2), Wd))
        cur = b
    for i, (x, w) in enumerate(wins):
        z0 = b0 if i == 0 else wz0
        if i: P.append(T.box('ws', (w, .10, wz0 - b0), (x, Y + .05, (wz0 + b0) / 2), Wd))
        P += [B.rbox('f', sz, lc, Br, None, .015) for sz, lc in (((w + .10, .07, .06), (x, Y - .02, wz1)), ((w + .10, .09, .06), (x, Y - .02, z0)), ((.06, .07, wz1 - z0), (x - w / 2, Y - .02, (z0 + wz1) / 2)), ((.06, .07, wz1 - z0), (x + w / 2, Y - .02, (z0 + wz1) / 2)))]
    P += [T.box('pn', (.62, .02, .44), (x0 + .5 + k * .75, Y - .008, .36), W2) for k in range(int(L / .75))] + [T.box('sk', (L, .04, .08), ((x0 + x1) / 2, Y - .02, .04), Br), T.box('ce', (L, 3.4, .1), ((x0 + x1) / 2, 0, Hh + .05), Cr)] + [T.box('rb', (.07, 3.0, .06), (x0 + k * 1.0, 0, Hh - .02), Wd) for k in range(int(L) + 1)]
    P += [T.cyl('hr', .02, .02, L, ((x0 + x1) / 2, y, 2.20), Br, seg=12, rot=(0, rad(90), 0)) for y in (.55, -.75)] + [T.cyl('hb', .012, .012, .36, (x0 + .5 + k * 2, y, 2.38), Br, seg=8) for k in range(int(L / 2)) for y in (.55, -.75)] + [T.tube('rk', [(x0, 1.12 + d, 2.28), (x1, 1.12 + d, 2.28)], .012, Br) for d in (0, .1, .2)]
    P += [T.cyl('p', .024, .024, Hh, (x, y, Hh / 2), Br, seg=16) for x, y in ((-2.05, .30), (3.0, -.2), (-5.2, .30))]
    for x in (x0, x1): P += [T.box('en', (.1, 3.0, Hh), (x, 0, Hh / 2), Wd), B.rbox('ed', (.06, .8, 1.95), (x + (.08 if x == x0 else -.08), .2, .98), W.M('TrDoor', '#1f8f8a', .4), None, .03)]
    P += [B.rbox('bag', (.52, .24, .30), (-3.0, 1.18, 2.45), W.M('Bag1', '#ff6a5a', .7), None, .05), B.rbox('bag', (.40, .24, .22), (-.6, 1.18, 2.41), W.M('Bag2', '#ffc23a', .7), None, .05)]
    P += [T.sphere('gl', .13, (x, -.1, Hh - .14), B.glow('CarLamp', '#ffe0a0', 1.7), (1, 1, .7), 20, 12) for x in (-5.5, -3.5, -1.5, .5, 2.5, 4.4)] + [T.cyl('gc', .15, .15, .04, (x, -.1, Hh - .03), Br, seg=24) for x in (-5.5, -3.5, -1.5, .5, 2.5, 4.4)]
    W.put(W.join(P, 'CarM'), (0, 0, 0)); g = W.tiles('CarFloor', '#2a7f86', '#ffe0b0', '#1f5a66', .40, .22); T.box('cfl', (L, 3.4, .06), ((x0 + x1) / 2, -.2, -.03), g)
    m = rush_mat(); T.box('rush', (60, .02, 12), (0, 5.0, 1.5), m).visible_shadow = False
    for f in (-1, F + 4): W.V.key_val(m, 'T', f, f * .72)
    H = W.H.setdefault('linear_mats', []); H.append(m)
    gl = W.mk('CarGlass'); q = gl.xyz(gl.g.outputs['Position']); tr = gl.N.new('ShaderNodeBsdfTransparent'); em = gl.N.new('ShaderNodeEmission'); s_ = gl.math('ADD', q['X'], gl.math('MULTIPLY', q['Z'], .6)); fr = gl.math('FRACT', gl.math('MULTIPLY', s_, .55)); gl.L.new(gl.math('MULTIPLY', gl.math('ADD', gl.math('MULTIPLY', gl.rng(fr, .30, .31), gl.rng(fr, .42, .41)), gl.math('MULTIPLY', gl.rng(fr, .46, .47), gl.rng(fr, .50, .49))), .07 * T.gain()), em.inputs[1]); ad = gl.N.new('ShaderNodeAddShader'); gl.L.new(tr.outputs[0], ad.inputs[0]); gl.L.new(em.outputs[0], ad.inputs[1]); gl.L.new(ad.outputs[0], gl.N['Material Output'].inputs['Surface']); o = T.box('cglass', (L, .01, 1.6), ((x0 + x1) / 2, Y + .02, 1.5), gl.m); o.visible_shadow = o.visible_diffuse = False
    st = W._once('P_strap', lambda: [T.box('s1', (.045, .012, .26), (0, 0, -.13), W.M('StrapL', '#7a3a2a', .7)), T.tube('s2', [(.0, 0, -.26), (-.075, 0, -.39), (.075, 0, -.39), (0, 0, -.26)], .013, Cr)])
    for k in range(int(L / .62)):
        for j, y in enumerate((.55, -.75)):
            o = W.put(st, (x0 + .4 + k * .62, y, 2.19))
            for f in range(-3, F + 8, 4): o.rotation_euler = (.05 * math.sin(f * .3 + k), .20 * math.sin(f * .45 + k * .35 + j), 0); o.keyframe_insert('rotation_euler', frame=f)
def linear_mats():
    """After W.finish(): node values that must run evenly."""
    for m in W.H.get('linear_mats', []):
        for fc in B._fcurves(m.node_tree.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def newspaper(parent, w=.44, h=.56):
    """Open paper, front (print) to -Y of its empty, no letters: bars + a picture. Returns (empty, left page, right page): page.rotation_euler.z opens it (0 = flat)."""
    e = B.empty('Paper', (0, 0, 0), parent); Pp = W.M('NewsP', '#fff4dc', .9); In = W.M('NewsI', '#a89c98', .9); Pc = W.M('NewsPic', '#4fb4c8', .8); P2 = W.M('NewsPic2', '#ff8a5a', .8); out = [e]
    for s_ in (-1, 1):
        p = B.empty('page', (0, 0, 0), e); q = [T.box('pg', (w, .006, h), (s_ * w / 2, 0, 0), Pp)]
        for side in (-1, 1):
            y = side * .0045; q += [T.box('ln', (w * .84, .003, .035), (s_ * w / 2, y, h / 2 - .05), In)] + [T.box('ln', (w * .38, .003, .014), (s_ * w / 2 + d * w * .22, y, h / 2 - .29 - k * .034), In) for k in range(7) for d in (-1, 1)] + [T.box('pc', (w * .84, .003, .15), (s_ * w / 2, y, h / 2 - .165), Pc if s_ > 0 else P2), T.sphere('sn', .035, (s_ * w / 2 + .08, y, h / 2 - .14), W.M('NewsSun', '#ffd23f', .8), (1, .06, 1), 14, 8)]
        W.put(W.join(q, f'PgM{s_}'), (0, 0, 0), parent=p); out.append(p)
    return out
