"""19: so I made the whole ocean soup. Hero on top of the small round Earth tips a pot far bigger than he is: orange soup runs down over the blue sea, faster and faster; on 'soup' (1.53) it bursts: noodles, carrots, peas fly at us"""
from world import *; from kit_r3 import *
T0 = 27.17; E_ = (0, 2.7, 1.02); R = 62; PD = unit(A3((.42, .50, .76)))       # PD = where the soup lands on the globe (Earth's own axes, yaw -90: +x = to us, +y = right)
def soupcap(F, a, t):
    """orange cap round PD with a wavy running edge, a = its half angle in deg"""
    if a <= 1: return
    u = unit(np.cross(PD, (0, 0, 1))); v = np.cross(u, PD); n, m = 72, 26; V = []; q = 2 * math.pi * np.arange(n) / n; ed = a * (1 + .10 * np.sin(5 * q + 1) + .07 * np.sin(9 * q + 2 * t) + .05 * np.sin(14 * q)); T_ = []
    for i in range(m):
        th = np.radians(np.minimum(ed * (i / (m - 1)), 179)); r = R * (1.022 + .012 * np.sin(4 * q + 6 * th - 5 * t) * (i > 2)) * (1 if i < m - 1 else .985); r = r + (1.4 if i == m - 2 else 0); V += list((PD[None] * np.cos(th)[:, None] + (u[None] * np.cos(q)[:, None] + v[None] * np.sin(q)[:, None]) * np.sin(th)[:, None]) * r[:, None])
        if i: T_ += [x for j in range(n) for x in (((i - 1) * n + j, i * n + j, i * n + (j + 1) % n), ((i - 1) * n + j, i * n + (j + 1) % n, (i - 1) * n + (j + 1) % n))]
    V = np.array(V); F.add(V, T_, lerp(np.tile(L('#f0720c'), (len(V), 1)), L('#ffa030'), .4 * np.clip(.5 + .5 * np.sin(V[:, 0] * .2 + V[:, 2] * .15 - 4 * t), 0, 1)), 'horn'); r_ = np.random.RandomState(8)
    for i in range(110):                                                    # what swims in it, shows up when the soup gets there
        w = r_.normal(0, 1, 3); w /= np.linalg.norm(w); an = math.degrees(math.acos(np.clip(w @ PD, -1, 1))); k = clamp((a * .93 - an) / 9)
        if k <= .05: continue
        a_ = unit(np.cross(w, (.3, .2, 1))); b_ = np.cross(w, a_); c = w * R * 1.04
        if i % 3 == 0: F.tube([unit(w + (a_ * (.17 * s_) + b_ * .045 * math.sin(5 * s_ + i + 2 * t)) * k) * R * 1.042 for s_ in np.linspace(-1, 1, 13)], 1.25, NOOD, 6, lump=.02, mat='horn')
        elif i % 3 == 1: m_ = np.eye(4); m_[:3, 0], m_[:3, 1], m_[:3, 2], m_[:3, 3] = a_, b_, w, c; carrot(F, m_ @ Rx(12 * math.sin(3 * t + i)), 3.6 * k)
        else: F.blob(c, (2.1 * k,) * 3, PEA, 2, .02, mat='horn')
def pot(F, M, t, full=1):
    """giant steel pot, opening +z at z 50, r 30, middle of the foot at 0"""
    F.tube([(0, 0, 0), (0, 0, 2), (0, 0, 48), (0, 0, 50)], (27, 29.5, 30, 31.5), '#cfd6e2', 30, M=M, lump=.004, mat='horn', ends=False); F.tube([(0, 0, 49), (0, 0, 8)], (28.5, 27.5), '#7a8290', 30, M=M, lump=0, mat='horn', ends=False); F.tube([(0, 0, 48.6), (0, 0, 51)], 32.2, '#f4f6fa', 30, M=M, lump=0, mat='horn', ends=False); F.tube([(0, 0, 13), (0, 0, 17)], 30.4, RED, 30, M=M, lump=0, mat='horn', ends=False); [F.tube([(0, 29 * s, 40), (0, 38 * s, 41), (0, 38 * s, 33), (0, 29 * s, 32)], 2.4, RED, 8, M=M, lump=0, mat='horn') for s in (1, -1)]
def draw(t):
    a = 8 * ease((t - .10) / .1) + 34 * ease(t / .9) + 28 * clamp(t - .5) + 118 * ease((t - 1.12) / .50); tip = 96 + 14 * ease(t / .5) + 5 * wave(t, 2.4); m = talk(T0 + t)['open']; w = wave; hit = snap(t, 1.50, .1); push = .5 + .5 * w(t, 2.4)
    put('earth', lambda F: earth(F, (0, 0, 0), R, 0), *E_, -90); put('cap', lambda F: soupcap(F, a, t), *E_, -90)
    heaven(hole=(0, 270, 150))
    L_ = A3(E_) + R / 100 * A3((PD[1], -PD[0], PD[2])); top = A3(E_) + [0, 0, R / 100]; D_ = unit(A3((.93, -.30, -.30 - .22 * ease(t / .5) - .05 * wave(t, 2.4)))); C = top + [.08, .03, 1.20 + .02 * push]; e = unit(np.cross((0, 0, 1), D_)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(e, D_), e, D_, C * 100; M = M @ Rz(90) @ Tr(0, 0, -25)
    down = unit(A3((0, 0, -1)) - D_ * -D_[2]); lip = C * 100 + D_ * 37 + down * 25; go = clamp(t / .16)
    put('pot', lambda F: pot(F, M, t), 0, 0)
    def stream(F):
        P = [C * 100 + D_ * 12 + down * 14, C * 100 + D_ * 26 + down * 17] + [lip * (1 - v) + (L_ * 100) * v + [0, 0, 18 * math.sin(math.pi * min(1, v + .12)) * (1 - v)] + [1.2 * math.sin(9 * v - 16 * t), 0, 0] for v in np.linspace(0, go, 9)]; r_ = [8, 9] + [11 - 2.5 * v + 1.3 * math.sin(11 * v - 20 * t) + 5 * hit for v in np.linspace(0, 1, 9)]; F.tube(P, r_, '#f0720c', 16, .8, side=(0, 1, 0), lump=.02, mat='horn')
        F.blob(C * 100 + D_ * 18 + down * 10, (17, 17, 9), '#f0720c', 3, .02, mat='horn')
        for i in range(9): v = (t * 1.5 + i / 9) % 1; q = lip * (1 - v) + L_ * 100 * v + [3 * math.sin(4 * i), -9, 5 + 12 * math.sin(math.pi * v)]; v < go and (F.tube([q + [3 * math.sin(3 * s_ + i), 0, 9 * s_] for s_ in np.linspace(-1, 1, 9)], 1.5, NOOD, 6, lump=.02, mat='horn') if i % 2 else F.blob(q, (3.4,) * 3, (CARR, PEA)[i % 4 == 0], 2, .02, mat='horn'))
        for i in range(14): v = (t * 2.2 + i * .37) % 1; b_ = 2.4 * i; go >= 1 and F.blob(L_ * 100 + [(8 + 20 * v) * math.cos(b_), (8 + 20 * v) * math.sin(b_), 22 * v - 26 * v * v], (2.6 * (1 - v) + .5,) * 3, '#ff8a20', 2, .03, mat='horn')
    t > 0 and put('stream', stream, 0, 0)
    def burst(F):                                                           # on 'soup': everything jumps out of the pot and off the sea, at us
        z = t - 1.50; q = np.random.RandomState(6)
        if z <= 0: return
        for i in range(34):
            p = (L_ * 100 if i % 3 else lip) + A3((q.uniform(-1, 1) * 95, -q.uniform(60, 330), q.uniform(40, 210))) * z * 1.35 - [0, 0, 190 * z * z]; r = q.uniform(3.0, 6.0); a_ = 300 * z + 40 * i
            if i % 4 == 0: carrot(F, Tr(*p) @ Rz(a_) @ Rx(a_ * .7), r * 1.6)
            elif i % 4 == 1: F.tube([p + ap(Rz(a_) @ Rx(a_), (11 * s_, 3.5 * math.sin(3 * s_ + i + 9 * z), 0)) for s_ in np.linspace(-1, 1, 11)], 1.7, NOOD, 7, lump=.02, mat='horn')
            elif i % 4 == 2: F.blob(p, (r,) * 3, PEA, 3, .01, mat='horn')
            else: F.blob(p, (r, r, r * 1.3), '#ff8a20', 3, .03, mat='horn')
    put('burst', burst, 0, 0)
    def h(F): return hero8(F, .70, pitch=4 + 5 * push, wings=(66 + 7 * w(t, 2.4), 66 - 7 * w(t, 2.4)), head=(16 - 38 * snap(t, .30) + 30 * snap(t, .95) - 14 * hit, 4 - 6 * hit, 5 * w(t, .7)), lid=.36 - .32 * hit, open=m, st=.045, puff=1.02 + .1 * hit, z=-1.5 * push)
    put('hero', h, -.10, top[1] + .02, top[2] + .01, -84)
    put('moon', lambda F: moon(F, (0, 0, 0), 70), -2.0, 12, 5.0, -80); put('moon2', lambda F: moon(F, (0, 0, 0), 42, col='#f6d8c0'), -1.5, 14, 6.6, -95); flyer_(t, 'teen', 1.5 + .2 * t, 8, 1.8, -110, p=.4)
def cam(t): u = t / 2; aim((.20 - .22 * u, -.65 + .16 * u, 1.86), (.05, 2.7, 1.83), 69 - 1 * u, 3.2, 8)
if __name__ == '__main__': import world as W; W.run(19, draw, cam)
