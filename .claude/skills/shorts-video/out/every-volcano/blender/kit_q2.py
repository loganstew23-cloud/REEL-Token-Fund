"""Helpers for shots 05-08 (every-volcano, quarter 2).   import kit_q2 as Q   (after import world as W)
side_deck(root)   porch goes on past the right house corner (x 5..10.6, y -3.2..0, z .5) with the same white rail: a look-out over the drop.
wavers(spots)     happy, animated townspeople (instanced): spots = [(x, y, z, rz)].    basket(k, loc)   small balloon taxi with two waving riders.
flame(loc, s)     looping cartoon fire (instanced).   scorched(...)  dark crust islands with burning trees and old houses on the lava sea.
bunting(a, b)     flag line in one mesh.   burn_volcano(...)  cone standing in the lava sea, already erupting.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, noise
import world as W
T, B, BT, A, K, M, put, join = W.T, W.B, W.BT, W.A, W.K, W.M, W.put, W.join; rad = math.radians
_C = {}

def _col(name): c = bpy.data.collections.new(name); _C[name] = c; return c
def _move(root, col):
    for o in [root] + list(root.children_recursive):
        for u in list(o.users_collection): u.objects.unlink(o)
        col.objects.link(o)
def inst(col, loc, rz=0.0, s=1.0, parent=None, name='in'):
    e = bpy.data.objects.new(name, None); T.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = col; e.location = loc; e.rotation_euler = (0, 0, rad(rz)); e.scale = (s,) * 3
    if parent: e.parent = parent
    return e

# ------------------------------------------------------------------------------------------------ porch look-out
def side_deck(root, x1=10.6, rail=True):
    Wt, Wd = M('TrimW', '#fffdf6', .5), W.two('Deck2', '#d99a5e', '#b97a45', 1.6, .75); o = []; n = int((x1 - 5.0) / .553)
    for k in range(n): o.append(T.box('d', (.53, 3.2, .12), (5.26 + k * .553, -1.65, .44), Wd))
    o += [T.box('s1', (x1 - 4.9, .12, .45), ((x1 + 5) / 2, -3.2, .24), Wt), T.box('s2', (x1 - 5, .12, .45), ((x1 + 5) / 2, -.03, .24), Wt), T.box('s3', (.12, 3.3, .45), (x1, -1.62, .24), Wt)]
    for y in (-2.9, -.4): a, b = Vector((x1 - .3, y, .1)), Vector((6.2, y, -2.6)); o.append(T.cyl('st', .11, .11, (b - a).length, (a + b) / 2, Wd, seg=8, rot=(b - a).to_track_quat('Z', 'Y').to_euler()))
    def rl(a, b, posts):
        a, b = Vector(a), Vector(b); d = b - a; rz = math.atan2(d.y, d.x); m = int(d.length / .36)
        for z in (1.32, .72): o.append(T.box('rl', (d.length, .10, .09), (a + b) / 2 + Vector((0, 0, z)), Wt, rot=(0, 0, rz)))
        for j in range(m): p = a.lerp(b, (j + .5) / m); o.append(T.box('bl', (.06, .06, .6), (p.x, p.y, 1.02), Wt, rot=(0, 0, rz)))
        for t in posts: p = a.lerp(b, t); o.append(T.box('ps', (.18, .18, 1.0), (p.x, p.y, 1.0), Wt)); o.append(T.sphere('pk', .13, (p.x, p.y, 1.58), M('Gold2', '#ffd23f', .3), seg=12, ring=8))
    rl((5.1, -.06, 0), (x1 - .05, -.06, 0), (0, .5, 1)); rl((x1 - .05, -.06, 0), (x1 - .05, -3.1, 0), (1,)); rl((4.7, -3.1, 0), (x1 - .05, -3.1, 0), (.5,))
    return put(join(o, 'SideDeck'), (0, 0, 0), parent=root)

# ------------------------------------------------------------------------------------------------ happy people
_WV = [(0, 'grin', 'wave'), (1, 'open', 'cheer'), (3, 'smile', 'wave'), (4, 'grin', 'jump'), (5, 'grin', 'cheer'), (6, 'smile', 'wave'), (2, 'grin', 'jump'), (7, 'open', 'wave')]
def wavers(spots, seed=1, s=1.0, parent=None):
    """Happy folk with looping arms (8 looks, 16-frame loop, keys -16..80)."""
    if 'wv0' not in _C:
        for j, (i, ex, act) in enumerate(_WV):
            c = W.folk(i, f'wvT{j}'); c.set_face(*c.EXPR[ex], key=False)
            for q, f in enumerate(range(-16 + j, 82, 4)):
                a = q % 2
                if act == 'wave': c.at(f, (0, 0, 0), 0, 'wave_a' if a else 'wave_b')
                elif act == 'cheer': c.at(f, (0, 0, 0), 0, 'cheer', None, la=(20, 150 - 26 * a), ra=(20, 124 + 26 * a), body=(0, 0, 5 - 10 * a), lift=0)
                else: c.at(f, (0, 0, .30 * a), 0, 'cheer', None, lk=0 if a else 26, rk=0 if a else 26, ll=(0 if a else 13, 0), rl=(0 if a else 13, 0), lift=0 if a else -.05)
            _move(c.root, _col(f'wv{j}'))
    r = random.Random(seed); return [inst(_C[f'wv{r.randrange(8)}'], (x, y, z), rz, s, parent, f'wvi{seed}_{k}') for k, (x, y, z, rz) in enumerate(spots)]

def basket(k, loc, s=1.0, F=60, d=(0, 0, 0), people=True, parent=None):
    """Balloon taxi: patchwork balloon (R 3), wicker basket, two riders. d = drift over the shot."""
    e = B.empty(f'bsk{k}', loc, parent); e.scale = (s,) * 3; key = f'P_bsk{k % 10}'
    if key not in W._P:
        o = [bpy.data.objects.new('b', W.balloon_mesh(k))]; o[0].location = (0, 0, 3.4); o[0].scale = (3.0,) * 3; Wk = W.two('Wicker', '#c98a4a', '#8f5a2c', 9, .9)
        o += [T.box('k', (1.7, 1.3, .1), (0, 0, .05), Wk)] + [T.box('k', sz, p, Wk) for sz, p in (((1.7, .1, .85), (0, -.6, .45)), ((1.7, .1, .85), (0, .6, .45)), ((.1, 1.3, .85), (-.8, 0, .45)), ((.1, 1.3, .85), (.8, 0, .45)))]
        o += [T.box('k', (1.9, 1.5, .12), (0, 0, .9), M('WickR', '#ff4f6d', .7)), T.box('k', (1.5, 1.1, .14), (0, 0, .9), M('WickI', '#5a3520', .9))]
        for x, y in ((-.8, -.6), (.8, -.6), (-.8, .6), (.8, .6)): a, b = Vector((x, y, .9)), Vector((x * .55, y * .6, 3.5)); o.append(T.cyl('r', .03, .03, (b - a).length, (a + b) / 2, M('Rope', '#e8c890', .9), seg=5, rot=(b - a).to_track_quat('Z', 'Y').to_euler()))
        W._P[key] = join(o, key)
    put(W._P[key], (0, 0, 0), parent=e)
    if people: wavers([(-.4, 0, .1, -20), (.4, .05, .1, 25)], 100 + k, .92, e)
    p = Vector(loc)
    for f in range(1, F + 7, 6): t = f / F; A.key_obj(e, f, p + Vector(d) * t + Vector((0, 0, .4 * math.sin(f * .18 + k))), (0, 0, 3 * math.sin(f * .1 + k)))
    return e

# ------------------------------------------------------------------------------------------------ fire below
def flame(loc, s=1.0, k=0, parent=None):
    """Looping 3-colour cartoon flame, unit about 1 wide, 2 tall."""
    if 'fl0' not in _C:
        G = [B.glow(n, c, e) for n, c, e in (('FlO', '#ff4a18', 1.15), ('FlM', '#ff9a1a', 1.25), ('FlI', '#ffe86a', 1.5))]
        for j in range(3):
            col = _col(f'fl{j}'); r = random.Random(j)
            for q in range(9):
                x, y = r.uniform(-.42, .42), r.uniform(-.42, .42); lv = q % 3; bm = bmesh.new(); rows = []; h = r.uniform(1.2, 2.1) * (1, .72, .45)[lv]; w = r.uniform(.30, .42) * (1, .72, .5)[lv]
                for i in range(8):
                    t = i / 7; R = w * (math.sin(math.pi * min(1, t * .85 + .16)) ** 1.1) * (1 - t) ** .35; sw = .16 * math.sin(t * 4 + q); rows.append([bm.verts.new((math.cos(a) * R + sw * t, math.sin(a) * R, t * h)) for a in [z * math.tau / 9 for z in range(9)]])
                for i in range(7): [bm.faces.new((rows[i][z], rows[i][(z + 1) % 9], rows[i + 1][(z + 1) % 9], rows[i + 1][z])) for z in range(9)]
                o = T.mesh_obj(f'flm{j}{q}', bm, G[lv], smooth=True); o.location = (x, y - .12 * lv, 0)
                for u in list(o.users_collection): u.objects.unlink(o)
                col.objects.link(o); ph = r.uniform(0, 6)
                for f in range(-1, 76, 2): o.scale = (1 + .15 * math.sin(f * 1.9 + ph), 1, 1 + .32 * math.sin(f * 1.35 + ph)); o.rotation_euler = (0, .16 * math.sin(f * 1.1 + ph), 0); o.keyframe_insert('scale', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    return inst(_C[f'fl{k % 3}'], loc, k * 77, s, parent, 'flame')

def scorched(spots, z=-260.0, seed=1):
    """spots = [(x, y, radius)]: black crust islands with the burning rests of the old town."""
    r = random.Random(seed); crust = W.two('Crust', '#5a3048', '#2c1830', .25, .95); black = M('BurntW', '#2a1a22', .9)
    for k, (x, y, R) in enumerate(spots):
        bm = bmesh.new(); n = 26; rows = []
        for q, h in ((1.0, -2), (.94, 2.2), (.6, 3.6), (0.02, 4.2)): rows.append([bm.verts.new((math.cos(a) * R * q * (1 + .35 * noise.noise(Vector((math.cos(a) * 1.6 + k * 3, math.sin(a) * 1.6, 0)))), math.sin(a) * R * q * (1 + .35 * noise.noise(Vector((math.cos(a) * 1.6 + k * 3, math.sin(a) * 1.6, 0)))), h + 1.2 * noise.noise(Vector((a * 2, q * 5, k))))) for a in [j * math.tau / n for j in range(n)]])
        for i in range(3): [bm.faces.new((rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j])) for j in range(n)]
        o = T.mesh_obj(f'crust{k}', bm, crust); o.location = (x, y, z)
        for j in range(max(2, int(R / 9))):
            a, q = r.uniform(0, 6.28), R * r.uniform(.05, .62); p = Vector((x + math.cos(a) * q, y + math.sin(a) * q, z + 3.0)); s = r.uniform(1.3, 1.9)
            if j % 2 == 0: put(W.cottage(r.randrange(8), 1), p, (rad(r.uniform(-9, 9)), rad(r.uniform(-9, 9)), r.uniform(0, 6)), s); flame(p + Vector((0, 0, 7 * s)), 6.5 * s, j + k); flame(p + Vector((3 * s, -3 * s, 0)), 5 * s, j + k + 1)
            else: T.cyl(f'bt{k}{j}', 1.0, .3, 16, p + Vector((0, 0, 7)), black, seg=6, rot=(.1, .1, 0)); flame(p + Vector((0, 0, 9)), 8 * s, j + k + 2)

def burn_volcano(name, loc, h, R, seed, look, F, plume=.7, reach=.95, n=18, hi=False, drift=(.25, 0), power=1.0, top_z=1.5):
    v = W.volcano(name, loc, h, R, seed, look, cap=False, ns=132 if hi else 84, nr=40 if hi else 28); v['cap'] = False; W.erupt(v, -40, plume, reach, F, n=n, drift=drift, power=power, top_z=top_z)
    for q in v['mat'].node_tree.nodes:                                                                       # scorched foot (no green ring on the lava)
        if q.type == 'VALTORGB' and len(q.color_ramp.elements) == 5:
            for j, c in ((0, ('#4a1c3c', '#3a2058')[look % 2]), (1, ('#8a3a40', '#5a3a86')[look % 2])): q.color_ramp.elements[j].color = (*B.lin(c), 1)
            break
    return v

# ------------------------------------------------------------------------------------------------ party bits
def bunting(a, b, sag=1.2, n=16, s=.45, parent=None, name='bunt', off=0):
    a, b = Vector(a), Vector(b); d = b - a; e = Vector((d.x, d.y, 0)).normalized(); P = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); o = [T.tube('w', [P(k / 20) for k in range(21)], .03 * s / .45, M('Rope', '#e8c890', .9))]
    for k in range(n):
        p = P((k + .5) / n); bm = bmesh.new(); bm.faces.new([bm.verts.new(p - e * s * .5), bm.verts.new(p + e * s * .5), bm.verts.new(p - Vector((0, 0, s * 1.15)))]); c = (k + off) % 6; o.append(T.mesh_obj('f', bm, M(f'Flg{c}', W.PAL[c], .7)))
    return put(join(o, name), (0, 0, 0), parent=parent)

def spin(F, rate=.55):
    """Ferris wheel at a constant speed (no ease at the shot ends)."""
    for f in range(-23, F + 25, 12):
        A.key_obj(W.H['wheel'], f, rot=(0, rate * f, 0)); [A.key_obj(c, f, rot=(0, -rate * f, 0)) for c in W.H['cabins']]
def swing(o, F, amp=24, per=9.0, axis=0):
    for f in range(-1, F + 5, 2): r = [0, 0, 0]; r[axis] = amp * math.sin(f / per * math.tau); A.key_obj(o, f, rot=tuple(r))
def tailflap(c, F, amp=12, base=-24):
    for f in range(1, F + 3, 3): A.key_obj(c.tail, f, rot=(base - amp * math.sin(f * .7), 0, 8 * math.sin(f * .5)))

def isle(name, loc, w, d, bals, seed=1, rmin=.12):
    """W.island with hand-placed balloons: bals = [(x, y, z, R)] so nothing hides the building on it."""
    e = W.island(name, loc, w, d, 0, 1, 1, seed); pr = []
    for k, (x, y, z, R) in enumerate(bals):
        put(W.balloon_mesh(seed * 3 + k), (x, y, z), (0, 0, k), R, e); q = Vector((max(-w * .42, min(w * .42, x * .8)), max(-d * .42, min(d * .42, y * .8)), 0)); pr += [(q + Vector((a, b, 0)), (x, y, z)) for a, b in ((-1.2, -1), (1.2, -1), (0, 1.2))]
    if pr: W.ropes(pr, .10, e, name + '_r')
    return e
def planter(a, b, z, parent=None, seed=1):
    """Flower box along a rail (outside), full of flowers and leaves."""
    a, b = Vector(a), Vector(b); d = b - a; rz = math.atan2(d.y, d.x); r = random.Random(seed); o = [T.box('p', (d.length, .30, .26), (a + b) / 2 + Vector((0, 0, z)), M('Planter', '#a86a3d', .8), rot=(0, 0, rz))]; n = int(d.length / .13)
    for k in range(n):
        p = a.lerp(b, (k + .5) / n) + Vector((0, r.uniform(-.09, .09), z + r.uniform(.16, .32))); c = k % 5
        o.append(T.sphere('f', r.uniform(.07, .12), p, [M('Flw0', '#ff4f6d', .7), M('Flw1', '#ffe066', .7), M('Flw2', '#ff8fc0', .7), M('LeafP', '#4fae3f', .8), M('LeafP2', '#7ccf4a', .8)][c], seg=8, ring=6))
    return put(join(o, 'planter'), (0, 0, 0), parent=parent)
def bluer_sky(top=.76, mid=.54):
    """'sky' look: pull the blue down so tall frames show gold, pink AND blue."""
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'VALTORGB': e = n.color_ramp.elements; e[len(e) - 1].position = top; e[len(e) - 2].position = mid

# ------------------------------------------------------------------------------------------------ acting: arm IK, runners on a bridge
def ik(c, side, target):
    """Arm angles ((fwd, out), bend) that put c's hand on target (space of c.root's parent). Call after c.root + c.P(pose) are set."""
    from mathutils import Matrix
    mx = lambda o: Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); t = (mx(c.root) @ mx(c.pelvis)).inverted() @ Vector(target) - c.sh[side].location; sx = 1 if side == 'L' else -1; L1, L2 = .75 * c.U, .86 * c.U
    r2 = math.hypot(t.x, t.z); th, z = min(((math.atan2(t.x, t.z), r2), (math.atan2(-t.x, -t.z), -r2)), key=lambda q: abs(q[0])); d = min(math.hypot(t.y, z), (L1 + L2) * .999); b = math.acos(max(-1, min(1, (d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2))))
    return (math.degrees(math.atan2(-t.y, -z) - math.atan2(L2 * math.sin(b), L1 + L2 * math.cos(b))), -sx * math.degrees(th)), math.degrees(b)
def act(c, f, loc, rz, pose='stand', R=None, L=None, expr=None, **ov):
    """One key; R / L = points the hands must hold."""
    c.root.location = loc; c.root.rotation_euler = (0, 0, rad(rz)); c.P(pose, **ov)
    if R is not None: ov['ra'], ov['re'] = ik(c, 'R', R)
    if L is not None: ov['la'], ov['le'] = ik(c, 'L', L)
    c.P(pose, **ov); c.key(f)
    if expr: c.face(f, expr)
def run_on(c, f0, f1, pos, rz, sw=44, kn=70, el=70, up=.07, lean=9, per=8, over=None, back=1):
    """Run cycle along pos(f) (Vector, sole height). over(f) -> pose overrides."""
    q = per // 4
    for i, f in enumerate(range(f0, f1 + 1, q)):
        s = [1, 0, -1, 0][i % 4] * back; d = dict(la=(-s * sw, 8), ra=(s * sw, 8), le=el, re=el, ll=(s * sw * .9, 0), rl=(-s * sw * .9, 0), lk=kn * (.25 if s > 0 else 1 if s < 0 else .7), rk=kn * (.25 if s < 0 else 1 if s > 0 else .7), body=(lean, s * 6, 0), lift=(up if s == 0 else -up * .3), head=(-lean * .5, 0, 0))
        if over: d.update(over(f))
        c.root.location = pos(f); c.root.rotation_euler = (0, 0, rad(rz)); c.pose(**d); c.key(f)
def backpack(c, col='#ff8a3d', col2='#ffe066'):
    U = c.U; e = B.empty(c.name + '.bag', (0, .52 * U, 1.05 * U), c.pelvis); Ma, Mb = M(f'Bag{col}', col, .6), M(f'Bag{col2}', col2, .6)
    B.rbox(c.name + 'bg', (1.55 * U, .75 * U, 1.65 * U), (0, .34 * U, 0), Ma, e, .16 * U); B.rbox(c.name + 'bp', (1.1 * U, .3 * U, .7 * U), (0, .78 * U, -.32 * U), Mb, e, .1 * U); B.rbox(c.name + 'bf', (1.6 * U, .8 * U, .25 * U), (0, .35 * U, .62 * U), Mb, e, .08 * U)
    for s in (-1, 1): B.rbox(f'{c.name}bs{s}', (.24 * U, 1.12 * U, 1.7 * U), (s * .55 * U, -.52 * U, .12 * U), Mb, e, .05 * U)
    return e

# ------------------------------------------------------------------------------------------------ cooking over a volcano
def winch(root, loc=(9.2, -2.55, .5)):
    """Wooden winch on the deck: drum + crank (H 'crank' empty, handle radius .24 at x -.55), boom over the rail with a wheel at the tip. Returns dict(crank, tip)."""
    e = B.empty('Winch', loc, root); Wd, Wk, G = W.two('Deck2', '#d99a5e', '#b97a45', 1.6, .75), W.two('WinD', '#8f5a34', '#6b4026', 2, .8), M('Gold2', '#ffd23f', .3); o = []
    for s in (-1, 1): o += [T.box('p', (.09, .12, 1.05), (s * .36, 0, .52), Wd), T.box('q', (.09, .8, .10), (s * .36, 0, .05), Wd), T.cyl('st', .035, .035, .75, (s * .36, -.17, .42), Wd, seg=6, rot=(rad(-28), 0, 0))]
    a, b = Vector((0, .05, .62)), Vector((0, -2.15, 1.95)); o += [T.cyl('bm', .075, .06, (b - a).length, (a + b) / 2, Wd, seg=10, rot=(b - a).to_track_quat('Z', 'Y').to_euler()), T.box('cb', (.80, .12, .12), (0, 0, .60), Wd), T.cyl('pl', .13, .13, .07, b + Vector((0, 0, -.02)), G, seg=18, rot=(0, rad(90), 0))]
    put(join(o, 'WinchM'), (0, 0, 0), parent=e); cr = B.empty('Crank', (0, 0, .92), e); d = [T.cyl('dr', .15, .15, .62, (0, 0, 0), W.two('Rope2', '#e8c890', '#b98f52', 14, .9), seg=18, rot=(0, rad(90), 0)), T.cyl('ax', .035, .035, 1.0, (-.06, 0, 0), Wk, seg=8, rot=(0, rad(90), 0)), T.box('ar', (.05, .06, .30), (-.50, 0, .12), G), T.cyl('hd', .035, .035, .22, (-.62, 0, .24), M('GripR', '#e5483f', .5), seg=10, rot=(0, rad(90), 0))]
    d += [T.cyl('fl', .21, .21, .05, (s * .29, 0, 0), Wk, seg=18, rot=(0, rad(90), 0)) for s in (-1, 1)]; put(join(d, 'CrankM'), (0, 0, 0), parent=cr); r_ = T.cyl('rp', .022, .022, 1, (0, 0, 0), M('Rope', '#e8c890', .9), seg=6); a, b = Vector((0, -.1, 1.05)), Vector((0, -2.15, 2.06)); r_.location = (a + b) / 2; r_.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); r_.scale = (1, 1, (b - a).length); r_.parent = e
    return dict(root=e, crank=cr, tip=Vector(loc) + Vector((0, -2.28, 1.93)))
def pot(name='Pot', R=.62):
    """Big iron soup pot, origin at the top of its handle. Material node 'Hot' 0..1 makes the bottom glow."""
    e = B.empty(name); g = W.mk(name + 'M'); z = g.xyz(g.tc.outputs['Generated'])['Z']; hot = g.val('Hot', 0.0); g.p.inputs['Base Color'].default_value = (*B.lin('#46506e'), 1); g.p.inputs['Roughness'].default_value = .38; g.p.inputs['Metallic'].default_value = .25
    h = g.math('MULTIPLY', g.rng(z, .62, .0), hot); g.L.new(g.ramp(g.rng(z, .55, 0), [(0, '#7a1420'), (.45, '#ff4a18'), (1, '#ffc03a')]), g.p.inputs['Emission Color']); g.L.new(g.math('MULTIPLY', h, 1.5 * T.gain()), g.p.inputs['Emission Strength'])
    bm = bmesh.new(); pr = [(0, -1.02), (.42, -.98), (.78, -.80), (.98, -.45), (1.0, -.10), (.90, .18), (.86, .28), (1.02, .34), (1.02, .42), (.84, .42), (.80, .26)]; n = 32; rows = [[bm.verts.new((math.cos(a) * max(r, .01) * R, math.sin(a) * max(r, .01) * R, z_ * R - R * 1.35)) for a in [k * math.tau / n for k in range(n)]] for r, z_ in pr]
    for i in range(len(pr) - 1): [bm.faces.new((rows[i][k], rows[i][(k + 1) % n], rows[i + 1][(k + 1) % n], rows[i + 1][k])) for k in range(n)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); T.mesh_obj(name + 'B', bm, g.m, smooth=True).parent = e; T.tube(name + 'H', [(math.cos(a) * R * .95, 0, -R * 1.0 + math.sin(a) * R * 1.0) for a in [math.pi * k / 14 for k in range(15)]], .035, M('Gold2', '#ffd23f', .3), e)
    for a in (0.5, 2.6, 4.2): T.cyl(f'{name}l{a}', .06, .04, .22, (math.cos(a) * R * .55, math.sin(a) * R * .55, -R * 2.32), M('PotK', '#2f3650', .4), seg=8).parent = e
    so = T.cyl(name + 'S', R * .83, R * .83, .03, (0, 0, -R * 1.06), M('Soup', '#ffb02e', .25, emit=.25), seg=28); so.parent = e; r = random.Random(3)
    for k in range(16):
        a, q = r.uniform(0, 6.28), R * .68 * math.sqrt(r.random()); c = [('#ff6a1a', 'Car'), ('#5fcf62', 'Pea'), ('#e5483f', 'Tom'), ('#fff4dc', 'Ptt')][k % 4]; v = T.cyl(f'{name}v{k}', .055, .055, .05, (math.cos(a) * q, math.sin(a) * q, -R * 1.02), M('Veg' + c[1], c[0], .5), seg=9); v.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), 0); v.parent = e
        for f in range(-1, 76, 3): v.location.z = -R * 1.02 + .02 * math.sin(f * .9 + k * 2); v.keyframe_insert('location', frame=f)
    return e, g.m
def bowl(c, side, tot, col):
    """Soup bowl standing on the flat hand of c; tot = fwd + bend of that arm (deg)."""
    U = c.U; t = rad(tot); e = B.empty(f'{c.name}bw{side}', (0, -math.sin(t) * .30 * U, -.86 * U + math.cos(t) * .30 * U), c.el[side], (t, 0, 0)); T.cyl(f'{c.name}b1{side}', .085, .17, .13, (0, 0, .065), M(f'Bw{col}', col, .3), seg=22).parent = e; T.cyl(f'{c.name}b2{side}', .15, .15, .01, (0, 0, .128), M('BwIn', '#fffdf6', .4), seg=22).parent = e; return e
def steam(loc, f0, F, n=12, s=.4, rise=.16, spread=.35, name='stm', mat_=None, parent=None, life=16):
    """Soft white puffs that rise in a loop from frame f0."""
    m = mat_ or W.puff_mat('Steam', '#ffd9c0', '#ffffff', None, .30); r = random.Random(len(name) + n)
    for k in range(n):
        o = put(W.puff_mesh(k, m), loc, (0, 0, k), .001, parent, f'{name}{k}'); a, q = r.uniform(0, 6.28), spread * math.sqrt(r.random()); ph = k * life / n; p0 = Vector(loc) + Vector((math.cos(a) * q, math.sin(a) * q, 0)); A.key_obj(o, 1, scale=.001)
        t0 = f0 + ph
        while t0 < F + 2:
            for u in (0, .12, .4, .75, 1): A.key_obj(o, t0 + u * life * .97, p0 + Vector((.12 * math.sin(k + u * 5), .10 * math.cos(k * 2 + u * 4), rise * life * u)), (k, u * 2 * 57, k * 40), max(.001, s * (0 if u in (0, 1) else (.45, .9, .75)[(u > .2) + (u > .5)])))
            t0 += life
def bubbles(centre, R, F, n=26, seed=2):
    G = [B.glow('BubA', '#ffc21f', 1.35), B.glow('BubB', '#ff8416', 1.25), B.glow('LvB0', '#fff0a0', 1.6)]; r = random.Random(seed)
    for k in range(n):
        a, q, s, per = r.uniform(0, 6.28), R * math.sqrt(r.random()), r.uniform(.16, .55), r.randrange(10, 17); o = T.sphere(f'bub{k}', 1, (0, 0, 0), G[k % 3], seg=12, ring=8); p = Vector(centre) + Vector((math.cos(a) * q, math.sin(a) * q, 0)); t = -r.randrange(per)
        while t < F + 2:
            for u, z_ in ((0, .001), (.55, 1), (.85, 1.25), (.93, .001)): A.key_obj(o, t + u * per, p, None, (s * z_, s * z_, s * z_ * .8))
            t += per
