"""Helpers of shots 15-18 (q4), also for q5 (19-23): the barber's SACK of hair and the barber at night.
  import kit_p4 as K4
  K4.sackman(x, y, turn=1, flip=False, **pose)       barber with the sack on his back (front fist holds its neck at the shoulder); no arms needed. turn 1 = looks ahead, -1 = looks back over his shoulder (keep |turn| > .3)
  K4.tiptoe(ph, stride=13)                            pose of a sneaky walk: feet planted, move the body 4 * stride * h / 100 per phase (K4.pace(ph, stride, h) = metres walked); K4.sackman(x + K4.pace(ph), y, **K4.tiptoe(ph))
  K4.sack(F, m, fill, open_)                          the sack in any Fig (units of a person figure, 100 = 1.90 m): neck at the origin, hangs 36 units down (y down)
  K4.sack_stand(x, y, z=0, k=1.9, r=0, fill=1, key=)  the sack alone, standing on z
  K4.man(who, x, y, h, turn=, mid=, before=, ...)     person() with a head that turns
  K4.heap(x, y, z, k, size, n, seed)                  a hill of dark curls    K4.no_sign() = no blue road sign in the street photo    K4.Place = second photo world for a cut inside a shot"""
import world as W, relief as Q, math, bpy, numpy as np
from world import *
CURLS = '#1a1415 #33242a #241a1c #4a332e #150f12'.split(); BAG, BAG2 = '#efe9f4', '#5d6ea8'; HB = 1.90
# ---------------------------------------------------------------- head that turns
class TFig(W.Fig):
    """head parts (skull .. hair) are squeezed sideways about the neck"""
    X = None; on = False
    def draw(s, m, mat=None, tint=None, **k):
        if s.X is not None and not s.on and any(m is v for n, v in FK_c.items() if isinstance(n, str) and n.endswith('he') and n.startswith('f[')): s.on = True
        if s.on: mat = s.X @ (np.eye(3) if mat is None else mat)
        super().draw(m, mat, tint, **k)
def man(who, x, y, h, yaw=0, push=0, extra=None, flip=False, key=None, z=0, over=None, mid=None, before=None, turn=1, style='real', **pose):
    F = TFig(key or who)
    if before: before(F, chain(np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1.0]]) if flip else np.eye(3), T(0, -48 + pose.get('bob', 0)), Rot(pose.get('lean', 0))))
    H = chain(np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1.0]]) if flip else np.eye(3), T(0, -48 + pose.get('bob', 0)), Rot(pose.get('lean', 0)), T(.4, -34.5), Rot(pose.get('head', 0)))
    q = turn if abs(turn) > .45 else (.45 if turn >= 0 else -.45); F.X = chain(H, S(q, 1), T(-(1 - q) * .4, 0), np.linalg.inv(H)) if q != 1 else np.eye(3)
    r = folk(F, 0, 0, who, pose, style, flip); F.on = False; F.X, X = None, F.X; r['head'] = X @ r['head']
    if mid: mid(F, r)
    F.push = push; hd = r['hand'](); F.push = 0
    if extra: extra(F, hd)
    if over: over(F, r)
    F.build(key or who, (x, y, z), h, yaw); return hd
def bhand(qx, qy, wide=1.2, back=False, up=False):
    """(shoulder, elbow) that put the palm on a point of the body frame (units, y down, shoulders y -30)"""
    a, b = qx - (1.5 if back else -.8) * wide, qy + 29.4; d = min(31.3, max(4, math.hypot(a, b))); th = math.degrees(math.atan2(a, b)); A = math.degrees(math.acos((14.5 ** 2 + d * d - 17 ** 2) / (29 * d))); B = math.degrees(math.acos((17 ** 2 + d * d - 14.5 ** 2) / (34 * d)))
    return (th + A, A + B) if up else (th - A, -(A + B))
# ---------------------------------------------------------------- the sack
def no_sign(yaw=290):
    """call in props of place='street' (yaw 290): paints the blue road sign at the end of the alley out of the photo"""
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links; mp = next(n for n in N if n.type == 'MAPPING'); src = mp.inputs[0].links[0].from_socket; q = Q.Matrix.Rotation(math.radians(290 - yaw), 3, 'Z')
    D = N.new('ShaderNodeVectorMath'); D.operation = 'DISTANCE'; D.inputs[1].default_value = q @ Q.Vector((.1312, 1, .0571)).normalized(); lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .0215; sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[0].default_value = q @ Q.Vector((.004, 0, .043)); ad = N.new('ShaderNodeVectorMath')
    nm = N.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'; L.new(src, nm.inputs[0]); L.new(nm.outputs[0], D.inputs[0]); L.new(D.outputs['Value'], lt.inputs[0]); L.new(lt.outputs[0], sc.inputs['Scale']); L.new(nm.outputs[0], ad.inputs[0]); L.new(sc.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], mp.inputs[0])
def sack(F, m, fill=1.0, open_=0, neck=True):
    """canvas sack, neck at the origin, bottom at y 36. fill 0..1 = how fat; open_ = 1: wide mouth for stuffing"""
    f = round(.45 + .55 * fill, 2); c = lambda a, b: mix(mix(BAG, '#ffffff', .16), mix(BAG, BAG2, .5), min(1, max(0, (b + 2) / 40 + .012 * -a)))
    w = 2.6 + 6.4 * open_
    if not open_:
        for j, (a, b, r) in enumerate(((-2.2, -5.4, -30), (1.8, -6.2, 24), (.2, -8, 80))): curl(F, chain(T(0, 0), m, T(a, b), Rot(r)), CURLS[j], r0=2.7, w=.62)
        F.draw(M('sk4f', [(-1.8, 1), (1.8, 1), (4.6, -5), (2.2, -4), (.4, -6.4), (-1.6, -4.2), (-4.4, -5.4)], mix(BAG, '#ffffff', .1), puff=1.6, rings=2), m)
    F.draw(mesh([(-w, 0), (w, 0), (max(w, 3.4), 3), (9.4 * f + 1.4, 8), (13.6 * f, 17), (13.4 * f, 27), (9 * f, 34), (3, 36.2), (-4, 36), (-10 * f, 33.6), (-14 * f, 26), (-13.4 * f, 15.6), (-8.6 * f - 1.4, 7), (-max(w, 3.4), 3)], c, puff=8, rings=3, seed=4), m)
    for j, (a, b, r) in enumerate(((-9.6 * f, 13, 0), (-5.6 * f, 10.4, 60), (-12 * f, 17.6, 200))): curl(F, chain(m, T(a, b), Rot(r)), CURLS[j], r0=2.3, w=.55)
    for j, p in enumerate(([(-7, 13), (-6, 12.6), (-7.4, 24), (-8, 24)], [(5, 10), (5.8, 10.4), (8.6, 20), (7.8, 20)], [(-1, 7), (-.2, 7), (-.8, 15), (-1.4, 15)])): F.draw(M('sk4c%d' % j, p, mix(BAG, BAG2, .5), puff=.1, rings=1), m @ S(f, 1), decal=True)
    F.draw(M('sk4p', [(0, 20), (6.6, 19), (7.6, 26), (1, 27)], '#ff4f6a', puff=.3, rings=1), m @ S(f, 1), decal=True)
    for j, (a, b, r) in enumerate(((.6, 19.4, 8), (4, 18.8, -6), (7.2, 22, 80), (4.2, 26.8, 0), (.2, 23.6, 88))): F.draw(M('sk4t', [(-.24, -1.1), (.24, -1.1), (.24, 1.1), (-.24, 1.1)], '#fff3dc', puff=.1, rings=1), chain(m, S(f, 1), T(a, b), Rot(r)), decal=True)
    if not open_: F.draw(M('sk4r', [(-3.5, -.6), (3.5, -.6), (3.7, 1.6), (-3.7, 1.6)], '#8a4a2a', puff=1.8, rings=2), m)
def sack_stand(x, y, z=0, k=HB, r=0, fill=1.0, key='sack', yaw=0):
    F = W.Fig(key); sack(F, chain(Rot(r), T(0, -36)), fill); return F.build(key, (x, y, z), k, yaw)
GRIP = (6.4, -27.5)                                                          # fist at the front of the shoulder (body frame)
def sackman(x, y, yaw=0, turn=1, flip=False, key='sackman', sway=0, fill=1.0, h=HB, mid=None, over=None, **p):
    """the barber, sack on his back. sway = degrees the sack swings"""
    a, e = bhand(*GRIP); p = {**dict(armB=16, elbB=-24, bob=2, lean=5), **p}; p.update(armF=a, elbF=e, wrF=0)
    def before(F, B): sack(F, chain(B, T(-7, -31), Rot(24 - p['lean'] + sway), S(1.15)), fill)
    def md(F, r):
        apron(F, r); B = r['body']
        F.draw(M('sk4n', [(-12, -27.4), (-10.6, -33.6), (-5, -37), (1, -35.8), (7.6, -29.6), (6.4, -25.6), (3.4, -27.2), (-1, -31.4), (-5, -31.6), (-8, -28)], lambda a, b: mix(mix(BAG, '#ffffff', .18), mix(BAG, BAG2, .35), min(1, max(0, (b + 37) / 11))), puff=2.2, rings=2, seed=3), B)
        for j, (a_, b_, r_) in enumerate(((8.6, -25.4, 20), (6.4, -22.6, 90))): curl(F, chain(B, T(a_, b_), Rot(r_)), CURLS[j], r0=2.0, w=.5)
        if mid: mid(F, r)
    def ov(F, r):
        comb_ear(F, r)
        if over: over(F, r)
    return man('barber', x, y, h, yaw, flip=flip, key=key, turn=turn, before=before, mid=md, over=ov, **p)
def pace(ph, stride=13, h=HB): return 4 * stride * h / 100 * ph
def tiptoe(ph, stride=13, lift=15, crouch=6):
    """sneaky walk: high knees, on the toes, body dips at every step"""
    r = dict(bob=crouch - 2.2 * math.cos(4 * math.pi * ph) - 3)
    for n, o in (('F', 0), ('B', .5)):
        q = (ph + o) % 1
        if q < .5: xx, yy, a = stride * (1 - 4 * q), 1.4, 16
        else: u = (q - .5) * 2; e = u * u * (3 - 2 * u); xx, yy, a = stride * (2 * e - 1), 1.4 + lift * math.sin(math.pi * u), 16 + 22 * math.sin(math.pi * u)
        r.update(foot(n, xx, yy, r['bob'], a))
    s = math.cos(2 * math.pi * ph); r.update(lean=11 + 3 * math.cos(4 * math.pi * ph), head=-7, armB=34 + 16 * s, elbB=-52, wrB=30, sway=5 * math.sin(4 * math.pi * ph)); return r
# ---------------------------------------------------------------- hair
def heap(x, y, z, k=1.9, size=1.0, w=26, hh=44, n=120, seed=3, key='heap'):
    """hill of dark curls, w = half width, hh = height (units of k / 100 m); size shrinks it"""
    F = W.Fig(key); rr = np.random.RandomState(seed); P = [(-w, 0), (-w * .86, -hh * .34), (-w * .5, -hh * .72), (-w * .12, -hh * .95), (w * .2, -hh * .92), (w * .56, -hh * .62), (w * .88, -hh * .28), (w, 0)]; q = S(size ** .5, size)
    F.draw(M(f'hp4{w}{hh}', P, '#120d10', puff=9, rings=3), q)
    for j in range(n):
        b = rr.uniform(0, 1) ** 1.2; a = rr.uniform(-1, 1); xx = a * w * (1 - b) ** .75 * 1.02; F.push = 0; m = chain(q, T(xx, -hh * b * .97 - .5), np.linalg.inv(q), Rot(rr.uniform(0, 360))); curl(F, m, CURLS[j % 5], r0=(2.4, 3.2, 3.9)[j % 3], w=.62, turns=1.5)
    return F.build(key, (x, y, z), k)
def loose(x, y, z, r, k=1.9, n=0, key='lc'): F = W.Fig(f'{key}{n}'); curl(F, Rot(r), CURLS[n % 5], r0=2.7, w=.65); return F.build(f'{key}{n}', (x, y, z), k)
# ---------------------------------------------------------------- second place inside one shot
class Place:
    """In props: A = Place.first(); B = Place.second('street', objs) ... in draw: A.show() / B.show(). Objects made between belong to that place."""
    now = None
    def __init__(s, name, yaw=None, strength=None, ground=None, sun=None):
        P = PLACE[name]; s.img = bpy.data.images.load(f"{Q.PH}/hdri/{P['hdri']}.hdr", check_existing=True); s.yaw = P['yaw'] if yaw is None else yaw; s.st = P['strength'] if strength is None else strength; s.gr = P['ground'] if ground is None else ground; s.sun = P['sun'] if sun is None else sun; s.night = 'night' in P['hdri']; s.obj = []; s.old = set(bpy.data.objects)
    def close(s): s.obj = [o for o in bpy.data.objects if o not in s.old]; return s
    def show(s, *others):
        if Place.now is s: return
        Place.now = s
        for nt in (bpy.context.scene.world.node_tree, bpy.data.materials['ground'].node_tree):
            for n in nt.nodes:
                if n.type == 'TEX_ENVIRONMENT': n.image = s.img
                if n.type == 'MAPPING': n.inputs['Rotation'].default_value[2] = math.radians(s.yaw)
                if n.type == 'BACKGROUND': n.inputs[1].default_value = s.st
                if n.type == 'VECT_MATH' and n.operation == 'SCALE' and nt is bpy.data.materials['ground'].node_tree: n.inputs['Scale'].default_value = s.gr
        l = bpy.data.objects['sun']; l.data.energy = s.sun[0]; l.rotation_euler = (math.radians(90 - s.sun[1]), 0, math.radians(s.sun[2])); l.data.color = (.55, .66, 1) if s.night else (1, .95, .88)
        for o in s.obj: o.hide_render = False
        for p in others:
            for o in p.obj: o.hide_render = True
# ---------------------------------------------------------------- shots 15, 16 (need kit_p3 of q3: flat chair, lying towel man)
def splat(x, y, z, k=1.0):
    """tiny white drop on the sill; k 0..1 = how far it has spread"""
    if k <= 0: return
    cyl('spl_', (x, y, z + .001), .031 * (.5 + .5 * k), .003, '#8f8fa0', n=9, rough=.4, r2=.028 * (.5 + .5 * k)); cyl('splm', (x + .004, y - .002, z + .006), .0085 * k, .004, '#4a5147', n=7, rough=.4, r2=.006 * k)
    for j, (a, b, r) in enumerate(((0, 0, .025), (.028, .006, .008), (-.027, -.010, .009), (.008, -.027, .006), (-.012, .024, .006))): cyl('spl%d' % j, (x + a * k, y + b * k, z + .002), r * (.5 + .5 * k), .005, '#fbfaf4', n=9, rough=.25, r2=r * .6 * (.5 + .5 * k))
def plume(F, n, m):
    """one light feather of the hero"""
    c = '#e8edf9 #b9c4e6 #ffffff #8b97b9'.split()[n % 4]; F.draw(M('plm%d' % (n % 4), [(-9, 1), (-5, -1.6), (1, -2.9), (7, -1.9), (11, .8), (6, 1.9), (0, 2.1), (-5, 2.4)], lambda a, b: mix(c, '#5d6ea8', .35 if b > .6 else 0), puff=.6, rings=1, seed=n % 4), m); F.draw(M('plq', [(-13, 2.6), (-5, .4), (6, .2), (6, .6), (-5, 1), (-13, 3.2)], '#f6f3ec', puff=.2, rings=1), m, decal=True)
def towelman_up(t, key='towelup'):
    """sits up at .42-.72, towel slides off at .85-1.2, stretches from 1.1 on (t of shot 15; shot 16 goes on with t + 2.42)"""
    import kit_p3 as P3
    tw = pop(t, .16, .07, .03, .1); u = min(1, max(0, (t - .42) / .28)); over_ = pop(t, .66, .08, .02, .22); st = ease((t - 1.05) / .4); w = wave(t, .7); sm = ease((t - .95) / .2)
    p = P3._lp(u + .035 * tw); p['lean'] += 9 * over_ - 7 * st; up = u + .035 * tw
    F_ = dict(lean=p['lean'], lid=1 - ease((t - .98) / .12) * (1 - .9 * st * (t < 1.9)) , mouth=.12 + .55 * sm - .15 * st, smile=.3 + .7 * sm, brow=.8 * sm, blush=.5 * sm, breath=st, head=p['head'] - 10 * st + 2 * w)
    if st > 0:
        q = P3.body_at(10.5, -15, 1); a, e = hand(*q, P3.LX, P3.HL, p['lean'], p['bob'], wide=1.05); b, f = hand(*P3.body_at(10.5, -18.5, 1), P3.LX, P3.HL, p['lean'], p['bob'], wide=1.05, back=True); g = lambda x, y: x + (y - x) * st
        F_.update(armF=g(a, -138 + 4 * w), elbF=g(e, -30 - 6 * w), armB=g(b, 142 + 4 * w), elbB=g(f, 34 + 6 * w))
    P3.laid(t, up, key=key, **F_)
    fall = ease((t - .86) / .34); dz = min(.66, 3.2 * max(0, t - 1.16) ** 2); L = (P3.LX - .02, .985 - dz); R_ = (P3.LX + .32, .94 - dz)
    keep, P3._lp = P3._lp, lambda q: {**p, 'head': F_['head']}                 # the towel follows the swing of the body
    P3.cover(1 - fall, L, R_, up=up, t=0, key='towel', **({} if fall < .5 else {'y': P3.LY - .30})); P3._lp = keep
