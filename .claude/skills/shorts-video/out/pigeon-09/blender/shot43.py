"""43: You delivered me?! (T0 63.58). Beak to beak on the table: the hero has KEVIN by the gold chain and shakes him, screams; Kevin wobbles, his fry flaps, he does not care. His helmet rolls behind them"""
from kit_r6 import *
T0 = 63.5833; Y = 2.02; HXY, KXY = (-.325, Y), (.315, Y)
def cam(t): aim((-.08 + .05 * t, .66 + .10 * ease(t / 1.2), 1.03), (.03, Y, 1.08), 76, 1.42, 9)
def shake(t):                                                                # -1 (pulled to the hero) .. 1 (pushed away), hard on "delivered", again on "me"
    a = ease((t - .10) / .12) * (1 - .55 * ease((t - .72) / .1)) + .55 * ease((t - .84) / .06) * (1 - ease((t - 1.12) / .12)); return a * math.sin(2 * math.pi * 4.0 * (t - .10))
def draw(t):
    m = min(1, 1.3 * talk(T0 + t)['open']); s, s2 = shake(t), shake(t - .055); grab = ease((t + .06) / .14); yell = max(m, .0)
    dinner(t, plate=0, vase=0, men=0, seat=0); guests(t, ((1.15, 5.0, 1), (-1.2, 4.6, 2)))
    kp, kh = 4 - 13 * s, dict(head=(-9 + 15 * s2, 8 + 20 * s2, 15 * s2 + 6 * wave(t, 2.1)), hx=(-2.5 - 8 * s2, -2.5 * abs(s2)))
    def kev(F):
        o = bird(F, 'kevin', hair=.55 + .5 * s2, pitch=kp, feet=((-2 , 7, 0), (5, -7, 0)), lid=.60 + .37 * blink(t, .78) - .10 * bump(t, .3, .05, .2), open=.05 + .05 * wave(t, 2.6), st=.042, **kh)
        f = o['head'] @ Tr(1.30, -.06, -.17) @ Rz(-26) @ Ry(10 + 34 * s2); fry(F, f, .95, .085); return o
    o = put('kev', kev, *KXY, TOP, 180 + 4)
    B = wm(*KXY, TOP, 184) @ o['body']; ch = [ap(B, (33.0, 6.0 * q, 13.0)) for q in (-1, 1)]                              # both sides of the chain, in the world
    hp = 9 + 8 * s; Bh = Sc(.5) @ Tr(0, 0, 40) @ Ry(hp); g = [ap(np.linalg.inv(wm(*HXY, TOP, -4) @ Bh), c) for c in ch]
    def he(F):
        rest = [A3((20, 24 * q, -4)) for q in (1, -1)]; to = [rest[i] + (g[i] - rest[i]) * grab for i in (0, 1)]
        bird(F, arms=tuple(dict(to=tuple(to[i]), dirn=(1, -.25 * (1, -1)[i], .10), grip=.9, n=4, l=(46, 52)) for i in (0, 1)), pitch=hp, head=(5, -4 - 7 * yell, -4 * s), hx=(1 + 3 * s + 3 * yell, 3 * yell), lid=.30 - .30 * ease((t - .02) / .1), open=m, tuft=-.9 * grab, puff=1 + .05 * m, tail=14 * m, feet=((-6, 7, 0), (8, -7, 0)), st=.042)
    put('hero', he, *HXY, TOP, -4)
    r = 9 * wave(t, 2.0) * math.exp(-.8 * t); put('helm', lambda F: loosehelmet(F, Tr(0, 0, 10.6) @ Rx(r) @ Rz(-62)), .33 + .02 * t, Y + .50, TOP, 0)
    for i in range(9):                                                        # spit and small feathers fly off
        q = np.random.RandomState(i + 40); u = t - (.32, .36, .45, .55, .90, .93, .95, .4, .97)[i]
        if 0 < u < .5: put(f'sp{i}', lambda F: F.blob((0, 0, 0), (.55, .5, .5), '#dff2ff', 1, .02, mat='wet') if i % 3 else feather(F, (0, 0, 0), (300 * u, 80, 200 * u), .34, '#8f9bb8'), -.06 + u * q.uniform(.2, .9), Y - .06 - .3 * u * q.rand(), 1.21 + q.uniform(-.1, .5) * u - 1.6 * u * u * (1 if i % 3 else .15))
if __name__ == '__main__': W.run(43, draw, cam, fill=(1.4, -20, 24))
