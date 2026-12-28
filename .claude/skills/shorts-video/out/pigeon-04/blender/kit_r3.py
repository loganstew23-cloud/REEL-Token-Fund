"""helpers of agent r3 (shots 13-18): swallowing, the cell"""
from world import *
from p3_r1 import ramp, lin
CORR = -205                                                                # run(yaw=CORR): the photo turned so +y looks down the corridor
def hp(o, p, x, y, z=0, yaw=0): """head-space point of a pigeon put at (x, y, z, yaw) -> world"""; return wpt(ap(o['head'], p), x, y, z, yaw)
def bulge(F, o, u, r=5.6, col='#22a07f'):
    """a lump that slides down the throat, u 0 .. 1; call right after pigeon()"""
    if not 0 < u < 1: return
    a, b = ap(o['head'], (.25, 0, -1.15)), ap(o['body'], (22, 0, 22)); p = a * (1 - u) + b * u; q = r * math.sin(math.pi * u) ** .5; F.blob(p + [2.4, 0, 0], (q, q * 1.08, q * .9), col, 2, .03, seed=3)
def gate(F, w=96, h=215, n=4, col='#4a5260', r=2.3):
    """sliding door across y, centred at 0: frame + n upright bars, a lock box at the -y edge"""
    for y in (-w / 2, w / 2): bx(F, (0, y, h / 2), (6, 6, h), col, mat='horn')
    for z in (4, h - 4): bx(F, (0, 0, z), (4.6, w - 6.2, 7), col, mat='horn')
    for i in range(1, n + 1): F.tube([(0, -w / 2 + w * i / (n + 1), 4), (0, -w / 2 + w * i / (n + 1), h - 4)], r, col, 9, lump=.01, mat='horn', ends=False)
    bx(F, (1.5, -w / 2 + 7, 62), (9, 13, 18), '#8b94a4', mat='horn'); F.blob((6.6, -w / 2 + 7, 64), (1.2, 2.2, 2.2), '#14161c', 1, 0); F.tube([(6.4, -w / 2 + 7, 63), (6.4, -w / 2 + 7, 58)], .9, '#14161c', 6, lump=0)
def wall(F, w=300, h=240, col='#e9e6de', th=8): bx(F, (0, 0, h / 2), (th, w, h), col)
def stamp(F, M, k=1.0, col='#f4f1e6'):
    """pigeon foot print on the yz plane of M, facing +x"""
    for a, l in ((-34, 12), (0, 14), (34, 12), (180, 6)): a = math.radians(a); F.tube([(0, 0, 0), (0, k * l * math.sin(a), k * l * math.cos(a))], (1.5 * k, 1.0 * k), col, 6, .4, M=M, side=(1, 0, 0), lump=.03)
def push_arms(F, w=12, who='cop'):
    """two sleeves and hands that push something along +x; wrists at x = 0, z = 0"""
    W = WEAR[who]; S = WHO[who]['skin']
    for s in (1, -1): F.tube([(-60, 1.5 * w * s, 26), (-30, 1.4 * w * s, 11), (-4, w * s, .5)], (8, 6.8, 5.2), W['top'], 10, seed=11 + s); F.tube([(-7, 1.03 * w * s, 1.2), (-3.4, w * s, .4)], 5.9, W['st'], 10, lump=.03, ends=False); F.tube([(-4, w * s, .4), (1, w * s, 0)], 3.6, S, 8); hand(F, A3((0, w * s, 0)), np.eye(3) @ Ry(12)[:3, :3], S, -s, .25)
