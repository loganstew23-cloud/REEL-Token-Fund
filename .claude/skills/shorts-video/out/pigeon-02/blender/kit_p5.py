"""Helpers for shots 19-23 (the alley): star() = hero with a bigger eye, second wing and planted feet; man() / sackman() = barber whose head can look back (from kit_p4); note, coin, glint, alley set."""
import world as W, relief as Q
from world import *
from cast import pigeon as _pg
class Star(P1.Bird):
    eye = 1.0; far = 0; legs = None; hip = 0; base = 0; nleg = 0; lf = 1; dark = 1.0
    def draw(s, m, mat=None, tint=None, **k):
        g = FK_c.get; E = None
        if m is g('pleg'): s.nleg += 1
        if s.legs and (m is g('pleg') or any(m is g('ptoe%d' % q) for q in range(3))):                      # leg from the hip to a foot at (x, y up, toe turn)
            fx, fy, an = s.legs[s.nleg - 1]; hx = -3 if s.nleg == 1 else 11; X = s.X; dx, dy = fx - hx, 26 - s.hip - fy - 2; ln = max(5, math.hypot(dx, dy)); r = -math.degrees(math.atan2(dx, dy))
            mat = chain(X, T(hx, -26 + s.hip), Rot(r), S(1, ln / 24)) if m is g('pleg') else chain(X, T(fx, -2 - fy), Rot(an))
        if m is g('pbody'): super().draw(FK_c['pwing'], chain(s.X, T(0, -26 + s.hip), Rot(s.base), T(20, -40), Rot(-s.far), T(-18, 36)), (.7,) * 3)      # the far wing
        if s.eye != 1 and any(m is g(q) for q in ('pring', 'piris', 'ppup', 'pspk')) : E = 1
        lid = s.lidn and m is not g('pwing')
        if s.eye != 1 and lid: E = 1
        if E: c = s.EC; mat = c @ S(s.eye) @ np.linalg.inv(c) @ mat
        if s.eye != 1 and m is g('dla'): mat = chain(s.head, T(6.5, -57), S(s.eye), T(-6.5, 57), np.linalg.inv(s.head)) @ mat
        up = 2.2 * (s.eye - 1) if m is g('ppup') or m is g('pspk') or lid else 0; s.push += max(0, up); super().draw(m, mat, tint, **k); s.push -= max(0, up)      # a big eye bulges: pupil and lid must stay on top
_pg(type('X', (), {'draw': lambda s, *a, **k: None})(), 0, 0, 1)                                        # fills the part cache
DONE = set()
def star(x, y, z, s=.42, yaw=0, turn=1.0, tilt=0, key='star', cast=(1, 1, 1), flip=False, over=None, jaw=True, eye=1.0, far=0, legs=None, **pose):
    """like W.hero, plus eye = size of the eye, far = far wing in degrees (flap = near wing), legs = ((x, y, toe), (x, y, toe)) back foot, front foot in bird units"""
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32)))
    def one(lid, first=False):
        F = Star(key, cast); p = {**pose, 'lid': lid}; F.turn = turn; F.jaw = jaw; X = F.X = S(-1, 1) if flip else np.eye(3); F.hip = p.get('bob', 0); F.base = p.get('rot', 0); F.legs = legs; F.eye = eye; F.far = far
        N = chain(X, T(0, -26 + F.hip), Rot(F.base), T(24, -48), Rot(p.get('head', 0) * .35)); F.px = (N @ np.array([3, -44, 1.0]))[0]; F.EC = chain(N, T(5, -40), Rot(p.get('head', 0) * .65), T(-5, 40), T(6.5, -57))
        _pg(F, 0, 0, 1, flip=flip, **p)
        if over: over(F)
        return F
    if key not in DONE: DONE.add(key); one(.95)
    return one(pose['lid']).build(key, (x, y, z), s, yaw, tilt=tilt)
def wife(x, y, z, s=.40, curls=0, key='wife', over=None, cast=DC, **k):
    def ov(F):
        bonnet(F, curls)
        if over: over(F)
    return star(x, y, z, s, key=key + str(curls), cast=cast, over=ov, **k)
# ================ copied from kit_p4.py (agent q4), so that sack and barber look the same as in shots 17-18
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
    q = turn if abs(turn) > .3 else (.3 if turn >= 0 else -.3); F.X = chain(H, S(q, 1), T(-(1 - q) * .4, 0), np.linalg.inv(H)) if q != 1 else np.eye(3)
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
# ================ end of the copy
_TF = TFig
class TFig(_TF):
    """without the stripe under the shoe: on a lifted foot it was painted across the other trouser leg"""
    def draw(s, m, mat=None, tint=None, **k):
        if k.get('decal') and any(m is v for n, v in FK_c.items() if isinstance(n, str) and n.startswith('f[') and n.endswith(')]s2')): return
        super().draw(m, mat, tint, **k)
# ---------------------------------------------------------------- things
def note(F, m, col='#ffe08a'):
    F.draw(M('nt', [(-2.6, 1), (-1, -.4), (.6, -.2), (.6, -9), (4.4, -7.4), (4.6, -4.6), (1.6, -6), (1.6, 1), (0, 2.6), (-2, 2.6)], col, puff=.5, rings=1), m)
def star4(name, loc, r, rot=0, emit=9, col='#fff6d8'):
    """four-pointed glint turned to the camera (xz plane)"""
    P = []
    for i in range(8): a = math.radians(45 * i + rot); q = r if i % 2 == 0 else r * .13; P.append((q * math.cos(a), 0, q * math.sin(a)))
    me = bpy.data.meshes.new(name); me.from_pydata(P + [(0, 0, 0)], [], [(i, (i + 1) % 8, 8) for i in range(8)]); me.materials.append(mat('glint', col, .5, 0, emit)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def coin(x, y, z, r=.05, tilt=(0, 0, 0)):
    """big shiny quarter: rim, plain face, glows a little so that it reads at night (no words)"""
    for n, q, h, c, e in (('coin', 1, .012, '#f4f7ff', .75), ('coin2', .80, .0145, '#aab4c6', .45)):
        o = cyl(n, (x, y, z), r * q, h, c, tilt, 32); o.data.materials.clear(); o.data.materials.append(mat(n, c, .2, .3, e))
CAN = (.47, 2.42)
def alley(can=CAN, h=.72):
    if can: model('metal_trash_can', (*can, 0), 20, h)
LIDO = []
def alley(can=CAN, h=.80, key=(26, (-.9, -.1, 1.9), (0, 2.1, .4)), rim=(30, (1.5, 3.6, 2.2), (0, 2.1, .4))):
    """props: one trash can with its lid on (LIDO[0] = lid object), a warm key light like the street lamp on the left, a cool rim light from behind"""
    global LIDO
    k = h / .906
    if can:
        e = model('metal_trash_can', (0, 0, 0), 0, h); bpy.context.view_layer.update()
        for o in list(e.children): 
            if 'rust' in o.name: bpy.data.objects.remove(o)
        c = next(o for o in e.children if o.name.startswith('metal_trash_can') and 'lid' not in o.name and 'handle' not in o.name)
        p = c.matrix_world.translation; e.location = (can[0] - p.x, can[1] - p.y, 0); lid = next(o for o in e.children if 'lid' in o.name); bpy.context.view_layer.update(); lid.parent = None; lid.rotation_mode = 'XYZ'; lid.rotation_euler = (.10, .14, .5); lid.scale = (k * 1.12,) * 3; lid.location = (can[0], can[1], h + .035); LIDO[:] = [lid]
    if key: lamp('akey', key[1], key[2], key[0], .5, (1, .84, .62))
    if rim: lamp('arim', rim[1], rim[2], rim[0], .5, (.55, .7, 1))
    no_sign()
def sneak(ph, stride=20, lift=20, hop=1):
    """legs= for star(): long low steps, planted feet; the body moves 4 * stride * s / 100 metres per phase"""
    out = []
    for hx, o in ((-3, .5), (11, 0)):
        q = (ph + o) % 1
        if q < .5: out.append((hx + stride * (1 - 4 * q), 0, 0))
        else: u = (q - .5) * 2; e = ease(u); out.append((hx + stride * (2 * e - 1), lift * math.sin(math.pi * u), 38 * math.sin(math.pi * u)))
    return out
