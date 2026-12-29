"""helpers of r4 (shots 20-25): build in courtroom coordinates, then slide the whole set in front of the camera"""
from world import *
WS = (1.62, BY - .82, .935)                                                # hero on the rail of the witness stand
class slide:
    """with slide(dx, dy): everything put() inside is moved by (dx, dy) metres, so any corner of the court comes to the camera"""
    def __init__(s, dx, dy=0): s.d = dx, dy
    def __enter__(s): s.k = set(bpy.data.objects)
    def __exit__(s, *a):
        for o in bpy.data.objects:
            if o not in s.k: o.location.x += s.d[0]; o.location.y += s.d[1]
def loaf_at(name, p, M=None, k=.9): put(name, lambda F: loaf(F, np.eye(4) if M is None else M, k), *p)
def shed(F, t, t0, side, n=7, seed=1, B=None):
    """crumbs fly off his chest at t0 towards side (+1 / -1 = local y). Model cm"""
    q = np.random.RandomState(seed); u = t - t0
    for i in range(n):
        v = A3((q.uniform(10, 45), side * q.uniform(35, 120), q.uniform(20, 110))); p = A3((15, side * q.uniform(2, 8), q.uniform(20, 32))); r = q.uniform(.5, 1.15)
        if u > 0: p = p + v * u - A3((0, 0, 240)) * u * u; p[2] > -90 and F.blob(p, (r, r * .8, r * .9), ('#e8b25a', '#d99a4a', '#f3d08a')[i % 3], 1, .15, Rz(0), seed=i)
def sandwich(F, M, k=1.0):
    for i, (c, z, r) in enumerate((('#e0b06a', 0, 6.4), ('#5fbf3a', 1.5, 7.2), ('#ff5a4a', 2.6, 6.2), ('#ffd24a', 3.6, 6.6), ('#e0b06a', 5.2, 6.4))): bx(F, (0, 0, z), (2 * r, 2 * r, 1.9 if i in (0, 4) else 1.0), c, M @ Sc(k), seed=i)
def tip(name, deg, z=.47):
    """object `name` tips over sideways round the seat (z above its own floor), + = to its own right"""
    o = bpy.data.objects[name]; a = math.radians(deg); y = -o.rotation_euler.z; o.rotation_euler.x = a; c, s = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z); dy = z * math.sin(a); o.location += Vector_((-s * dy, c * dy, z * (1 - math.cos(a))))
from mathutils import Vector as Vector_
def judge_loose(t, gz=0, groll=0, f=None, y=BY, **d):
    """the judge with glasses that can jump: gz = up (head units), groll = askew in degrees"""
    def g(F): o = person(F, 'judge', **d); jrobe(F, o['torso']); curls(F, o['head']); glasses(F, o['head'] @ Tr(1.2 * min(1, abs(gz)), 0, gz) @ Rx(groll)); f and f(F, o)
    put('judge', g, 0, y + .48, BENCH_UP / 100, -90)
