"""02: and today this motherfucker wiped his face (T0 2.58). The stone eyes pop open, the stone hand wipes, brown skin shows"""
from kit_r1 import *
T0 = 2.58
def cam(t): k = ease(t / 2.25); aim((.24 - .12 * k, .42 + .04 * k, 1.70), (.015, 2.2, 1.845 + .012 * k), 112 + 5 * k, 1.62, 7)
def bg(t):
    put('lamp', lamp_post, -.80, 5.2, 0, 0); stroll(t, 'jogger', 1.7, 6.4, 172, 1.5, p=.1); stander(t, 'gran', .95, 6.0, 120); stroll(t, 'tourist', -1.0, 7.4, 20, .7, name='tourist'); birds(t, .3, 5.5, 4)
def draw(t):
    bg(t); base(*MAN[:2], 0, MAN[3])
    pop1, pop2 = snap(t, .24, .10), snap(t, .46, .08); lid = 1 - .42 * pop1 - .58 * pop2; mad = snap(t, .86, .14); up = snap(t, 1.98, .12); w = ease((t - 1.38) / .16); w2 = ease((t - 1.58) / .20)
    lid = max(lid, .85 * blink(t, .72), .75 * ease((t - 1.36) / .08) * (1 - ease((t - 1.80) / .10)), .22 * mad * (1 - up)); breath = .25 * wave(t, .45)
    head = (3 * snap(t, .46) - 5 * w * (1 - up) + 9 * w2 * (1 - up), -1.5 * snap(t, .46) + 3 * mad * (1 - up) - 4 * up, -4 * w * (1 - w2) + 5 * w2 * (1 - up)); hip = (0, 0, 62.5 + breath); H = hmat(hip, 1, 0, head)
    rest = A3((19, -4, 98)); P = track(t, (.90, rest), (1.18, (31, -17, 122)), (1.36, ap(H, (10.6, -1.8, 5.8))), (1.42, ap(H, (10.4, -1.6, 5.6))), (1.60, ap(H, (10.6, 2.6, 2.6))), (1.80, ap(H, (11.2, 4.6, -4.0))), (2.05, (33, -14, 112)), (2.3, (30, -20, 108)))
    look = A3((0, -.1)) + A3((-.05, .95)) * pop2 * (1 - mad) + A3((-.1, -.15)) * mad * (1 - up) + A3((0, 1.05)) * up; got = {}
    def f(F):
        o = statue(F, t, st=.2, hip=hip, head=head, lid=lid, brow=1.0 * pop2 * (1 - mad) - .7 * mad * (1 - up) + .8 * up, gaze=tuple(look), smile=-.3 * mad * (1 - up), hands=((3, 23, 72), tuple(P)), palm=((0, -1, .2), (-1, .1 - .1 * snap(t, .9, .4), .001)), elbow=((-.3, 1, 0), (.25, -1, -.55)), grip=(.5, .35 - .2 * snap(t, 1.0, .3)), wipe=grown(w, w2))
        splat(F, o['head'], head_field(WHO['stoneman']), (8.2, -1.0 + 1.5 * w, 5.6), r=2.3, k=1 - ease((t - 1.42) / .14), drip=1.2)
        if w > .1: a = o['wrist'][1]; b = o['hold'][1]; F.blob(b + unit(b - a) * .5, (1.4, 3.2, 3.6), '#f6f4ec', 2, .10)
        crumbs(F, t, .26, ap(H, (9, 3, 1)), 6, 2); crumbs(F, t, .48, ap(H, (9, -3, 1)), 6, 3); crumbs(F, t, .92, (17, -8, 104), 9, 5); crumbs(F, t, 1.62, ap(H, (9, 4, 0)), 9, 6); got['p'] = on_head(o, 1.0, 12.9)
    put('man', f, *MAN); p = wpt(got['p'], *MAN); hop = sum(math.sin(math.pi * clamp((t - a) / .20)) * h for a, h in ((.47, 7), (1.40, 9), (1.60, 5))); s = snap(t, 1.42) * 5
    dn = snap(t, .56) * (1 - snap(t, 1.28)) + snap(t, 2.02)
    put('hero', lambda F: hero(F, .5, pitch=-4 + 30 * dn + 1.2 * wave(t + 2.58, 1.1), head=(-32 + 22 * dn, 4 + 40 * dn, 14 * snap(t, .92) * dn), hx=(4 * dn, -26 * dn), feet=((-3 + s, 6, 0), (6 - s, -6, 0)), lid=.36 - .3 * dn + .3 * blink(t, 1.1), st=.055, open=talk(T0 + t)['open'], tail=14 * dn - 10 * hop / 9), p[0], p[1], p[2] - .012 + hop * .005, -58)
if __name__ == '__main__': import world as W; W.run(2, draw, cam)
