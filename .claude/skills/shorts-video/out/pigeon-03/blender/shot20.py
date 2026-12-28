"""20: I sat on his shoe. He said, good boy"""
import world as W; from world import *; from kit_r5 import *
T0 = 48.9167; O = (-.02, 1.98, 0); BW = -128; PY = 74                      # man: place, yaw; the bird's yaw against the man
def draw(t):
    tk = talk(T0 + t) if t < 1.85 else dict(open=0)
    j = clamp(t / .30); sit = ease((t - .46) / .36); a, b = (74, 40), (48, 12); q = L3(a, b, ease(j)); h = SHOE * ease(j * 1.4) + 17 * math.sin(math.pi * j); wg = math.sin(2 * math.pi * 5 * t) * (.42 < t < .95)
    st_ = clamp((t - 1.62) / .3) * (.5 - .5 * math.cos(2 * math.pi * 1.25 * (t - 1.62))) if t > 1.62 else 0                            # the stroke: 0 at the brow .. 1 at the back of the head
    hd = (6 - 24 * snap(t, .98) + 16 * snap(t, 1.86), -2 - 14 * snap(t, .98) + 7 * snap(t, 1.62) + 5 * st_ - 4 * tk['open'], 7 * wg)
    put('hero', lambda F: hen(F, sit, head=hd, wings=(38 + 30 * math.sin(8 * math.pi * j),) * 2 if j < 1 else None, roll=5 * wg, lid=clamp(.36 + .30 * ease((t - 1.7) / .4) * (1 - .35 * st_) + .9 * blink(t, .99), 0, 1), tail=6 * wg, st=.045, **tk), *wpos(O, BW, (q[0], q[1], h)), BW + PY + 30 * (1 - ease(j)))
    k = ease((t - .30) / 1.15); see = snap(t, .22, .18); m = goodboy(t); r = ease((t - .95) / .62)
    hR = L3((26, -24, 58), (50 - 1 * st_, 20 - 6 * st_, 55.5 - 1.0 * st_), r); hR = (hR[0], hR[1], hR[2] + 9 * math.sin(math.pi * r)); hL = (24 - 2 * k, 35 + 3 * k, 60 - 3 * k + .6 * wave(t, .7))
    def man(F):
        bench(F); person(F, 'oldman', hip=(-9, 0, 53), lean=16 + 42 * k + .8 * wave(t, .4), twist=14 * k, feet=((42, 11, 0, 0), (12, -15, 0, 0)), hands=(hL, hR), grip=(.7, (.12, .55, .7, .8, .6) if r > .25 else .6), palm=((-.1, -1, .2), (0, 0, -1)), head=(6 + 14 * k, 14 + 14 * see - 6 * k + 3 * max(0, wave(t, .9)) * k, 5 * k), st=.22, brow=.8 * see * (1 - k), lid=.06 + .16 * k + .85 * blink(t, .55, 1.5), gaze=(.1, -.3 - .5 * k), **m)
        bread(F, Tr(hL[0] + .5, hL[1] - 1.5, hL[2] + 3) @ Rz(75) @ Ry(-35) @ Sc(1.2))
        F.tube([(4, -30, 44), (10, -44, 44), (0, -56, 44), (16, -60, 44), (21.5, -58, 42), (23, -57, 20), (26, -58, 1.5), (44, -62, 1.5)], .9, '#2f6fe0', 6); ring(F, (50, -63, 1.6), 6.5, 1.3, '#e0342e', 'z')
    put('bench', man, *O, BW); glow('gold', wpos(O, BW, (92, 30, 92)), 7)
    sniffers(t + 2, .95, 5.4, 60); boss_stroller(t, -2.6, 8.4, 0, .5)
    put('shiba', lambda F: dog(F, 'shiba', dogpose('shiba', 'sit'), wag=wave(t, 2.2), open=.3, head=(35 * wave(t, .4), 0, 8), st=.45), 1.15, 7.6, 0, -120)
def cam(t): k = ease(t / 2.0); aim((-.05 - .05 * k, -.30 + .14 * k, .52), (-.02 + .0 * k, 1.6, .49 - .04 * k), 51 + 9 * k, 1.75, 6)
if __name__ == '__main__': W.run(20, draw, cam, props=lambda: glow('gold', (0, 0, 1), 0))
