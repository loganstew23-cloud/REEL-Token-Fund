"""Helpers for shots 08 to 13"""
from world import *
STEP = 13
def birdstep(ph, step=STEP):
    """pigeon walk kwargs; ph = distance / bstride(s). Feet planted, head stays put in the air, then jumps ahead"""
    fe = []
    for i, q in enumerate((1, -1)):
        f = (ph + .5 * i) % 1; du = .6
        if f < du: fe.append((2 + step * (1 - 2 * f / du), 7 * q, 0))
        else: u = (f - du) / (1 - du); fe.append((2 + step * (-1 + 2 * ease(u)), 7 * q, 7 * math.sin(math.pi * u)))
    h = (ph * 2) % 1; x = 5 - 12 * h / .72 if h < .72 else -7 + 12 * ease((h - .72) / .28); return dict(feet=fe, hx=(x, -.10 * abs(x)), z=-1.4 + 1.2 * math.cos(4 * math.pi * ph), roll=3.5 * math.cos(2 * math.pi * ph))
def bstride(s, A=STEP): return 2 * A / .6 * s / 100                         # metres per ph
def hat_askew(dx=0, dy=0, dz=0, yaw=0, roll=0, pitch=0): return lambda F, M: toupee(F, M @ Tr(dx, dy, dz) @ Rz(yaw) @ Rx(roll) @ Ry(pitch))
BEAT = 3.5                                                                  # pecks per second, same as the keys of typer()
def peck(t, p=0):
    """0 up .. 1 down, sharp: one hit per beat"""
    u = (t * BEAT + p) % 1; return ease((u - .15) / .3) * (1 - ease((u - .55) / .4))
def machine(F, p, t=0, paper=0):
    """typer() of props6 with a clean flat paper strip that rises, curls over the front and lies down on the desk. paper = length in m"""
    p = A3(p); bx(F, p + [.5, 0, 5], (25, 33, 10), '#3a3f4e', seed=1); bx(F, p + [8, 0, 13], (10, 30, 8), '#4a5064', seed=2); F.tube([p + [8, -17, 17.5], p + [8, 17, 17.5]], 2.0, GOLD, 9, lump=0, mat='horn')
    for r in range(3):
        for c in range(8): k = max(0, math.sin(2 * math.pi * (3.5 * t + .37 * c + .21 * r))) ** 6; F.blob(p + [-2 - 3.6 * r, (c - 3.5) * 3.7, 11.2 - 1.6 * k - .5 * r], (1.4, 1.5, 1.0), ('#ffffff', '#ff4f9a', '#c8ff3a')[(r + c) % 3], 1, .02, mat='horn')
    if paper <= 0: return
    n = 36; L_ = 100 * paper; x, z, a = 9.5, 18.0, 82.0; P = [(x, z)]; ds = L_ / n
    for i in range(n):                                                     # rises, bends over, falls, slides out along the desk
        a -= ds * 5.2 if a > -80 else 0; x += ds * math.cos(math.radians(a)); z += ds * math.sin(math.radians(a))
        if z < .8: z = .8; a = 0 if a < 0 else a; x += ds * (1 - math.cos(math.radians(a)))
        if z <= .81: x = P[-1][0] + ds; a = -80.001
        P.append((x, z))
    for u in (0, .35): F.add([p + [q[0] - u, y, q[1] - u * .3] for q in P for y in (-10.5, 0, 10.5)], [f for i in range(n) for j in range(2) for b in [i * 3 + j] for f in (((b, b + 3, b + 1), (b + 1, b + 3, b + 4)) if u else ((b, b + 1, b + 3), (b + 1, b + 4, b + 3)))], '#fbf8f0', 'clay')
    for i in range(1, n - 1, 2):                                           # grey typed lines, no letters
        q = P[i]; d = unit(A3((P[i + 1][0] - q[0], 0, P[i + 1][1] - q[1]))); nn = A3((-d[2], 0, d[0])); F.tube([p + A3((q[0], y, q[1])) + nn * .25 for y in (-8, 8 - 5 * ((i * 7) % 3))], .42, '#8a90a0', 5, lump=0)
def station(t, x, y, yaw=-90, go=1, paper=.5, st=.3, dw=90, dd=50, dx=0, head=None, bob=20, desk_=True, **kw):
    """typist at her machine: head and nails peck in the beat. go 0..1 = how hard she pecks. Desk centre 45 cm ahead of her"""
    a, b = peck(t) * go, peck(t, .5) * go; hd = (0, 4 + bob * a, 0) if head is None else head
    k = dict(head=hd, lean=10 + 5 * a, hip=(0, 0, 47), feet=((20, 10, 0, 0), (20, -9, 0, 0)), hands=((27.5, 8.5 + 1.2 * wave(t, .9), 92 - 3.5 * a), (27.5, -8.5 + 1.2 * wave(t, 1.1, .3), 92 - 3.5 * b)), grip=(.3, .3), brow=-.2, gaze=(0, -.7), lid=.30 + .9 * blink(t % 2.1, 1.4), st=st) | kw
    sitter(t, 'typist', x, y, yaw, f=lambda F, o: nails(F, o), **k); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); q = .47
    if desk_: put('tdesk', lambda F: desk(F, dw, dd), x + (q + dx) * c, y + (q + dx) * s, 0, yaw)
    put('typer', lambda F: machine(F, (0, 0, 74), t if go > .05 else 0, paper), x + q * c, y + q * s, 0, yaw); put('stool', lambda F: bx(F, (-4, 0, 20), (34, 38, 40), WOOD2), x, y, 0, yaw)
