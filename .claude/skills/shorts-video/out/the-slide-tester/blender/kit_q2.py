"""Story kit for shots 05-08 of 'The Slide Tester' (q2).   import kit_q2 as K
Only small story props + helpers; the shared world is world.py (never edited here).
  GREG / CAM05_END      Greg's spot by the entrance gate + the shared close-up framing (last frame of 05 = first frame of 06).
  gate_greenery()       a few trees/palms just outside the fence behind the gate (green soft background for the 85 mm close-up).
  thumb / thumb_key     a thumb on a blocky fist (same size as kit_q1's), shown with snap keys.
  clip_under_arm()      Greg's clipboard tucked under his LEFT arm (hands free for two thumbs up).
  climb()               keys a rider up H['stairs'] (step tops) with stair-climb legs, any speed.
"""
import bpy, math
from mathutils import Vector, Matrix
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat

GREG = Vector((4.5, -58.4, 0.0)); GREG_ROT = 171          # by the entrance gate, facing +Y (towards the park)
GREG_LOOK = GREG + Vector((0, 0, 1.36))
# the close-up: 85 mm, very shallow DOF; 05 ends here and 06 starts here (cut match)
CAM05_END = dict(loc=Vector((5.5, -52.6, 1.85)), look=GREG_LOOK + Vector((0, 0, 0.02)), lens=85, fstop=2.0)

def cam05_end_key(cam, f):
    c = CAM05_END; T.cam_key(cam, f, c['loc'], c['look'], lens=c['lens'], focus=(c['look'] - c['loc']).length, fstop=c['fstop'])

def gate_greenery():
    """Lollipop trees + palms outside the south fence, behind the gate (the close-up's soft background)."""
    for i, (x, y, h) in enumerate([(-9, -66, 7.5), (13, -67, 8.5), (2.5, -71, 6.0), (-3, -69, 7.0), (21, -66, 7.0), (8.5, -74, 8.0)]):
        W.tree(f'gtree{i}', (x, y, 0), h, seed=40 + i)
    for i, (x, y, h) in enumerate([(9.5, -64.5, 7.5), (-10.5, -64.0, 8.0)]):
        W.palm(f'gpalm{i}', (x, y, 0), h, lean=(-6, 6)[i])

def thumb(c, side='R'):
    """Thumb on a blocky fist (points up when the forearm is raised forward: la fwd + le ~ 90-120). Hidden until thumb_key."""
    U = c.U; Msk = bpy.data.objects[f'{c.name}.hand{side}'].data.materials[0]
    t = B.rbox(f'{c.name}.thumb{side}', (0.3 * U, 0.55 * U, 0.3 * U), (0, -0.6 * U, -0.8 * U), Msk, c.el[side], 0.1 * U)
    B.FACE.add(t.name)
    t.scale = (0.001,) * 3; t.keyframe_insert('scale', frame=1)
    return t

def thumb_key(t, f, on=True):
    t.scale = (1, 1, 1) if on else (0.001,) * 3; t.keyframe_insert('scale', frame=f)

def clip_under_arm(c, name='clipboard'):
    """Clipboard pinned between Greg's left upper arm and his side, long edge along the body, poking out in front."""
    cb = W.clipboard(name); U = c.U
    cb.parent = c.pelvis                                    # pinned against his left side (stays put when the arm lifts)
    cb.location = (1.39 * U, -0.05 * U, 1.3 * U)            # torso side under the armpit, grip end at the back
    R = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))          # board width -> up, thin -> sideways, length (-Z) -> forward (-Y)
    cb.rotation_euler = R.to_euler()
    return cb

def thumbs_pose(up=1.0, fwd=0.0, out=0, tw=-26):
    """Two thumbs up in front of the chest: upper arms forward and swung in (twist), forearms up. fwd > 0 pumps them at us."""
    return dict(la=(34 + 18 * fwd, out, tw), le=72 * up + 4 - 8 * fwd, ra=(38 + 18 * fwd, out, tw), re=70 * up + 4 - 8 * fwd)

def climb(c, H, f0, f1, i0, i1, power=1.0, over=None, every=1, stride=True):
    """Key c up the stairs from step index i0 to i1 over frames f0..f1 (feet on the step tops, facing the flight direction).
    power < 1 eases out (fast start), > 1 eases in. over(f, u) -> pose overrides."""
    st = H['stairs']; n = len(st)
    for j, f in enumerate(range(f0, f1 + 1, every)):
        u = (f - f0) / max(1, f1 - f0); u = u ** power
        x = i0 + (i1 - i0) * u; k = int(min(n - 2, max(0, math.floor(x)))); fr = x - k
        p = st[k].lerp(st[k + 1], fr) if abs(st[k + 1].x - st[k].x) < 0.1 else (st[k] if fr < 0.5 else st[k + 1])
        d = (st[min(n - 1, k + 1)] - st[k]); up = d.y > 0
        c.root.location = p; c.root.rotation_euler = (0, 0, rad(180 if up else 0))
        s = 1 if (j % 2 == 0) else -1
        if not stride: s = 0
        pz = dict(la=(-s * 35, 8), ra=(s * 35, 8), le=40, re=40, ll=(max(0, s) * 50 + 5, 0), rl=(max(0, -s) * 50 + 5, 0),
                  lk=(70 if s > 0 else 10), rk=(70 if s < 0 else 10), body=(14, s * 5, 0), head=(-8, 0, 0), lift=0.02)
        if over: pz.update(over(f, u))
        c.pose(**pz); c.key(f)
    return c

def entrance_walk(FR):
    """The entrance promenade between the gate and the pool (seen in 06's fly-back): palm rows + a few guests strolling in."""
    for i, y in enumerate((-50.0, -41.0, -32.0)):
        for sx in (-1, 1):
            W.palm(f'epalm{i}{sx}', (sx * 11.5 + (0.6 if sx > 0 else 0), y, 0), 6.5 + 0.5 * ((i + (sx > 0)) % 2), lean=sx * 5)
    out = []
    for k, (cast, i, x, y0, y1) in enumerate((('kid', 2, 0.8, -52.0, -47.5), ('guest', 1, 9.6, -46.0, -41.5), ('guest', 5, -2.6, -42.0, -37.5))):
        c = (W.kid if cast == 'kid' else W.guest)(i, f'stroll{k}')
        B.walk(c, 1, FR, (x, y0, 0), (x, y1, 0), period=10 if cast == 'kid' else 12, expr='smile'); out.append(c)
    return out

def constant_range(objs, f0, f1, shift=0.33):
    """Jump-cut / time-lapse: keys of objs (and their data) inside f0..f1 snap (CONSTANT) instead of easing. Call after B.finish().
    Keys move +shift (0.33) so every 12 fps still AND every 24 fps frame (keys x2, shutter 0.5) sits inside a hold: no double ghost."""
    for o in objs:
        for ad in (o.animation_data, getattr(getattr(o, 'data', None), 'animation_data', None)):
            if not ad or not ad.action: continue
            for fc in B._fcurves(ad.action):
                for k in fc.keyframe_points:
                    if f0 <= k.co.x <= f1:
                        k.co.x += shift; k.handle_left.x += shift; k.handle_right.x += shift; k.interpolation = 'CONSTANT'
                fc.update()

def rig_objs(c):
    return [c.root, c.pelvis, c.neck] + list(c.sh.values()) + list(c.el.values()) + list(c.hip.values()) + list(c.kn.values())
