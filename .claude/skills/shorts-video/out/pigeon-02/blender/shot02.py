"""02: And they TIP (.5) his ass"""
import world as W; from world import *; from kit_p1 import *; from kit_q4 import burst
H, HX, HY = 1.76, CHAIR[0] - .06, CHAIR[1] + .02; BX, BY = 1.36, CHAIR[1] + .16
TIP = .50; PALM = (.90, 1.20)
def draw(t):
    s = ease((t - .34) / .16); hit = pop(t, TIP, .05, .02, .22); up = math.sin(math.pi * min(1, max(0, t / .34))) * .03; gone = t >= TIP
    fl = [ease((t - a) / .20) for a in (.84, 1.12)]; tap = sum(pop(t, a + .20, .04, .02, .12) for a in (.84, 1.12))
    dip = -.05 * hit - .018 * tap; hx, hz = PALM[0], PALM[1] + dip
    # his hand: fan held high by the ear -> slap down -> two flicks on top -> stays open over the bills
    b = ease((t - TIP - .10) / .2); fk = sum(pop(t, a - .08, .08, .02, .16) for a in (.84, 1.12)); px, pz = .80 * (1 - s) + (hx - .05) * s, (1.62 + up) * (1 - s) + (hz + .05) * s; px -= .06 * b + .05 * fk; pz += .16 * b + .05 * fk
    ln, hd = -9 + 7 * s - 2 * b, 4 - 7 * pop(t, TIP, .06, .1, .3) + 3 * wave(t, 1.3); a, e = hand(px, pz, HX, H, ln, sit(H)['bob'])
    pose = {**sit(H), 'lean': ln, 'head': hd}; face = dict(mouth=.42 + .3 * hit + .08 * wave(t, 3), smile=1, brow=1.1, blush=1, lid=blink(t, .25, 1.45), eye=1.08, gaze=(1, -.2 + .5 * s))
    def held(F, M_): fan(F, chain(T(*(M_ @ [0, 2.2, 1])[:2])), 5, 17, -80 + 50 * s); fingers(F, M_, WHO['client']['skin'], 4)
    top = []; person('client', HX, HY, H, key='cl%d' % gone, mid=lambda F, r: (shine(F, r), top.append(F.top), cape(F, r)), extra=None if gone else held, armF=a, elbF=e, wrF=-20 * (1 - s), armB=10, elbB=-40, **pose, **face); q = top[0]; twinkle(HX + q[0] * H / 100, HY - .36, -q[1] * H / 100, .085, t, .10 if t < .6 else 1.22)
    # barber: palm up, takes the slap, slow nod
    bl = 7 + 2 * hit; nod = 9 * pop(t, 1.02, .16, .08, .3); a, e = hand(hx + .03, hz - .02, BX, 1.90, bl, 2, wide=1.2, flip=True)
    barber(BX, BY, flip=True, tool=False, lean=bl, bob=2, head=8 + nod, armF=a, elbF=e, wrF=-30, armB=6, elbB=-22, smile=.6, mouth=.05, brow=.25, lid=.12 + .8 * blink(t, 1.18), gaze=(1, .8), breath=.4 * wave(t, .5), **foot('F', 8, 0, 2), **foot('B', -7, 0, 2))
    if gone:
        F = Fig('cash'); fan(F, T(0, -2.2), 5, 17, -74); fingers(F, T(-1.0, -1.2) @ Rot(-78), WHO['barber']['skin'], 4)
        F.build('cash', (hx - .02, HY - .34, hz + .015), H, tilt=3 * hit)
        for j, (u, a) in enumerate(zip(fl, (.84, 1.12))):
            if u > 0:
                F = Fig('bx%d' % j); bill(F, chain(Rot(-28 + 34 * j + 300 * (1 - u))), j + 2); q = math.sin(math.pi * u) * .13; F.build('bx%d' % j, (px + (hx + .02 + .03 * j - px) * u, HY - .37 - .02 * j, pz + (hz + .10 + .02 * j - pz) * u + q), H)
    burst(hx, HY - .40, hz + .07, 1.5, (t - TIP) / .30, col=('#ffffff', '#ffd23c', '#57c477'))
    pole(-.86, 3.0, 1.75, t)
def cam(t): k = t / 1.67; aim((.42 + .05 * k, -.55 + .10 * k, 1.42), (.72 + .02 * k, 3.4, 1.29), 108, 3.75, 9)
if __name__ == '__main__': W.run(2, draw, cam, props=lambda: shop(sill_=False))
