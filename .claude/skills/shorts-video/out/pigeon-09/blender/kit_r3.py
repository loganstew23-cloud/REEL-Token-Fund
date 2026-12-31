"""r3 helpers (18 to 25): sparkles, ribbons, sheets of stills"""
from world import *
def sparkle(F, p, r=4, col='#fff6c8', turn=0, mat='glow'):
    """four-point star, flat, faces +x"""
    if r < .15: return
    P = [(r if i % 2 == 0 else r * .20) * A3((0, math.sin(a), math.cos(a))) for i, a in enumerate(np.arange(8) * math.pi / 4 + math.radians(turn))]; V = [A3(p) + (r * .14, 0, 0), A3(p) - (r * .14, 0, 0)] + [A3(p) + q for q in P]
    F.add(V, [t for i in range(8) for j in [(i + 1) % 8] for t in ((0, 2 + j, 2 + i), (1, 2 + i, 2 + j))], col, mat)
def ribbon(F, pts, w, col, up=(0, 0, 1), M=None, seed=2, cup=.12):
    """thin cloth strip along pts, w wide (number or list) along `up`, both sides, slightly cupped"""
    P = A3(pts); n = len(P); W = np.broadcast_to(np.array(w, float), (n,)); V = []; T_ = []; m = 5
    for i in range(n):
        d = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); u = unit(A3(up) - d * (A3(up) @ d)); s = np.cross(d, u)
        for j in range(m): a = 2 * j / (m - 1) - 1; V.append(P[i] + u * W[i] * a * .5 + s * W[i] * cup * (1 - a * a))
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; T_ += [(a, a + m, a + 1), (a + 1, a + m, a + m + 1)]
    F.add(V, T_ + [t[::-1] for t in T_], col, 'clay', M, seed=seed)
