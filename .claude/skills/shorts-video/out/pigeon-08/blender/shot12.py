"""12: Everybody wants some shit (T0 16.33, 1.75 s). Wall of TVs: a head in each, all beg and shout at once: girl with a toy pony, lady kisses the glass, Kevin with his mug, folded hands, a crier; only GARY frowns. Hero small in front, looks at us on 'shit' (1.09)"""
from kit_r2 import *
T0 = 16.33
def pony(F, M):
    F.tube([(-7, 0, 9), (0, 0, 8.6), (6, 0, 9.4)], (3.6, 3.8, 3.6), '#ff7ab0', 9, M=M); [F.tube([(x, y, 8), (x, y, 0)], (1.6, 1.4), '#ff7ab0', 7, M=M) for x in (-6, 5) for y in (1.8, -1.8)]; F.tube([(5, 0, 10), (9, 0, 17)], (3, 2.4), '#ff7ab0', 8, M=M); F.tube([(8, 0, 17.5), (14, 0, 14.6)], (2.8, 2.0), '#ff7ab0', 8, M=M)
    [F.blob((7.0 - 1.1 * i, 0, 20 - 2.6 * i), (2.0, 1.4, 2.0), '#ffd24a', 2, .1, M, seed=i) for i in range(5)]; F.tube([(-10, 0, 10), (-14, 0, 8), (-14, 0, 2)], (1.6, 2, .6), '#ffd24a', 7, M=M); [F.blob((9.6, 2.1 * s, 17.6), (.8, .6, .9), '#23242e', 1, 0, M) for s in (1, -1)]
SET = {(0, 0): ('gary', '#18a08a'), (0, 2): ('gran', '#ffd24a'), (1, 0): ('kevin', '#ffd24a'), (1, 1): ('auntie', '#8a4fd0'), (1, 2): ('hauler', '#ff7ab0'), (2, 0): ('girl', '#ff7a3c'), (2, 1): ('brain', '#18a08a'), (2, 2): ('signlady', '#2f63e0')}
def cam(t): aim((.05 - .06 * t, .20, 1.56), (.0, 3.0, 1.55 + .02 * t), 68 + 4 * t, 2.7, 9)
def draw(t):
    heaven(hole=(0, 330, 300)); desk_(0, 2.1); m = talk(T0 + t)['open']
    for n, ((r, c), (w, col)) in enumerate(SET.items()):
        p = .37 * n; on = snap(t, .02 + .07 * ((n * 5) % 8), .12); a = 1 if w == 'gary' else on; sh = 0 if w == 'gary' else a * math.sin(29 * t + 2 * n); yell = a * (.6 + .4 * abs(wave(t, 1.5 + .13 * n, p)))
        H0 = Tr(-2, 0, 15.4); h = dict(open=yell, brow=1, smile=.2, lid=.04 + .9 * blink((t + p) % 1.6, .8)); yp = (13 * wave(t, .9, p), -5 + 6 * wave(t, 1.3, p), 7 * wave(t, .8, p)); fw = 1.5 * a + 1.5 * a * wave(t, 1.5, p)
        if w == 'gary': h = dict(open=0, brow=-1, smile=-.9, lid=.30 + .6 * blink(t, .7)); yp = (-8 * snap(t, .9, .2), 7, 0); fw = 0
        if w == 'auntie': k = snap(t, .30, .14) - .5 * snap(t, .72, .12) + .5 * snap(t, .92, .12); h = dict(open=.10, round=1, brow=.6, lid=.1 + .85 * k, smile=0); yp = (4 * wave(t, 1), -4, 10 * k); fw = 11 * k
        if w == 'hauler': h |= dict(smile=-.5, lid=.35); yp = (yp[0], -8, yp[2])
        if w == 'girl': yp = (-10 + 8 * wave(t, 1.2), 2, 6 * wave(t, 1.1)); h['smile'] = .8
        def g(F):
            tv(F, np.eye(4), None, col)
            if w == 'kevin': return
            hat = dress(w).get('hat', False); k = (1.0 if callable(hat) or w == 'brain' else 1.14); HM = Tr(fw, 0, 0) @ H0 @ Rz(yp[0]) @ Ry(yp[1]) @ Rx(yp[2]) @ Sc(k); F.tube([(-2 + fw * .5, 0, 3.2), (-2 + fw * .5, 0, 5.4), (-2 + fw * .7, 0, 8.6)], (11, 9.5, 5.2), claybody.WEAR[w]['top'], 10, lump=.03, sq=1.25, ends=False)
            human_head(F, HM, w, st=.34, hat=hat, **h); w == 'brain' and (wildhair(F, HM @ Sc(.8)), glasses(F, HM, '#23242e')); w == 'hauler' and tears(F, HM, t, 1.1)
            if w == 'gran': begging(F, Tr(13.5, 0, 1.5), t, .3, skin=clay.WHO['gran']['skin'], cuff='#f7f7f2', arm=5, k=.62)
            if w == 'signlady': begging(F, Tr(13.5, 9, 1.5), t, .7, skin=clay.WHO['signlady']['skin'], cuff='#c85ae0', arm=5, k=.6)
            if w == 'girl': B = Tr(16, -9, 3 + 3.5 * abs(wave(t, 1.9))) @ Rz(50 + 14 * wave(t, 1.9)); pony(F, B)
        x, y, z, yw = (c - 1) * .455 - .0, 3.05 + .04 * ((n * 7) % 3), .88 + r * .53, -90 + (6, 0, -6)[c]; q = dict(z=z + .008 * abs(sh), yaw=yw + 1.6 * sh, roll=1.6 * sh)
        put('tv%d' % n, g, x, y, **q)
        if w == 'kevin':
            hd = 26 * (snap(t, .5) - snap(t, 1.0)); put('kev', lambda F: pigeon(F, .30, legs=False, st=.07, chain=True, open=.8 * yell, lid=.3, head=(hd, 0, 0)), x, y, z=z - .05, yaw=yw, cast=KEVIN); put('kmug', lambda F: mug(F, (13.5, -8, 3 + 2.5 * abs(wave(t, 1.7))), bird=1, k=1.0), x, y, z=z, yaw=yw)
    def hearts(F):
        for i in range(5):
            u = t - .42 - .22 * i
            if u > 0: k = min(1, u / .12) * (1 + .15 * math.sin(9 * u)); M = Tr(20 + 26 * u, 7 * (-1) ** i + 5 * math.sin(4 * u + i), 15 + 40 * u) @ Rx(14 * math.sin(3 * u + i)) @ Sc(k); [F.blob((0, 1.5 * s, 1), (1.4, 2.1, 2.0), '#ff2a55', 2, .02, M, mat='horn') for s in (1, -1)]; F.tube([(0, 0, .8), (0, 0, -3.6)], (3.0, .3), '#ff2a55', 10, .42, M, side=(1, 0, 0), lump=0, mat='horn')
    if t > .42: put('hearts', hearts, 0, 3.1, 1.41, -90)
    us = snap(t, 1.05, .12); l1, l2 = snap(t, .34), snap(t, .70)
    put('hero', lambda F: hero8(F, .45, st=.05, open=m, lid=.36, head=(150 * (1 - us) + 44 * (l1 - 1.7 * l2) * (1 - us) - 14 * us, -14 * (1 - us), 6 * us), hx=(0, 3 * us), up=1.3, roll=14 + 8 * math.sin(math.pi * us)), .0, 2.0, DTOP, -84)
if __name__ == '__main__': import world as W; W.run(12, draw, cam)
