"""02: and these motherfuckers gave me a job (T0 2.08, 2.17 s). Whip round: five office people lean in, all teeth, clapping; the lady puts a party hat on the wet hero on 'job' (1.42)"""
from kit_r1 import *
T0 = 2.08; JOB = 1.42; H = (0, 1.42, .78)
#        who       x     y     z   yaw   hip  lean  p
CREW = (('hr', -.31, 2.05, .06, -76, 50, 20, .0), ('water', .30, 1.97, .03, -103, 62, 25, .37), ('bigman', -.02, 2.50, .33, -90, 63, 14, .62),
        ('chart', -.40, 2.40, .28, -78, 63, 17, .21), ('auntie', .44, 2.42, .34, -102, 63, 17, .83))
def cam(t): u = 1 - ease(t / .26); k = t / 2.17; a = math.radians(44 * u); aim((0, -.34 + .16 * k, 1.42), (-1.9 * math.sin(a), -.34 + 1.9 * math.cos(a), 1.23 + .01 * k), 60 + 5 * k, 1.85, 7)
def draw(t):
    floor(); back('wall', 3.7); side(-1, 2.5); m = talk(T0 + t)['open']; put('ds', lambda F: desk(F, 260, 66, 78), 0, 1.45, 0, -90); O = {}
    for x, y, w, p in ((-1.25, 3.1, 'teen', .2),): stander(t, w, x, y, -70, p=p)
    turn = -34 * snap(t, .30) + 70 * snap(t, .72) - 36 * snap(t, 1.12); hat = snap(t, JOB - .04, .10)
    def h(F):
        o = hero(F, .56, open=m, st=.05, head=(turn, 2 - 6 * m + 9 * hat * (1 - snap(t, 1.6, .16)), 10 * snap(t, .72) * (1 - snap(t, 1.12)) - 9 * snap(t, 1.72)), hx=(0, -3 * hat * (1 - snap(t, 1.6, .16))), puff=1.02 + .02 * wave(t, .8), lid=.36 - .26 * snap(t, .30) + .30 * snap(t, 1.62) + .9 * blink(t, .72, 1.5))
        wet(F, o, t + 2, 12); puddle(F, 17); O['M'] = o['head'] @ Tr(-.18, 0, .74) @ Ry(-7) @ Sc(1 / 7.4)
        if t >= JOB: partyhat(F, O['M'])
    put('hero', h, *H, -90); top = wpt(ap(O['M'], (0, 0, 0)), *H, -90)
    for who, x, y, z, yaw, hip, ln, p in CREW:
        b = wave(t, 1.3, p); c = abs(wave(t, 2.1, p)); hat_ = who == 'water'; hz = hip + 32 + 1.5 * b; hd = [(37, 1.4 + 9 * c, hz), (37, -1.4 - 9 * c, hz)]; pm = [(0, -1, .1), (0, 1, .1)]; ex = None
        if hat_:                                                             # she carries the hat over his head and sets it down
            up = lerp3((.13, 1.56, 1.46), (.01, 1.47, 1.43), snap(t, 1.0, .26)); g = lerp3(up, top, snap(t, JOB - .12, .12)); g = lerp3(g, (.24, 1.66, 1.30), snap(t, JOB + .16, .24)); q = loc(g, x, y, z, yaw); hd = [None, q + [2, 0, 5]]; hd[0] = (30, 14, hz); pm = [(-.3, -.8, .3), (-.2, .9, -.3)]
        def f(F): o = person(F, who, **(dict(hip=(0, 1.5 * b, hip + 1.2 * b), lean=ln + 2 * b, head=(7 * wave(t, .45, p), 6 - ln * .6 + 3 * b, 7 * wave(t, .6, p + .2)), hands=hd, palm=pm, grip=(.12, .12) if not hat_ else (.3, .55), smile=1, brow=.5, lid=.04 + .9 * blink((t + p) % 1.9, .9), st=.3) | dress(who))); extra(F, who, o); grin(F, o['head'], who)
        put(who, f, x, y, z, yaw)
        if hat_ and t < JOB: put('hat', lambda F: partyhat(F, Tr(0, 0, 0)), *g, 0)
if __name__ == '__main__': import world as W; W.run(2, draw, cam, fill=(1.6, -32, 26))
