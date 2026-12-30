"""06: Everybody sit in a little box and (T0 9.42, 1.58 s). From above: a grid of little cubicles, a worker in each like battery hens, all heads bob; the hero walks along the top of the partition towards us, on 'box' (1.20) stops and looks down into one"""
from kit_r1 import *
T0 = 9.42; BOX = 1.12; V = .52; DX, DY, W_, D_, H_ = 1.02, 1.20, 93.8, 117, 98
def cam(t): k = t / 1.58; aim((.36 - .10 * k, -.06 + .06 * k, 2.60), (.02, 1.46, .90), 38 + 2 * k, 2.2, 8)
def box(F, col, t, i):
    for (x, y, sx, sy) in ((0, 0, 5, W_), (D_ / 2, W_ / 2, D_, 5), (D_ / 2, -W_ / 2, D_, 5)): bx(F, (x, y, H_ / 2), (sx, sy, H_), col, seed=2); bx(F, (x, y, H_ + 1.5 + .5 * (x == 0)), (sx + 3, sy + 3, 3), '#e9ebf0', seed=3)
    bx(F, (25, 0, 71.5), (44, W_ - 6, 4), '#f3efe6', seed=4); screen(F, (13, 0, 73.5), CLOTH[(i * 3 + 1) % 5], t + i, w=36, h=17); keys(F, (37, 0, 73.5), t + .13 * i, 32, 12)
    k = i % 4; k == 0 and mug(F, (28, 34, 73.5), 40, '#ffc52e'); k == 1 and bx(F, (24, -36, 77), (20, 14, 7), '#ffffff', seed=7); k == 2 and plant_(F, (22, 36, 73.5)); k == 3 and (mug(F, (30, -34, 73.5), 10, '#ff4f9a'), bx(F, (20, 36, 75), (24, 16, 3), '#c8ff3a', seed=8))
def plant_(F, p):
    M = Tr(*p); F.tube([(0, 0, 0), (0, 0, 8)], (4, 5), '#ffffff', 10, M=M, lump=0)
    for i in range(6): a = i; F.tube([(0, 0, 7), (4 * math.cos(a), 4 * math.sin(a), 15), (9 * math.cos(a), 9 * math.sin(a), 18)], (.6, 2.2, .3), '#2f9a4a', 5, .25, M, side=(0, 0, 1))
def draw(t):
    floor(); back('wall', 5.3); m = talk(T0 + t)['open']; n = 0
    for r in range(4):
        for c in range(4):
            i = r * 4 + c; x = (c - 1.5) * DX; y = 1.42 + r * DY; p = (.37 * i) % 1; bob = abs(wave(t, 1.6, p)); put('box%d' % i, lambda F: box(F, CLOTH[(c + 2 * r) % 5], t, i), x, y, 0, -90)
            if abs(x) > 1.2 and r == 0: continue
            sitter(t, OFFICE[(i * 2 + 1) % len(OFFICE)], x, y - .74, 90, .5, p, name='w%d' % i, lean=8 + 3 * bob, hands=((37, 8, 77.5 + 1.8 * wave(t, 3.2, p)), (37, -8, 77.5 - 1.8 * wave(t, 3.2, p))), head=(5 * wave(t, .4, p), 4 + 14 * bob, 0)); put('c%d' % i, lambda F: swivel(F, 0, CLOTH[(i + 2) % 5]), x, y - .74, -.02, 90)
    # the hero on the partition between the two middle columns (x = 0), walks towards us
    T = min(t, BOX); s = .70; y = 1.78 - V * T; ph = V * T / (.30 * s / .6); fe = []
    for i, q in enumerate((1, -1)):
        f = (ph + .5 * i) % 1
        if f < .6: fe.append((15 * (1 - 2 * f / .6), 4.2 * q, 0))
        else: u = (f - .6) / .4; fe.append((15 * (-1 + 2 * ease(u)), 4.2 * q, 7 * math.sin(math.pi * u)))
    u = (2 * ph) % 1; hold = 1 - snap(t, BOX); push = (6 * (1 - ease(u / .75)) if u < .75 else 6 * ease((u - .75) / .25)) * hold; st = snap(t, BOX)
    put('hero', lambda F: hero7(F, s, open=m, st=.05, feet=fe, head=(-52 * st + 10 * hold, -30 * hold + 26 * st - 5 * m, 10 * st), hx=(push - 3, 0), roll=3 * wave(ph, 1) * hold, lid=.36 - .22 * st + .9 * blink(t, .5, BOX), sw=9 * wave(ph, 1) * hold + 6 * st * wave(t, 1.5)), 0, y, (H_ + 3) / 100, -90)
if __name__ == '__main__': import world as W; W.run(6, draw, cam, fill=(1.6, -32, 26))
