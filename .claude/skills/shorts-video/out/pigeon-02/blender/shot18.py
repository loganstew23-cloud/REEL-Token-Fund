"""18: Every night (.2) he bag up all them feathers (.7-1.7), look both ways (2.4-2.8), and hit the alley (3.2-3.7)"""
import world as W; from world import *
import kit_p4 as K4
CUT = 2.2; PL = {}
def street(t):
    go = max(0, t - 3.12); ph = go * 1.35 + .0; x0 = -.12; walk = ease(go / .12)
    st = {**K4.tiptoe(0), **foot('F', 8, 0, 3), **foot('B', -8, 0, 3), 'bob': 3, 'lean': 1, 'head': 2, 'armB': 24, 'elbB': -40, 'sway': 0}
    tn = 1 - 1.9 * snap(t, 2.36) + 1.9 * snap(t, 2.72); w = K4.tiptoe(ph); p = blend(st, w, walk); peek = pop(t, 2.36, .1, .2, .1) - pop(t, 2.74, .1, .26, .14)
    p['lean'] -= 7 * peek; p['head'] += -4 + 3 * peek; sw = p.pop('sway')
    K4.sackman(x0 + K4.pace(ph) * walk, 3.3, turn=tn, sway=sw + 3 * wave(t, .7) - 5 * peek, eye=1.25, gaze=(1.2, 0), brow=.6, mouth=.05, smile=-.3, breath=wave(t, .8), **p)
BX, BY, HB = -.42, 2.55, K4.HB; MOUTH = (.10, 1.10); PATH = [(0, .50, 1.00), (.22, .50, .90), (.40, .44, 1.22), (.58, .12, 1.36), (.70, .11, 1.16), (.86, .11, 1.30), (1.06, .52, .86), (1.24, .46, 1.18), (1.42, .12, 1.36), (1.55, .11, 1.12), (1.68, .11, 1.22), (1.80, .11, 1.08), (1.95, .11, 1.20), (2.3, .11, 1.20)]
def path(t):
    for (a, x, z), (b, u, w) in zip(PATH, PATH[1:]):
        if t <= b: k = ease((t - a) / (b - a)); return x + (u - x) * k, z + (w - z) * k
    return PATH[-1][1:]
def shop_(t):
    hx, hz = path(t); far = ease((hx - .1) / .4); full = .25 + .35 * snap(t, .66, .1) + .4 * snap(t, 1.5, .1); jolt = pop(t, .66, .08, .04, .2) + pop(t, 1.5, .08, .04, .2) + .7 * pop(t, 1.76, .06, .03, .16)
    ln = 13 + 13 * far + 3 * jolt; bob = 5 + 4 * far; look = pop(t, 1.86, .1, .5, .1); hold = .2 < t < .66 or 1.05 < t < 1.5
    a, e = hand(hx, hz, BX, HB, ln, bob, wide=1.2); b, f = hand(.0, 1.06 - .03 * jolt, BX, HB, ln, bob, wide=1.2, back=True)
    def mid(F, r):
        apron(F, r); m = chain(T((MOUTH[0] - BX) / HB * 100, -(MOUTH[1] - .03 * jolt) / HB * 100), Rot(2 * wave(t, 1.1)), S(1.1 + .05 * jolt, 1.12 - .06 * jolt))
        for j in range(9): curl(F, chain(m, T(-7 + 1.8 * j, 1.5 - 5.0 * full * (1 - abs(j - 4) / 5) - 1), Rot(70 * j)), K4.CURLS[j % 5], r0=3.0, w=.62)
        K4.sack(F, m, full, 1)
    def armful(F, M_):
        for j in range(9): curl(F, chain(M_, T(3.6 * math.cos(j * 2.4) * (.3 + .1 * j), 2.5 + 3.4 * math.sin(j * 2.4) * (.3 + .1 * j)), Rot(50 * j), S(1 if hold else .01)), K4.CURLS[j % 5], r0=2.9, w=.62)
    K4.man('barber', BX, BY, HB, key='bag', turn=1 - 1.9 * look, mid=mid, extra=armful, over=comb_ear, push=4, lean=ln, bob=bob, head=9 - 3 * far - 5 * look, armF=a, elbF=e, armB=b, elbB=f, gaze=(1, .8 - look), smile=.6, brow=.2 + .5 * look, mouth=.05, breath=wave(t, .8), **foot('F', 11, 0, bob), **foot('B', -12, 0, bob))
    K4.heap(.58, BY + .10, 0, HB, 1 - .10 * snap(t, .26, .14) - .12 * snap(t, 1.1, .14), w=25, hh=46)
    for j in range(8):                                                        # curls that hop out of the heap
        t0 = (.24, 1.08)[j % 2] + .02 * j; u = t - t0; s0 = np.random.RandomState(j + 7).uniform(-1, 1, 3)
        if 0 < u < .62: K4.loose(.52 + .34 * s0[0] + .7 * s0[0] * u, BY - .12, .84 + (1.5 + .5 * s0[1]) * u - 4.2 * u * u, 400 * u * s0[2] + 60 * j, n=j)
first = True
def draw(t):
    global first
    if first or t < CUT: PL and PL['shop'].show(PL['street']); shop_(t)
    if first or t >= CUT: PL and not first and PL['street'].show(PL['shop']); street(max(t, CUT))
    first = False
def cam(t):
    if t < CUT: aim((.22, -.6, 1.12 - .02 * t), (.02, 2.5, .97), 71 + 3 * t, 3.15, 7); return
    k = ease((t - 3.1) / 1.0); aim((0, -.6, 1.15), (-.10 + .84 * k, 3.3, 1.20 - .28 * k), 92 - 19 * k, 3.9, 6)
def props():
    A = K4.Place('shop', strength=.36, sun=(.25, 62, -38)); shop(sill_=False, chair_=False); lamp('warm', (-1.5, 1.0, 2.7), (.25, 2.6, .9), 62, .5, (1, .80, .55)); lamp('cool', (1.9, 3.9, 2.3), (.2, 2.6, 1.0), 26, .6, (.55, .68, 1)); A.close(); k = bpy.data.objects['key']; k.data.energy = 7; A.obj.append(k)
    B = K4.Place('street'); K4.no_sign(); lamp('spot', (-1.4, 1.0, 3.4), (.2, 3.3, 1.2), 160, .4, (1, .8, .5)); lamp('rim', (2.0, 5.0, 3.0), (.2, 3.3, 1.2), 160, .5, (.5, .65, 1)); B.close(); PL.update(shop=A, street=B)
if __name__ == '__main__': W.run(18, draw, cam, place='shop', props=props)
