"""Helpers for shots 02-04 (Stolen Sun).   import kit_q1 as Q   (after `import world as W`)
WAVE   w = Q.Wave(T, C0) parametric curling wave: w.point(s, k, A, c) ; Q.sea_wave_mat() one material for wave + harbour (freezes from the foot up with the 'FreezeZ' value)
SET    Q.quay() stone harbour mole with kerb, bollards, lamps | Q.cafe_table() | Q.ferry() | Q.gull()
STREET Q.torch(c, side) small flashlight with a beam cone | Q.ladder(L)
"""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
import world as W
import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A
rad = math.radians; M = B.mat; K = W.K; V = W.V; sm = W.sm; two = W.two
def lin(c): return (*B.lin(c), 1)
def lerp(a, b, t): return a + (b - a) * t
def keyval(m, node, pts):
    for f, v in pts: V.key_val(m, node, f, v)
def own(objs, parent):
    for o in objs: o.parent = parent
    return objs

# ==================================================================================== THE WAVE
SWELL = [(-3.0, 0), (-2.2, .015), (-1.55, .10), (-1.0, .33), (-.55, .68), (-.18, .93), (.03, .99), (.14, .965), (.23, .92), (.30, .87), (.345, .82), (.39, .755), (.44, .67), (.50, .565), (.57, .45), (.66, .325), (.79, .195), (.97, .09), (1.25, .025), (1.7, 0), (2.4, 0)]
BREAK = [(-3.0, 0), (-2.2, .03), (-1.55, .16), (-1.0, .42), (-.55, .74), (-.12, .96), (.32, 1.03), (.72, .93), (1.00, .71), (1.13, .47), (1.10, .33), (.99, .47), (.80, .65), (.50, .775), (.18, .745), (-.05, .58), (-.13, .36), (-.02, .15), (.30, .03), (.95, 0), (2.4, 0)]
TIP = 10
def spline(P, u):
    """Catmull-Rom through P at u in 0..len-1 (numpy, any shape of u)."""
    P = np.asarray(P, float); n = P.shape[0]; i = np.clip(np.floor(u).astype(int), 0, n - 2); t = (u - i)[..., None]
    p0, p1, p2, p3 = P[np.clip(i - 1, 0, n - 1)], P[i], P[i + 1], P[np.clip(i + 2, 0, n - 1)]
    return .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
def sm_np(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Wave:
    """Breaking wave. Crest runs along dir (degrees, 0 = +X), it travels and curls to the right-hand side of dir. s = metres along the crest, k = control index 0..20 (0 back foot, 6 crest, 10 tip of the lip, 16 hollow, 20 front foot)."""
    def __init__(s, O=(-2, -131), crest=42.0, z0=-3.0, half=66.0, ns=190, nk=150, seed=4):
        a = rad(crest); s.C = Vector((math.cos(a), math.sin(a), 0)); s.P = Vector((math.sin(a), -math.cos(a), 0)); s.O = Vector((O[0], O[1], 0)); s.z0 = z0; s.seed = seed
        q = np.linspace(-1, 1, ns); s.S = np.sign(q) * np.abs(q) ** 1.35 * half
        kk = np.linspace(0, 1, nk); w = 1.0 + 1.6 * np.exp(-((kk - .52) / .16) ** 2); w = np.cumsum(w); s.Kk = (w - w[0]) / (w[-1] - w[0]) * 20
        s.rib = np.array([noise.noise(Vector((x * .62, 3.1, seed))) for x in s.S]); s.rib2 = np.array([noise.noise(Vector((x * 1.9, 7.7, seed))) for x in s.S]); s.big = np.array([noise.noise(Vector((x * .11, 1.3, seed))) for x in s.S])
    def shape(s, S, KK, Am, cu, adv=0.0, rib=0.0, rib2=0.0, big=0.0):
        """Local (p, z) in metres for arrays S, KK (same shape)."""
        am = Am * np.exp(-((S - 2) / 16.5) ** 2) * (1 + .10 * big); c = cu * np.exp(-((S - 1.5) / 11.0) ** 2); c = np.clip(c * (1 + .22 * big), 0, 1.08)[..., None]
        P = spline(SWELL, KK) * (1 - c) + spline(BREAK, KK) * c; lip = np.exp(-((KK - TIP) / 1.5) ** 2); lp = lip * c[..., 0]
        w = .30 * Am + .70 * am + 1.0; p = P[..., 0] * w * .80; z = P[..., 1] * am
        p = p + lp * (.75 * rib + .42 * rib2) * am * .085; z = z - lp * (.9 * rib2 + .6 * rib) * am * .075                      # torn, fingered lip
        fc = np.exp(-((KK - 14.5) / 2.6) ** 2) + .6 * np.exp(-((KK - 7.5) / 1.8) ** 2); p = p + fc * (.030 * rib + .016 * rib2) * am    # ribs up the face
        z = z - .22 * sm_np(KK, 19.0, 20.0) - .22 * sm_np(-KK, -1.0, 0.0)                                               # edges dive under the flat sea: no seam
        return p + adv + 2.4 * np.exp(-(S / 15.0) ** 2) * cu, z
    def point(s, S, k, Am, cu, adv=0.0):
        p, z = s.shape(np.array([float(S)]), np.array([float(k)]), Am, cu, adv); return s.O + s.C * S + s.P * float(p[0]) + Vector((0, 0, s.z0 + float(z[0])))
    def verts(s, Am, cu, adv):
        S, KK = np.meshgrid(s.S, s.Kk, indexing='ij'); f = lambda a: np.broadcast_to(a[:, None], S.shape); p, z = s.shape(S, KK, Am, cu, adv, f(s.rib), f(s.rib2), f(s.big))
        x = s.O.x + s.C.x * S + s.P.x * p; y = s.O.y + s.C.y * S + s.P.y * p; return np.stack([x, y, s.z0 + z], -1).reshape(-1, 3)
    def build(s, m, keys):
        """keys = [(frame, height, curl 0..1, metres travelled)] -> mesh with one morph target per key."""
        ns, nk = len(s.S), len(s.Kk); co = s.verts(*keys[0][1:]); idx = np.arange(ns * nk).reshape(ns, nk); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new('WaveSea'); me.from_pydata(co.tolist(), [], q[:, ::-1].tolist()); me.materials.append(m); me.shade_smooth()
        last = s.verts(*keys[-1][1:]).reshape(ns, nk, 3); arc = np.concatenate([np.zeros((ns, 1)), np.cumsum(np.linalg.norm(np.diff(last, axis=1), axis=2), 1)], 1); arc -= arc[:, [np.argmin(abs(s.Kk - TIP))]]
        SS = np.broadcast_to(s.S[:, None], (ns, nk)); lip = np.exp(-(np.where(s.Kk < TIP, (s.Kk - TIP) / 4.2, (s.Kk - TIP) / 2.0)) ** 2)[None, :] * np.exp(-((SS - 1.5) / 15.0) ** 2); am = np.exp(-((SS - 2) / 16.5) ** 2) * np.clip(np.minimum(s.Kk, 20 - s.Kk) / 3.0, 0, 1)[None, :]
        lv = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', lv)
        hol = np.exp(-((s.Kk - 14.2) / 2.3) ** 2)[None, :] * np.exp(-((SS - 1.5) / 12.0) ** 2)
        for n, a, b in (('Flow', SS, arc), ('Aux', lip, am), ('Hol', hol, hol)): u = me.uv_layers.new(name=n); u.data.foreach_set('uv', np.stack([a.reshape(-1)[lv], b.reshape(-1)[lv]], -1).astype(np.float32).ravel())
        o = bpy.data.objects.new('WaveSea', me); T.link(o); o.shape_key_add(name='Basis'); ks = []
        for i, k in enumerate(keys[1:]): sk = o.shape_key_add(name=f'k{i}'); sk.data.foreach_set('co', s.verts(*k[1:]).astype(np.float32).ravel()); sk.value = 0; ks.append(sk)
        for i, sk in enumerate(ks):
            fr = [k[0] for k in keys]; pts = [(fr[i], 0), (fr[i + 1], 1)] + ([(fr[i + 2], 0)] if i + 2 < len(fr) else [])
            for f, v in pts: sk.value = v; sk.keyframe_insert('value', frame=f)
        for fc in B._fcurves(me.shape_keys.animation_data.action):
            for p in fc.keyframe_points: p.interpolation = 'LINEAR'
        s.obj = o; return o

def sea_wave_mat():
    """Harbour water + wave in one: teal water with foam streaks -> ice-white with glowing cracks. Values: SeaT (chop), FlowT (streaks run up the face), FreezeZ (freezing front height, m), IceGlow."""
    g = W.mk('SeaWave'); p = g.p; P = g.g.outputs['Position']; q = g.xyz(P); N = g.N; L = g.L
    def uv(n): u = N.new('ShaderNodeUVMap'); u.uv_map = n; return g.xyz(u.outputs[0])
    fl, ax = uv('Flow'), uv('Aux'); lip, am = ax['X'], ax['Y']; ft = g.val('FlowT', 0.0); tm = g.val('SeaT', 0.0); fz = g.val('FreezeZ', -9.0)
    def comb(a, b, c=0.0):
        n = N.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    nz = g.noise(P, .012, 4); nz2 = g.noise(P, .10, 4); lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; hz = g.math('ADD', q['Z'], 3.0)
    # --- water
    st1 = g.noise(comb(g.math('MULTIPLY', fl['X'], 1.05), g.math('MULTIPLY', g.math('ADD', fl['Y'], ft), .13), 1.0), 1.0, 4, .7); st2 = g.noise(comb(g.math('MULTIPLY', fl['X'], 3.2), g.math('MULTIPLY', g.math('ADD', fl['Y'], ft), .33), 5.0), 1.0, 3, .5)
    wat = g.mix(g.rng(nz, .35, .65), '#1272c4', '#2cbcd2'); wav = g.ramp(g.math('ADD', g.rng(hz, 0, 17), g.math('MULTIPLY', st1, .25)), [(.10, '#0f63bb'), (.45, '#1488d6'), (.75, '#1fbcd8'), (1.0, '#66e6dc')]); wat = g.mix(am, wat, wav); wat = g.mix(g.math('MULTIPLY', lw.outputs['Facing'], .40), wat, '#bfefff')
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = .16; wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = .22; wn.inputs['Detail'].default_value = 4; L.new(P, wn.inputs['Vector']); ws = N.new('ShaderNodeVectorMath'); ws.operation = 'SCALE'; ws.inputs['Scale'].default_value = 8.0; L.new(wn.outputs['Color'], ws.inputs[0]); wa = N.new('ShaderNodeVectorMath'); L.new(P, wa.inputs[0]); L.new(ws.outputs[0], wa.inputs[1]); L.new(wa.outputs[0], vo.inputs['Vector']); ck = vo.outputs['Distance']
    foam = g.math('MAXIMUM', g.math('MULTIPLY', am, g.math('MULTIPLY', g.rng(st1, .56, .68), g.rng(st2, .36, .62))), g.rng(g.math('ADD', g.math('MULTIPLY', lip, 1.05), g.math('MULTIPLY', g.math('SUBTRACT', st2, .5), 1.1)), .52, .86)); foot = g.math('MULTIPLY', g.math('MULTIPLY', g.rng(hz, 2.6, .5), am), g.rng(g.noise(P, .42, 5, .8), .48, .60)); foam = g.math('MAXIMUM', foam, g.math('MULTIPLY', foot, .85)); wat = g.mix(foam, wat, '#f2fdff')
    # --- ice
    ice = g.mix(g.rng(nz2, .35, .65), '#5fa8f0', '#c4e8ff'); up = g.xyz(g.g.outputs['Normal'])['Z']; wi = g.mix(g.rng(st1, .30, .62), '#a6d8ff', '#f0fbff'); wi = g.mix(g.rng(st2, .50, .72, 0, .75), wi, '#ffffff'); wi = g.mix(g.rng(g.math('ADD', up, g.math('MULTIPLY', nz2, .4)), .30, .85, 0, .85), wi, '#f4fbff'); wi = g.mix(g.rng(lip, .35, .95, 0, .80), wi, '#ffffff'); wi = g.mix(g.math('MULTIPLY', uv('Hol')['X'], .62), wi, '#4a9cf2'); ice = g.mix(am, ice, wi); ice = g.mix(g.rng(ck, .030, .005), ice, '#f2fbff')
    d = g.math('SUBTRACT', fz, g.math('ADD', q['Z'], g.math('MULTIPLY', g.math('SUBTRACT', g.noise(P, .30, 4), .5), 7.0))); k = g.rng(d, -.25, .55); H_ = g.math('MULTIPLY', g.rng(d, -.5, .1), g.rng(d, 2.4, .2))
    L.new(g.mix(k, wat, ice), p.inputs['Base Color']); L.new(g.rng(k, 0, 1, .10, .17), p.inputs['Roughness']); 
    vf = N.new('ShaderNodeTexVoronoi'); vf.feature = 'DISTANCE_TO_EDGE'; vf.inputs['Scale'].default_value = .21; va = N.new('ShaderNodeVectorMath'); L.new(P, va.inputs[0]); w2 = N.new('ShaderNodeVectorMath'); w2.operation = 'SCALE'; w2.inputs['Scale'].default_value = 3.5; L.new(wn.outputs['Color'], w2.inputs[0]); L.new(w2.outputs[0], va.inputs[1]); L.new(va.outputs[0], vf.inputs['Vector']); crk = g.math('MULTIPLY', g.math('MULTIPLY', g.rng(vf.outputs["Distance"], .010, .002), am), k)
    ig = g.val('IceGlow', 1.0); thin = g.math('MULTIPLY', g.rng(lip, .15, .9), g.math('SUBTRACT', 1.0, k)); L.new(g.mix(g.rng(H_, 0, .6), g.mix(g.rng(crk, 0, .3), '#8fd0ff', '#b8f8ff'), '#c8fdff'), p.inputs['Emission Color']); L.new(g.math('MULTIPLY', g.math('ADD', g.math('ADD', g.math('MULTIPLY', H_, g.math('ADD', g.math('MULTIPLY', am, .62), .22)), g.math('MULTIPLY', g.math('MULTIPLY', crk, .55), ig)), g.math('ADD', g.math('MULTIPLY', thin, .16), g.math('MULTIPLY', g.math('MULTIPLY', k, am), .17))), T.gain()), p.inputs['Emission Strength'])
    mv = comb(q['X'], g.math('ADD', q['Y'], tm), g.math('MULTIPLY', tm, .6)); h1 = g.math('ADD', g.noise(mv, .30, 3), g.math('MULTIPLY', g.noise(mv, 1.4, 3), .35)); h1 = g.math('MULTIPLY', h1, g.math('SUBTRACT', 1.0, g.math('MULTIPLY', am, .6))); hw = g.math('ADD', h1, g.math('MULTIPLY', am, g.math('ADD', g.math('MULTIPLY', st1, .9), g.math('MULTIPLY', st2, .5)))); hi = g.math('ADD', g.math('MULTIPLY', am, g.math('ADD', g.math('MULTIPLY', st2, .9), g.math('MULTIPLY', g.rng(vf.outputs['Distance'], 0, .10), .45))), g.math('MULTIPLY', h1, .18))
    b = N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = .8; b.inputs['Strength'].default_value = .55; mx = g.math('ADD', g.math('MULTIPLY', hw, g.math('SUBTRACT', 1.0, k)), g.math('MULTIPLY', hi, k)); L.new(mx, b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal']); T.add_haze(N, L, p); return g.m
def sea_plane(m, z=-3.05):
    L_ = 9000; bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, z)) for x, y in ((-L_, -L_), (L_, -L_), (L_, L_), (-L_, L_))]); return T.mesh_obj('SeaFlat', bm, m)
def threads(s):
    """Stills honour RTHREADS too (render_anim already does)."""
    import os
    if os.environ.get('RTHREADS'): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ['RTHREADS'])

# ==================================================================================== HARBOUR SET
def quay(y=-166.0, x=(-60, 60), lamps=(), bollards=()):
    """Old stone harbour mole: paved top at z 0, big kerb stones, iron bollards with rope, wall down into the water. Front edge at y, land side towards -Y."""
    Pv = BT.tex_mat('QuayPave', '#a99fc4', '#958bb4', '#6a6292', scale=.95, bw=1.0, rh=.5, msize=.03, offset=.5, rough=.75); Wl = BT.tex_mat('QuayWall', '#8f88ac', '#7f789e', '#554f78', scale=.7, msize=.03, offset=.5, rough=.8); r = random.Random(4)
    T.box('quayTop', (x[1] - x[0], 40, .5), ((x[0] + x[1]) / 2, y - 20 - .02, -.25), Pv); T.box('quayWall', (x[1] - x[0], 1.2, 8), ((x[0] + x[1]) / 2, y - .62, -4.3), Wl); L_ = []; u = x[0]
    Ks = [M(f'QuayKerb{k}', c, .7) for k, c in enumerate(('#c9bfdc', '#b8aed0', '#d8cde6'))]; o = []
    while u < x[1]:
        l = r.uniform(1.1, 1.7)
        if abs(u) < 12: o.append(B.rbox('kb', (l - .03, .72, .30), (u + l / 2, y - .34, .12), Ks[r.randrange(3)], None, .05))
        else: L_.append(((l - .03, .72, .30), (u + l / 2, y - .34, .12), Ks[r.randrange(3)]))
        u += l
    W.put(W._boxes('kerbs', L_), (0, 0, 0)); I = M('QuayIron', '#2f3560', .35, .5); Rp = two('QuayRope', '#e8c98a', '#c79a56', 14, .9)
    for q in o: pass
    for bx in bollards:
        W.put(W.join([T.cyl('b1', .24, .18, .10, (0, 0, .05), I, seg=20), T.cyl('b2', .15, .13, .50, (0, 0, .32), I, seg=20), T.sphere('b3', .21, (0, 0, .60), I, (1, 1, .62), 20, 12), T.cyl('b4', .045, .045, .56, (0, 0, .42), I, seg=10, rot=(0, rad(90), 0))], f'bollard{bx}'), (bx, y - .95, 0))
        for k in range(3): T.tube(f'rp{bx}{k}', [(bx + math.cos(i * math.tau / 12) * .185, y - .95 + math.sin(i * math.tau / 12) * .185, .16 + k * .065 + .012 * math.sin(i * 1.7)) for i in range(13)], .036, Rp)
        T.tube(f'rl{bx}', [(bx + .1, y - .80, .20), (bx + .25, y - .45, .34), (bx + .42, y - .04, .26), (bx + .5, y + .06, -.6), (bx + .52, y + .1, -3.2)], .036, Rp)
    for lx, ly in lamps: W.street_lamp(lx, ly, 0, 0)
def checks(name='CafeCheck', a='#f2394f', b='#fff4e6', n=7.0):
    """Red and white checked cloth (UV)."""
    if name in B._M: return B._M[name]
    g = W.mk(name); u = g.N.new('ShaderNodeUVMap'); c = g.N.new('ShaderNodeTexChecker'); c.inputs['Scale'].default_value = n; c.inputs['Color1'].default_value = lin(a); c.inputs['Color2'].default_value = lin(b); g.L.new(u.outputs[0], c.inputs['Vector']); g.L.new(c.outputs[0], g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .85; T.add_haze(g.N, g.L, g.p); return g.m
def cloth(R=.52, drop=.30, z=.76):
    """Round table cloth with soft folds and a fluttering-free hem (one mesh, UV checks)."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); n = 72; rs = [0.001, .2, .4, R - .02, R, R + .008] + [None] * 7; rows = []; uvs = {}
    for i, rr in enumerate(rs):
        row = []
        for k in range(n):
            a = k * math.tau / n
            if rr is not None: r_, zz, fl = rr, z - (.004 if rr >= R else 0) - (.012 if rr > R else 0), rr
            else: t = (i - 5) / 7; r_ = R + .012 + (.035 + .05 * math.sin(a * 9 + .6 * math.sin(a * 2))) * t + .02 * t; zz = z - .012 - drop * t * (1 + .10 * math.sin(a * 4 + 1)); fl = R + drop * t
            v = bm.verts.new((math.cos(a) * r_, math.sin(a) * r_, zz)); uvs[v] = (math.cos(a) * fl + .5, math.sin(a) * fl + .5); row.append(v)
        rows.append(row)
    for i in range(len(rows) - 1):
        for k in range(n):
            f = bm.faces.new((rows[i][k], rows[i][(k + 1) % n], rows[i + 1][(k + 1) % n], rows[i + 1][k])); f.normal_flip()
            for l in f.loops: l[uv].uv = uvs[l.vert]
    return T.mesh_obj('CafeCloth', bm, checks(), smooth=True)
def cafe_table(loc, rz=0.0):
    """Round cafe table with a half-eaten lunch: checked cloth, bitten sandwich, soup cup, juice glass, fork, napkin. Children sit at table height .76. Returns (root, cup_top)."""
    e = B.empty('Cafe', loc, None, (0, 0, rad(rz))); I = M('QuayIron', '#2f3560', .35, .5); Cr = M('CafeCrust', '#d9954a', .8); Bd = M('CafeBread', '#ffdf9e', .9); P_ = M('CafePlate', '#fff8ee', .25); o = [cloth()]
    o += [T.cyl('leg', .05, .04, .74, (0, 0, .37), I, seg=12), T.cyl('ft', .30, .26, .05, (0, 0, .025), I, seg=24)]
    o += [T.cyl('pl', .19, .13, .024, (-.12, -.10, .775), P_, seg=36), T.cyl('pl2', .185, .185, .006, (-.12, -.10, .789), M('CafeRim', '#5fb8ff', .3), seg=36), T.cyl('pl3', .165, .165, .006, (-.12, -.10, .7915), P_, seg=36)]
    for k, (z, c, s_) in enumerate(((.812, Bd, 1), (.832, M('CafeSalad', '#5fd04a', .7), 1.06), (.846, M('CafeCheese', '#ffc52e', .5), 1.02), (.860, M('CafeTomato', '#ff4a3a', .5), 1.0), (.884, Bd, 1))):   # sandwich with a bite: C-shaped slab
        bm = bmesh.new(); th = .036 if k in (0, 4) else .014; pts = [(-.115 * s_, -.085 * s_), (.02, -.085 * s_), (.035, -.045), (.062, -.03), (.066, .005), (.095, .02), (.115 * s_, .05), (.115 * s_, .085 * s_), (-.115 * s_, .085 * s_)]; f = bm.faces.new([bm.verts.new((x, y, -th / 2)) for x, y in pts]); r_ = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r_['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, th)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); q = T.mesh_obj('sw', bm, c); q.location = (-.12, -.10, z); q.rotation_euler = (0, 0, .5); o.append(q)
    for k, (dx, dy) in enumerate(((.10, .02), (.04, -.13), (-.02, .12))): o.append(T.sphere('crumb', .012, (-.12 + dx, -.10 + dy, .80), Cr, seg=8, ring=6))
    Cu = M('CafeCup', '#ffb92e', .3); o += [T.cyl('sc', .12, .10, .014, (.20, .06, .772), P_, seg=28), T.cyl('cp', .055, .080, .11, (.20, .06, .834), Cu, seg=28), T.cyl('ci', .072, .072, .004, (.20, .06, .889), M('CafeSoup', '#a8522a', .15), seg=28)]
    o.append(T.tube('hd', [(.20 + .075, .06, .87), (.20 + .125, .06, .872), (.20 + .128, .06, .82), (.20 + .066, .06, .805)], .011, Cu)); o += [T.cyl('gl', .036, .045, .15, (-.02, .24, .835), M('CafeJuice', '#ff8a2a', .1), seg=20), T.cyl('gt', .046, .047, .03, (-.02, .24, .925), M('CafeGlass', '#dff4ff', .05), seg=20), T.cyl('st', .007, .007, .24, (.005, .24, .97), M('CafeStraw', '#ff5d8f', .4), seg=8, rot=(0, .28, 0))]
    o += [T.box('kn', (.012, .20, .006), (.12, -.20, .768), M('CafeSteel', '#e6ecff', .2, .8)), T.box('np', (.13, .16, .008), (.20, -.22, .765), M('CafeNap', '#ffffff', .9), rot=(0, 0, .3))]; own(o, e); return e
def steam(root, loc, f_freeze, F, n=3):
    """Steam curls over the cup: they rise and wave, then turn to standing frost curls at f_freeze."""
    g = W.mk('SteamIce'); em = g.N.new('ShaderNodeEmission'); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); fz = g.val('Frz', 0.0); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; g.L.new(g.mix(fz, '#ffffff', g.mix(lw.outputs['Facing'], '#8fdcff', '#f2fdff')), em.inputs['Color']); em.inputs['Strength'].default_value = .85 * T.gain(); z = g.xyz(g.tc.outputs['Generated'])['Z']; al = g.math('MULTIPLY', g.rng(lw.outputs['Facing'], 1.0, .2), g.math('MULTIPLY', g.rng(z, 1.0, .55), .55)); g.L.new(g.math('ADD', g.math('MULTIPLY', al, g.math('SUBTRACT', 1.0, fz)), g.math('MULTIPLY', fz, .97)), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface'])
    keyval(g.m, 'Frz', ((-1, 0), (f_freeze, 0), (f_freeze + 6, 1), (F + 3, 1))); out = []
    for k in range(n):
        N_ = 26; m_ = 10; bm = bmesh.new(); h = .34 + .10 * (k % 2)
        def cen(i, ph): t = i / (N_ - 1); return Vector(((k - (n - 1) / 2) * .035 + math.sin(t * 9 + ph + k * 2.1) * .052 * (.2 + t), math.cos(t * 7 + ph * .8 + k) * .03 * t, t * h)), .019 * math.sin(math.pi * min(1, .18 + t * .82)) ** .7 + .002
        def ring(ph): return [c + Vector((math.cos(a) * r, math.sin(a) * r, 0)) for i in range(N_) for c, r in [cen(i, ph)] for a in [j * math.tau / m_ for j in range(m_)]]
        vs = [bm.verts.new(q) for q in ring(0)]; [bm.faces.new((vs[i * m_ + j], vs[i * m_ + (j + 1) % m_], vs[(i + 1) * m_ + (j + 1) % m_], vs[(i + 1) * m_ + j])) for i in range(N_ - 1) for j in range(m_)]
        o = T.mesh_obj(f'steam{k}', bm, g.m, smooth=True); o.parent = root; o.location = loc; o.visible_shadow = False; o.shape_key_add(name='Basis'); fr = list(range(-1, f_freeze + 3, 3))
        for i, f in enumerate(fr[1:]): sk = o.shape_key_add(name=f's{i}'); [setattr(sk.data[j], 'co', q) for j, q in enumerate(ring(-(i + 1) * .85))]; [(setattr(sk, 'value', v), sk.keyframe_insert('value', frame=ff)) for ff, v in ((fr[i], 0), (f, 1)) + (((fr[i + 2], 0),) if i + 2 < len(fr) else ())]
        out.append(o)
    return out
def bistro_chair(loc, rz):
    I = M('ChairTeal', '#18b8b0', .4, .2); e = B.empty('Chair', loc, None, (0, 0, rad(rz))); o = [T.cyl('s', .20, .20, .035, (0, 0, .45), I, seg=28), T.tube('b', [(-.17, .13, .45), (-.18, .19, .80), (0, .22, .95), (.18, .19, .80), (.17, .13, .45)], .017, I)] + [T.tube(f'l{x}{y}', [(x * .12, y * .12, .44), (x * .19, y * .19, 0)], .016, I) for x in (-1, 1) for y in (-1, 1)] + [T.tube(f'bk{x}', [(x * .07, .15, .46), (x * .07, .215, .88)], .012, I) for x in (-1, 0, 1)]; W.put(W.join(o, f'chair{rz}'), (0, 0, 0), parent=e); return e

# ==================================================================================== FERRY, GULL
def ferry(name='Ferry', L=18.0, folk=6):
    """Red and white two-deck harbour ferry, bow at -Y, keel z 0: lit windows, railings, wheelhouse, red funnel with a gold star, life rings, boats, light string. Returns (root, people, horn position)."""
    e = B.empty(name); R_ = M('FerryRed', '#e8323f', .4); Wt = M('FerryWhite', '#fff6ea', .45); Go = M('FerryGold', '#ffc84a', .3, .4); Dk = two('FerryDeck', '#c98f58', '#b57c48', 3, .7); Wn = M('FerryLamp', '#ffc86a', .3, emit=1.25); Bl = M('FerryBlack', '#272c50', .5); Or = M('FerryOrange', '#ff8a2a', .5); Lb = M('FerryLampW', '#fff0c0', .3, emit=2.0); St = M('FerrySteel', '#dfe6f5', .35, .4)
    h = K.hull(name + 'h', L, 6.0, 2.7, low='#c9252f', top='#e8323f', stripe='#fff6ea', sheer=.22, blunt=.65, deck='#c98f58'); h.parent = e; o = []; d1, d2, d3 = 2.35, 4.75, 6.95
    def panes(x, y0, y1, z, n, w=.78, hh=.85):
        for k in range(n):
            y = lerp(y0, y1, k / (n - 1))
            for s in (-1, 1): o.append(T.box('w', (.06, w, hh), (s * x, y, z), Wn)); o.append(T.box('wf', (.04, w + .18, hh + .18), (s * (x - .012), y, z), M('FerryFrame', '#c9d4f0', .5)))
    o += [B.rbox('c1', (4.9, 12.0, 2.3), (0, 1.2, d1 + 1.15), Wt, None, .15), T.box('b1', (4.96, 12.06, .28), (0, 1.2, d1 + .30), R_), B.rbox('s2', (5.7, 13.6, .22), (0, 1.0, d2), Wt, None, .08), T.box('dk2', (5.4, 13.2, .03), (0, 1.0, d2 + .125), Dk)]; panes(2.46, -3.8, 6.2, d1 + 1.30, 9)
    o += [B.rbox('c2', (3.7, 7.4, 2.0), (0, 2.6, d2 + 1.1), Wt, None, .15), T.box('b2', (3.76, 7.46, .22), (0, 2.6, d2 + .30), R_), B.rbox('s3', (4.4, 8.2, .18), (0, 2.5, d3), R_, None, .06)]; panes(1.86, -.2, 5.4, d2 + 1.25, 6)
    o += [B.rbox('wh', (3.0, 2.3, 1.9), (0, -.4, d3 + 1.0), Wt, None, .2), B.rbox('wr', (3.5, 2.9, .18), (0, -.45, d3 + 2.02), R_, None, .06), T.box('wg', (2.5, .06, .85), (0, -1.56, d3 + 1.2), Wn), T.box('wg2', (3.06, 1.5, .8), (0, -.4, d3 + 1.2), Wn)]
    o += [T.box('wm', (.07, .09, .86), (x, -1.57, d3 + 1.2), Wt) for x in (-.62, 0, .62)]
    o += [T.cyl('fn', .95, .80, 3.0, (0, 3.6, d3 + 1.5), R_, seg=28), T.cyl('fb', .885, .86, .55, (0, 3.6, d3 + 1.9), Wt, seg=28), T.cyl('ft', .86, .86, .45, (0, 3.6, d3 + 3.05), Bl, seg=28)]
    for s in (-1, 1): q = W.put(W.star_mesh(), (s * .90, 3.6, d3 + 1.95), (0, 0, rad(90)), .30); q.data = q.data.copy(); q.data.materials.clear(); q.data.materials.append(Go); q.parent = e
    o += [T.cyl('ms', .07, .04, 3.6, (0, 1.0, d3 + 1.9), St, seg=8), T.sphere('ml', .16, (0, 1.0, d3 + 3.75), Lb, seg=12, ring=8), T.cyl('hn', .20, .07, .8, (.9, -.1, d3 + 2.4), Go, seg=16, rot=(rad(-80), 0, 0))]
    def rail(pts, z, hh=1.0):
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = Vector((*a, z)), Vector((*b, z)); l = (b - a).length; n = max(1, round(l / 1.1)); an = math.atan2((b - a).y, (b - a).x)
            o.extend(T.box('rl', (l, .05, .05), (a + b) / 2 + Vector((0, 0, q)), St, rot=(0, 0, an)) for q in (hh, hh * .52)); o.extend(T.box('rp', (.05, .05, hh), a.lerp(b, i / n) + Vector((0, 0, hh / 2)), St) for i in range(n + 1))
    rail([(-2.65, 7.6), (-2.65, -5.6), (2.65, -5.6), (2.65, 7.6), (-2.65, 7.6)], d2 + .12); rail([(-2.55, -4.9), (-1.9, -7.4), (0, -8.6), (1.9, -7.4), (2.55, -4.9)], d1 + .25, .9)
    for s in (-1, 1):
        for y in (-1.6, 6.9):
            for k in range(8): a = (k + .5) * math.tau / 8; o.append(T.box('lr', (.13, .30, .16), (s * 2.92, y + math.cos(a) * .36, d2 - .75 + math.sin(a) * .36), Or if k % 2 else Wt, rot=(a + math.pi / 2, 0, 0)))
        o += [T.sphere('lb', 1.0, (s * 2.0, 5.0, d3 + .75), Or, (.52, 1.35, .46), 20, 12), T.box('lbk', (.08, .1, .8), (s * 2.0, 4.2, d3 + .45), St), T.box('lbk', (.08, .1, .8), (s * 2.0, 5.8, d3 + .45), St)]
    cols = [M('FerryBulb' + c, c, .3, emit=1.6) for c in ('#ffd84a', '#ff7ac8', '#5fe0ff', '#8fff9a')]
    for a, b, n in (((0, 1.0, d3 + 3.6), (0, -8.4, d1 + 1.4), 13), ((0, 1.0, d3 + 3.6), (0, 7.6, d2 + 1.3), 9)):
        a, b = Vector(a), Vector(b); f_ = lambda t: a.lerp(b, t) + Vector((0, 0, -.7 * math.sin(math.pi * t))); o.append(T.tube('gs', [f_(t / 8) for t in range(9)], .02, Bl)); o.extend(T.sphere('gb', .12, f_((k + .5) / n) - Vector((0, 0, .1)), cols[k % 4], seg=10, ring=7) for k in range(n))
    W.put(W.join(o, name + 'm'), (0, 0, 0), parent=e); ps = []
    for k, (x, y, rz) in enumerate(((-2.1, -4.2, -80), (-2.1, -1.9, -95), (-2.15, .6, -90), (-2.1, 6.4, -100), (-.9, -5.0, -30), (2.0, -3.0, 60))[:folk]): c = W.folk(k + 1, f'fp{k}'); c.root.parent = e; c.home = (x, y, d2 + .14, rz); ps.append(c)
    return e, ps, Vector((0, 3.6, d3 + 3.4))
def gull(name='Gull', s=1.0):
    """Round cartoon gull, beak to -Y. Returns (root, [wing roots], [eyelids])."""
    e = B.empty(name); Wh = M('GullWhite_', '#ffffff', .7, emit=.34); Gr = M('GullGrey_', '#8fa3d8', .7, emit=.22); Bk = M('GullTip_', '#2a2f55', .6); Or = M('GullBeak_', '#ff9a1f', .4, emit=.35); K_ = M('FaceInk', B.INK, .35, haze=False); o = [T.sphere('b', .30, (0, 0, 0), Wh, (.86, 1.35, .86), 28, 18), T.sphere('h', .235, (0, -.36, .20), Wh, (1, 1, 1), 28, 18), T.sphere('bk', .080, (0, -.63, .165), Or, (.85, 1.9, .62), 16, 10), T.sphere('tl', .16, (0, .48, .05), Gr, (1.1, 1.5, .28), 16, 10)]
    for x in (-1, 1): o += [T.sphere('ey', .055, (x * .105, -.560, .265), K_, (.8, .5, 1.25), 14, 10), T.sphere('eg', .018, (x * .105 + .012, -.592, .295), M('FaceWhite', '#ffffff', .4, haze=False), seg=8, ring=6), T.sphere('ft', .06, (x * .10, .16, -.27), Or, (.9, 1.5, .5), 10, 8)]
    q = own(o, e); ws, ls = [], []
    for x in (-1, 1):
        w = B.empty(f'{name}w{x}', (x * .20, -.02, .10), e); w2 = B.empty(f'{name}v{x}', (x * .52, 0, 0), w); own([T.sphere('w1', .30, (x * .26, 0, 0), Gr, (1.05, .72, .17), 20, 12)], w); own([T.sphere('w2', .26, (x * .22, .04, 0), Gr, (1.15, .60, .14), 20, 12), T.sphere('w3', .16, (x * .46, .07, 0), Bk, (1.15, .62, .16), 16, 10)], w2); ws.append((w, w2, x))
        l = T.sphere('lid', .066, (x * .105, -.556, .268), Wh, (.9, .62, 1.25), 14, 10); l.parent = e; ls.append(l)
    e.scale = (s,) * 3; return e, ws, ls
def bead_mat():
    """Clear ice: see-through in the middle, bright cyan-white rim."""
    if 'IceBead' in B._M: return B._M['IceBead']
    g = W.mk('IceBead'); tr = g.N.new('ShaderNodeBsdfTransparent'); em = g.N.new('ShaderNodeEmission'); gl = g.N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .06; mx = g.N.new('ShaderNodeMixShader'); mx2 = g.N.new('ShaderNodeMixShader'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .30; n = g.noise(g.tc.outputs['Object'], 3.2, 3, .6); em.inputs['Color'].default_value = lin('#aef0ff'); em.inputs['Strength'].default_value = .80 * T.gain(); tr.inputs[0].default_value = lin('#e4f8ff'); g.L.new(g.math('ADD', g.rng(lw.outputs['Facing'], .45, 1.0, .02, .80), g.rng(n, .64, .76, 0, .22)), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); mx2.inputs[0].default_value = .14; g.L.new(mx.outputs[0], mx2.inputs[1]); g.L.new(gl.outputs[0], mx2.inputs[2]); g.L.new(mx2.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def spray_mat():
    if 'SpraySea' in B._M: return B._M['SpraySea']
    g = W.mk('SpraySea'); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .4; c = g.mix(lw.outputs['Facing'], '#d4f6ff', '#7fd8ff'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .12; g.L.new(c, g.p.inputs['Emission Color']); g.p.inputs['Emission Strength'].default_value = .30 * T.gain(); T.add_haze(g.N, g.L, g.p); return g.m
def lantern(loc, s=1.0, c='#ffc45a', power=40.0):
    """Brass harbour lantern standing on a kerb, warm glowing glass."""
    e = B.empty('Lantern', loc); Br = M('LanternBrass', '#d99a2e', .3, .6); o = [T.cyl('a', .13, .11, .05, (0, 0, .025), Br, seg=20), T.cyl('g', .085, .085, .20, (0, 0, .15), M('LampLantern', c, .3, emit=2.2), seg=20), T.cyl('b', .12, .03, .10, (0, 0, .30), Br, seg=20), T.tube('h', [(-.10, 0, .25), (-.11, 0, .40), (0, 0, .48), (.11, 0, .40), (.10, 0, .25)], .010, Br)] + [T.cyl('r', .008, .008, .22, (math.cos(k * math.pi / 2) * .10, math.sin(k * math.pi / 2) * .10, .15), Br, seg=6) for k in range(4)]
    W.put(W.join(o, 'P_lant'), (0, 0, 0), parent=e); e.scale = (s,) * 3; W.light('LanternL', (loc[0], loc[1] - .35 * s, loc[2] + .30 * s), power, c, .15); return e
def lump_mat():
    """Rough ice lumps (same colours as the frozen wave)."""
    if 'LumpIce' in B._M: return B._M['LumpIce']
    g = W.mk('LumpIce'); up = g.xyz(g.g.outputs['Normal'])['Z']; c = g.mix(g.rng(g.math('ADD', up, g.math('MULTIPLY', g.noise(g.g.outputs['Position'], .8, 4), .5)), -.2, .9), '#8fc4fa', '#f4fcff'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .2; g.p.inputs['Coat Weight'].default_value = .3; g.L.new(c, g.p.inputs['Emission Color']); g.p.inputs['Emission Strength'].default_value = .10 * T.gain(); T.add_haze(g.N, g.L, g.p); return g.m
def coil(loc, R=.34, n=5, c=('#e8c98a', '#c79a56')):
    """Coil of thick harbour rope with a loose end."""
    Rp = two('QuayRope', c[0], c[1], 14, .9); pts = [(math.cos(i * .42) * (R - .028 * (i % 15) / 15 * (i // 45)), math.sin(i * .42) * R, .035 + .062 * i * .42 / math.tau) for i in range(int(n * 15))]; o = T.tube('coil', pts, .036, Rp); o.location = loc; e = T.tube('coile', [(R, 0, .035), (R + .2, .22, .035), (R + .55, .12, .035), (R + .75, -.12, .035), (R + 1.1, -.05, .035)], .036, Rp); e.location = loc; e.rotation_euler = (0, 0, -.5); return o
