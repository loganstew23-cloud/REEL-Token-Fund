"""PIGEON 04 helpers of agent r1 (shots 02-07): the stone man on his plinth, the hero on his head."""
from world import *
BROW, CHEEK = ((8, 0, 4.5), (5, 6, 3.6)), ((7, 4, -1.5), (3, 3, 2.6)); SKIN = [BROW, CHEEK]          # the patch he wiped (continuity)
def hmat(hip=(0, 0, 62.5), lean=1, twist=0, head=(0, 0, 0)):
    """head matrix that person() will use for this pose"""
    T0 = Tr(*hip) @ Rz(twist) @ Ry(lean); return Tr(*ap(T0, (2.2, 0, 51.5))) @ Rz(twist + head[0]) @ Ry(head[1]) @ Rx(head[2]) @ Sc(1.95) @ Tr(2.4, 0, 11.2)
def mixp(a, b, u): return A3(a) * (1 - u) + A3(b) * u
def track(t, *keys):
    """keys (time, value) -> eased value"""
    v = A3(keys[0][1])
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t >= a: v = mixp(p, q, ease((t - a) / (b - a)))
    return v
def grown(u1, u2):
    """the wiped patch while it grows, u 0..1 for brow and cheek"""
    return [(q, tuple(max(.01, r * u) for r in rad)) for (q, rad), u in ((BROW, u1), (CHEEK, u2)) if u > .02] or None
def crumbs(F, t, t0, p, n=7, seed=1, v=22, r=1.0):
    """little flakes of stone paint that fall from p (cm) at t0"""
    q = np.random.RandomState(seed)
    for i in range(n):
        u = t - t0 - q.uniform(0, .12); d, k = q.normal(0, 1, 3), q.uniform(.5, 1.2)
        if 0 < u < .8: F.blob(A3(p) + A3((q.uniform(2, v), d[1] * v * .6, q.uniform(0, 18))) * u + [0, d[1] * 2.0, -330 * u * u], (r * k, r * k, r * .5 * k), '#c4bfb2', 1, .25, Rx(0), seed=i)
_PG = np.eye(4); _PG[:3, :3] = np.array([(0, 0, 1), (0, 1, 0), (1, 0, 0)], float)                     # tally plane -> page (props.notebook writes off the page)
def pages(F, M, turn=0, k=1.0, last=0, i=0):
    """open fat notebook like props.notebook (page top at +x, reader's left page at +y) with the tallies ON the pages. turn 0..1 one page goes over, i = number of that page, last = the final red group appears"""
    notebook(F, M, 0, 0, 0, k); M = M @ Sc(k); ink = '#23262e'
    for j in range(6): bx(F, (0, 0, -1.6 - .8 * j), (15.0, 21.6, .5), '#f3ecd8' if j % 2 else '#d3c7a6', M, seed=j)
    bx(F, (0, 0, -6.6), (16.6, 24.2, .8), '#d0342a', M, seed=7); F.tube([(-8.2, 0, -3.6), (8.2, 0, -3.6)], 3.0, '#a5241e', 8, M=M, lump=.01)
    def sheet(R, s, z, n, seed): tally(F, R @ Tr(6.5, 5.6 * s + 4.6, z) @ _PG, n, ink, 2.2, .56, 3, .17, seed=seed)
    sheet(M @ Rx(9), 1, .62, 60, 5 + i); sheet(M @ Rx(-9), -1, .62, 55, 40 + i)
    if last: tally(F, M @ Rx(-9) @ Tr(6.5 - 9.9, -5.6 + 4.6 - 6.05, .70) @ _PG, last, '#e0342e', 2.2, .56, 3, .26, seed=3)
    if 0 < turn < 1: R = M @ Rx(-9 - 162 * ease(turn)); bx(F, (0, -5.6, .75), (15.0, 10.8, .12), '#fbf5e4', R); sheet(R, -1, .85, 60, 9 + i); sheet(R, -1, .64, 60, 19 + i)
