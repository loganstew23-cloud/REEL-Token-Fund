"""03: Where I'm from (.0), you pluck somebody (.9), it's on SIGHT (2.2)"""
import world as W; from world import *; from kit_p1 import *; from kit_q4 import burst
X, Y, Z = -.10, 1.18, .86; SI = 2.20
def draw(t):
    # a loose curl from the shop lands on his head, he throws it off on "pluck"
    land = snap(t, .22, .07); jerk = pop(t, .90, .07, .05, .16)
    pf = ease((t - 1.10) / .35); r = (t - 1.35) / .75; roll = math.sin(2 * math.pi * r) * (0 < r < 1); g = ease((t - SI + .06) / .12)
    j1, j2 = pop(t, 2.42, .06, .03, .13), pop(t, 2.72, .06, .05, .16); sh = .5 * wave(t, 2.6) * g
    hd = -4 + 8 * snap(t, .24, .08) - 18 * jerk + 26 * roll - 8 * pf + 10 * g + 5 * (j1 + j2); tn = .7 if t > .52 else 1 - .3 * snap(t, .40)
    P = dict(turn=tn, head=hd, gaze=(.35, -1) if .24 < t < .9 else ((.5, .1) if t > .4 else (1, -.1)), lid=max(.32 + .12 * pf - .16 * g + .3 * pop(t, .24, .05, .02, .1), blink(t, 1.7) * .95), puff=1 + .13 * pf + .02 * wave(t, .6), rot=-5 * pf + 3 * g + 5 * j1 + 5 * j2, tail=-6 * pf + 8 * jerk, tuft=1 + .25 * pf + .55 * g)
    x = X + .012 * sh + .02 * (j1 + j2)
    if t < SI - .06: boxer(x, Y, Z, flap=34 * pop(t, SI - .22, .1, .1, .1) + 10 * jerk, **P)
    else:
        bx, by = 2.5 * wave(t, 2.6), 2.5 * wave(t, 2.6, .25); f0, b0 = np.array([30, -40.]), np.array([44, -46.]); f = f0 + (np.array([60 + bx, -88 + by]) - f0) * g; b = b0 + (np.array([80 - bx, -99 + by]) - b0) * g
        f = f + (np.array([68, -72]) - f) * j1; b = b + (np.array([82, -88]) - b) * j2; boxer(x, Y, Z, arms=dict(f=f, b=b, kf=1 + .95 * j1, kb=1 + .9 * j2), **P)
    burst(x + .30, Y - .34, Z + .30, 1.0, (t - 2.46) / .20, r=(25, 38)); burst(x + .39, Y - .30, Z + .39, 1.0, (t - 2.76) / .20, r=(25, 38))
    # the curl
    u = t - .92
    if u < .5:
        q = ease(t / .22); hx, hz = x + .125, Z + .605
        if u < 0: cx, cz, a = hx - .02 + .10 * (1 - q), hz + .20 * (1 - q) + .004, 200 * (1 - q) + 8 * wave(t, 2) * land
        else: cx, cz, a = hx - .02 - 1.5 * u, hz + 1.5 * u - 3.4 * u * u, -700 * u
        F = Fig('cu'); curl(F, Rot(a), '#1a1415', r0=2.6, w=.7); F.build('cu', (cx, Y - .16, cz), 1.6)
    # behind, soft: he goes on plucking
    k = max(pop(t, a, .12, .1, .3) for a in (.4, 1.3, 2.3)); hx = CHAIR[0] - .06
    person('waiter1', hx + .10, CHAIR[1] + .02, 1.76, over=cape, mouth=.1 + .6 * k, lid=.1, brow=.5 + k, **{**sit(1.76), 'head': 6 - 8 * k})
    a, e = hand(hx + .02, 1.52 + .2 * k, -.13, 1.9, 9 - 8 * k, 2, wide=1.2); barber(-.13, CHAIR[1] + .26, tool=False, lean=9 - 8 * k, bob=2, head=12 - 6 * k, armF=a, elbF=e, armB=20, elbB=-40, smile=.4, gaze=(1, .7), **foot('F', 7, 0, 2), **foot('B', -9, 0, 2))
    pole(-.86, 3.0, 1.75, t)
def cam(t): k = t / 3.08; aim((.44 - .05 * k, -.62 + .10 * k, 1.34), (.05, 1.18, 1.265), 100, 1.80, 3.2)
if __name__ == '__main__': W.run(3, draw, cam, props=shop)
