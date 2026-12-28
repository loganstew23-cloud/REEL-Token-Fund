"""19: So I found me a human. Old dude on a bench had bread"""
import world as W; from world import *; from kit_r5 import *
T0 = 45.1667; BX, BY, BW = .46, 2.72, -104
def px(t): u = min(t, 2.95); return .27 * u - .02 * math.sin(2 * math.pi * u / 2.95) / 6             # metres he has walked; the bread stops him dead
def draw(t):
    d = px(t); yw = 70; look = 1 - snap(t, 1.42); back = snap(t, .10) * look; r = math.radians(yw); tk = talk(T0 + t); wow = snap(t, 2.95); b = birdwalk(d / birdstride() + .1); b['hx'] = (b['hx'][0] * (1 - wow) + 4 * wow, b['hx'][1] * (1 - wow) + 7 * wow)
    x, y = -.20 + d * math.cos(r), 1.02 + d * math.sin(r)
    put('hero', lambda F: pigeon(F, .5, head=(-112 * back - 22 * (1 - look) * (1 - snap(t, 2.05)) + 16 * snap(t, 2.05) - 16 * wow, 3 - 4 * tk['open'] - 8 * (1 - back) - 8 * wow, 4 * back), lid=.36 + .8 * blink(t, .62, 1.42, 2.5), tuft=wow, tail=4 * wave(t, 1.3), puff=1 + .03 * wave(t, .9), **b, **tk), x, y, 0, yw)
    u = ease((t - 2.6) / .45); hb = L3((31, 17, 75 + .8 * wave(t, .4)), (24, 35, 101 + 1.0 * wave(t, .8)), u)
    def man(F):
        bench(F); person(F, 'oldman', hip=(-9, 0, 53), lean=9 + .8 * wave(t, .35), feet=((36, 11, 0, 0), (31, -13, 0, -9 * max(0, wave(t, 1.3)))), hands=(hb, (25, -20, 60)), grip=(.62, .85), palm=((-.3, -1, .1), None), head=(-2 + 22 * u - 5 * wave(t, .16), 13 - 12 * u + 2 * wave(t, .4), -4 * u), st=.25, smile=.75 + .25 * u, brow=.35 * u, lid=.10 + .85 * blink(t, .9, 2.35), gaze=(.6 * u, .1 * u))
        bread(F, Tr(hb[0] + .5, hb[1] - 1.5, hb[2] + 4) @ Rz(80) @ Ry(-62 - 18 * u + 7 * wave(t, .8) * u) @ Sc(1.25)); leash_heap(F, (25, -20, 58), (36, -38))
    put('bench', man, BX, BY, 0, BW); glow('gold', wpos((BX, BY, 0), BW, (58 + 4 * u, 6 + 34 * u, 112)), 5 + 13 * u * (.85 + .15 * wave(t, 2.2)))
    sniffers(t + 1, -1.05, 5.6, 150); boss_stroller(t, -.7, 8.6, 0, .55)
    put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(t, 2), open=.35 + .1 * wave(t, 2.6), head=(30 + 18 * wave(t, .35), 0, 0), collar='#2f6fe0', st=.4), 1.75, 6.2, 0, -120)
    a = wave(t, .45); put('lady', lambda F: (person(F, 'lady', twist=10 * a, hands=((32, 28, 132 + 14 * a), None), palm=((0, 0, 1), None), grip=(.5, .4), head=(0, 4, 0), smile=.6, st=.45), ball(F, (34, 28, 140 + 14 * a))), 2.85, 9.0, 0, 200)
def cam(t): k = ease(t / 3.3); aim((-.30 + .06 * k, -.40 + .10 * k, .70 + .06 * k), (-.02 + .34 * k, 2.3, .62 + .14 * k), 56 + 21 * k, 1.5 + 1.5 * snap(t, 1.4, .4), 5)
if __name__ == '__main__': W.run(19, draw, cam, props=lambda: glow('gold', (0, 0, 1), 0))
