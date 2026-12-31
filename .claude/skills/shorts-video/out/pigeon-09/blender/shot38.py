"""38: she ran out crying (T0 56.17). We stand at the door: she storms past us, wings over her eyes, two fountains of tears, the bib rips off, on 'crying' (.61) the tablecloth, caught on her dress, whips off the table under the hero (he and his plate stay where they are); her chair falls"""
from world import *; from kit_r5 import *
T0 = 56.1667; TB = (-.20, 2.75); HP = (-.30, 2.62, TOP); LS = 1.08; PULL = .60
def way(t): return .05 * ease(t / .15) + .95 * clamp((t - .05) / 1.2) ** 1.25
def spot(t): k = way(t); return A3((.40 + .09 * math.sin(k * 2.6) - .04 * k, 2.95 - 1.62 * k, 0))
def draw(t):
    m = talk(T0 + t)['open']; x, y, _ = spot(t); st = 13; dist = 1.66 * way(t); ph = dist / (stride(st) / 100) + .1; q = walk(ph, st, 6, 13); bob = 3.2 * abs(math.sin(2 * math.pi * ph)); yw = -96 + 5 * math.sin(2 * math.pi * ph); at = (x, y, 0)
    guests(t, ((-1.35, 4.7, 2),), st=.5, open=.12, brow=1); courier(t, .10, 5.2, .0, bag=1)
    put('runner', lambda F: (bx(F, (0, 0, .4), (170, 620, .8), '#1d4a3c'), [bx(F, (75 * q_, 0, .75), (5, 610, .5), GOLD) for q_ in (1, -1)]), .22, 2.75)
    # chair falls on its back
    c = track(t, (0, 4), (.06, 8), (.38, 92), (.46, 82), (.54, 92), (2, 92)); put('lchair', lambda F: (setattr(F, 'M', Tr(0, 21, .5) @ Rx(-c) @ Tr(0, -21, 0)), rchair(F, k=1.0, high=104)), .80, 3.02, 0, -100)
    off = t >= PULL; jolt = damp(t - PULL - .02, 7, 5)
    def tb(F):
        bare(F) if off else rtable(F, 56); w = 5 * jolt; glass(F, (0, 0, 0), 1, M=Tr(-10, -30, 78 + .1) @ Rx(12 * jolt) @ Ry(9 * jolt)); u = max(0, t - PULL - .03)
        a = min(90, 900 * u * u + 60 * u); candle(F, (14, 30, 78), t, 0, 12) if u == 0 else F.tube([ap(Tr(14, 30 + 30 * min(u, .5), 79.7) @ Rx(-a), p_) for p_ in ((0, 0, 0), (0, 0, 12))], 1.7, '#fbf3df', 8, seed=2)
    put('table', tb, *TB, 0, -90); lift = .024 * ease((t - PULL + .06) / .06) * (1 - ease((t - PULL - .27) / .08)); spin = 40 * ease((t - PULL) / .5); put('plate', lambda F: (setattr(F, 'M', Rz(-spin) @ Rx(3 * jolt)), salad(F, 25)), HP[0], HP[1] + .02, TOP + lift)
    look = math.degrees(math.atan2(y - HP[1] - .02, x - HP[0])); look = clamp(look + 82, -20, 62)
    def g(F):
        hop = 6 * abs(math.sin(math.pi * clamp((t - PULL) / .16))) * (0 < t - PULL < .16); b = pigeon(F, .5, legs=True, z=hop, pitch=-3 - 5 * m + 6 * jolt, roll=7 * jolt, head=(look * snap(t, .10) * (1 - .35 * snap(t, .62)) , 3 - 7 * m, 4 * jolt), wings=(30 * jolt + 8, 8 - 30 * jolt) if 0 < t - PULL < .5 else None, lid=.24 - .16 * snap(t, .12) + .85 * blink(t, .52), open=m, tuft=.3 + .5 * abs(jolt), st=.05); bowtie(F, b)
    put('hero', g, HP[0], HP[1], TOP + .012 + lift, -82)
    OUT = []
    def w(F):
        sob = wave(t, 4.2); hp, ln, tw, ro = (0, 1.5 * math.sin(2 * math.pi * ph), 57 + bob), 15 + 2 * sob, 5 * math.sin(2 * math.pi * ph), 3 * math.sin(2 * math.pi * ph); yaw_, pi_ = 5 * wave(t, 1.7), 4 * sob; hd = shield(hp, ln, tw, ro, (yaw_, pi_), sob); o = hawk(F, LS, hip=hp, lean=ln, twist=tw, roll=ro, feet=tuple((f[0], f[1], f[2]) for f in q['feet']), st=.05, hands=hd, tool=((-.1, -.7, 1), (-.1, .7, 1)), head=(yaw_, pi_, 6 * wave(t, 1.4)), lid=.97, brow=1, open=.32 + .16 * sob, crest=.6 + .3 * sob)
        if t < .30: bib5(F, o)
        return o
    o = put('lady', w, *at, yw); put('jets', lambda F: fountain(F, o['head'], t, k=1.2, v=.82), *at, yw); bpy.data.objects['jets'].visible_shadow = False
    if t >= .30:                                                             # the bib rips off and sails away over the table
        u = t - .30; b0 = Tr(*[v * 100 for v in spot(.30)]) @ Rz(-96) @ o['body']; c0 = A3((x * 0 + spot(.30)[0] * 100, (spot(.30)[1] - .30) * 100, 112)); p = c0 + A3((-62 * u, 34 * u, 125 * u - 95 * u * u)); m_ = Tr(*p) @ Rz(-96 + 120 * u) @ Ry(-150 * u) @ Rx(40 * math.sin(6 * u)) @ Tr(-26, 0, -42)
        put('bib', lambda F: (bib5(F, dict(body=m_)), [F.P.pop(1) for _ in range(2)]), 0, 0)
    # the cloth: a corner is caught on the back of her dress
    back = glo(ap(o['body'], (-6, -27, 12)), at, yw); edge = A3((TB[0] + .50, TB[1] - .12, TOP - .01)); T = ease((t - PULL) / .30)
    if t > .18 and not off:
        k = ease((t - .18) / .42); mid = (back + edge) / 2 - [0, 0, .20 * (1 - k)]; put('corner', lambda F: sheet(F, [edge - [.10, 0, -.012], edge + [.02, 0, .01], mid, back], (.62, .55, .30, .10), 2.0 * (1 - .6 * k), 4), 0, 0)
    if off:
        far = A3((TB[0] - .42, TB[1] + .05, TOP + .03)); L_ = 1.25; dr = back + A3((-.62, L_ * .62, 0)); dr[2] = .62 + .13 * math.sin(9 * t); u = t - PULL; tail = far * (1 - T) + dr * T; tail[2] = max(.05, tail[2] + .14 * math.sin(math.pi * T)); mid = (back * .5 + tail * .5); mid[2] = mid[2] - .10 * T + .10 * (1 - T); q2 = back * .78 + tail * .22; q3 = back * .22 + tail * .78; q3[2] += .10 * T * math.sin(9 * t + 1.2) + .07 * math.sin(math.pi * T)
        put('cloth', lambda F: sheet(F, [back, q2, mid, q3, tail], (.10, .34, .66, .90, .84), 5.0, 4, t=t, over=(*TB, .54, TOP) if T < .95 else None), 0, 0)
def cam(t): k = t / 1.25; aim((-.06, -.05 - .05 * k, 1.32), (.08 + .11 * k, 2.4, 1.20), 44, 2.0, 11)
if __name__ == '__main__': import world as W; W.run(38, draw, cam)
