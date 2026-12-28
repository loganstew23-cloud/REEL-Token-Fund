"""07 I sat on the fence (.1-.9) to see who (1.0-1.4) really running this place (1.5-2.6)"""
import world as W; from world import *; from kit_r2 import *; T0 = 12.92
H = 62; TOP = (H * .92 + 3.2) / 100; TL = .62                              # rail top, touch down time
def draw(t):
    put('fence', lambda F: fence(F, 400, H), .27, 1.62, 0, 90)
    a = clamp(t / TL); e = 1 - (1 - a) ** 2; land = snap(t, TL, .1); fold = ease((t - TL - .05) / .2); dip = 3.2 * land * math.exp(-max(0, t - TL) * 7) * math.cos(max(0, t - TL) * 16)
    x, y, z = -.33 + .35 * e, 1.52 + .10 * e, TOP + .30 * (1 - e) + .03 * math.sin(math.pi * a); w = flap(t, 3.6, 66, -20)[0] * (1 - fold) + 62 * fold
    turn = 25 * (1 - land) - 62 * snap(t, .98) + 108 * snap(t, 1.36) - 98 * snap(t, 1.82) + 30 * snap(t, 2.3); b = wave(t, .8)
    ft = ((2, 7, 0), (2, -7, 0)) if t >= TL else ((6 + 3 * a, 7, 5 * (1 - a)), (4 + 3 * a, -7, 7 * (1 - a)))
    if t < TL: ft = tuple((p[0] * (1 - a) + 2 * a, p[1], p[2]) for p in ft)
    put('hero', lambda F: pigeon(F, .5, pitch=-20 * (1 - ease((t - TL + .1) / .25)) + .8 * b, z=-dip, wings=(w, w) if fold < .97 else None, feet=ft, hx=(6 * snap(t, 1.36) - 5 * snap(t, 1.82) + 5 * snap(t, 2.3), -dip * .5 + .5 * b), head=(turn, 6 * snap(t, .98) - 8 * snap(t, 1.36) + 6 * snap(t, 1.82) - 4 * talk(T0 + t)['open'], 9 * snap(t, 1.36) - 9 * snap(t, 1.82)), lid=.30 + .16 * snap(t, 1.36) - .06 * snap(t, 1.82) + .85 * blink(t, .72, 1.86), st=.05, **talk(T0 + t)), x, y, z, -62)
    lady(t, 1.55, 6.9, 200); spotty(t, .72, 5.6, 25); bull(t, -.62, 5.6, -50)
    fluffy(t, -3.0, 9.0, 4, v=1.6, k=.8); butterfly(t, -1.75 + 1.6 * t, 8.6, 1.35 + .15 * wave(t, .9), 10, 1.6); boss_stroller(t, 3.2, 10.6, 180, .6); man_bench(t, -1.95, 7.4, -62)
def cam(t): k = ease(t / 2.83); aim((-.02 + .06 * k, -.28 + .12 * k, 1.12 - .06 * k), (-.02 + .06 * k, 1.62, .80 + .025 * k), 80 + 26 * k, 1.85, 5)
if __name__ == '__main__': W.run(7, draw, cam)
