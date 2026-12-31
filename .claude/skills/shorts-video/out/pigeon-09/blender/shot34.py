"""34: hold up, you ordered a hawk (T0 49.75). Her knife chops down at the hero on his plate: he stops the blade with one flat foot on 'hold up' (.07), clang, sparks; wing up like a traffic cop; on 'hawk' (1.31) the foot shoves the knife away and she blinks"""
from world import *; from kit_r5 import *
T0 = 49.75; HP = (-.21, 1.94, TOP); HY = -12; LP = (.50, 2.72, 0); LYAW = -128; LS = 1.08; HIT = .09
def foot(t): return track(t, (0, (16, -8, 14)), (.07, (54, -13, 47)), (HIT, (54, -13, 47)), (.14, (45, -12, 44)), (.24, (53, -13, 47)), (.80, (53, -13, 47)), (1.08, (47, -12, 44)), (1.28, (46, -12, 43)), (1.36, (58, -13, 52)), (1.6, (53, -13, 49))) + A3((0, 0, .5 * damp(t - HIT, 11, 5)))
def draw(t):
    guests(t, ((-1.25, 4.5, 0),)); dinner(t, plate=0, men=0, vase=0, seat=0); put('plate', lambda F: salad(F, 25), HP[0] + .02, HP[1], TOP)
    h, m = t - HIT, talk(T0 + t)['open']; up = ease((t - .30) / .14); push = ease((t - 1.28) / .10); sh = .6 * wave(t, 13) * ease((t - .75) / .3) * (1 - push)
    f = foot(t); n = unit(track(t, (0, (-.2, 0, .9)), (.07, (-.66, 0, -.62)), (9, (-.66, 0, -.62)))); hz = HP[2] + .012
    # hero: stands on his left foot, right foot up
    def g(F):
        o = pigeon(F, .5, legs=False, pitch=-19 - 5 * m + 4 * damp(h, 5, 6) + 5 * push * math.exp(-4 * max(0, t - 1.36)), z=1 - 2.0 * math.exp(-9 * max(0, h)) * (h > 0), roll=2 * wave(t, .8), head=(10 - 40 * snap(t, .34) + 34 * snap(t, .70) - 8 * snap(t, .92) + 8 * snap(t, 1.17) - 26 * snap(t, 1.62), 12 - 8 * m + 5 * snap(t, .92) - 5 * snap(t, 1.05) + 6 * snap(t, 1.30), 4 * snap(t, 1.62)), hx=(3 * push, 1),
                   wings=(-30 + 10 * up + 3 * wave(t, 1.1), -40 + 126 * up + 4 * wave(t, 2.1) * up + 7 * damp(t - .44, 6, 7)), lid=.36 - .33 * snap(t, .02) + .20 * snap(t, 1.55), st=.045, open=m, tuft=.8 * snap(t, .04) - .4 * snap(t, 1.5), puff=1.02 + .03 * m)
        legs(F, .5, o['body'], ((1, 7, 1), f), ((0, 0, 1), n), ((1, 0, 0), (-.62, 0, .66))); bowtie(F, o); return o
    put('hero', g, HP[0], HP[1], hz, HY)
    # the knife: edge on the sole
    K = 1.85; sole = glo(A3(f) * .5, (*HP[:2], hz), HY); deg = track(t, (0, 80), (HIT, 27), (.13, 33), (.22, 28), (1.28, 24), (1.40, 58), (1.60, 48), (2, 50)) + 4 * damp(h, 12, 5) + sh
    def dirs(g_): a = math.radians(g_); c, s_ = math.cos(math.radians(-10)), math.sin(math.radians(-10)); return A3((-math.cos(a) * c, math.cos(a) * s_, math.sin(a))), unit(A3((-math.sin(a) * c, math.sin(a) * s_, -math.cos(a))))
    d, e = dirs(deg); off = track(t, (0, (.10, .06, .22)), (HIT, (0, 0, 0)), (1.28, (0, 0, 0)), (1.40, (.12, .02, .09)), (1.6, (.15, .02, .05)), (2, (.15, .02, .06))); d1, e1 = dirs(deg if HIT <= t <= 1.28 else 27)
    hold = sole - e1 * (.0205 * K - .003) - d1 * (.235 * K) + off
    lat = dict(head=(-3 + 3 * wave(t, .4) + 9 * snap(t, 1.45), 24 - 7 * math.exp(-8 * max(0, h)) * (h > 0) - 6 * snap(t, 1.40), -4 + 10 * snap(t, 1.50)), gaze=(-.25, -.45 + .25 * snap(t, 1.4)), brow=-.9 + 1.5 * snap(t, 1.44), lid=.14 - .12 * snap(t, HIT + .02) + .10 * snap(t, .5) + .8 * blink(t, 1.52), pup=.46 - .20 * snap(t, HIT + .02) + .14 * snap(t, .6) - .16 * snap(t, 1.44), open=.10 + .28 * math.exp(-5 * max(0, h)) * (h > 0) + .10 * snap(t, 1.46), crest=.8 * snap(t, HIT + .03) * math.exp(-2.5 * max(0, h)))
    lean = 15 + 2.0 * math.sin(3.1 * t) + 3 * ease((t - .75) / .4) * (1 - push) - 5 * push
    put('lchair', lambda F: rchair(F, k=1.15, high=112), LP[0] + .06, LP[1] + .06, 0, LYAW)
    def w(F):
        o = hawk(F, LS, hip=(0, 0, 50), lean=lean, legs=0, st=.05, hands=(loc(hold, LP, LYAW, LS), (30, -30, 92 + 2 * wave(t, .7))), tool=((lambda q: tuple(q))(np.linalg.inv(Rz(LYAW)[:3, :3]) @ d), (.05, .2, 1)), **lat); bib5(F, o); fork_(F, o['face'][1] @ Tr(0, 0, 15), 1.7); return o
    o = put('lady', w, *LP, LYAW); p = glo(o['face'][0], LP, LYAW)
    def kn(F): F.M = frame3(p + d * .075 * K, d, np.cross(d, e) if np.cross(d, e)[1] < 0 else -np.cross(d, e)); F.M = F.M @ (Rz(180) if (F.M[:3, 1] @ e) > 0 else np.eye(4)); knife(F, None, K)
    put('knife', kn, 0, 0); sparks(h, sole + A3((0, -.03, .01)), 26, 3, (.1, -.3, .8), 1.7, .5, 1.5); sparks(t - 1.31, sole + A3((0, -.03, .01)), 9, 5, (.5, -.2, .6), 1.1, .3, 1.0)
    # one lemon slice and a leaf hop off the plate at the hit
    if h > 0: u = min(h, .52); put('hop', lambda F: lemon(F, Rz(-70) @ Ry(20 + 500 * u) @ Rz(200 * u), 5), HP[0] - .06 - .42 * u, HP[1] - .22, TOP + .05 + 1.55 * u - 2.85 * u * u)
def cam(t): k = t / 1.92; aim((.03 + .05 * k, .30 + .07 * k, 1.34), (.075, 2.1, 1.185), 62 + 3 * k, 1.68, 7)
if __name__ == '__main__': import world as W; W.run(34, draw, cam)
