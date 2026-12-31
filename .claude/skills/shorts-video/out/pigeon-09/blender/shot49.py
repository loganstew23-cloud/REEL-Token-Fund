"""49: I said, "Baby." (T0 73.33). THE LOOP: hero on the restaurant table, phone at his ear, soft voice on 'baby' (.65). Behind him the hawk lady plumps down on her chair again, sniffs him, ties on the bib, fetches knife and fork; he lets the phone drop out of the picture and turns to us. The last frame (t = E) is exactly shot01 at t = 0: same camera, office, hawk, hero"""
from kit_r6 import *; import shot01 as S
T0 = 73.3333; E = 43 / 24                                                    # time of the last frame
END = dict(hands=((36, 36, 108), (32, -48, 122)), head=(-9, 13, 0), gaze=(-.2, -.7), brow=-.7, lid=.12, pup=.34, open=.22, x=.20, y=2.82, s=1.12)      # = shot01.her(0)
def cam(t):
    k = ease((t - .55) / (E - .55)); tt = min(0, t - E)
    if t >= E - 1e-6: return S.look_cam(0)
    k0 = 0; mixv = lambda a, b: tuple(p + (q - p) * k for p, q in zip(a, b)); aim(mixv((-.02 + .02 * t, .52, 1.27), (.05, .30, 1.28)), mixv((-.075 + .02 * t, 2.2, 1.205), (.03, 2.2, 1.245)), 76 + (57 - 76) * k, 1.42 + (1.75 - 1.42) * k, 9)
def lady49(t):
    tt = t - E
    if t >= E - 1e-6: return S.her(0)
    sit = ease(t / .40); b = boing(t, .38, 3.2, 6); sn = ease((t - .46) / .12) * (1 - ease((t - .74) / .12)); nod = sn * math.sin(2 * math.pi * 7 * t); tie = ease((t - .70) / .14) * (1 - ease((t - 1.06) / .12)); on = t > .90; tug = bump(t, .92, .06, .16)
    neck = lambda q: (-8, 17 * q, 124); low = lambda q: (13, 33 * q, 50); rest = lambda q: (26, 25 * q, 74)
    hands = []
    for i, q in enumerate((1, -1)): d = .05 * i; hands.append(key(t - d, (.55, rest(q)), (.80, neck(q)), (.96, neck(q)), (1.18, low(q)), (1.26, low(q)), (1.62 - d, END['hands'][i])))
    got = t > 1.24; u = ease((t - 1.15) / .5); L = lambda a, b_: a + (b_ - a) * u
    k = dict(hands=tuple(hands), tool=((.1, -.25, 1), (.1, .25, 1)), hip=(0, 0, 50 + 26 * (1 - sit) - 3 * b + .5 * wave(tt, .4)), lean=0 + 10 * (1 - sit) * 1 + 7 * sn, head=(L(2, -9) + 14 * (1 - sit) + 5 * tie * wave(t, 3) + 4 * wave(tt, .5) * u, L(9, 13) - 15 * sn + 5 * nod + 9 * tie, L(0, 0) + 4 * wave(tt, .4) * u + 6 * tug), gaze=(L(-.2, -.2), L(-.5, -.7)), brow=round(L(.2, -.7) * 4) / 4, lid=max(L(.26, .12), .97 * sn * (t > .5) * .9), pup=L(.55, .34), open=L(.05, .22) + .16 * wave(tt, .9) * u, crest=.6 * tug)
    def g(F, o):
        if on: bib(F, o)
        if got: knife(F, o['face'][0] @ Tr(0, 0, 9), 1.5); fork_(F, o['face'][1] @ Tr(0, 0, 15), 1.7)
    return lady(t if t < .4 else tt, x=END['x'] + .10 * (1 - sit), y=END['y'] + .10 * (1 - sit), s=END['s'], f=g, **k)
TD = 1.08                                                                    # he lets go of the phone
def hero49(t):
    if t >= E - 1e-6: put('hero', lambda F: bowtie(F, hero(F, .5, **S.bird(0, 0))), *S.HERO, -84); return
    m = talk(T0 + t)['open'] if t < 1.25 else 0; m *= .72; u = snap(t, 1.20, .13); let = ease((t - TD - .02) / .22); soft = ease((t - .55) / .18) * (1 - ease((t - 1.02) / .12)); br = math.sin(math.pi * clamp((t - 1.38) / (E - 1.38))) ** 2
    lp = lambda a, b: a + (b - a) * u; hd = (lp(15 - 34 * snap(t, .24) + 26 * snap(t, .50), 2), lp(1 + 5 * soft - 5 * m, 2), lp(9 + 7 * soft, 0)); hx = (lp(1.5 * m, 0), lp(-2.0 - 1.5 * soft, 0) + .8 * br)
    def arm(o):
        a = holdear(-1)(o); q = A3(a['to']); f = A3((-3, -24, -8)); mid = A3((18, -40, 16)); w = let; p = q * (1 - w) ** 2 + mid * 2 * w * (1 - w) + f * w * w; d = A3(a['dirn']) * (1 - w) + A3((-.9, 0, -.4)) * w + A3((.2, -.9, 0)) * 2 * w * (1 - w); return a | dict(to=tuple(p), dirn=tuple(unit(d)), long=1 - .5 * w, n=4)
    def g(F):
        o = bird(F, arms=(None, arm if t < TD + .24 else None), pitch=lp(1 + 3 * soft, -3), head=hd, hx=hx, lid=max(lp(.30 + .24 * soft, .36), .95 * blink(t, .33, 1.24)), open=m, st=.045, puff=1 + .03 * m + .045 * br, tail=5 * soft, gaze=(lp(-.5 * snap(t, .24) * (1 - snap(t, .50)), 0), 0)); t < TD and earfone(F, o, -1); g.o = o; return o
    put('hero', g, *S.HERO, -84)
def phonefall(t):
    """thrown away over the table edge, tumbles out of the picture"""
    if t < TD or t > TD + .75: return
    if not hasattr(phonefall, 'M'):
        F = Fig(); m = 0; o = bird(F, head=(7, 1, 9), hx=(0, -2), pitch=1, lid=.36, st=.09); phonefall.M = wm(*S.HERO, -84) @ earM(o['head'], -1) @ Sc(.9 / 7.75)
    u = t - TD; M = phonefall.M; p = M[:3, 3] + A3((-.15 * u, -.85 * u, .60 * u - 4.9 * u * u)); R = M.copy(); R[:3, 3] = 0; D = Tr(*p) @ Rx(-250 * u) @ Ry(140 * u) @ R; put('phone', lambda F: fone(F, D), 0, 0, 0, 0, k=1.0)
def draw(t):
    tt = min(0, t - E); S.office(tt); lady49(t); hero49(t); phonefall(t)
if __name__ == '__main__': W.run(49, draw, cam)
