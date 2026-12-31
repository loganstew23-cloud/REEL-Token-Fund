"""24: Nice place, candles and shit (T0 34.08). The hawk lady lifts a silver cloche off the table on 'place' (.34): in the light and the steam stands the hero, blinks, then looks round at the candles (1.00), left, right, nods at us on 'shit'. Guests eat behind, Kevin waits at the door"""
from kit_r3 import *
T0 = 34.08; HY = 2.20; K = 1.95
def cam(t): u = ease(t / 2); aim((-.16 + .22 * u, .10 + .10 * u, 1.62 - .02 * u), (.03, 2.3, 1.175 - .005 * u), 80 + 20 * ease((t - .5) / 1.5), 2.1, 7)
def draw(t):
    up = snap(t, .28, .24); mv = ease((t - .40) / .28); ri = ease((t - .27) / .20); wob = math.exp(-5 * max(0, t - .60)) * math.sin(17 * max(0, t - .60)); pl = snap(t, .06, .12) * (1 - snap(t, .24, .06))
    dinner(t, plate=0, vase=0); guests(t, ((-1.12, 4.7, 0), (1.22, 4.5, 2))); courier(t, -.58, 5.6, .0)
    def tab(F): dish(F, (0, 0, 0), 35, '#dfe5ee'); [candle(F, (x, y, .3), t + 1.3 * i, i + 5, h) for i, (x, y, h) in enumerate(((20, -38, 9), (24, 37, 7)))]; rosevase(F, (4, -47, 0))
    put('tray', tab, 0, HY, TOP + .003, -90)
    kn = A3((78, -5, 78.6 + 17.6 * K + 2.5)) + ri * A3((-4, 0, 38)) * (1 - .15 * mv) + mv * A3((-22, 74, 0)) + (0, 0, 1.0 * wob + 1.0 * pl)
    de = snap(t, .52, .12)
    o = lady(t, x=.0, st=.055, lean=15 - 5 * mv, hands=(kn, (40, -45 - 10 * de, 90 + 14 * de + 1.5 * wave(t, .7))), tool=((0, 0, 1), (.3, -.55, 1)), head=(-4 + 3 * wave(t, .5), 15 - 3 * de, 4 - 9 * de), gaze=(0, -.5), lid=max(.20 - .08 * de, .97 * blink(t, .16, 1.46)), pup=.36 + .18 * de, brow=.3 * de, crest=.4 * de, open=.16 * snap(t, .60, .1) * (1 - snap(t, 1.5, .2)))
    h = o['hold'][0][:3, 3]
    putas('metal', 'wet', 'cloche', lambda F: cloche9(F, K, Tr(*(h - (0, 0, 3 - 1.0 * (1 - up)))) @ Rx(-15 * mv - 4 * wob + 2.5 * pl * math.sin(50 * t)) @ Ry(-12 * mv) @ Tr(0, 0, -17.6 * K)), 0, LADY[1], 0, -90)
    st = snap(t, .53, .16); m = talk(T0 + t)['open']; lk = snap(t, .96, .11); rt = snap(t, 1.34, .12); us = snap(t, 1.62, .11); nod = math.sin(math.pi * clamp((t - 1.74) / .20))
    def he(F):
        o = hero(F, .5, z=-14 * (1 - st) + .5 * wave(t, .8), pitch=-3 - 3 * st, head=(2 + 50 * lk - 98 * rt + 44 * us, 8 - 10 * st - 4 * lk + 4 * us + 14 * nod, -5 * lk + 10 * rt - 5 * us), hx=(4 * (1 - st), -28 * (1 - st)), lid=max(.36 - .28 * snap(t, .34, .06) * (1 - snap(t, .86, .12)), .97 * blink(t, .56, .70, 1.38)), gaze=(0, .15 * lk), open=m, st=.045, puff=1 + .05 * (1 - st), tuft=1.2 * (1 - st)); bowtie(F, o)
    t > .24 and put('hero', he, 0, HY, TOP + .012, -86)
    def st_(F):                                                            # the steam that was locked in rolls out, then thin steam
        for i in range(26):
            r = np.random.RandomState(500 + i); a = t - .30 - .10 * r.rand(); f = a / r.uniform(.55, 1.1)
            if 0 < f < 1: an = r.uniform(0, 6.28); d = 14 + 38 * (1 - math.exp(-3 * a)) * r.uniform(.5, 1.1); R_ = (6 + 13 * f) * r.uniform(.6, 1.3) * (1 - f ** 2.5); x_ = d * math.cos(an); F.blob((x_ - 6, d * math.sin(an), 4 + R_ * .5 + 42 * f * r.rand() * (.3 + .7 * (x_ < 0))), (R_, R_ * 1.1, R_ * .8), '#fff8ee', 3, .035, seed=i, mat='hair')
        t > .5 and puffs(F, (-16, 0, 4), t, 11, 1.6, 9, 30)
    putas('mist', 'hair', 'steam', st_, 0, HY, TOP, -90)
if __name__ == '__main__': import world as W; W.run(24, draw, cam, props=tablelight)
