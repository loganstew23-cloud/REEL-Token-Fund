"""19: She said, "you look delicious" (T0 26.92). The hawk at home on her couch, napkin already on, fork ready, pots jump behind her; she says it into the phone (beak .74 to 1.75), pupils blow up on 'delicious' (1.18), tongue goes round the beak at the end"""
from kit_r3 import *
T0 = 26.92
def cam(t): u = ease(t / 2); aim((.20 - .14 * u, .05 + .12 * u, 1.38), (.05, 2.4, 1.28 + .07 * u), 76 + 11 * u, 2.05, 7)
def lick(F, o, t):
    """fat tongue sweeps from one side of the beak over the tip to the other"""
    u = (t - 1.60) / .40
    if u <= 0: return
    H = o['head']; a = math.radians(-108 + 216 * ease(u)); l = math.sin(math.pi * min(1, .12 + .80 * u)) ** .5; S_, C_ = math.sin(a), math.cos(a)
    base = A3((1.02, .08 * S_, -.40)); tip = A3((1.42 + .42 * C_, .62 * S_, -.62 - .10 * C_ + .34 * abs(S_))); m1 = base * .55 + tip * .45 + (.10, .10 * S_, -.13); P = [base, base + (m1 - base) * l, base + (tip - base) * l * .8 + (0, 0, -.09), base + (tip - base) * l + (.05 * C_, .06 * S_, .13 * l)]
    F.tube([(.80, 0, -.32)] + P, (.17, .19, .19, .16, .08), '#f0647e', 10, .50, H, side=(-.3, 0, 1), lump=.01, mat='wet')
def draw(t):
    kitchen(t, sx=-.60, sz=.27); put('couch', lambda F: couch(F, 150, '#1f7a74'), 0, 2.62, 0, -90)
    say = talk(T0 + t)['open'] if .72 < t < 1.78 else 0; look = snap(t, 1.10, .14) - snap(t, 1.62, .14); de = snap(t, 1.14, .12); nod = 5 * wave(t, 2.2) * (say > .05)
    up = ease(t / .45)
    def f(F, o):
        bib(F, o); fone(F, o['face'][0] @ Tr(1, 0, 11) @ Rz(-158) @ Ry(-6), 1.75, pic='hero', glow=0); fork_(F, o['face'][1] @ Tr(0, 0, 14), 1.6); lick(F, o, t)
    lady(t, y=2.60, x=0, f=f, st=.045, legs=1, feet=((44, 16, 0), (46, -13, 0)), lean=5 * look, hip=(0, 0, 51 + .6 * wave(t, .5)), hands=((42, 34, 92 + 27 * up + 1.2 * wave(t, .7)), (43, -24, 97 + 5 * wave(t, 1.3))), tool=((-.12, .12, 1), (.05, -.30 + .15 * wave(t, 1.3), 1)),
         head=(27 - 24 * de + 2 * wave(t, .6), 7 + nod - 3 * de, 5 - 10 * de), gaze=(.5 - .5 * de, -.05), lid=max(.24 - .16 * de, .97 * blink(t, .42)), pup=.34 + .30 * de, brow=.25 + .3 * de, open=max(min(1, 1.35 * say), .55 * snap(t, 1.56, .1)), crest=.5 * de)
if __name__ == '__main__': import world as W; W.run(19, draw, cam)
