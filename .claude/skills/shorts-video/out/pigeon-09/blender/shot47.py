"""47: So I called Denise (T0 70.25). Under the tablecloth, half dark: the hero crouches with the phone at his ear, its light in his face, whispers; outside under the hem giant eagle feet stomp past, the big one lands right next to him on 'Denise' (.53), then a chick runs after it"""
from kit_r6 import *
T0 = 70.25; HX, HY = -.055, .24; FY = 1.13
def cam(t): k = ease(t / 1.2); aim((.02 - .03 * k, -.56 + .05 * k, .315), (-.024, .3, .272), 65 + 2 * k, .74, 9)
LAND = (-.16, .08, .30, .53, .76, .98, 1.22)
def step(t, n0, x0=.93, d=.23, T=LAND, dur=.27, h=17):
    """foot that lands at T[n0], T[n0 + 2] ..: (x, lift, pitch)"""
    x, z, p = x0 - d * n0, 0, 0
    for n in range(n0 + 2, len(T), 2):
        u = clamp((t - T[n] + dur) / dur); x += -2 * d * ease(u) if u > 0 else 0
        if 0 < u < 1: z = h * math.sin(math.pi * u) ** .8; p = 38 * math.sin(2 * math.pi * u) * (1 if u < .5 else .35)
    return x, z, p
def draw(t):
    m = talk(T0 + t)['open']; J = max([0] + [math.exp(-8 * (t - l)) * abs(math.cos(20 * (t - l))) for l in LAND if 0 <= t - l < .4]) ; big = math.exp(-5 * (t - .53)) * abs(math.cos(17 * (t - .53))) if t > .53 else 0
    put('top', lambda F: bx(F, (0, -10, 84), (250, 230, 4), '#8a5a34'), 0, 0); put('cloth', lambda F: clothring(F, 108, 90, 30 + .5 * J, 82, amp=3.0), 0, -.10); put('leg', lambda F: (F.tube([(0, 0, 0), (0, 0, 5), (0, 0, 30), (0, 0, 60), (0, 0, 82)], (7, 5, 3.6, 5, 6.5), '#7a4526', 12, lump=.02), ring(F, (0, 0, 32), 4.4, 1.2, '#5a3018', 'z')), -.40, .46)
    for i in (0, 1): x, z, p = step(t, i); put(f'ft{i}', lambda F: efoot(F, 1.62, z, p), x, FY + (.13 if i else 0), 0, 180 + (6 if i else -6))
    ct = tuple(.60 + .105 * i for i in range(8))                                # the chick runs after it
    for i in (0, 1): x, z, p = step(t, i, .92, .17, ct, .10, 6); put(f'cf{i}', lambda F: efoot(F, .72, z, p * .7, 'chick'), x, FY - .16 + (.07 if i else 0), 0, 180)
    s1, s2, s3 = snap(t, .28), snap(t, .54, .09), snap(t, .84)
    def he(F):
        o = bird(F, arms=(None, holdear(-1)), pitch=9 - 5 * s2, z=-15 + 1.6 * big + .8 * J, feet=((-3, 9, 0), (7, -9, 0)), head=(4 + 15 * s1 - 4 * s2 - 26 * s3, 3 - 5 * s2 + 1.2 * wave(t, 6), 9 - 5 * s1 - 8 * s2 + 1.2 * wave(t, 8)), hx=(1 - 4 * s2, -2 - 5 * s2 + 1.5 * J), lid=.16 - .14 * s2 + .85 * blink(t, .20), open=.62 * m, gaze=(.25 * s1 - .45 * s3, 0), tuft=1.1 * s2 * (1 - .5 * s3), st=.042, puff=1 + .05 * s2, tail=6 * s2); earfone(F, o, -1); return o
    o = put('hero', he, HX, HY, 0, -86)
    lit('ph', ap(wm(HX, HY, 0, -86) @ o['head'], (2.1, -1.35, -.9)), .36 + .04 * wave(t, 5)); lit('in', (.45, -.45, .62), 2.6); lit('back', (-.35, .62, .66), .9)
    for l in LAND[1:]: put(f'du{l}', lambda F: dust(F, (0, 0, 1), t - l, 9, int(l * 100), 1.5, v=20), .93 - .23 * LAND.index(l) - .1, FY - .12, 0)
    for i in range(7):                                                        # crumbs come down from the table at every stomp
        q = np.random.RandomState(i + 9); u = t - (.09, .31, .54, .55, .57, .77, 1.0)[i]; z = .80 - 4.9 * u * u
        if u > 0 and z > .004: put(f'cr{i}', lambda F: F.blob((0, 0, 0), (.5, .42, .4), '#f0dcb0', 1, .12, seed=i), HX + (.17, -.2, .13, -.13, .2, .1, -.17)[i], HY + q.uniform(-.1, .15), z)
def lamps(): lamp_('ph', (1, .50, .36), .03); lamp_('in', (.62, .72, 1), .25); lamp_('back', (1, .62, .30), .10)
if __name__ == '__main__': W.run(47, draw, cam, fill=(.02, -25, 20), props=lamps, strength=.8, expo=.55)
