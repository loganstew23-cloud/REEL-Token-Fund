"""26: I said, "Motherfucker, I'm a bird." (T0 51.25, 2.08 s). Close on his face, then the camera jumps back and both wings burst open on 'bird' (1.35)"""
from world import *; from kit_r5 import *
T0 = 51.25; HX, HY = .22, 1.75
def draw(t):
    b = snap(t, 1.33, .13); fl = b * math.sin(26 * (t - 1.4)) * math.exp(-4 * max(0, t - 1.4)); m = talk(T0 + t)['open']; lean = snap(t, .43, .12) * (1 - snap(t, 1.0, .15))
    court(witness=0, desk_=0); put('stand', stand, HX, HY + .27, 0, -90)
    judge(t, up=.9 - .5 * b, lean=14 - 12 * b, hands=((38, 18, 63), (38, -18, 63)), head=(6, 6 - 9 * b, 5 * b), brow=.9 * b - .5, lid=.30 * (1 - b) + .9 * blink(t, 1.75), gaze=(.1, -.3)); shift(('judge', 'bench', 'throne'), -.42)
    stander(t, 'bailiff', .66, 2.7, -110, st=.4, p=.4, head=(8 - 10 * b, 4 - 14 * b, 0), lid=.05)
    def h(F):
        inh = ease((t - 1.12) / .18) * (1 - b); w = (66 * b + 9 * fl - 45 * (1 - b)); wings = (w, w + 2) if t > 1.20 else None
        yaw = 40 * snap(t, .08) * (1 - snap(t, .40)) + 16 * snap(t, .40) * (1 - b); o = hero(F, .54, pitch=-3 - 5 * lean - 12 * b + 5 * inh, z=-3 * inh + 2.5 * b, wings=wings, head=(yaw - 6 * b, 2 - 7 * m + 6 * inh - 4 * b, 7 * snap(t, 1.02) * (1 - b)), hx=(5 * lean, 1.5 * m + 3 * b), puff=1 + .06 * b, lid=.36 - .30 * b + .9 * blink(t, .22, 1.02, 1.85), st=.045, open=m)
    put('hero', h, HX, HY, .935, -82)
    if t > 1.38:
        for i, (x, dx, sp) in enumerate(((.20, .07, .62),)):
            u = t - 1.38 - .1 * i; u = max(0, u); put(f'fe{i}', lambda F: feather(F, (0, 0, 0), 100 + 40 * wave(u, .7), 35 * wave(u, 1.5), .9, '#8f9bb8'), HX + x + dx * math.sin(3.2 * u), HY - .20, 1.72 - sp * u)
def cam(t):
    q = ease((t - 1.28) / .16); k = t / 2.08; aim((.50 - .03 * k, .02 - .20 * q + .03 * k, 1.33 - .14 * q), (HX - .03 + .03 * q, HY, 1.265 + .085 * q), 118 - 47 * q + 3 * k, 1.75, 4)
if __name__ == '__main__': import world as W; W.run(26, draw, cam, fill=(1.7, -32, 26))
