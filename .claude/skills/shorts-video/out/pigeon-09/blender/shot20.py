"""20: I said, "you too, girl!" (T0 28.92). His bed on the street: hero on his back against the pillow, feet kick like a teenager, phone in his wing; big kiss on the screen on 'you' (.54), then he giggles into his wing; hearts"""
from kit_r3 import *
T0 = 28.92; A = Ry(-148); R = A[:3, :3]
def cam(t): u = ease(t / 1.6); aim((-.16 + .20 * u, .02, 1.16 - .06 * u), (.05, 1.75, .335), 100 + 8 * u, None)
def bed(F, t):
    F.tube([(2, -34, 6), (2, 0, 6), (2, 34, 6)], (31, 36, 31), '#ff7fb4', 18, .20, side=(0, 0, 1), lump=.02, seed=4)
    F.tube([(-24, -25, 27), (-25, 0, 28), (-24, 25, 27)], (17, 21, 17), '#fff1f6', 16, .42, side=(1, 0, .5), lump=.04, seed=6)
    lights(F, (-40, -34, 58), (-40, 36, 60), 13, t, 9)
def draw(t):
    m = talk(T0 + t)['open']; k = snap(t, .46, .10) * (1 - snap(t, .78, .16)); gg = snap(t, 1.16, .12); ph = 2 * math.pi * 2.2 * t; sq = gg * math.sin(2 * math.pi * 5.5 * t); b = wave(t, 1.1)
    put('bed', lambda F: bed(F, t), 0, 1.75, 0, -90); put('case', lambda F: suitcase(F, Tr(0, 0, 58) @ Sc(1.42), '#c8643a'), 0, 2.26, 0, 0)
    def f(F):
        p = A3((6, 1.5 * sq, 23 + .4 * b)); F.M = Tr(*p) @ Rz(5 * sq) @ A @ Tr(0, 0, -20); W2B = lambda q: R.T @ (A3(q) - p) * 2         # cm of the figure -> body units
        H = A3((-13 + 2 * k, 0, 43 + 1.0 * k)); lookp = unit((.62, .66 + .1 * k, .10)); PH = H + lookp * (15.2 + 9 * (1 - k)) + (0, 5 * gg + .5 * wave(t, .8), 3 * (1 - k) + .5 * wave(t, .6))
        fd = unit(lookp * (1 - gg) + A3((1, -.22, .28)) * gg); hb = W2B(H); hd = aimhead(R.T @ fd, R.T @ A3((-.25, -.16 + .3 * gg, 1)))
        hand = PH + A3((-2, 3, -7)); other = lerp2((13, -17, 27), (7, -2, 41.5), gg)
        o = armhero(F, tips=(W2B(hand), W2B(other + (0, 0, .8 * sq + 3 * wave(t, 1.4) * (1 - gg)))), poles=((-.8, .8, -.1), (-.6, .9, -.2)), backs=((-1, .5, .2), (-1, .5, .3)), feet=((-23 + 9 * math.sin(ph), 9, -29 + 9 * math.cos(ph)), (-23 - 9 * math.sin(ph), -9, -29 - 9 * math.cos(ph))), head=hd, hx=(hb[0] - 24, hb[2] - 47), lid=max(.26, .97 * k, .86 * gg), gaze=(0, 0), open=max(m * (1 - k) * (1 - gg), .25 * gg * abs(sq)), st=.042, tuft=.6, tie=0)
        F.M = np.eye(4); tie_at(F, face_m(H + (11.5, 0, -9.6), (1, 0, .45)) @ Sc(.55)); fone(F, face_m(PH, -lookp + A3((.35, 0, 0)) * (1 - k), (-.1, .15, 1)), 1.15, glow=1); burst(F, H + lookp * 15 + (3, 0, 4), t - .52, 10, 6, 150, -12, (1.8, 4.2), life=1.0, diry=.55, dirz=1.0)
    put('hero', f, 0, 1.75, 0, -90); hearts(t + .3, .0, 1.95, .50, n=5, seed=5, w=.32, k=.6)
def lerp2(a, b, u): return A3(a) * (1 - u) + A3(b) * u
if __name__ == '__main__': import world as W; W.run(20, draw, cam, place='night')
