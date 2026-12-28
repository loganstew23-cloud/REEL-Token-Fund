"""Helpers for shots 11-14 (and 15): flat chair with the towel man lying in it, the towel, steam, lollipop, wing on the heart.
  W.run(NN, draw, cam, props=flat_shop)      the shop with the chair laid flat
  laid(t, up=0, **pose)     THE POSE: towel man on the flat chair, hands folded on the chest. up 0 = lies, 1 = sits upright (0..1 free in between). Any pose key of person() overrides (lid, mouth, armF ...)
  cover(q)                  the towel on his face while he lies: q=1 lies on the face, q=0 held up between the two points of cover(q, A, B). For shot 15: cover(1, up=u) stays on the head of laid(up=u)
  face_at(px, py, up)       world (x, z) of a point of his head (head units: nose 8.7,-6 · crown 0,-16)"""
import world as W; from world import *; from world import FK_c
import functools
HL, BACK = 1.78, 76; LX, LY = CHAIR[0] - .03, CHAIR[1] - .04      # towel man: height, chair back, hip x, depth
LTOP = .665                                                        # his hip rides a bit higher than sit(): the back lies ON the cushion
def primed(*times):
    """decorator for draw: the first call runs all states once, so every key freezes its depths the same way in every process"""
    def deco(f):
        seen = []
        @functools.wraps(f)
        def g(t):
            if not seen: seen.append(1); [f(q) for q in times]
            f(t)
        return g
    return deco
def flat_shop(sill_=True, z=.86):
    W.shop(back=BACK, sill_=False)
    if sill_: W.sill(z=z)
def _lp(up): u = ease(up); return dict(lean=-(BACK + 1) * (1 - u) + 4 * u, head=6 * (1 - u) + 2 * u, bob=48 - (LTOP + .085) / (HL / 100))
def head_mat(up=0, head=None):
    p = _lp(up); return chain(T(0, -48 + p['bob']), Rot(p['lean']), T(.4, -34.5), Rot(p['head'] if head is None else head), S(1.16))
def face_at(px, py, up=0): p = head_mat(up) @ np.array([px, py, 1.0]); return LX + p[0] * HL / 100, -p[1] * HL / 100
def body_at(px, py, up=0): p = _lp(up); q = chain(T(0, -48 + p['bob']), Rot(p['lean'])) @ np.array([px, py, 1.0]); return LX + q[0] * HL / 100, -q[1] * HL / 100
def laid(t, up=0, key='laid', **kw):
    p = _lp(up); br = .5 + .5 * wave(t, .3); X = {**SIT, **p, 'lid': 1, 'breath': br, 'smile': .3}
    a, e = hand(*body_at(10.5, -15, up), LX, HL, p['lean'], p['bob'], wide=1.05); b, f = hand(*body_at(10.5, -18.5, up), LX, HL, p['lean'], p['bob'], wide=1.05, back=True)
    X.update(armF=a, elbF=e, armB=b, elbB=f); X.update(kw); return person('towelman', LX, LY, HL, key=key, push=2, **X)
# ---- the towel: one fixed grid of triangles whose corners move
NU, NV = 12, 6
TOP = [(-2.6, -17.6), (2, -18.2), (5.8, -16.6), (8, -13.6), (8.8, -10.4), (9.6, -8.2), (10.6, -6.2), (9.4, -4.6), (9, -3), (8.8, -1), (8, 1.4), (6.4, 3.4), (4.4, 5)]      # over crown, brow, nose, lips, chin
LOW = [(-6.6, -14), (-7.4, -12.4), (-7.2, -11), (-6.8, -9.6), (-6.2, -8.2), (-5.8, -7), (-5.4, -5.6), (-5, -4.2), (-4.6, -3), (-4.2, -1.8), (-3.6, -.4), (-3, 1), (-2.4, 2.4)]      # behind the ear
def _drape(i, j, up):
    v = j / NV; a, b = np.array(TOP[i], float), np.array(LOW[i], float); p = a + (b - a) * v; bul = 8.2 * math.sqrt(max(0, math.sin(math.pi * (.06 + .84 * v)))) + (.5 if (i + j) % 2 else -.3)
    x, z = face_at(p[0], p[1], up); return x, z, bul * HL / 100 * .62
def _held(i, j, A, B, t):
    u, v = i / NU, j / NV; x = A[0] + (B[0] - A[0]) * u; z = A[1] + (B[1] - A[1]) * u - .05 * math.sin(math.pi * u) * (1 - v * .6); return x + .012 * v * math.sin(9 * u + 5 * t), z - .25 * v, .022 * math.sin(4.5 * math.pi * u + 1.5 * v) + .03
def cover(q=1, A=(0, 0), B=(0, 0), up=0, t=0, y=None, key='towel'):
    """q 0 held between A (left hand) and B (right hand), 1 on the face"""
    P = {}
    for i in range(NU + 1):
        for j in range(NV + 1):
            d = _drape(i, j, up)
            if q < 1: h = _held(i, j, A, B, t); e = ease(min(1, max(0, q * 1.35 - .35 * abs(i / NU - .5) * 2))); d = tuple(h[n] * (1 - e) + d[n] * e for n in range(3))
            P[i, j] = d
    tr, co = [], []; rr = np.random.RandomState(4)
    for i in range(NU):
        for j in range(NV):
            c = '#fbfbff'
            for T3 in ([(i, j), (i + 1, j), (i + 1, j + 1)], [(i, j), (i + 1, j + 1), (i, j + 1)]) if (i + j) % 2 else ([(i, j), (i + 1, j), (i, j + 1)], [(i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                tr.append([(P[k][0] * 100, -P[k][1] * 100, P[k][2] * 100 / Q.FLAT) for k in T3]); co.append(rgb(mix(c, '#aab6cf', .10 + .22 * j / NV + rr.uniform(-.06, .06))) if i not in (1, 10) else rgb('#4a90d9'))
    F = Fig(); m = W.lp2d.Mesh(np.array(tr, float), np.array(co)); f = min(1, 2.6 / max(2.6, m.tri[..., 2].max())) ** .35; m.tri[..., 2] /= f; F.draw(m)      # undo the flattening of Q.Fig: depth is real here
    return F.build(key, (0, LY - .26 if y is None else y, 0), 1.0)
# ---- screen
def spot(fx, fy, y, C, A, lens):
    """world (x, z) of the picture point fx, fy (0..1 from the left, from the top) at depth y"""
    f = W.Q.Vector(A) - W.Q.Vector(C); f.normalize(); r = f.cross(W.Q.Vector((0, 0, 1))).normalized(); u = r.cross(f); d = f + r * ((fx - .5) * 36 / lens) - u * ((fy - .5) * 64 / lens); k = (y - C[1]) / d.y; return C[0] + d.x * k, C[2] + d.z * k
# ---- steam
def _steam_mat():
    m = bpy.data.materials.get('relief_steam')
    if m: return m
    m = bpy.data.materials.new('relief_steam'); m.use_fake_user = True; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 1, 1, 1); em.inputs[1].default_value = .95; mx = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial'); sp = N.new('ShaderNodeSeparateColor')
    L.new(a.outputs[0], sp.inputs[0]); L.new(sp.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def steam(x, y, z, t, h=.45, w=.035, ph=0, a=.5):
    """one soft curl that rises; a = 0..1 strength"""
    if a <= 0: return
    n, c = 30, (-1, -.5, 0, .5, 1); V, K, f = [], [], []
    for i in range(n + 1):
        u = i / n; X = x + (.02 + .07 * u) * math.sin(7 * u - 3.4 * t + ph) ; ww = w * (.35 + 1.2 * u)
        for s in c: V.append((X + s * ww, y, z + h * u)); K.append(a * math.sin(math.pi * u ** .7) * (1 - abs(s)) * (.75 + .25 * math.sin(11 * u - 5 * t + ph)))
    for i in range(n):
        for j in range(4): k = i * 5 + j; f.append((k, k + 1, k + 6, k + 5))
    me = bpy.data.meshes.new('steam'); me.from_pydata(V, [], f); at_ = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at_.data.foreach_set('color', np.array([(k, k, k, 1) for k in K], 'f').ravel()); me.materials.append(_steam_mat())
    o = bpy.data.objects.new('steam', me); o.visible_shadow = False; bpy.context.scene.collection.objects.link(o); return o
def after(t):
    """everything behind the birds once the towel lies: still man, steam, praying barber, the sleeper"""
    laid(t, mouth=.12, smile=.6); cover(1); bx = face_at(6, -7)[0] - .60; ln = 6; p, e = hand(bx + .25, 1.31, bx, 1.90, ln, 2, wide=1.2); q, f = hand(bx + .27, 1.27, bx, 1.90, ln, 2, wide=1.2, back=True)
    barber(bx, LY + .04, tool=False, push=9, lean=ln, bob=2, head=28, lid=1, brow=.6, smile=-.3, armF=p, elbF=e, armB=q, elbB=f, breath=wave(t, .3), **foot('F', 5, 0, 2), **foot('B', -8, 0, 2))
    for j in range(3): x, z = face_at(9.5, -13 + 6 * j); steam(x, LY - .16, z + .02, t + 3, .46 + .1 * (j % 2), .045, j * 2.1, .8)
    n = max(0, wave(t, .33, .1)); person('waiter1', .21, 4.05, 1.80, flip=True, lean=5, head=20 + 9 * n, lid=1, mouth=.2 + .25 * n, bob=2, **foot('F', 5, 0, 2), **foot('B', -6, 0, 2))
# ---- a bird that uses its wing like a hand
class HBird(W.P1.Bird):
    """wg = (k, x, y, r, s): the wing leaves the body (k 0) and goes with its shoulder to (x, y), turned by r degrees, size s (k 1). cloth = colour of a cloth in the wing tip"""
    wg = None; cloth = None
    def draw(s, m, mat=None, tint=None, **kw):
        if s.wg and 'pwing' in FK_c and m is FK_c['pwing']:
            k, x, y, r, z = s.wg; mat = chain(mat, T(18 + (x - 18) * k, -36 + (y + 36) * k), Rot(r * k), S(1 + (z - 1) * k, (1 + (z - 1) * k) * (1 - 1.9 * ease(k)) if s.fy else 1 + (z - 1) * k), T(-18, 36)); s.push += 9; super().draw(m, mat, tint, **kw)
            if s.cloth: super().draw(M('hk' + s.cloth, [(-58, -4), (-64, -8), (-73, -9), (-86, -12), (-79, -2), (-80, 8), (-69, 5), (-60, 4)], lambda a, b: mix(s.cloth, '#ffffff', .25 if b < 0 else 0), puff=2.4, rings=2, seed=3), mat, None)
            s.push -= 9; return
        super().draw(m, mat, tint, **kw)
def winged(fn, *a, wing=None, cloth=None, fy=True, **k):
    """winged(hero or denise, x, y, z, ..., wing=HEART(k))"""
    old = W.P1.Bird; HBird.wg, HBird.cloth, HBird.fy = wing, cloth, fy; W.P1.Bird = HBird
    try: return fn(*a, **k)
    finally: W.P1.Bird = old
def HEART(d=0): return (1, 7, -21, 118 + d, .70)
def EYE(k, d=0): return (k, 14, -48, 128 + d, .66)
# ---- shot 11: lil man
KH, KTOP = 1.12, .86; KX, KY = CHAIR[0] - .05, CHAIR[1] - .03
KC = [(-7, -31), (0, -34), (5.4, -32.6), (9.4, -25), (14, -13), (25, -8), (30, -4), (31.4, 8), (31, 21), (20, 23), (8, 21), (-4, 23), (-12, 20), (-12.4, 4), (-11.4, -14), (-9.6, -25)]
def kid_cape(F, r, sh=0):
    """star cape from the neck to his feet; sh shakes the hem"""
    B = r['body']; f = lambda a, b: mix(mix('#ffcf24', '#ffffff', .15), mix('#ff7a1c', '#b3202c', .25), min(1, max(0, (b + 30) / 56))); Z = chain(B, Rot(9)); F.draw(M('kcape', KC, f, puff=9, rings=3, seed=5, jit=.05), chain(Z, np.array([[1, sh * .04, 0], [0, 1, 0], [0, 0, 1.0]])))
    for a, b, s, q in ((-3, -20, 3.2, 10), (6, -12, 2.6, 40), (-6, -5, 2.6, 60), (16, -1, 3, 20), (3, 6, 3.4, 0), (24, 10, 2.8, 50), (-5, 14, 2.6, 30), (12, 15, 2.6, 5)): F.draw(M('kst', [((1 if j % 2 == 0 else .45) * math.sin(j * math.pi / 5), -(1 if j % 2 == 0 else .45) * math.cos(j * math.pi / 5)) for j in range(10)], '#ffffff', puff=.05, rings=1), chain(Z, T(a, b), Rot(q), S(s)), decal=True)
    F.draw(M('kcn', [(-5.6, -31), (-4.8, -35), (0, -36), (4.6, -34.8), (5.6, -31), (0, -29.4)], '#f4f1ea', puff=1.8, rings=2), B)
def scream(F, H, g, w=0):
    """a mouth as big as the face: g 0..1 open, w = wobble of the tongue"""
    sk = WHO['kid']['skin']; J = chain(H, T(4, -5), S(1, .25 + .75 * g), T(-4, 5)); F.draw(M('kjaw', [(-1.6, -6), (7.2, -6.2), (8.6, -1), (8.4, 5), (6, 8.4), (2, 8), (-1, 4)], mix(sk, '#ffffff', .05), puff=1.2, rings=2, seed=2), J)
    F.draw(M('kml', [(.2, -5.4), (3, -6.6), (7.4, -6.6), (8.4, -3), (8.3, 3.4), (6.4, 6.6), (3, 6.4), (.4, 2.6)], '#b8434c', puff=.3, rings=1), J, decal=True); F.draw(M('kmo', [(.9, -4.8), (3.2, -5.8), (6.9, -5.8), (7.6, -3), (7.5, 3), (6, 5.6), (3.2, 5.4), (1.1, 2.2)], '#4a1020', puff=.1, rings=1), J, decal=True)
    F.draw(M('kmt', [(2.2, -5.4), (6.9, -5.7), (7, -4), (2.4, -3.8)], '#fbf6ea', puff=.1, rings=1), J, decal=True); F.draw(M('kto', [(2, 3.4), (3, 1.4), (5, 1), (6.8, 2.4), (6.4, 4.8), (3.6, 5)], '#e8697a', puff=.2, rings=1), chain(J, T(.4 * w, .5 * w)), decal=True); F.draw(M('kuv', [(3.6, -3.9), (4.6, -3.9), (4.8, -1.6), (4.1, -.8), (3.4, -1.6)], '#e8697a', puff=.2, rings=1), chain(J, T(.7 * w, 0)), decal=True)
def cheek(F, H, k):
    """the lollipop behind his cheek"""
    sk = WHO['kid']['skin']; c = chain(H, T(3.4, -3.2), S(k)); F.draw(M('kck', [(4.7 * math.cos(a * .628), 4.3 * math.sin(a * .628)) for a in range(10)], lambda a, b: mix(mix(sk, '#ffffff', .1), '#ff4a55', .34 * max(0, 1 - math.hypot(a, b) / 4.6)), puff=3.4, rings=3, seed=3), c)
def lolly(x, y, z, r=0, cut=0, size=1.0, stick=-50, key='lolly'):
    """giant swirl, 24 cm wide. r turns the swirl, stick = its direction in degrees (0 right, -90 down). cut 0..1 = the left part that is in the mouth"""
    import shapely.geometry as sg_; F = Fig(key + str(cut > 0)); R0 = 12; cx = -R0 + 2 * R0 * cut; keep = sg_.box(cx, -20, 20, 20); C = ['#ff3d6e', '#ffffff', '#ffb52e', '#ffffff', '#2fb7ff', '#ffffff', '#8a52dc', '#ffffff']
    if stick is not None: F.draw(M('lst', [(6, -.75), (27, -.75), (27, .75), (6, .75)], '#fbf8f0', puff=.7, rings=1), Rot(-stick))
    F.draw(mesh(list(sg_.Polygon([(R0 * math.cos(a * .2618), R0 * math.sin(a * .2618)) for a in range(24)]).intersection(keep).exterior.coords)[:-1], '#ffffff', puff=2.4, rings=2), None)
    for j, c in enumerate(C):
        ed = lambda o: [((R0 - .5) * u * math.cos(math.radians(r + 45 * (j + o) + 150 * u)), (R0 - .5) * u * math.sin(math.radians(r + 45 * (j + o) + 150 * u))) for u in [q / 9 for q in range(10)]]
        g = sg_.Polygon(ed(0) + ed(1)[:0:-1]).buffer(0).intersection(keep)
        for q in getattr(g, 'geoms', [g]):
            if c != '#ffffff' and q.geom_type == 'Polygon' and q.area > .3: F.draw(mesh(list(q.exterior.coords)[:-1], c, puff=.15, rings=1), None, decal=True)
    return F.build(key, (x, y, z), size)
def kid_pose(t, lean=-6, head=0): return {**SIT, 'bob': 48 - (KTOP + .085) / (KH / 100), 'lean': lean, 'head': head}
def kid_head(px, py, lean, head): p = chain(T(0, -(KTOP + .085) / KH * 100), Rot(lean), T(.4, -34.5 * .92), Rot(head), S(1.62)) @ np.array([px, py, 1.0]); return KX + p[0] * KH / 100, -p[1] * KH / 100
def kid_shop(): W.shop(sill_=False); kid_box()
def kid_box(): box('booster', (CHAIR[0] - .02, CHAIR[1], .66 + (KTOP - .66) / 2), (.42, .44, KTOP - .66), '#2b8f8a', bev=.03)
def sucking(t, key='kid_b', bulge=1, lean=-6, head=2, **kw):
    """lil man with the lollipop in his mouth: silent, happy"""
    P = kid_pose(t, lean + 1.5 * wave(t, .7), head + 5 * wave(t, .7, .1)); P.update(dict(eye=1.38, brow=1.1, smile=1, blush=1, gaze=(.6, .2))); P.update(kw)
    person('kid', KX, KY, KH, style='kid', key=key, over=lambda F, r: (kid_cape(F, r), cheek(F, r['head'], bulge + .05 * wave(t, 2))), **P)
    x, z = kid_head(7.2, -3.4, P['lean'], P['head']); lolly(x + .03, KY - .05, z, 40 * t, stick=-38, key='lolb'); return P
# ---- shot 12: the memory
import kit_q4 as _P4
P4_nest, P4c = _P4.nest, _P4.chick
def noodle(x, y, zcut, z, L, t):
    """a long worm that drops from above; everything under zcut is already swallowed"""
    P = [(x + .022 * math.sin(9 + 26 * (q / 24 * L) + 7 * t) * min(1, 6 * max(0, z + q / 24 * L - zcut)), max(zcut, z + q / 24 * L)) for q in range(25) if z + (q + 1) / 24 * L > zcut]
    if len(P) < 3: return
    tr, co = [], []; w = .017
    for n in range(len(P) - 1):
        (a, b), (c, d) = P[n], P[n + 1]; l = math.hypot(c - a, d - b) or 1; q = -(d - b) / l * w, (c - a) / l * w; col = rgb('#ff9aa8' if (n + 25 - len(P)) % 4 < 3 else '#e8697a')
        for s, k in ((1, 1.0), (-1, .82)): e0, e1 = (a + s * q[0], b + s * q[1]), (c + s * q[0], d + s * q[1]); tr += [[(100 * e0[0], -100 * e0[1], 0), (100 * e1[0], -100 * e1[1], 0), (100 * c, -100 * d, 2)], [(100 * e0[0], -100 * e0[1], 0), (100 * c, -100 * d, 2), (100 * a, -100 * b, 2)]]; co += [col * k] * 2
    F = Fig(); F.draw(W.lp2d.Mesh(np.array(tr), np.array(co))); F.build('noodle', (0, y, 0), 1.0)
def backdrop(x, y, z):
    """warm evening sky with soft discs of light, 6 m wide, for the memory; plus its own golden lamp"""
    def emit(name, P, F_, C, k):
        me = bpy.data.meshes.new(name); me.from_pydata(P, [], F_); me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array([(*[v ** 2.2 for v in c[:3]], c[3] if len(c) > 3 else 1) for c in C], 'f').ravel()); m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
        a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = k; o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(a.outputs[0], e.inputs[0]); L.new(a.outputs[1], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); me.materials.append(m); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    R_ = [(-3.0, '#7a4a2c'), (-.9, '#c9793a'), (.1, '#f3ae58'), (.9, '#ffd48a'), (3.0, '#ffb978')]; emit('mem_sky', [(x + s * 4, y, z + h) for h, _ in R_ for s in (-1, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)], [rgb(c) for _, c in R_ for _ in (0, 1)], 1.0)
    rr = np.random.RandomState(8)
    for j in range(34):
        a, b, r = x + rr.uniform(-1.3, 1.3), z + rr.uniform(-1.3, 1.7), rr.uniform(.05, .17); c = mix(*[('#ffe9b0', '#ffc46a'), ('#b9c46a', '#8a9a4a'), ('#fff2d0', '#ffd890')][j % 3], rr.rand()); ring = lambda q_: [(a + q_ * r * math.cos(q * .2618), y - .02 - .004 * j, b + q_ * r * math.sin(q * .2618)) for q in range(24)]; al = rr.uniform(.25, .6); emit('mem_dot%d' % j, [(a, y - .02 - .004 * j, b)] + ring(.72) + ring(1.1), [(0, q + 1, (q + 1) % 24 + 1) for q in range(24)] + [(q + 1, q + 25, (q + 1) % 24 + 25, (q + 1) % 24 + 1) for q in range(24)], [(*c, al * .8)] + [(*c, al)] * 24 + [(*c, 0)] * 24, 1.0)
    lamp('mem', (x - 1.2, y - 3.4, z + 1.6), (x, y - 1.6, z), 80, .8, (1, .78, .45)); lamp('memb', (x + 1.0, y - .7, z + 1.5), (x, y - 1.6, z + .2), 40, .5, (1, .85, .55))
def soft_chick():
    """a rounder, softer belly than the one of pigeon-01"""
    FK_c['cbody'] = mesh(_P4._fluff(17.6, 15.6, 22, 1.7, 3), lambda a, b: mix('#ffec7c', '#eda92c', min(1, max(0, (b + 14) / 30))), puff=14, rings=4, seed=4, jit=.05)
    FK_c['cbib'] = mesh([(-1, -1), (1, -1), (1, 1), (-1, 1)], '#f0b83c', puff=.1, rings=1)
