"""03: Motherfucker, I can't even use a door (T0 2.83, 2.17 s). Golden glass door alone on the cloud, he flies at it, bonk on 'use' (1.17), slides down from 'door' (1.51). There is a handle, he never sees it"""
from kit_r1 import *
T0 = 2.8333; HIT = 1.17; Y = 2.4; HW = .39; TOP = 2.05
def cam(t): k = ease(t / 2.1); view(.98 - .10 * k, (.10 - .10 * k, .15, 1.18), (0, Y, 1.03 - .03 * k), 2.3, 9)
def door(t):
    sh = bounce(t, HIT, 1.0, 7, 5)
    def f(F):
        for s in (1, -1): bx(F, (s * (HW * 100 + 4.5), 0, TOP * 50), (9, 9, TOP * 100), GOLD, seed=1, mat='horn')
        bx(F, (0, 0, TOP * 100 + 4), (HW * 200 + 18, 9, 9), GOLD, seed=2, mat='horn'); bx(F, (0, 0, 9), (HW * 200, 7, 18), GOLD, seed=3, mat='horn'); bx(F, (0, 0, 1), (HW * 200 + 40, 40, 5), '#fffaf0', seed=4)
        F.tube([(HW * 100 - 7, -4, 92), (HW * 100 - 7, -10, 92), (HW * 100 - 7, -11, 95), (HW * 100 - 7, -11, 121), (HW * 100 - 7, -10, 124), (HW * 100 - 7, -4, 124)], 2.3, GOLD, 10, lump=0, mat='horn', side=(1, 0, 0)); [F.blob((HW * 100 - 7, -3, z), (4.2, 1.6, 4.2), GOLD, 3, 0, mat='horn') for z in (92, 124)]
        for x, w in ((-30, 3.2), (-23, 1.2)): F.add([(x, 1, 150), (x + w, 1, 150), (x + w + 22, 1, 188), (x + 22, 1, 188)], [(0, 1, 2), (0, 2, 3)], '#ffffff', 'clay')
    put('door', f, 0, Y, 0, 0, tilt=0, roll=1.2 * sh); pane(-HW, HW, Y, .18, TOP)
def draw(t):
    heaven(hole=(0, 400, 330)); world_(t, -1.5, 6.5, 1.9, 60); door(t); m = talk(T0 + t)['open']
    v = clamp(t / HIT); y = Y + .21 + 1.5 * (1 - v ** 1.7); fl = wave(t, 5.2)
    if t < HIT:
        put('hero', lambda F: (lambda o: halo(F, o['head'], 360 * t, 8 + 5 * fl, -10, 1.7))(hero(F, .68, pitch=-6 + 4 * fl, wings=(18 + 48 * fl, 18 + 48 * fl), feet=((-26, 7, 14), (-20, -7, 12)), head=(6 * wave(t, .7), 4, 0), lid=.12, open=m, tail=12, st=.055)), .02, y, .76 + .08 * v + .03 * fl, -90); return
    u = t - HIT; sq = snap(t, HIT, .05); sl = clamp((t - 1.50) / .62); z = .84 - .58 * sl ** 1.4 - .012 * abs(wave(t, 9)) * (sl > 0)
    def h(F):
        F.M = Tr(-3 - 2 * sq, 0, 0) @ Sc(1); S_ = np.eye(4); S_[0, 0] = 1 - .46 * sq + bounce(t, HIT, .10, 5, 6); S_[1, 1] = 1 + .24 * sq - bounce(t, HIT, .12, 5, 6); S_[2, 2] = 1 + .05 * sq; F.M = F.M @ S_
        a = 52 + 6 * wave(t, .9) - 26 * sl; o = hero(F, .68, pitch=-4, wings=(a, a - 16), feet=((22, 17, 12 - 4 * sl), (24, -15, 6 + 6 * sl)), head=(-58 + 6 * sl, 2, -12 - 8 * sl), hx=(4, 0), lid=.0 if t < 1.42 else .36 * snap(t, 1.42), gaze=(0, 0), open=max(m, .22), tail=14, st=.055, puff=1.12)
        F.M = np.eye(4); halo(F, F.M @ Tr(-3, 0, 0) @ o['head'], 40 + 900 * u * math.exp(-2.5 * u), 16 + bounce(t, HIT, 25, 3, 4), -20, 1.75)
    put('hero', h, .0, Y + .165, z, -90)
    def press(F):                                                             # what the glass does to him: flat pale belly and cheek, greasy streaks, impact star
        g = 1 + bounce(t, HIT, .16, 5, 6); b = 100 * z + 27; F.blob((0, 1.2, b), (12 * sq * g, 1.0, 13 * sq * g), '#adb7d2', 3, .05, seed=2)
        for i, x in enumerate((-13.5, -11.2, 11.6, 14.2)):
            top = 121 - 7 * abs(i - 1.4); bot = b + 11
            if top - bot > 3: F.add([(x - .5, -.4, top), (x + .5, -.4, top), (x + .7, -.4, bot), (x - .7, -.4, bot)], [(0, 1, 2), (0, 2, 3)], '#e9eef6', 'clay')
        if u < .30:
            for i in range(11): an = 2 * math.pi * i / 11 + .2; r0, r1 = 30 + 90 * u, 30 + 90 * u + 17 * (1 - u / .30); c_, s_ = math.cos(an), math.sin(an); F.tube([(r0 * c_, -2, 118 + r0 * s_), (r1 * c_, -2, 118 + r1 * s_)], (.4, 1.6), '#ffffff' if i % 2 else '#ffd24a', 6, lump=0)
        for i in range(5):                                                      # dizzy stars round his head
            an = 5.5 * u + 2 * math.pi * i / 5 + .5 * math.sin(3 * i); F.M = Tr(27 * math.cos(an), 14 + 12 * math.sin(an), 100 * z + 66 + 5 * math.sin(2.3 * an + i)) @ Rz(-90 + 40 * math.sin(4 * u + i)); star(F, np.eye(4), 3.6 * min(1, u / .15)); F.M = np.eye(4)
    put('press', press, 0, Y, 0)
    put('ft', lambda F: feathers(F, t, HIT, (0, 14, 40), 16, 170, k=1.2), 0, Y, .95)
if __name__ == '__main__': W.run(3, draw, cam)
