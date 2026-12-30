"""PIGEON 07 helpers of builder r2 (shots 08 to 13)"""
from world import *
def fly(p, v, dt, g=520, floor_=0):
    """thrown thing: start p, speed v (cm/s), dt s after the throw; stays where it lands (z = floor_)"""
    p, v = A3(p), A3(v); T = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * g * max(0, p[2] - floor_)))) / g; u = min(dt, T); q = p + v * u - [0, 0, .5 * g * u * u]; q[2] = max(q[2], floor_); return q, u
def key_(F, p, a=(0, 0, 0), k=1.0, i=0): bx(F, (0, 0, 0), (3.5 * k, 3.4 * k, 2.2 * k), ('#ffffff', '#cfd4e0', '#ffc52e')[2 if i % 7 == 3 else i % 2], Tr(*p) @ Rz(a[0]) @ Ry(a[1]) @ Rx(a[2]), seed=1)
def held(F, M, f):
    """draws f(F) in the frame M (cm)"""
    m = F.M; F.M = m @ M; f(F); F.M = m
def cookie(F, p, r=5, a=(0, 0, 0), i=0, bite=0):
    """fat cookie with chocolate chips"""
    M = Tr(*p) @ Rz(a[0]) @ Ry(a[1]) @ Rx(a[2]); F.blob((0, 0, 0), (r, r, 1.7), ('#d99a4a', '#e0a85a', '#c98a40')[i % 3], 2, .09, M, seed=i)
    for j in range(6): b = 2.4 * j + i; q = r * (.25 + .13 * j); F.blob((q * math.cos(b), q * math.sin(b), 1.5), (.95, .85, .7), '#3a2014', 1, .1, M, seed=j)
def plate(F, p, r=17, n=9):
    """white plate with a heap of cookies"""
    F.tube([A3(p) + [0, 0, .2], A3(p) + [0, 0, 1.6]], (r * .7, r), '#ffffff', 20, lump=0, mat='horn', ends=False); F.blob(A3(p) + [0, 0, .9], (r * .93, r * .93, .5), '#ffffff', 3, 0, mat='horn')
    for i in range(n): b = 2.4 * i; q = r * .62 * math.sqrt(i / max(1, n)); cookie(F, A3(p) + [q * math.cos(b), q * math.sin(b), 3.2 + 2.2 * max(0, 1.6 - q / 5)], 5, (40 * i, 14 * math.sin(i), 14 * math.cos(2 * i)), i)
def crew(t, seats, n, st=.4, near=2.2, nf=.32, name='s', **kw):
    """people on swivel chairs round the table, (who, x, y, yaw). kw values may be functions of the index"""
    for i, (w, x, y, a) in enumerate(seats):
        c = 1 if abs(a) < 90 else -1; o = {k: v(i) if callable(v) else v for k, v in kw.items()}; sitter(t, w, x, y, a, nf if y < near else st, .2 * i, name=name + str(i), **(dict(lean=6 + 3 * n, hands=((40, 9, 77), (40, -9, 77)), head=(-c * 16, 2 + 15 * n, 0), smile=.4) | o)); put('%sc%d' % (name, i), lambda F: swivel(F, 0, CLOTH[i % 5]), x - .02 * c, y, -.02, a)
def meetroom(yb=5.0, xs=2.4): floor(); back('wall', yb); side(1, xs, y=2.5); side(-1, xs, y=2.5)
