"""28: Then she rubbed butter on my back (T0 39.83). Massage: he lies on his belly on a folded napkin, chin on his wings, eyes roll away; her big feather hand slaps a lump of butter on him and rubs, his foot kicks each time"""
from kit_r4 import *
T0 = 39.83; BIRD = (.035, 1.96, TOP + .035); YAW = -134
def stroke(t): return -8 + 17 * math.sin(2 * math.pi * 1.55 * (t - .40)) if t > .42 else -8 + 17 * math.sin(2 * math.pi * 1.55 * .02) * ease(t / .42)     # where the butter is along his back (body cm)
def cam(t): k = t / 1.75; aim((-.12 + .06 * k, .84 + .04 * k, 1.42), (.02, 2.05, 1.075), 67 + 5 * k, 1.22, 4.5)
def draw(t):
    dinner(t, vase=0, men=0, plate=0, seat=0); guests(t, ((-1.3, 4.7, 3),), st=.6); m = talk(T0 + t)['open']
    dn = ease((t - .27) / .17) ** 2; hit = math.exp(-9 * max(0, t - .44)) * (t > .44); x = stroke(t); v = (stroke(t + .02) - stroke(t - .02)) / .04 / 165 if t > .46 else 0; lift = 13 * (1 - dn) + 1.5 * hit
    P = Tr(*BIRD) @ Rz(YAW) @ Sc(.01); kick = (max(0, math.sin(2 * math.pi * 1.55 * (t - .43))) if t > .43 else .15, .08 + .1 * wave(t, .7) + .5 * hit)
    def bird(F):
        o = pigeon(F, .5, z=-21 - 1.5 * hit, legs=False, pitch=1 * v, roll=0, puff=1.06 + .05 * hit, tail=8 + 12 * kick[0], head=(43 + 5 * v, -4 - 5 * m, -9 + 4 * wave(t, .8)), hx=(15 + 4 * v + 4 * hit, -31), st=.04, open=m, lid=.36 + .50 * ease((t - .5) / .3) - .3 * hit, gaze=(0, .9 * ease((t - .5) / .25)), tuft=.5 * hit)
        del F.P[7:15]; B = o['body']; [spa_leg(F, B, q, kick[i], i) for i, q in enumerate((1, -1))]; j0 = len(F.P); glaze(F, 0, j0, tint=(1.16, 1.08, .80), k=.35 + .55 * ease((t - .4) / .8))
        coat(F, B, 1.06 + .05 * hit, mix('#98a0b0', '#b3a878', ease((t - .4) / .8))); arm(F, B, 1, (50, -9, -14), (.3, 1, 0), (-1, .5, 0), fl=20); arm(F, B, -1, (53, -9, -11), (.3, 1, 0), (-1, .5, 0), fl=20); bowtie(F, o, k=.9)
        g = ease((t - .42) / .7); q = np.random.RandomState(5)
        surf_ = lambda X, Y: 22.4 * math.sqrt(max(.03, 1 - (X / 33.5) ** 2 - (Y / 21) ** 2))
        if g > .02:                                                            # melted butter: long flat smears where the hand went, some run down his side
            for i in range(9): Y = q.uniform(-13, 13); X = q.uniform(-20, 4); l = q.uniform(8, 20) * g; F.tube([(X + l * u, Y + 1.5 * math.sin(u * 4 + i), surf_(X + l * u, Y) + .1) for u in (0, .33, .66, 1)], (1.0, 3.6, 3.0, 1.0), '#ffd83c', 9, .30, B, side=(0, 0, 1), mat='wet', lump=.12, seed=i)
            for i in range(6): X = q.uniform(-16, 18); Y = 15.5; l = q.uniform(3, 11) * g; F.tube([(X, Y - 2, surf_(X, Y - 2) + .2), (X, Y + 2.2, surf_(X, Y) - 2 - .4 * l), (X, Y + 4.2, surf_(X, Y) - 5 - l)], (.9, 1.0, 1.5), '#ffd83c', 8, .6, B, side=(0, 1, 0), mat='wet', lump=.05, seed=i)
        return o
    B = P @ put('hero', bird, *BIRD, YAW)['body']
    def nap(F): [F.tube([(-26 + i, 0, .6 + 1.15 * i), (26 - i, 0, .6 + 1.15 * i)], (19.5 - i, 19.5 - i), ('#ffffff', '#ffe3e3')[i % 2], 4, .06, side=(0, 0, 1), lump=.01, seed=i, ends=False) for i in range(3)]
    put('nap', nap, BIRD[0], BIRD[1], TOP, YAW); L_ = (.13, 2.80); top = ap(B, (x, 0, 22.5 * math.sqrt(1 - (x / 36) ** 2) + 1.5 + lift)); h = A3(((L_[1] - top[1]) * 100 - 7, (top[0] - L_[0]) * 100, top[2] * 100 + 2.5))
    def f(F, o):
        H = o['hold'][0]; palm(F, H, 1.0, .8 * dn); s = 1 - .45 * ease((t - .45) / 1.2); F.blob((8, -5.4 + 1.2 * dn, 0), (8 * s, 3.8 * s + .8, 9.5 * s), '#ffe04a', 2, .10, H, seed=4, mat='wet')
    lady(t, x=L_[0], y=L_[1], lean=13, hands=(tuple(h), (44, -34, 86)), tool=((0, -1, .0), (0, 1, 0)), head=(-8 + 2 * v, 26 - 3 * hit, 7 + 3 * v), hx=(0, 1.5 * v), lid=.34 + .3 * blink(t % 1.3, 1.0), pup=.66, brow=.5, gaze=(-.2, -.7), open=.10 + .12 * max(0, wave(t, 1.55)), f=f)
    put('but', lambda F: butter(F, (0, 0, 0), .95), -.31, 2.12, TOP, -70)
if __name__ == '__main__': import world as W; W.run(28, draw, cam)
