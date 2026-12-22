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

# ==================================================================================== FROZEN STREET
def beam_mat(name='TorchBeam', c='#ffe9a8', k=.55):
    """Thin additive light cone: bright at the torch, fades along local -Z (length 1) and at the rim. Strength * object colour alpha-less red channel (key o.color)."""
    if name in B._M: return B._M[name]
    g = W.mk(name); em = g.N.new('ShaderNodeEmission'); tr = g.N.new('ShaderNodeBsdfTransparent'); ad = g.N.new('ShaderNodeAddShader'); z = g.math('MULTIPLY', g.xyz(g.tc.outputs['Object'])['Z'], -1.0); lw = g.N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; oi = g.N.new('ShaderNodeObjectInfo'); on = g.xyz(oi.outputs['Color'])['X']
    a = g.math('MULTIPLY', g.math('POWER', g.math('MAXIMUM', g.math('SUBTRACT', 1.0, z), 0.0), 2.5), g.math('POWER', g.math('SUBTRACT', 1.0, lw.outputs['Facing']), 1.4)); a = g.math('MULTIPLY', a, on); em.inputs['Color'].default_value = lin(c); g.L.new(g.math('MULTIPLY', a, k * T.gain()), em.inputs['Strength']); g.L.new(em.outputs[0], ad.inputs[0]); g.L.new(tr.outputs[0], ad.inputs[1]); g.L.new(ad.outputs[0], g.N['Material Output'].inputs['Surface']); return g.m
def torch(c, side='R', L=4.0, r=.62, col='#ff4f6d', spot=0.0, name=None):
    """Flashlight in the fist, beam along the forearm. Returns dict with key(f, on)."""
    U = c.U; n = name or c.name + 'to'; e = B.empty(n); BT.hold(c, e, side, (0, -.02, -1.10)); e.scale = (1.55,) * 3; L, r = L / 1.55, r / 1.55; Bd = M('Torch' + col, col, .35); St = M('TorchSteel', '#dfe6f5', .3, .5)
    own([T.cyl(n + 'b', .035, .035, .16, (0, 0, 0), Bd, seg=16), T.cyl(n + 'h', .058, .038, .07, (0, 0, -.11), St, seg=18), T.cyl(n + 'k', .038, .038, .02, (0, 0, .085), St, seg=16)], e)
    gl = W.mk('LampTorch') if 'LampTorch' not in B._M else None
    if gl: oi = gl.N.new('ShaderNodeObjectInfo'); on = gl.xyz(oi.outputs['Color'])['X']; gl.p.inputs['Base Color'].default_value = lin('#8f96b8'); gl.p.inputs['Emission Color'].default_value = lin('#fff2c0'); gl.L.new(gl.math('MULTIPLY', on, 4.0 * T.gain()), gl.p.inputs['Emission Strength'])
    ln = T.cyl(n + 'l', .052, .052, .012, (0, 0, -.150), B._M['LampTorch'], seg=18); ln.parent = e
    if 'P_beam' not in W._P:
        bm = bmesh.new(); N_ = 28; rows = [[bm.verts.new((math.cos(q * math.tau / N_) * (.05 + .95 * t), math.sin(q * math.tau / N_) * (.05 + .95 * t), -t)) for q in range(N_)] for t in (0, .15, .35, .6, .8, 1)]
        for i in range(5):
            for q in range(N_): bm.faces.new((rows[i][q], rows[i][(q + 1) % N_], rows[i + 1][(q + 1) % N_], rows[i + 1][q]))
        me = bpy.data.meshes.new('P_beam'); bm.to_mesh(me); bm.free(); me.materials.append(beam_mat()); me.shade_smooth(); W._P['P_beam'] = me
    bo = W.put(W._P['P_beam'], (0, 0, -.15), (0, 0, 0), (r, r, L), e); T.camera_only(bo); sp = None
    if spot:
        l = bpy.data.lights.new(n + 's', 'SPOT'); l.energy = 0; l.color = B.lin('#ffe2a0'); l.spot_size = 2 * math.atan(r / L) * 1.35; l.spot_blend = .5; l.shadow_soft_size = .05; sp = bpy.data.objects.new(n + 's', l); T.link(sp); sp.parent = e; sp.location = (0, 0, -.20)
    def key(f, on):
        for o in (ln, bo): o.color = (on, on, on, 1); o.keyframe_insert('color', frame=f)
        if sp: sp.data.energy = spot * on; sp.data.keyframe_insert('energy', frame=f)
    key(-1, 0); return dict(root=e, key=key, beam=bo, spot=sp)
def flick(t, f):
    """Torch clicks on at f with a short flicker."""
    for q, v in ((f - .4, 0), (f, 1.2), (f + .7, .25), (f + 1.3, 1)): t['key'](q, v)
def ladder(L=15.0, w=.52, name='Ladder'):
    """Very long wooden ladder. Axis = local Y (front end at -Y side y=0 .. L), rungs along X, iron bands and a red rag at the far end."""
    e = B.empty(name); Wd = glowy(two('LadderWood', '#ffb35a', '#e08a3a', 5, .7), '#ff9a3a', .16); Rg = glowy(two('LadderRung', '#ffd08a', '#f0aa58', 5, .7), '#ffb45a', .16); Ir = M('LadderIron', '#3a4470', .4, .5); o = []
    for x in (-1, 1): o.append(B.rbox('r', (.062, L, .10), (x * w / 2, L / 2, 0), Wd, None, .018))
    for k in range(int(L / .34)): o.append(T.cyl('g', .026, .026, w, (0, .22 + k * .34, 0), Rg, seg=10, rot=(0, rad(90), 0)))
    for y in (.05, L / 3, L * 2 / 3, L - .05): o += [T.box('i', (.068, .10, .098), (x * w / 2, y, 0), Ir) for x in (-1, 1)]
    q = W.put(W.join(o, name + 'm'), (0, 0, 0), parent=e); rg = T.tri_obj(name + 'rag', [(0, L - .1, -.02), (.16, L - .06, -.02), (.10, L - .02, -.55), (-.05, L - .1, -.50)], [(0, 1, 2, 3)], M('ScarfRag', '#ff3f55', .9), e, .01); return e
def snow_air(F, box=(-6, 6, 0, 22, 0, 9), n=420, fall=.10, seed=3, r=(.008, .022), at=(0, 0, 0), c='#ffffff'):
    """Fine glitter snow drifting down for the whole shot (one mesh, two copies so it never runs out)."""
    rr = random.Random(seed); m = M('StarSnow', c, .6, emit=.9, haze=False); bm = bmesh.new(); H_ = box[5] - box[4]
    for _ in range(n):
        p = Vector((rr.uniform(box[0], box[1]), rr.uniform(box[2], box[3]), rr.uniform(box[4], box[5]))); s = rr.uniform(*r); vs = [bm.verts.new(p + Vector(q) * s) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        for a, b, c_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)): bm.faces.new((vs[a], vs[b], vs[c_]))
    o = T.mesh_obj('SnowAir', bm, m); o2 = bpy.data.objects.new('SnowAir2', o.data); T.link(o2)
    for q, dz in ((o, 0), (o2, H_)):
        q.visible_shadow = False
        for f in (-1, F + 4): q.location = Vector(at) + Vector((.02 * f, -.01 * f, dz - fall * f)); q.keyframe_insert('location', frame=f)
    return o, o2
def snow_pile(loc, s=1.0, k=0):
    q = W.put(W.puff(k, snow_mat()), loc, (0, 0, k * 1.7)); q.scale = (s * 1.3, s, s * .55); return q
def snow_mat():
    if 'SnowIce' in B._M: return B._M['SnowIce']
    g = W.mk('SnowIce'); up = g.xyz(g.g.outputs['Normal'])['Z']; c = g.mix(g.rng(g.math('ADD', up, g.math('MULTIPLY', g.noise(g.g.outputs['Position'], .8, 4), .4)), -.1, .8), '#8fb0f0', '#eef6ff'); g.L.new(c, g.p.inputs['Base Color']); g.p.inputs['Roughness'].default_value = .7; b = g.N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .2; b.inputs['Distance'].default_value = .1; g.L.new(g.noise(g.g.outputs['Position'], 9, 3), b.inputs['Height']); g.L.new(b.outputs[0], g.p.inputs['Normal']); T.add_haze(g.N, g.L, g.p); return g.m
def glowy(m, c, k):
    """A little self-light so a prop stays readable at night."""
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = lin(c); p.inputs['Emission Strength'].default_value = k * T.gain(); return m
def footprints(paths, z=.006, s=1.0, seed=2):
    """Trodden prints in the snow: paths = [(x0, y0, x1, y1)]; soft blue dents (sole + heel), one mesh."""
    m = M('PrintIce', '#8ea3e4', .95); bm = bmesh.new(); rr = random.Random(seed); zz = z
    for x0, y0, x1, y1 in paths:
        d = Vector((x1 - x0, y1 - y0)); n = int(d.length / .42); d.normalize(); q = Vector((-d.y, d.x))
        for k in range(n):
            c = Vector((x0, y0)) + d * (k * .42 + rr.uniform(-.04, .04)) + q * (.15 if k % 2 else -.15) + Vector((rr.uniform(-.03, .03), rr.uniform(-.03, .03)))
            zz += .00006
            for off, l, w_ in ((.060, .100, .074), (-.112, .050, .060)):
                f = bm.faces.new([bm.verts.new((*(c + d * (off + math.cos(a) * l) * s + q * math.sin(a) * w_ * s), zz)) for a in [i * math.tau / 14 for i in range(14)]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    o = T.mesh_obj('Prints', bm, m); o.visible_shadow = False; return o

# ==================================================================================== HOLE IN THE FROZEN CLOUD
LIP = [(1.80, -.05), (1.56, .005), (1.36, .07), (1.21, .24), (1.09, .39), (1.00, .40), (.94, .30), (.915, .12), (.93, -.08), (1.0, -.26), (1.2, -.42), (1.7, -.55), (2.8, -.7), (4.6, -.8)]
def hole_z(x, y, hole):
    """Ground height round the hole (hx, hy, r): cloud + rounded lip."""
    d = math.hypot(x - hole[0], y - hole[1]) / hole[2]; return W.cz(x, y) + (float(np.interp(d, [q[0] for q in LIP[5::-1]], [q[1] for q in LIP[5::-1]])) if d < 1.8 else 0)
def cut_hole(ground, hx, hy, r):
    """Cut the cloud ground round (hx, hy) and add a thick rounded frozen lip that opens like a bell below."""
    me = ground.data; bm = bmesh.new(); bm.from_mesh(me); dd = [v for v in bm.verts if math.hypot(v.co.x - hx, v.co.y - hy) < r * 1.15]; bmesh.ops.delete(bm, geom=dd, context='VERTS'); bm.to_mesh(me); bm.free()
    PR = LIP; n = 120; bm = bmesh.new(); rows = []
    for i, u in enumerate(np.linspace(0, len(PR) - 1, 46)):
        pr = spline(PR, np.array([u]))[0]; w = max(0, 1 - abs(u - 4.8) / 3.6); row = []
        for k in range(n):
            a = k * math.tau / n; lump = .5 + noise.noise(Vector((math.cos(a) * 2.3, math.sin(a) * 2.3, 1.7))) + .35 * noise.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, 4.0))); rr = r * (pr[0] + .10 * (lump - .5) * w); row.append(bm.verts.new((hx + math.cos(a) * rr, hy + math.sin(a) * rr, pr[1] + W.cz(hx + math.cos(a) * rr, hy + math.sin(a) * rr) * W.sm(1.0, 1.3, pr[0]) * (1 if u < 5 else 0) + (.16 * (lump - .5)) * w)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for k in range(n): bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % n], rows[i][(k + 1) % n]))
    return T.mesh_obj('HoleLip', bm, W.cloud_ice(), smooth=True)
def city_below(z=-230.0, x=(-450, 180), y=(240, 1050), p=40.0, seed=3):
    """The real tower town far down in the dark: plain boxes with the W facade (lit windows, doubled in size so they read), warm streets full of car lights."""
    g = W.mk('LampTownBelow'); em = g.N.new('ShaderNodeEmission'); q = g.xyz(g.g.outputs['Position']); P = g.g.outputs['Position']
    def fr(v): return g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', g.math('DIVIDE', v, p)), .5))
    rd = g.math('MAXIMUM', g.rng(fr(q['X']), .16, .06), g.rng(fr(q['Y']), .16, .06)); vo = g.N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .32; g.L.new(P, vo.inputs['Vector']); dt = g.rng(vo.outputs['Distance'], .34, .14); c = g.mix(rd, '#1a2470', '#d8702c'); c = g.mix(g.math('MULTIPLY', dt, rd), c, '#fff0b0'); g.L.new(c, em.inputs['Color']); em.inputs['Strength'].default_value = .85 * T.gain(); g.L.new(em.outputs[0], g.N['Material Output'].inputs['Surface'])
    T.box('TownBelow', (1800, 1800, .1), (0, 200, z), g.m); wl = W._facade_mat(); r = random.Random(seed); S = 2.5; rf = [M('TownRoof%d' % k, c_, .8, emit=.22) for k, c_ in enumerate(('#5a5fb8', '#8a4fb0', '#3f86b8', '#b0567a'))]; L_ = []
    for a in range(int(x[0] / p), int(x[1] / p)):
        for b in range(int(y[0] / p), int(y[1] / p)):
            w, d, h = r.uniform(.46, .66) * p, r.uniform(.46, .66) * p, r.choice((16, 24, 32, 44, 60, 78)) * r.uniform(.8, 1.2); o = T.box('tb', (w / S, d / S, h / S), (0, 0, 0), wl)
            for v in o.data.vertices: v.co.z += h / S / 2
            cx, cy = (a + .5) * p + p / 2, (b + .5) * p + p / 2; o.location = (cx, cy, z); o.scale = (S,) * 3; o.color = (*B.lin(r.choice(W.TOWER_C)), 1); L_.append(((w * 1.05, d * 1.05, 1.2), (cx, cy, z + h + .5), rf[(a * 3 + b) % 4]))
    W.put(W._boxes('TownRoofs', L_), (0, 0, 0))
def ring_fx(loc, f0, R=1.7, name='ring', hole=None):
    """Ice ring that runs out from a stamp: glowing ring + short cracks + chips that jump up and fall back."""
    if 'IceRing' not in B._M:
        g = W.mk('IceRing'); em = g.N.new('ShaderNodeEmission'); tr = g.N.new('ShaderNodeBsdfTransparent'); mx = g.N.new('ShaderNodeMixShader'); oi = g.N.new('ShaderNodeObjectInfo'); em.inputs['Color'].default_value = lin('#a8fbff'); em.inputs['Strength'].default_value = 1.5 * T.gain(); g.L.new(g.xyz(oi.outputs['Color'])['X'], mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], g.N['Material Output'].inputs['Surface'])
    m = B._M['IceRing']; rr = random.Random(int(f0 * 7)); n = 96; lx, ly = loc[0], loc[1]; zz = lambda x, y: (hole_z(lx + x, ly + y, hole) if hole else W.cz(lx + x, ly + y)) - loc[2]
    PT = [(math.cos(a) * w * (1 + .02 * math.sin(a * 7)), math.sin(a) * w * (1 + .02 * math.sin(a * 7))) for w in (.92, 1.0, .73, .76) for a in [k * math.tau / n for k in range(n)]]; at_ = lambda s_: [(x * s_, y * s_, zz(x * s_, y * s_) + .045) for x, y in PT]
    me = bpy.data.meshes.new(name); me.from_pydata(at_(.15), [], [(b * n + k, (b + 1) * n + k, (b + 1) * n + (k + 1) % n, b * n + (k + 1) % n) for b in (0, 2) for k in range(n)]); me.materials.append(m); o = bpy.data.objects.new(name, me); T.link(o); o.location = loc; o.visible_shadow = False; o.shape_key_add(name='Basis'); KF = [(f0, .15), (f0 + 1.5, R * .45), (f0 + 3, R * .72), (f0 + 5, R * .93), (f0 + 7, R * 1.05)]
    for q, (f, s_) in enumerate(KF[1:], 1):
        sk = o.shape_key_add(name=f'k{q}'); sk.data.foreach_set('co', np.array(at_(s_), np.float32).ravel())
        for ff, v in [(KF[q - 1][0], 0), (f, 1)] + ([(KF[q + 1][0], 0)] if q + 1 < len(KF) else []): sk.value = v; sk.keyframe_insert('value', frame=ff)
    for fc in B._fcurves(me.shape_keys.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    for f, c in ((1, 0), (f0 - .3, 0), (f0, 1), (f0 + 3, 1), (f0 + 5, .5), (f0 + 7, 0)): o.color = (c, c, c, 1); o.keyframe_insert('color', frame=f); o.scale = (1, 1, 1) if f0 <= f < f0 + 7 else (.001,) * 3; o.keyframe_insert('scale', frame=f)
    bm = bmesh.new()                                                                        # jagged crack star that stays
    for k in range(9):
        a = k * math.tau / 9 + rr.uniform(-.25, .25); p = Vector((math.cos(a) * .16, math.sin(a) * .16, 0)); w = .030
        for i in range(rr.randint(3, 5)):
            a += rr.uniform(-.6, .6); q = p + Vector((math.cos(a), math.sin(a), 0)) * rr.uniform(.14, .26); s_ = Vector((-math.sin(a), math.cos(a), 0)); w2 = w * .68; f = bm.faces.new([bm.verts.new(x) for x in (p - s_ * w / 2, p + s_ * w / 2, q + s_ * w2 / 2, q - s_ * w2 / 2)]); p = q; w = w2
            if f.normal.z < 0: f.normal_flip()
    for v in bm.verts: v.co.z = zz(v.co.x, v.co.y)
    o = T.mesh_obj(name + 'c', bm, m); o.location = Vector(loc) + Vector((0, 0, .045)); o.visible_shadow = False
    for f, s_, c in ((1, .001, 0), (f0 - .3, .001, 0), (f0 + 1.2, 1.05, 1), (f0 + 6, 1, .65), (60, 1, .5)): o.scale = (s_, s_, 1); o.color = (c, c, c, 1); o.keyframe_insert('scale', frame=f); o.keyframe_insert('color', frame=f)
    ch = W.join([T.tri_obj('c', [(-.5, -.3, 0), (.5, -.35, 0), (.1, .55, 0), (0, 0, .5), (0, 0, -.4)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)], W.ice_mat('IceClear', '#c4ecff', '#f2fcff'))], 'P_chip')
    for k in range(16):
        a = rr.uniform(0, math.tau); v = rr.uniform(.05, .13); vz = rr.uniform(.12, .26); s_ = rr.uniform(.05, .11); o = W.put(ch, loc); T0 = vz / .028
        o.scale = (.001,) * 3; o.keyframe_insert('scale', frame=f0 - .3); o.scale = (s_,) * 3; o.keyframe_insert('scale', frame=f0 + .3)
        for i in range(6): t = T0 * i / 5; o.location = Vector(loc) + Vector((math.cos(a) * (.18 + v * t), math.sin(a) * (.18 + v * t), max(.03, vz * t - .028 * t * t))); o.rotation_euler = (t * .8 + k, t * .5, k); o.keyframe_insert('location', frame=f0 + t); o.keyframe_insert('rotation_euler', frame=f0 + t)
def crystals(loc, s=1.0, seed=1, n=9):
    """Cluster of standing ice crystals (six-sided, pointed)."""
    rr = random.Random(seed); m = W.ice_mat('IceCrystal', '#7fd8ff', '#e2fbff'); o = []
    for k in range(n): a = rr.uniform(0, math.tau); d = rr.uniform(0, .34) * s; h = rr.uniform(.35, 1.0) * s * (1.2 - d / s); w = rr.uniform(.05, .10) * s; e = Euler((-math.sin(a) * d * .9 / s, math.cos(a) * d * .9 / s, a)); c = Vector((math.cos(a) * d, math.sin(a) * d, 0)); ax = e.to_matrix() @ Vector((0, 0, 1)); o += [T.cyl('c', w * .85, w, h, c + ax * h / 2, m, seg=6, rot=tuple(e), smooth=False), T.cyl('t', w, .004, w * 2.2, c + ax * (h + w * 1.1), m, seg=6, rot=tuple(e), smooth=False)]
    return W.put(W.join(o, f'cryst{seed}'), loc)
def kite(loc, rot, s=1.0):
    """Red and yellow diamond kite frozen in the cloud, with a stiff bow tail."""
    e = B.empty('Kite', loc, None, tuple(rad(a) for a in rot)); P = [(0, 0, 1.0), (.62, 0, .25), (0, 0, -.9), (-.62, 0, .25), (0, -.10, .25)]; cs = ['#ff4f6d', '#ffc52e', '#ff4f6d', '#ffc52e']
    for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))): T.tri_obj(f'kt{k}', [P[a], P[b], P[4]], [(0, 1, 2)], glowy(M('KiteC' + cs[k], cs[k], .7), cs[k], .10), e, .015)
    pts = [Vector((math.sin(t * 5) * .16, .02, -.9 - t * 1.5)) for t in [k / 12 for k in range(13)]]; T.tube('ktt', pts, .012, M('KiteRope', '#fff3dc', .8), e)
    for k in (3, 6, 9, 12): own([T.sphere('kb', .075, pts[k] + Vector((x * .07, 0, 0)), M('KiteBow' + cs[k // 3 % 2], ['#3fb8ff', '#ff7ac8'][k // 3 % 2], .7), (1.2, .4, .7), 10, 8) for x in (-1, 1)], e)
    e.scale = (s,) * 3; return e
def soft_cracks(m, k=.30):
    """Turn the neon cracks of W.cloud_ice down (they are fat right in front of the lens)."""
    for n in m.node_tree.nodes:
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - .75) < 1e-4 and not n.inputs[1].is_linked: n.inputs[1].default_value = k
