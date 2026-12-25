"""Beats 0-7: hook wide (the whole crowd slaps the floor together, the king chills), then two shots of the floppers close."""
from show import *
from render import floor_spots
NF = 30; HID = Matrix.Translation((0, 0, -60)); DR = 11                                   # DR = drops per slap
class Reset:
    """Sits in S.L, so Show.frame clears it before every frame of every shot: splash away, launch tilt off."""
    def __init__(s, S): s.S, s.data = S, type('D', (), dict(energy=0, color=(0, 0, 0)))(); s.rotation_euler, s.name = None, 'q1reset'
    @property
    def location(s): return None
    @location.setter
    def location(s, v): s.S.q1w.matrix_world = HID; [setattr(o, 'matrix_world', Matrix()) for f in s.S.F for o in (f.B.o, f.D.o, f.A.o)]
def setup(S):
    if hasattr(S, 'q1w'): return
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); me = bpy.data.meshes.new('q1d'); bm.to_mesh(me); bm.free(); S.q1u = np.array([v.co[:] for v in me.vertices]); fa = np.array([p.vertices[:] for p in me.polygons]); n = NF * DR; m = len(S.q1u)
    w = bpy.data.meshes.new('q1w'); w.from_pydata(np.zeros((n * m, 3)).tolist(), [], np.concatenate([fa + i * m for i in range(n)]).tolist()); w.shade_smooth(); w.materials.append(mat('Q1Water', '#5fd4ff', .05, coat=1., emit=.35)); S.q1w = bpy.data.objects.new('q1w', w); bpy.context.scene.collection.objects.link(S.q1w); S.L[Reset(S)] = (None, None, 0, 0)
def splash(S, b, hits):
    """hits [(x, y, power)]: a crown of water drops jumps out from under every fish ON the beat."""
    f = b % 1; t = f * BEAT + .012; r = np.random.default_rng(int(b) * 7 + 1); co = np.zeros((NF * DR, len(S.q1u), 3)); co[:, :, 2] = -9
    for i, (x, y, k) in enumerate(hits):
        for j in range(DR):
            a = (j + r.uniform(-.3, .3)) * math.tau / DR; v, vz, q = r.uniform(1.0, 1.9) * k, r.uniform(1.2, 2.2) * k ** .5, r.uniform(.014, .036) * k ** .5; z = .04 + vz * t - 6.5 * t * t; d = .24 * k + v * t
            if z > 0: sq = 1 + 1.8 * math.exp(-t * 9); co[i * DR + j] = S.q1u * V(q, q, q * sq) * max(0, min(1, 1.9 - f * 3.4)) + V(x + math.cos(a) * d, y + math.sin(a) * d, z)
    S.q1w.data.vertices.foreach_set('co', co.ravel()); S.q1w.data.update(); S.q1w.matrix_world = Matrix()
def flop(S, i, b, pos, yaw, k, H=None, to=None, roll=0., seed=None):
    """One fish for this frame: H = jump height, to = where it comes down (it flies there), roll = turns its flat side in the air."""
    F = S.F[i]; o = F.every, F.H, F.sd; f = b % 1; air = min(1, max(0, (f - .1) / .9)); p = V(*pos, 0) if to is None else V(*pos, 0) * (1 - air) + V(*to, 0) * air
    F.every, F.H, F.sd = 1, o[1] if H is None else H, o[2] if seed is None else seed; F.pos, F.yaw, F.k = p, yaw, k; F.h.scale = (k,) * 3; F.pose(b); z = F.low; F.every, F.H, F.sd = o; S.nf = max(S.nf, i + 1)
    if roll:
        s = math.sin(math.pi * air) ** .7; c = p + V(0, 0, z + .1 * k); ax = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)); M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(roll) * s, 4, ax) @ Matrix.Translation(-Vector(c))
        for q in (F.B.o, F.D.o, F.A.o): q.matrix_world = M
        for q in (F.t, F.h, *F.pf): q.matrix_world = M @ q.matrix_world
    return p
def king(b): p = m_sit(b); w = tri(math.floor(b)) * (1 - 2 * min(1, max(0, (b % 1 - .55) / .45)) ** 2); return merge(p, side=p['side'] + 3 * w, hip=p['hip'] + V(.012 * w, 0, .02 * (1 - pul(b))))       # the whole lazy body feels the beat, not only the head
FISH = ((-1.33, -.25), (0, -1.15), (1.33, -.25))
def crowd(S, b, key, n, seed, keep, x, y, d, up=1.):
    if key not in S.lay: S.lay[key] = floor_spots(n, seed, x, y, keep, d)
    L = S.lay[key]; [flop(S, i, b, (x_, y_), yw, k, S.F[i].H * up) for i, (x_, y_, _, yw, k) in enumerate(L)]; return [(q[0], q[1], q[4]) for q in L]
def hook(S, b, u):
    setup(S); S.moose(king(b), TH); [S.fish(i, f_rock(b), p, (10, 0, -10)[i]) for i, p in enumerate(FISH)]
    h = crowd(S, b, 'q1a', NF, 5, [(x, y, .85) for x, y in FISH], (-2.7, 2.7), (-4.9, 1.5), .78, 1.45 if u >= 3 else 1.1); splash(S, b, h)
    e = smooth(u / 4); return (.35 - .5 * e, -10.6 + .7 * e, 4.1 - .5 * e), (0, 1.2, 1.72), 48
def low(S, b, u):
    setup(S); S.moose(king(b), TH); n = int(u); S.fish(0, f_rock(b), (-1.8, 1.0), 26); S.fish(2, f_rock(b), (1.35, 1.1), 6)
    A = (((-.35, -.7), (.22, -2.1), 1.3, -70), ((1.15, -.9), (1.45, -2.35), 1.6, -80)); h = []                # launchers: from, to, height, roll
    for i, (p, q, H, r) in enumerate(A):
        if n == i: flop(S, i, b, p, (155, 20)[i], 1.25, H, q, r, 1)
        else: c = p if n < i else q; flop(S, i, b, c, (155, 20)[i], 1.25, .35, None, 0, 1)
        h.append((*(p if n <= i else q), 1.5))
    if 'q1b' not in S.lay: S.lay['q1b'] = floor_spots(NF - 3, 11, (-2.4, 2.4), (-3.45, .7), [(-.35, -.7, .7), (.22, -2.1, .75), (1.15, -.9, .7), (1.45, -2.35, .75), (-1.8, 1., .8), (1.35, 1.1, .8), (1.4, -4.4, 1.1)], .64); S.lay['q1b'] = [q for q in S.lay['q1b'] if math.hypot(q[0] - 1.5, q[1] + 4.5) > 1.75]
    for j, (x, y, _, yw, k) in enumerate(S.lay['q1b']): flop(S, j + 2, b, (x, y), yw, k, S.F[j + 2].H * (.8 if y > -2.4 else .6), None, -50 if y > -1.5 else 0); h.append((x, y, k))
    for F in S.F[len(S.lay['q1b']) + 2:NF - 1]: F.pos = AWAY; F.pose(b)                                                   # fish without a place: off stage
    flop(S, NF - 1, b, (.92, -3.2), 158, .8, .42, None, -62, 1); h.append((.92, -3.2, .8))                         # nearest to the lens: flat side with the eye to us
    splash(S, b, h); return (1.6 - .12 * u, -4.5 + .1 * u, .66), (-.1, 1, 1.62), 27, 5 - 4 * u
def top(S, b, u):
    setup(S); h = []; S.W.key.location = (-6.2, -5.5, 5.2); S.W.key.data.energy = 620                # key aside: no white mirror spot on the floor
    if 'q1c' not in S.lay: S.lay['q1c'] = [(1.25 * math.cos(a), 1.25 * math.sin(a), math.degrees(a), 1.05) for a in np.arange(8) * math.tau / 8 + .39] + [(2.35 * math.cos(a), 2.35 * math.sin(a), math.degrees(a) + 90, 1.05) for a in np.arange(13) * math.tau / 13] + [(0, 0, 60, 1.25)]
    for i, (x, y, yw, k) in enumerate(S.lay['q1c']): flop(S, i, b, (x, y - 1.2), yw, k, 3.1 if i == 21 else .8 if i < 8 else .5, None, 0, 1); h.append((x, y - 1.2, k * 1.1))
    splash(S, b, h); return (0, -1.9, 5.6), (0, -1.2, 0), 30, 14 * u - 7
SHOTS = [(0, 4, hook), (4, 6, low), (6, 7, top)]
