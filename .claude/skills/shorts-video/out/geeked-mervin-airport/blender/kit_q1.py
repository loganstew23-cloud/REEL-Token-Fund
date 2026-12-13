"""Quarter-1 kit (shots 1-3) for 'Geeked Mervin at the airport' (low-poly).   import kit_q1 as K
Built only from lowpoly.py (LP) + world.py (W). Story props and helpers for shots 1-3:
- pose(c, f, ...)            pose + key a LPChar with SANE signs (lean>0 = bend forward, nod>0 = chin down), face, pupils, bob.
- neck_pillow(c)             loud leopard-neon horseshoe neck pillow on 'you' (parented to the spine).
- pockets(c)                 Mervin's white pocket linings (hidden, pivot at each hip side); key with pocket_key().
- moth(name) / moth_key()    big dusty low-poly moth with flapping wings; moth_fly() keys a path + flaps every frame.
- dust_puff()                little grey puff (pocket dust), scale-pop and drift.
- lolly(name, parent)        neon ice lolly on a stick (3 stripes) for Mervin's mitten; tongue(c) pink tongue (scale key).
- fog(name, src, f0, ...)    icy fog puffs pouring out of the freezer towards the camera.
- tower_pose()/tower_fold()  key the 10-suitcase tower: per-level fold (bend back/forward) + sideways sway; fold_needed()
                             searches the fold so nothing pokes through the hall's door header (limbo under the doors).
- reach(c, side, target, set_body, start) = gk2.reach2 (mitten onto a world point).
- screen(points, frames)     framing check without a render."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import world as W
import bpy
from mathutils import Vector, Euler
import lowpoly as LP
from gk2 import reach2 as reach, pupils          # noqa: F401
from gk3 import key_tf, vis_keys                 # noqa: F401
from prev_k3 import screen, visible              # noqa: F401

rad = math.radians


# ------------------------------------------------------------------------------------------- characters
def pose(c, f, loc=None, rot=None, lean=0.0, nod=0.0, turn=0.0, tilt=0.0, twist=0.0, side=0.0, arms=None, legs=None,
         expr='neutral', eyes=None, bob=0.0, look=None, pup=None, wink=None, key=True):
    """Pose with sane signs: lean>0 forward, nod>0 chin down. look=(dx, dz) both pupils, pup=((l), (r)) each pupil."""
    if loc is not None: c.place(loc, rot if rot is not None else math.degrees(c.root.rotation_euler.z))
    c.bob(bob)
    c.pose(lean=-lean, twist=twist, side=side, nod=-nod, turn=turn, tilt=tilt, arms=arms, legs=legs)
    c.expr(expr, wink=wink, eyes=eyes)
    if getattr(c, 'googly', False):
        if pup: pupils(c, pup[0], pup[1])
        else: c.look_at(*(look or (0, 0)))
    if key: c.key(f)


def neck_pillow(c, rgb='#ff4fa3'):
    """Horseshoe neck pillow (open at the front) round the neck of `c`, on the spine at the shoulders."""
    M =LP.mat('NeckPillow', rgb, LP.pix_noise('pil', 8, 0.75, 1.0), 4)
    S = LP.mat('PillowSpot', '#2a1030')
    root = LP.empty(f'{c.name}_pillow', (0, 0.0, c.torso * 0.97), c.spine)
    R = c.width * 0.52 + 0.06
    for k in range(9):
        a = rad(40 + k * 35)                      # 40..320 deg: gap at the front (-Y)
        p = (math.sin(a) * R, -math.cos(a) * R, 0.0)
        LP.ball(f'{c.name}_pil{k}', 0.085, p, M, root, (1, 1, 0.9), seg=7, ring=5)
        if k % 2 == 0:
            LP.ball(f'{c.name}_pils{k}', 0.03, (math.sin(a) * (R + 0.075), -math.cos(a) * (R + 0.075), 0.02), S, root, (1, 0.4, 1), seg=5, ring=3)
    return root


def pockets(c):
    """White pocket linings on Mervin's lederhosen (hidden: scale 0). Returns dict L/R pivots at the hip sides; the lining
    hangs down-outwards from the pivot (tip at local z -0.29)."""
    Wh = LP.mat('PocketLining', '#f4f1e8', LP.pix_noise('pkt', 8, 0.82, 1.0), 6, floor=0.35)
    out = {}
    for side, sx in (('L', 1), ('R', -1)):
        p = LP.empty(f'{c.name}_pocket{side}', (sx * 0.17, -0.06, 0.06), c.hips, (0, rad(-sx * 35), 0))
        LP.loft(f'{c.name}_pocketM{side}', [(0.0, 0.05, 0.02), (-0.1, 0.085, 0.032), (-0.22, 0.075, 0.03), (-0.29, 0.035, 0.02)], Wh, p, seg=6)
        p.scale = (0.001, 0.001, 0.001); out[side] = p
    return out


def pocket_key(pk, f, s):
    for p in pk.values():
        p.scale = (max(s, 0.001),) * 3; p.keyframe_insert('scale', frame=f)


def tongue(c):
    """Pink tongue poking out under the moustache (scale 0 = hidden). Parent = head."""
    p, n = c.surf(0, c.mouth_v - 2, 0.0)
    t = LP.empty(f'{c.name}_tongueP', p, c.head)
    t.rotation_euler = (n + Vector((0, 0, -0.5))).normalized().to_track_quat('Z', 'Y').to_euler()
    LP.ball(f'{c.name}_tongue', 0.045, (0, 0, 0.05), LP.mat('Tongue', '#f0607a', floor=0.35), t, (1.0, 0.45, 1.3), seg=6, ring=4)
    t.scale = (0.001,) * 3
    return t


# ------------------------------------------------------------------------------------------- props
def moth(name='Moth', s=1.0):
    """Big dusty moth (wingspan ~0.34 m * s). Root faces -Y (head at -Y). Returns dict(root, wings=[(pivot, side)])."""
    B = LP.mat('MothBody', '#7a6a55', LP.pix_noise('mb', 8, 0.7, 1.0), 6)
    Wg = LP.mat('MothWing', '#b8a888', LP.pix_noise('mw', 8, 0.65, 1.0), 4, floor=0.3)
    Sp = LP.mat('MothSpot', '#3a2a20')
    root = LP.empty(name)
    LP.ball(f'{name}_body', 0.03 * s, (0, 0.02 * s, 0), B, root, (1, 2.6, 1), seg=6, ring=4)
    LP.ball(f'{name}_head', 0.024 * s, (0, -0.06 * s, 0.005 * s), B, root, seg=6, ring=4)
    for sx in (1, -1):
        LP.ball(f'{name}_eye{sx}', 0.011 * s, (sx * 0.016 * s, -0.075 * s, 0.012 * s), LP.flat_black(), root, seg=5, ring=3)
        ant = LP.cyl(f'{name}_ant{sx}', 0.004 * s, 0.002 * s, 0.07 * s, (sx * 0.02 * s, -0.09 * s, 0.035 * s), B, seg=3, parent=root)
        ant.rotation_euler = (rad(-55), rad(-sx * 25), 0)
    wings = []
    for sx in (1, -1):
        pv = LP.empty(f'{name}_wp{sx}', (sx * 0.02 * s, 0, 0.012 * s), root)
        LP.poly(f'{name}_wf{sx}', [(0, -0.04 * s, 0), (sx * 0.17 * s, -0.07 * s, 0), (sx * 0.16 * s, 0.03 * s, 0), (0, 0.02 * s, 0)], [(0, 1, 2, 3)], Wg, pv, solid=0.004 * s)
        LP.poly(f'{name}_wb{sx}', [(0, 0.02 * s, 0), (sx * 0.12 * s, 0.04 * s, 0), (sx * 0.07 * s, 0.12 * s, 0), (0, 0.08 * s, 0)], [(0, 1, 2, 3)], Wg, pv, solid=0.004 * s)
        LP.ball(f'{name}_ws{sx}', 0.022 * s, (sx * 0.1 * s, -0.025 * s, 0.004 * s), Sp, pv, (1, 1, 0.2), seg=6, ring=3)
        wings.append((pv, sx))
    return dict(root=root, wings=wings)


def moth_fly(m, path, f0, f1, flap=70, land=None):
    """Key the moth along path [(f, loc, heading_deg)] and flap its wings every frame from f0 to f1 (alternating).
    land = frame after which the wings fold up and stay still."""
    for f, p, hd in path:
        m['root'].location = Vector(p); m['root'].rotation_euler = (rad(10), 0, rad(hd))
        m['root'].keyframe_insert('location', frame=f); m['root'].keyframe_insert('rotation_euler', frame=f)
    for f in range(f0, f1 + 1):
        up = (f % 2 == 0)
        a = flap if up else -flap * 0.4
        if land is not None and f >= land: a = 75 + (8 if f % 4 == 0 else 0)
        for pv, sx in m['wings']:
            pv.rotation_euler = (0, rad(-sx * a), 0); pv.keyframe_insert('rotation_euler', frame=f)


def dust_puff(name, centre, f0, n=7, seed=3, r=0.05, spread=0.25, life=8, rgb='#b8b0a0'):
    rr = random.Random(seed); M = LP.mat('PocketDust', rgb, floor=0.5)
    for i in range(n):
        o = LP.ball(f'{name}{i}', r * rr.uniform(0.7, 1.3), Vector(centre), M, None, seg=5, ring=3)
        d = Vector((rr.uniform(-1, 1), rr.uniform(-1, 0.3), rr.uniform(0.2, 1.0))).normalized() * spread * rr.uniform(0.6, 1.2)
        key_tf(o, 1, loc=Vector(centre), sc=0.001); key_tf(o, f0, loc=Vector(centre), sc=0.001)
        key_tf(o, f0 + 2, loc=Vector(centre) + d * 0.6, sc=1.2); key_tf(o, f0 + life, loc=Vector(centre) + d + Vector((0, 0, 0.12)), sc=0.001)


def lolly(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Neon ice lolly (stick down at the origin, ice up +Z): lime / hot pink / orange stripes, a bite out of the top."""
    root = LP.empty(name, loc, parent, rot)
    LP.box(f'{name}_stick', (0.025, 0.012, 0.12), (0, 0, 0.04), LP.mat('LollyStick', '#e0c08a'), root)
    for k, col in enumerate((W.ORANGE, W.PINK, W.LIME)):
        LP.box(f'{name}_ice{k}', (0.085, 0.04, 0.065), (0, 0, 0.13 + k * 0.065), LP.mat(f'Lolly{k}', col, floor=0.4, rough=0.3, spec=0.5), root)
    LP.box(f'{name}_bite', (0.04, 0.05, 0.04), (0.03, 0, 0.29), LP.mat('LollyLime2', '#c6ff6a', floor=0.4), root)
    return root


def fog(name, src, f0, n=14, seed=4, frames=41, to=Vector((0.4, -2.2, -0.5)), r=0.16, life=14, every=1):
    """Icy fog puffs pour out of `src` (world point) from f0, rolling towards `to` (offset) and down, growing then gone."""
    rr = random.Random(seed); M = LP.mat('IceFog', '#e4f6ff', floor=0.75, rough=1.0)
    pb = next(n for n in M.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); pb.inputs['Alpha'].default_value = 0.45
    for i in range(n):
        o = LP.ball(f'{name}{i}', r * rr.uniform(0.8, 1.4), Vector(src), M, None, seg=6, ring=4, ico=False)
        fs = f0 + (i * every) // 2 + rr.randint(0, 1); fe = min(frames, fs + life + rr.randint(-2, 3))
        p0 = Vector(src) + Vector((rr.uniform(-0.3, 0.3), rr.uniform(-0.1, 0.1), rr.uniform(-0.2, 0.2)))
        p1 = p0 + Vector((to.x * rr.uniform(0.4, 1.3) + rr.uniform(-0.5, 0.5), to.y * rr.uniform(0.6, 1.1), to.z * rr.uniform(0.5, 1.4)))
        key_tf(o, 1, loc=p0, sc=0.001); key_tf(o, max(2, fs), loc=p0, sc=0.001)
        key_tf(o, fs + 3, loc=p0.lerp(p1, 0.3), sc=1.3)
        key_tf(o, fs + (fe - fs) * 2 // 3, loc=p0.lerp(p1, 0.75), sc=1.9)
        key_tf(o, fe, loc=p1, sc=0.001)


# ------------------------------------------------------------------------------------------- suitcase tower
FOLD_W = [0.0, 0.0, 0.0, 0.0, 0.08, 0.36, 0.22, 0.14, 0.1, 0.1]     # how a fold spreads over level pivots 1..10 (sum 1)


def tower_pose(tw, f, fold=0.0, sway=0.0, phase=0.0, key=True):
    """fold (deg): + bends the top BACK (+Y of the trolley), - forward. sway (deg): wobble side to side (and a little
    forward/back) like W.tower_wobble. Keys every level at f."""
    for i, p in enumerate(tw['levels']):
        a = sway * math.sin(phase + i * 0.6) * (1.5 + i * 0.6) / 6.0
        b = sway * 0.35 * math.sin(phase * 1.3 + 1.0 + i * 0.5) * (1.0 + i * 0.3) / 6.0
        p.rotation_euler = (rad(-fold * FOLD_W[i] + b), rad(a), p.rotation_euler.z)
        if key: p.keyframe_insert('rotation_euler', frame=f)


def _desc_meshes(root):
    out, st = [], [root]
    while st:
        x = st.pop(); st += list(x.children)
        if x.type == 'MESH': out.append(x)
    return out


def poke(objs, y_wall=(11.86, 12.14), z_max=3.18, x_lim=2.5):
    """How far (m) any mesh pokes THROUGH the door header (the slab y_wall[0]..y_wall[1], above z_max, |x| < x_lim): a mesh's
    vertices above z_max must lie all in front of the slab or all behind it."""
    bpy.context.view_layer.update(); worst = 0.0
    for o in objs:
        mw = o.matrix_world; hi = [mw @ v.co for v in o.data.vertices]
        hi = [p for p in hi if p.z > z_max and abs(p.x) < x_lim + 0.3]
        if not hi: continue
        ys = [p.y for p in hi]
        if min(ys) < y_wall[1] and max(ys) > y_wall[0]:
            worst = max(worst, max(p.z for p in hi) - z_max)
    return worst


def fold_needed(tw, extra_objs=(), sway=0.0, phase=0.0, lo=0.0, hi=110.0):
    """Smallest fold (deg) so the tower (and extra_objs, e.g. a goose on top) does not poke through the header."""
    objs = _desc_meshes(tw['root']) + list(extra_objs)
    tower_pose(tw, 0, hi, sway, phase, key=False)
    if poke(objs) > 0: return hi
    tower_pose(tw, 0, lo, sway, phase, key=False)
    if poke(objs) == 0: return lo
    for _ in range(14):
        mid = (lo + hi) / 2; tower_pose(tw, 0, mid, sway, phase, key=False)
        if poke(objs) > 0: lo = mid
        else: hi = mid
    return hi


def walk(c, f0, f1, p0, p1, rot=None, step=4, swing=25, leg=28, lean=4, kn=22, bob=0.03, extra=None, key_ends=True):
    """Walk p0 -> p1 over key frames f0..f1, a step every `step` frames, with sane lean (>0 forward). extra(c, f, i, ph)
    may return a dict of pose() kwargs to merge (arms, expr, nod, ...). Returns the list of keyed frames."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    rz = rot if rot is not None else (math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-6 else 0.0)
    n = max(1, round((f1 - f0) / step)); out = []
    for i in range(n + 1):
        f = round(f0 + (f1 - f0) * i / n); ph = 0 if i in (0, n) else (1 if i % 2 else -1)
        kw = dict(loc=p0.lerp(p1, i / n), rot=rz, lean=lean, bob=-bob if ph else 0.0,
                  arms={'L': (-swing * ph, 8, 20), 'R': (swing * ph, 8, 20)},
                  legs={'L': (leg * ph, 0, kn if ph < 0 else 4), 'R': (-leg * ph, 0, kn if ph > 0 else 4)})
        if extra: kw.update(extra(c, f, i, ph) or {})
        if not key_ends and i in (0, n): continue
        pose(c, f, **kw); out.append(f)
    return out
