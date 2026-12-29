"""r5 helpers (shots 26 to 31): box <-> unc's frame, fork in the hand, sliding blanket, lectern, feathers, rolled camera"""
from world import *
from mathutils import Matrix
def at_of(up): M = LIE_AT.copy(); M[0, 3] += 34 * up; M[2, 3] += 10 * up; return M
def hb(x, y, z, up=1): return tuple(ap(np.linalg.inv(at_of(up)), (x, y, z)))       # box point -> unc's frame
def vb(x, y, z): return (z, -y, x)                                                # box direction -> unc's frame
def mixp(a, b, u): return tuple(float(p + (q - p) * u) for p, q in zip(a, b))
def track(t, *keys):
    """keys (time, value) with value a number or tuple; eased between them"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb_) in zip(keys, keys[1:]):
        if t < b: u = ease((t - a) / (b - a)); return mixp(va, vb_, u) if isinstance(va, tuple) else va + (vb_ - va) * u
    return keys[-1][1]
def hold_fork(F, o, d, i=1, k=1.7, face=(-.35, -.9, .25)):
    """fork in hand i of unc, tines along d (his frame); face = box direction the flat of the fork looks to (the camera)"""
    z = unit(A3(d)); y = unit(np.cross(z, A3(vb(*face)))); M = np.eye(4); M[:3, :3] = np.stack([np.cross(y, z), y, z], 1); M[:3, 3] = o['hold'][i]; fork_(F, M @ Tr(0, 0, 9 * k), k)
def roll_cam(deg): c = bpy.context.scene.camera; m = c.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(deg), 3, 'Z'); c.rotation_euler = m.to_euler()
def cape(F, s, t=0, col='#fbf8f2'):
    """hero's (s=.5) white blanket worn as a hood with a face opening, s 0 on the head .. 1 on a heap round his feet"""
    A, N = 56, 16; V = []; H = 57 - 49 * s
    for i in range(N + 1):
        u = i / N; z = H * u; op = math.radians(np.interp(u, (0, .35, .6, .75, .93, 1), (14, 20, 34, 62, 66, 40)) * (1 - 1.12 * ease(s * 1.1)))
        r0 = np.interp(u, (0, .16, .32, .47, .60, .72, .84, .95, 1), (25, 23, 20.5, 17.5, 13.5, 11.8, 11.6, 8.2, .8)); c0 = np.interp(u, (0, .3, .47, .65, 1), (-2, 0, 4, 9.5, 8.5))
        body = np.interp(z, (0, 8, 14, 24, 32, 38, 46, 56), (11, 15, 19, 19, 13, 9, 11.5, 8)); cb = np.interp(z, (0, 14, 24, 34, 46), (0, 0, 1, 7, 10)); r1 = body + 3 + 17 * s * (1 - u) ; c1 = cb - 3 * s
        w = ease(s * 2.2); r, cx = r0 + (r1 - r0) * w, c0 + (c1 - c0) * w - 9 * math.sin(math.pi * min(1, s * 1.5)) * u ** 3 * (s < .67)
        for j in range(A + 1):
            a = op + (2 * math.pi - 2 * op) * j / A; fo = np.interp(u, (0, .3, .6, .8, 1), (.14, .09, .04, .015, 0)) + .02 * s; rr = r * (1 + fo * (math.sin(9 * a + .8 * math.sin(2 * a + t * 3)) + .5 * math.sin(17 * a + 1.3)))
            V.append((cx + rr * math.cos(a), rr * math.sin(a), z + .6 + 3.5 * s * u * (1 - u) * 4 * (.5 + .5 * math.sin(5 * a + 7 * u))))
    n = A + 1; T_ = [q for i in range(N) for j in range(A) for a, b in [(i * n + j, i * n + j + 1)] for q in ((a, b, a + n), (b, b + n, a + n), (a, a + n, b), (b, a + n, b + n))]; F.add(V, T_, col, 'clay', seed=9, jit=.02)
def lectern(F, wood='#8a5230'):
    """small speaker's desk, flat top z 95"""
    d = mix(wood, '#000000', .25); bx(F, (0, 0, 92), (52, 70, 6), wood, seed=1); bx(F, (0, 0, 86), (46, 62, 6), d, seed=2); bx(F, (0, 0, 44), (32, 44, 80), wood, seed=3); bx(F, (0, 0, 3), (46, 60, 6), d, seed=4)
    for y in (-13, 13): bx(F, (16.5, y, 46), (2, 17, 62), mix(wood, '#ffffff', .10), seed=5)
def feather(F, p, l, rz, ry, rx, col='#7d89a8'): M = Tr(*p) @ Rz(rz) @ Ry(ry) @ Rx(rx); F.tube([(-l / 2, 0, 0), (-l * .2, 0, .5), (l * .2, 0, .5), (l / 2, 0, 0)], (.5, l * .15, l * .17, .5), col, 7, .16, M, side=(0, 0, 1), lump=.03); F.tube([(-l * .75, 0, .2), (l * .4, 0, .7)], .35, '#e8ecf4', 5, M=M, lump=0)
def burst(F, c, t, n=14, seed=2, v=150, g=130, l=10, cols=('#7d89a8', '#5d6884', '#aab4cc', '#8f9bb8')):
    """feathers thrown out of c, t = seconds since the burst: fast out, then they float down"""
    if t <= 0: return
    q = np.random.RandomState(seed)
    for i in range(n):
        a, e, k = q.uniform(0, 6.28), q.uniform(-.2, 1.2), q.uniform(.6, 1.1); d = (1 - math.exp(-5 * t)) / 5 * v * k; sp, ph = q.uniform(150, 420), q.uniform(0, 360)
        feather(F, A3(c) + [d * math.cos(a) * math.cos(e) + 3 * math.sin(5 * t + i), d * math.sin(a) * math.cos(e), d * math.sin(e) - g * .16 * t * t], l * q.uniform(.7, 1.2), ph + sp * t, 40 * math.sin(4 * t + i), ph * 2 + 90 * t, cols[i % len(cols)])
def shave(F, o=None):
    """takes out the few beard strands that hang under unc's nostrils (white dots in a close-up)"""
    import clay
    for i, (w, t, c, m, r) in enumerate(F.P):
        if clay.MATS[m] != 'hair' or len(r) != len(w): continue
        bad = (np.abs(r[:, 1]) < 3.6) & (r[:, 2] > -6.7) & (r[:, 2] < -1) & (r[:, 0] > 5); F.P[i] = (w, t[~bad[t].any(1)], c, m, r)
    for s in (1, -1): F.blob((7.95, .88 * s, -4.62), (.68, .66, .62), '#70432a', 2, .02, o['head'])      # matt skin in the fold under the nose, it shone white
