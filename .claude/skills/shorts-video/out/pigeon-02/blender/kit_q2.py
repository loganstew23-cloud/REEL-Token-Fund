"""Helpers of shots 05-08: a round pigeon that can really turn his head, a hand that really grips a phone, the lady + dog and tall man of the square."""
import world as W
from world import *
import cast as CA, folk as FO
BODY = ('pleg', 'ptoe', 'ptail', 'pbody', 'pneck', 'pwing')
class Round(W.Fig):
    """Pigeon as a closed shape, same on both sides, head on its own upright axis."""
    def __init__(s, key, cast=(1, 1, 1), tuft=1): super().__init__(key, cast); s.name, s.tuft = [], tuft
    def draw(s, m, mat=None, tint=None, **k):
        n = next((a for a, b in CA._c.items() if b is m), 'lid'); s.name.append(n)
        if n.startswith('ptuft'): mat = mat @ T(0, 5) @ S(1 + .15 * (s.tuft - 1), s.tuft) @ T(0, -5)
        super().draw(m, mat, tint, **k)
    def make(s, name, loc, size, yaw, turn):
        zh = next(t[..., 2].min() for t, n in zip(s.t, s.name) if n == 'phead'); ey = next(t[..., 2].min() for t, n in zip(s.t, s.name) if n == 'pring'); pv = (s.head @ [1, -50, 1])[:2]; V, C, sp = [], [], 0; a = math.radians(turn); ca, sa = math.cos(a), math.sin(a)
        for j, (t, c, n) in enumerate(zip(s.t, s.c, s.name)):
            lo = t[..., 2].min(); head = not n.startswith(BODY); r = t[..., 2] - lo
            if n in ('phead', 'pbeak', 'pbeakb', 'hbk', 'hbi') or n.startswith(('ptuft', 'ptail')): z = r * (2.0 if n[:2] in ('ph', 'hb') else 1.5); sheets = [z, -z]
            elif n == 'pneck': sheets = [r * 2.1, r * -2.1]
            elif n == 'pbody': sheets = [r * 1.75, r * -1.75]
            elif n == 'pwing': z = lo * 1.45 + r; b = lo * 1.45 - .5 * r; sheets = [z, b, -z, -b]
            elif n.startswith(('pleg', 'ptoe')): o = -4.5 if j < 4 else 4.5; sheets = [o + r, o - r]
            else: o = (ey - zh) * 1.95 + (lo - ey) * .7 if n != 'pcere' else (lo - zh) * 1.5; o = sp + .45 if n == 'lid' else o; sp = o if n == 'pspk' else sp; z = o + .65 * r; b = np.full_like(r, o - 1.2); sheets = [z, b, -z, -b]                          # eye, cere, lid: on both cheeks
            for z in sheets:
                x, y = t[..., 0], t[..., 1]; d = -z
                if head: X = x - pv[0]; x, d = pv[0] + X * ca - d * sa, X * sa + d * ca
                V.append(np.stack([x, d, -y], -1)); C.append(c)
        k = size / 100; v = (np.concatenate(V) * k).reshape(-1, 3); c = np.concatenate(C); n = len(c); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], np.arange(3 * n).reshape(-1, 3).tolist())
        lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); col = np.ones((3 * n, 4)); col[:, :3] = np.repeat(lin, 3, 0); me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', col.ravel().astype('f'))
        me.materials.append(Q.paint()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, math.radians(yaw)); return o
def bird3(x, y, z, yaw=0, turn=0, s=.42, key='pigeon3', cast=(1, 1, 1), over=None, tuft=1, **pose):
    """bird() with a head that turns: turn = degrees to the left seen from above, on top of yaw. lid stays >= .05 (the lid must stay a part)."""
    pose['lid'] = min(.95, max(.05, pose.get('lid', .32)))
    if key not in W.PRIMED: W.PRIMED.add(key); W._pigeon(Round(key), 0, 0, 1, lid=.95)          # lid depth from a shut eye, as in world.bird
    F = Round(key, cast, tuft); W._pigeon(F, 0, 0, 1, **pose)
    if over: over(F)
    return F.make(key, (x, y, z), s, yaw, turn)
# ---- hand and phone
def grip(F, H, skin='#c99273', case='#ff3d8b'):
    """phone lying along the hand (hand matrix H), screen to us; finger tips over one edge, thumb over the other"""
    f = lambda a, b: mix(mix(skin, '#ffffff', .1), mix(skin, '#5a2436', .3), min(1, max(0, (b + 2) / 5)))
    F.draw(M('q2case' + case, [(-2.5, -4.6), (-2, -5.2), (2, -5.2), (2.5, -4.6), (2.5, 5.2), (2, 5.8), (-2, 5.8), (-2.5, 5.2)], case, puff=.9, rings=1), H @ T(0, 2))
    F.draw(M('q2scr', [(-2.05, -4.5), (2.05, -4.5), (2.05, 5.1), (-2.05, 5.1)], '#15324a', puff=.1, rings=1), H @ T(0, 2))
    for j in range(4): F.draw(M('q2fin', [(-1.7, -.6), (1, -.8), (1.6, 0), (1, .8), (-1.7, .7)], f, puff=.8, rings=2), H @ T(-2.4, -2.1 + 1.62 * j) @ Rot(8 - 5 * j) @ S(.95 if j in (1, 2) else .82))
    F.draw(M('q2thu', [(-2.6, -.9), (1, -.9), (1.9, -.1), (1.2, .9), (-2.6, 1.1)], f, puff=.95, rings=2), H @ T(2.75, -.9) @ Rot(103))
def glow(name, pts, loc, rgb_, power=1.6):
    """flat shining shapes (screen light, sound streaks): pts = lists of (x, z) in metres"""
    v, fc = [], []
    for p in pts: fc.append(list(range(len(v), len(v) + len(p)))); v += [(a, 0, b) for a, b in p]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], fc); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*rgb_, 1); b.inputs['Emission Strength'].default_value = power
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
# ---- the others on the square
def lady_dog(t, x, y, h=1.68, rate=1.1):
    """dog drags the lady to the left"""
    pu = (t * rate) % 1; n = int(t * rate); e = ease(pu / .3); lx = x - .13 * (n + e); j = math.exp(-pu * 5.5) * ease(pu / .06); hop = math.sin(math.pi * min(1, pu / .3)); bb = 5 - 2.5 * hop; k = h / 100
    hd = person('lady', lx, y, h, flip=True, lean=-25 + 27 * j, head=20 - 34 * j + 3 * wave(t, 2.2), bob=bb, armF=70 + 12 * j, elbF=-22 + 20 * j, armB=64 + 14 * j, elbB=-20 + 18 * j, **foot('F', 18 - 3 * hop, 3 * hop, bb, -16), **foot('B', -1 + 5 * hop, 5 * hop, bb, 4), brow=1.5, eye=1.08 + .3 * j, mouth=.3 + .7 * j, smile=-.6, blush=.5, gaze=(1.2, .8), breath=.6 * j)
    F = W.Fig('dog'); dx = lx - .82 - .05 * j; c = terrier(F, 0, 0, t * 3.4, True); F.build('dog', (dx, y - .05, .012 * abs(wave(t, 3.4))), 1.7, tilt=5 * j)
    rod('leash', at((hd @ [0, 0, 1])[:2], lx, y, k, .13), at(c, dx, y - .05, .017, .08), .007, (.6, .04, .05))
def tall_peck(t, x, y, pecks, looks=(), flip=True, h=2.0):
    p = sum(pop(t, a, .13, .06, .17) for a in pecks); hs = sum(g * snap(t, a, .1) for a, g in looks)
    person('tall', x, y, h, 6, flip=flip, lean=3 + 50 * p, head=2 + 30 * p + hs, bob=5 * p, wob=1 + .8 * p, ph=t * 7, armF=4 - 40 * p, armB=-4 - 44 * p, gaze=(1, 0))
