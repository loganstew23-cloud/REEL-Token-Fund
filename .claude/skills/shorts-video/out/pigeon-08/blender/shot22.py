"""22: so I dropped a stop sign. We look up past the edge of the cloud at the hero: he drags a full size stop sign over the rim, one eye shut to aim, on 'stop' (.75) lets go: it falls past us, he looks after it"""
from world import *; from kit_r3 import *
T0 = 32.33; H = (.0, 2.30, 1.30)
def ledge(F, t):
    q = np.random.RandomState(2)
    for i in range(9): x = -190 + 47 * i; r = 44 + 12 * q.uniform(-1, 1); F.blob((x, 14 * q.uniform(-1, 1), -r * .72), (r, r * .9, r * .74), CLOUD, 4, .012, seed=i)
    F.blob((-16, -22, -30), (33, 30, 30), CLOUD, 4, .012, seed=9)
    for i in range(8): x = -200 + 57 * i; r = 60 + 10 * q.uniform(-1, 1); F.blob((x, 85 + 10 * q.uniform(-1, 1), -r * .70), (r, r, r * .74), CLOUD, 4, .012, seed=20 + i)
    for i in range(7): x = -210 + 70 * i; r = 40 + 14 * q.uniform(-1, 1); F.blob((x, 30, -70 - 18 * q.uniform()), (r, r, r * .8), '#dfe6f4', 3, .02, seed=40 + i)
def draw(t):
    go = max(0, t - .80); fall = 4.6 * go * go; pull = ease(t / .62); m = talk(T0 + t)['open']; w = wave; strain = 1 - snap(t, .62, .1); hop = abs(w(t, 2.6)) * strain
    put('ledge', lambda F: ledge(F, t), H[0], H[1], H[2] + .005)
    put('sign', lambda F: stopsign(F, Rz(-88 + 40 * go) @ Rx(-62 + 56 * pull + 3 * w(t, 2.6) * strain + 50 * go) @ Ry(3 + 20 * go), .84), .27 - .05 * pull, H[1] - .56 - .10 * go, H[2] - .07 + .06 * (1 - pull) + .02 * hop - fall)
    def h(F):
        j = snap(t, .80, .1); L_ = snap(t, .95, .12)
        return hero8(F, .56, pitch=-14 * strain + 8 * hop * strain + 16 * L_, wings=(1 + 5 * hop + 45 * j * (1 - L_ * .5), -40 + 16 * hop + 85 * j * (1 - L_ * .5)), head=(28 + 10 * strain - 6 * L_, 30 * L_ - 6 * strain + 14 * snap(t, .62, .1) * (1 - L_), 12 * snap(t, .60, .1) * (1 - L_)), hx=(6 * L_, -2 * L_), lid=(.12 if strain > .5 else .36 if L_ > .3 else .62), open=m, puff=1 + .08 * hop, st=.045, tail=10 * hop)
    put('hero', h, H[0] - .17 - .03 * strain, H[1] - .24, H[2] + .01 + .012 * hop, -108)
    put('moon', lambda F: moon(F, (0, 0, 0), 100), .9, 12, 6.9, -80); put('moon2', lambda F: moon(F, (0, 0, 0), 60, col='#f6d8c0'), 3.1, 14, 6.2, -95)
def cam(t): u = t / 1.25; aim((.12 - .06 * u, .55 + .06 * u, 1.10), (.07, 2.1, 1.40 - .08 * ease((t - .85) / .4)), 53, 1.5, 9)
if __name__ == '__main__': import world as W; W.run(22, draw, cam)
