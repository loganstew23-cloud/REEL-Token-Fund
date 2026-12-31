"""30: Then she tied on a bib (T0 43.33). She fumbles behind her neck with both wings, on 'bib' she pulls: it shoots up tight, badge right at us, her eyes pop; then she cracks her neck left and right. Low in front the back of his shiny little head"""
from kit_r4 import *
T0 = 43.33; HERO = (-.235, 2.17, TOP)
def cam(t): k = ease(t / 1.5); aim((-.02 + .05 * k, .55 + .08 * k, 1.17), (.03, 2.8, 1.235), 90 + 6 * k, 2.05, 6)
def draw(t):
    dinner(t, vase=0, men=0, plate=0); guests(t, ((-1.35, 4.5, 1), (1.45, 4.8, 3)), st=.6)
    T = snap(t, .92, .09); e = max(0, t - .98); ring_ = math.exp(-7 * e) * math.cos(26 * e) * (t > .98); pull = ease((t - .74) / .18) * (1 - T)      # pull = wind-up before the jerk
    fum = (1 - T) * (1 - pull); a, b = wave(t, 3.1), wave(t, 2.4, .3); dn = ease((t - 1.10) / .26)
    cr = -26 * snap(t, 1.14, .07) + 50 * snap(t, 1.32, .07); ck = math.exp(-14 * max(0, t - 1.18)) * (t > 1.18) + math.exp(-14 * max(0, t - 1.36)) * (t > 1.36)
    w = lambda s: (-15 - 3 * pull + 3 * fum * (a if s > 0 else b), s * (13 + 3.5 * fum * (b if s > 0 else -a) + 11 * T + 5 * ring_), 121 + 3 * fum * (a if s > 0 else -b) - 4 * pull + 5 * T); rest = lambda s: (37, s * 33, 85)
    hands = tuple(tuple(A3(w(s)) * (1 - dn) + A3(rest(s)) * dn + A3((0, 22 * s, 0)) * math.sin(math.pi * dn)) for s in (1, -1))
    def f(F, o):
        u = T * (1 + .10 * ring_); B = o['body']; m = B @ Tr(0, 2.0 * fum * a, 0) @ Rx(5 * fum * b) @ Tr(0, 0, -11 * (1 - u) + 4 * pull) @ Tr(0, 0, 40) @ Sc((1 + .20 * (1 - T), 1 + .20 * (1 - T) - .05 * ring_, 1 + .09 * ring_)) @ Tr(0, 0, -40); bib(F, o | dict(body=m))
        for s in (1, -1):                                                      # the two ends of the knot, like ears
            k = .75 + .25 * T; r0 = A3((-21, 3 * s, 71 - 6 * (1 - T))); d = A3((-2, s * (30 + 5 * ring_), (13 + 9 * ring_) * T - 6 * (1 - T) + 3 * fum * a)); F.tube([r0, r0 + d * .5 * k + [0, 0, 3], r0 + d * k * 1.25], (2.2, 6.0, 7.4), '#ffffff', 8, .22, B, side=(1, 0, 0), seed=5)
    pop = T * math.exp(-5.5 * e)
    lady(t, st=.045, twist=3 * fum * b, lean=2 - 4 * pull, hip=(0, 0, 50 + .5 * wave(t, .4) + 2.2 * ring_), hands=hands, tool=((0, -.2, 1), (0, .2, 1)), head=(5 * fum * wave(t, 1.1) + .2 * cr, 7 + 4 * pull - 7 * T * (1 - dn), 6 * fum * a + cr), hx=(2, 2.5 * ring_ + 1.5 * ck), lid=max(.24 - .24 * pop + .30 * snap(t, 1.14) - .2 * snap(t, 1.40), .95 * blink(t, .42)), pup=.46 - .22 * pop, brow=-.2 + 1.0 * pop - .8 * snap(t, 1.14), crest=.9 * pop, gaze=(.35 * fum * b, .3 * fum - .3 * dn), open=.55 * pop, f=f)
    j = pop
    def bird(F): o = pigeon(F, .5, head=(8 * snap(t, .25) - 14 * snap(t, .62) + 8 * snap(t, .97), -6 - 6 * T, 7 * snap(t, .62) - 12 * snap(t, 1.16)), hx=(-3 * T, 2 * j), st=.05, tuft=j); glaze(F, 0, tint=(1.10, 1.06, .86), k=.75); coat(F, o['body'], 1.0, '#b3a878'); bowtie(F, o)
    put('hero', bird, *HERO, 74)
    if 1.14 < t < 1.5:                                                         # crack!
        for i, t0 in enumerate((1.18, 1.36)):
            u = (t - t0) / .14
            if 0 < u < 1:
                q = np.random.RandomState(i + 3); s = 1 - 2 * i
                put('ck%d' % i, lambda F: [F.tube([r_ * 6 * (.6 + u) * d, r_ * 6 * (.6 + u) * d + d * 9 * r_ * math.sin(math.pi * u)], (1.0, .25), '#fff3c4', 5, lump=0, mat='glow') for d, r_ in [(A3((0, math.cos(a_), math.sin(a_))), q.uniform(.7, 1.3)) for a_ in np.linspace(-1.0, 1.1, 5) + q.uniform(-.12, .12, 5)]], .05 - s * .27, 2.80, 1.28, -90 if s < 0 else 90)
if __name__ == '__main__': import world as W; W.run(30, draw, cam)
