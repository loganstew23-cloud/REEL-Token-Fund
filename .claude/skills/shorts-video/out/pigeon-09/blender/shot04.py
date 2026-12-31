"""04: She said I don't listen (T0 5.17, 1.42 s). Close at home: Denise screams right into his face (HER beak talks), his feathers fly back, spit; on 'listen' (.71) he slowly turns his head after a butterfly"""
from kit_r1 import *
T0 = 5.17; Z = HZ - .035
def cam(t): k = t / 1.42; aim((.05 - .06 * k, .55 + .05 * k, 3.02), (.02, 2.3, 2.862), 104 + 5 * k, 1.68, 7)
def fly(t):
    """path of the butterfly"""
    u = t / 1.42; return A3((-.02 - .27 * (1 - ease(t / .5)) + .10 * ease((t - .42) / .5) + .10 * ease((t - .85) / .5), 2.10 - .07 * u, 3.175 - .055 * ease((t - .25) / .5) + .025 * ease((t - .95) / .4) + .012 * wave(t, 2.9)))
def draw(t):
    home(nest=0); put('nest', lambda F: twignest(F, r=40), 0, 2.33, HZ - .06, -90)
    m = min(1, talk(T0 + t)['open'] * 1.45) if .02 < t < 1.10 else 0; m = max(m, .5 * snap(t, .03, .08) * (1 - snap(t, .95, .12))); g = ease((t - .04) / .1) * (1 - ease((t - .98) / .16)) * (.55 + .45 * m)
    pk = wave(t, 5.2) * g
    put('denise', lambda F: denise(F, pitch=9 + 5 * g + 2 * pk, open=m, wings=(38 + 26 * pk, 30 - 24 * pk), feet=((-4, 7, 0), (5, -7, 0)), head=(-7 + 2 * pk, -3 + 4 * pk, 5 * wave(t, 2.1)), hx=(4 * g + 2.4 * pk, 2 + pk), lid=.04 + .85 * blink(t, 1.22), gaze=(0, 0), puff=1.10 + .06 * g, st=.045), -.262, 2.33, Z + .045, -17)
    f = ease((t - .62) / .42); b = fly(t); hy = 154 + 84 * f; flut = .10 * abs(wave(t, 7)) * g * (1 - f)
    def hr(F):
        o = hero(F, .5, pitch=-3 - 9 * g, feet=((0, 7, 0), (5, -7, 0)), head=(4 + 50 * f + 6 * snap(t, 1.12) + 1.5 * wave(t, 13) * g * (1 - f), -9 * g + 2 - 19 * f, (-9 * g + 2 * wave(t, 11) * g) * (1 - f) + 5 * f), hx=(-6 * g * (1 - .4 * f), -1), lid=max(.36 + .16 * g * (1 - f) + flut - .22 * f, .9 * blink(t, .60)), gaze=(.25 * f, .1 + .9 * f), open=0, st=.045, puff=1 + .02 * wave(t, .8), tuft=-1.2 * g)
        blown(F, o['head'], t, g * (1 - .25 * f), d=ap(np.linalg.inv(o['head'][:3, :3] @ np.eye(3)) if 0 else np.eye(4), (-1, .5 * f, .22)), l=1.6, n=22)
    put('hero', hr, .245, 2.34, Z, 205)
    def spit(F):
        for i in range(26):
            q = np.random.RandomState(300 + i); t0 = q.uniform(.06, .95); a = t - t0; l = q.uniform(.12, .24)
            if 0 <= a < l: v = q.uniform(.7, 1.4); F.blob((100 * (-.075 + v * a), q.uniform(-1, 1) * 100 * (.02 + .3 * a), 100 * (q.uniform(-.25, .32) * a - 3 * a * a)), (q.uniform(.22, .62),) * 3, '#dff1fb', 1, 0, mat='wet')
    put('spit', spit, 0, 2.27, Z + .425); feathers_(t, .16, (.30, 2.32, Z + .46), n=4, seed=9, v=(1.0, .4, .8), k=.24, fall=.3)
    d = fly(t + .02) - fly(t - .02); put('bfly', lambda F: butterfly(F, 26 + 46 * wave(t, 7.5), 1.0), *b, math.degrees(math.atan2(d[1], d[0] + 1e-9)) - 34, tilt=-38, roll=-14)
if __name__ == '__main__': W.run(4, draw, cam, place='cloud')
