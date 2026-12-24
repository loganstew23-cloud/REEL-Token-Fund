"""Helpers of shots 09-11: posable dog, arm IK, leash tube, bag + lump, dust."""
import math, numpy as np, bpy
import relief as Q
from cast import FLIP
from world import *
LH, DH = 1.68, 1.7                                                     # heights: lady (100 units), dog (100 units)
def lerp(a, b, k): return a + (b - a) * k
def wpt(F, p, loc, h, yaw=0, z=None, eps=.012):
    """figure point p (units) -> world point on the front surface of figure F (or at depth z)"""
    if z is None: v = Q._h(np.concatenate(F.t), np.array([p[:2]], float))[0]; z = v if np.isfinite(v) else 4
    k = h / 100; x, y = p[0] * k, -z * k - eps; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return (loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] - p[1] * k)
def reach(x, y, lean, bob, who='lady', back=False):
    """arm + elbow angles that put a hand at x units in front of the feet point, y units over the ground"""
    w = WHO[who].get('wide', 1); L = T(0, -48 + bob) @ Rot(lean) @ np.array([(1.5 if back else -.8) * w, -29.4, 1]); dx, dy = x - L[0], -y - L[1]; d = min(31.2, max(6, math.hypot(dx, dy)))
    al = math.degrees(math.acos((14.5 ** 2 + d * d - 17 ** 2) / (29 * d))); ga = math.degrees(math.acos((14.5 ** 2 + 17 ** 2 - d * d) / (2 * 14.5 * 17))); n = 'B' if back else 'F'
    return {'arm' + n: math.degrees(math.atan2(dx, dy)) - al + lean, 'elb' + n: ga - 180}
def backhand(who, pose, flip):
    w = WHO[who].get('wide', 1); return chain(FLIP if flip else np.eye(3), T(0, -48 + pose.get('bob', 0)), Rot(pose.get('lean', 0)), T(1.5 * w, -29.4), Rot(-pose['armB']), T(0, 14.5), Rot(pose['elbB']), T(0, 16.5))
def leash(a, b, sag=0, r=.0065, col=(.6, .04, .05), n=14):
    """one tube from a to b, hanging by sag metres"""
    a, b = np.array(a, float), np.array(b, float); P = np.array([a + (b - a) * u - np.array([0, 0, 4 * sag * u * (1 - u)]) for u in np.linspace(0, 1, n + 1)]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    s = np.cross(d, [0, 1, .01]); s /= np.linalg.norm(s, axis=1)[:, None]; q = np.cross(d, s); V = [tuple(P[i] + r * (math.cos(j * math.pi / 3) * s[i] + math.sin(j * math.pi / 3) * q[i])) for i in range(n + 1) for j in range(6)]
    me = bpy.data.meshes.new('leash'); me.from_pydata(V, [], [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(n) for j in range(6)])
    m = bpy.data.materials.new('leash'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); me.materials.append(m); o = bpy.data.objects.new('leash', me); bpy.context.scene.collection.objects.link(o)
def wolf(C, run=None, amp=5, flip=False, pitch=0, rear=0, sit=0, head=0, tail=0, lid=0, brow=0, mouth=0, gaze=(0, 0), feet=(0, 0, 0, 0), lift=(0, 0, 0, 0), breath=0, up=0, squint=0):
    """folk.terrier with a pose. run = gait phase, amp = step length, pitch = nose up (deg), rear = hips down (units), sit 0/1, head = chin up (deg), feet = x of each paw (back hind, back front, hind, front). Returns the head matrix and the collar point."""
    B = FLIP if flip else np.eye(3); X = [-5.5, 6, -8, 4.4]
    U = chain(B, T(0, -up + rear * .5), T(-7, -9), Rot(-pitch), T(7, 9), T(0, rear * .5)); 
    if sit: U = chain(B, T(-5, -4.6), Rot(-44), T(7, 9))
    f = lambda a, b: mix('#a8794f', '#efe0c4', min(1, max(0, (b + 17) / 11)))
    Bi = np.linalg.inv(B)
    for n, (ph, d) in enumerate(((0, .72), (.5, .72), (.5, 1), (0, 1))):
        hip = (Bi @ U @ np.array([X[n], -9 - (1.5 if sit else 0), 1]))[:2]; fx, fy = X[n] + feet[n], -lift[n]
        if run is not None: a = 2 * math.pi * (run + ph); fx += amp * math.sin(a); fy -= max(0, math.cos(a)) * amp * .5
        if sit: fx, fy = ((-2 + 1.5 * (n == 0), 0) if n in (0, 2) else (hip[0] + 1.2 + feet[n], -lift[n]))
        dx, dy = fx - hip[0], fy - hip[1]; L = chain(B, T(*hip), Rot(-math.degrees(math.atan2(dx, dy))), S(1, math.hypot(dx, dy) / 9)); hind = n in (0, 2)
        if hind and (sit or rear):                                      # folded thigh, paw flat on the ground
            C.draw(M('wth', [(-4.6, 1), (-4, -4), (0, -6), (4, -3.6), (5.4, .6), (2, 3), (-3, 3)], f, puff=2.6, rings=2, seed=2), chain(B, T(hip[0] * .4 + (fx - 1) * .6, -4.4 - .35 * (9 - rear if not sit else 0) * .4), Rot(-12)), tint=(d,) * 3)
            C.draw(M('wpw', [(-3.4, -2.4), (1.6, -2.2), (4.6, -1.4), (4.8, 0), (-3.4, 0)], '#d9c09a', puff=1.4), chain(B, T(fx + .6, fy)), tint=(d,) * 3)
        else:
            C.draw(M('tl', [(-1.9, -2), (1.9, -2), (1.2, 4), (1, 7.6), (2.2, 9), (-1.2, 9), (-1, 4)], '#d9c09a', puff=1.4), L, tint=(d,) * 3)
            C.draw(M('wp1', [(-1.6, -2.2), (1.6, -2.2), (3.2, -1.2), (3.2, 0), (-1.6, 0)], '#e8d6b4', puff=1.3), chain(B, T(fx, fy)), tint=(d,) * 3)
    C.draw(M('tt', [(-1.6, 1), (1.6, 1), (1.4, -5), (-.8, -10), (-2.2, -6)], '#96683f', puff=1.3), chain(U, T(-9.6, -14), Rot(-14 + tail)))
    Ub = chain(U, T(0, -11), S(1, 1 + .03 * breath), T(0, 11))
    C.draw(M('tb', [(-11, -9), (-11.6, -13.6), (-8, -16.6), (-1, -16.2), (6, -17.4), (9.6, -14.6), (9, -9.4), (5, -6.4), (1, -7.6), (-5, -8.2), (-8, -6.8)], f, puff=4.4, rings=3, seed=3, jit=.08), Ub)
    for n in range(4): x = -6.6 + 3.7 * n; C.draw(M('tv%d' % n, [(x - .3, -16.9), (x + 2, -17.8), (x + 4.2, -17.2), (x + 4.4, -11), (x + 3.8, -7.6), (x + .3, -7.9), (x - .5, -12)], lambda a, b: mix('#ffc53d', '#c9701c', min(1, max(0, (b + 17) / 11))), puff=2.2, rings=2, seed=n), Ub)
    H = chain(U, T(8, -16), Rot((44 if sit else pitch) - 10 - head)); J = chain(H, T(4.6, .8), Rot(26 * mouth), T(-4.6, -.8))
    C.draw(M('wja', [(3.6, 0), (9.4, .2), (9, 2.4), (6, 3.8), (3, 3)], '#e2d0ae', puff=1.6, rings=2), J)
    C.draw(M('wto', [(4.6, .4), (9, .5), (10.6, 1.4), (10.2, 2.6), (8, 1.9), (5, 1.6)], '#e8707c', puff=.5, rings=1), chain(H, T(4.6, .8), Rot(18 * mouth), T(-4.6, -.8), S(.9 + .1 * mouth)))
    C.draw(M('th', [(-4.6, 2.4), (-5, -4), (-2, -8), (2.4, -8.2), (5, -5.4), (9.6, -4), (10.4, -1.6), (9.4, .8), (5.6, 2.2), (1, 3)], lambda a, b: '#efe0c4' if a > 5 else '#a8794f', puff=3.4, rings=3, seed=4, jit=.08), H)
    C.draw(M('te', [(-4, -6), (-4.6, -11.6), (-1.6, -11), (.4, -7), (-1, -3.6)], '#7d5433', puff=1.3), H @ T(-2, -6) @ Rot(-10 * breath) @ T(2, 6)); C.draw(M('tn', [(8.8, -4.2), (10.8, -3.8), (10.6, -2), (9, -2.2)], '#1c1520', puff=.6, rings=1), H)
    E = H @ T(3.2, -4.4); o = lambda r, n=8: [(r * math.cos(j * 2 * math.pi / n), r * math.sin(j * 2 * math.pi / n)) for j in range(n)]
    D = lambda *a, m=E, **k: C.draw(M(*a, **k), m, decal=True); D('we0', o(1.55), '#f6f0e6', puff=.2, rings=1); D('we1', o(1.12), '#17121e', m=E @ T(.35 * gaze[0], .35 * gaze[1]), puff=.2, rings=1); lid < .5 and D('we2', o(.34, 5), '#ffffff', m=E @ T(.35 * gaze[0] + .4, .35 * gaze[1] - .45), puff=.1, rings=1)
    if lid > .03:                                                       # smug lids
        h = -1.8 + 3.6 * min(1, lid); top = [p for p in [(1.8 * math.cos(math.radians(a)), 1.8 * math.sin(math.radians(a))) for a in range(180, 361, 20)] if p[1] <= h]; w = math.sqrt(max(0, 1.8 ** 2 - h * h)) if h < 0 else 1.8
        pts = [(-w, h)] + top + [(w, h)]
        if sg_area(pts) > .05: C.draw(mesh(pts, '#8d6340', puff=.2, rings=1), E, decal=True); C.draw(mesh([(-w, h - .15), (w, h - .15), (w, h + .2), (-w, h + .2)], '#2e1c14', puff=.1, rings=1), E, decal=True)
    D('wbr', [(-1.9, .5), (-1.2, -.6), (1, -.7), (2, .1), (.8, .5)], '#5e3c22', m=chain(H, T(3.2, -6.9 - .5 * brow), Rot(-14 * brow)), puff=.2, rings=1)
    c = H @ np.array([-4.2, 2.5, 1.0]); C.draw(M('tc', [(-4.6, 1.4), (3.4, 2.4), (3.2, 4.4), (-4.6, 3.6)], '#c8323a', puff=.8, rings=1), H); C.draw(M('wtag', o(1.2, 7), '#ffd24a', puff=.6, rings=1), H @ T(.6, 5)); return H, c[:2]
def sg_area(p): return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2
def dog(x, y, h=DH, yaw=0, tilt=0, z=0, key='dog', **p):
    """builds the dog, returns the world point of the collar"""
    F = Fig(key); H, c = wolf(F, flip=True, **p); F.build(key, (x, y, z), h, yaw, tilt=tilt); q = wpt(F, c, (0, 0, 0), h, 0); a = math.radians(tilt); q = (q[0] * math.cos(a) + q[2] * math.sin(a), q[1], q[2] * math.cos(a) - q[0] * math.sin(a))
    b = math.radians(yaw); return (x + q[0] * math.cos(b) - q[1] * math.sin(b), y + q[0] * math.sin(b) + q[1] * math.cos(b), z + q[2])
def lump(F, m):
    c = lambda a, b: mix('#8a5a34', '#5a3820', min(1, max(0, (b + 6) / 6)))
    F.draw(M('lu0', [(-3.4, -.2), (-3, -2), (0, -2.7), (3, -2), (3.5, -.2), (0, .1)], c, puff=1.8, rings=2), m); F.draw(M('lu1', [(-2.4, -2), (-2, -3.7), (.2, -4.2), (2.2, -3.6), (2.5, -2), (0, -1.6)], c, puff=1.5, rings=2), m); F.draw(M('lu2', [(-1.4, -3.6), (-1, -5), (.9, -6.4), (.7, -5.2), (1.5, -3.8), (0, -3.4)], c, puff=1, rings=1), m)
def bag(F, H, k, sw=0):
    """little pink bag hanging from the hand, k = how much of the lump looks out of it"""
    A = chain(T(*(H @ [0, 1.5, 1])[:2]), Rot(sw)); c = lambda a, b: mix('#ff6ab0', '#e0217c', min(1, max(0, (b - 6) / 9)))
    F.draw(M('bgb', [(-4.4, 7), (4.4, 7), (4.8, 8.6), (-4.8, 8.6)], '#b3155f', puff=.6, rings=1), A)
    lump(F, chain(A, T(0, 9.6 + 3 * (1 - k)), S(1.12 if k else .05)))
    F.draw(M('bgh', [(-4.4, 8), (-1, -.6), (1, -.6), (4.4, 8), (3.3, 8), (.4, 1), (-.4, 1), (-3.3, 8)], '#ff8cc4', puff=.5, rings=1), A)
    F.draw(M('bga', [(-4.8, 8), (-2.4, 8.8), (0, 8.2), (2.4, 8.8), (4.8, 8), (5.8, 13), (4.6, 17.5), (0, 18.4), (-4.6, 17.5), (-5.8, 13)], c, puff=3, rings=3, seed=3), A)
def puff(name, x, y, z, r, col='#b4a9a8'):
    """little dust ball"""
    if r < .004: return
    F = Fig(); F.draw(M('dust', [(math.cos(a * math.pi / 4) * (100 if a % 2 else 84), -84 + math.sin(a * math.pi / 4) * (100 if a % 2 else 84)) for a in range(8)], col, puff=60, rings=2), np.eye(3)); F.build(name, (x, y, z), r)
def lidded(F, lid):
    """the pigeon's lid as paint on the eye (cast.pigeon puts it BEHIND the eye layers in 2.5D). Use as over=lambda F: lidded(F, lid)"""
    if lid < .03: return
    h = -8.8 + 17.6 * min(1, lid); w = math.sqrt(max(0, 8.8 ** 2 - h * h)); top = [p for p in [(8.8 * math.cos(math.radians(a)), 8.8 * math.sin(math.radians(a))) for a in range(180 if h < 0 else 180 - int(math.degrees(math.asin(min(1, h / 8.8)))), (361 if h < 0 else 361 + int(math.degrees(math.asin(min(1, h / 8.8))))), 15)] if p[1] < h - .2]
    F.draw(mesh([(-w, h)] + top + [(w, h)], '#69759c', puff=1.2, rings=1), chain(F.head, T(6.5, -57)), decal=True); F.draw(mesh([(-w, h - .7), (w, h - .7), (w, h + .5), (-w, h + .5)], '#3f4866', puff=.2, rings=1), chain(F.head, T(6.5, -57)), decal=True)
