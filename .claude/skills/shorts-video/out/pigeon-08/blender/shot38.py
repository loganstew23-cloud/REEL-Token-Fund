"""38: He looked at the soup, (T0 60.33) God bends over the round Earth, finger in the orange sea, tastes it on 'soup' (.63): brows up. Hero on the Earth beside him waits for the verdict"""
from kit_r6 import *
T0 = 60.33; K = .0115; GP = (-.12, 3.16, .0); EP = (.0, 2.42, .80); R = 46; DIP = R / 100 * A3((-.40, -.52, .76))
def draw(t):
    heaven(hole=(0, 300, 240)); sky(t); world_(t, *EP, R=R, soup=1, spin=-142 + 5 * t)
    out = ease((t - .20) / .34); yum = ease((t - .66) / .10); m = 1 - ease((t - .84) / .16); lick = clamp((t - .54) / .06) * m
    hip = (0, 0, 62); ln = 34 - 13 * out - 3 * yum; tw = 6; hd = (4 - 2 * out + 5 * wave(t, .9) * yum, 10 - 11 * out - 6 * yum, 4 + 5 * yum * wave(t, 1.6)); pl = (-.55, .35, -.75); s_ = -1
    HM = Tr(*ap(Tr(*hip) @ Rz(tw) @ Ry(ln), (2.2, 0, 51.5))) @ Rz(tw + hd[0]) @ Ry(hd[1]) @ Rx(hd[2]) @ Sc(1.95) @ Tr(2.4, 0, 11.2)
    dip = A3(tofig(A3(EP) + DIP + [.015 * wave(t, 3), 0, 0], GP, -90, K)); lip = A3(ap(HM, (11.2 + 5.0 * (1 - m), -1.0 - 1.5 * (1 - m), -6.5 - 2.5 * (1 - m)))); tip = dip * (1 - out) + lip * out + [7 * math.sin(math.pi * out), -5 * math.sin(math.pi * out), 5 * math.sin(math.pi * out)]
    p1 = A3(pl) * (1 - out) + A3((-.75, .55, .15)) * out; tg = tipto(hip, tw, ln, 1, tip, p1)
    def g(F):
        o = holiday(F, down=.85 * (1 - yum), up=.66 * yum, st=.2, hip=hip, lean=ln, twist=tw, hands=((20, 46, 70), tg), palm=((0, 0, -1), tuple(p1)), grip=(.2, .97), head=hd, brow=-.1 + 1.1 * yum + .3 * out, lid=.30 * (1 - out) + .55 * lick * (1 - yum) + .02, gaze=(0, -.5 * (1 - out)), open=.30 * lick * (1 - yum) + .10 * yum * m + .12 * yum * (1 - m), round=.8 * lick, smile=1.0 * yum * (1 - .7 * m) + .3)
        T = finger(F, o, 1, tg, p1, clay.WHO[sun_(1)]['skin'], SOUP if m > .2 else None)
        if out > .02 and m > .5: k = 1 - .7 * yum; F.tube([T + [.4, 0, .6], T + [1.6, 1.2, -4 * k], T + [1.2 + 2 * wave(t, 3), 0, -9 * k], T + [1.6 + 3 * wave(t, 3, -.1), -1, -15 * k]], .75, '#ffe08a', 7, lump=.02, seed=2); F.blob(T + [1.9, 0, -.9], (1.2, 1.2, 1.2), '#ff5a1e', 2, .04)
        if .2 < t < .75:
            q = np.random.RandomState(4)
            for i in range(9): u = t - .22 - .035 * i; (0 < u < .4) and drop(F, tuple(A3(tip) + [q.uniform(-2, 5), q.uniform(-4, 4), -3 - 420 * u * u]), q.uniform(.8, 1.7), SOUP)
    put('god', g, *GP, -90, k=K)
    if t < .3: put('rip', lambda F: [ring(F, (0, 0, 0), 3 + 3 * i + 9 * (t % .2), .5, '#ffb04a', 'z', n=20) for i in range(2)], *(A3(EP) + DIP * 1.01), 0, tilt=-24, roll=34)
    j = snap(t, .22) ; put('hero', lambda F: hero8(F, .42, roll=14, y=30 * t, pitch=2 - 6 * yum, puff=.96 + .08 * yum, head=(-30 - 32 * snap(t, .08) + 40 * snap(t, .40) - 34 * snap(t, .66), 0 - 8 * j, 6 * j), hx=(0, 4 * yum), lid=.36 - .22 * yum + .9 * blink(t, .50, .92), open=talk(T0 + t)['open'], st=.05), (.225), 2.36, EP[2] + .39, -88)
def cam(t): k = ease(t / 1.0); aim((.06 - .05 * k, .32, 1.66 + .02 * k), (.0 - .01 * k, 2.6, 1.42 + .02 * k), 80 + 6 * k, 2.2, 9)
if __name__ == '__main__': import world as W; W.run(38, draw, cam, fill=(2.3, -22, 8))
