"""25 PUNCHLINE: It's the big (.1-.65) fat (.8) fluffy (1.1-1.4) fucker (1.55-1.9)! He hops on the couch at every word, crash push in; on the last word cheek to cheek: joy and horror"""
from kit_r6 import *
T0 = 58.5
def hop(t): return sum(math.sin(math.pi * clamp((t - a) / d)) * h for a, d, h in ((.02, .34, .07), (.42, .30, .06), (.76, .28, .09), (1.08, .30, .10)))
def draw(t):
    couch_(); h = hop(t); j = ease((t - 1.46) / .14); jy = wave(t, 5) * j; tk = talk(T0 + t)['open']
    p = dogpose('fluffy', 'sit'); p['z'] += 0; p['neck'] = 66 - 14 * j + 160 * h; p['pitch'] -= 60 * h
    put('fluffy', lambda F: dog(F, 'fluffy', p, wag=wave(t, 4.2), head=(6 + 9 * wave(t, .9) * (1 - j) + 8 * j, 5 + 7 * j, -5 + 6 * wave(t, 1.7) * (1 - j) + 12 * j), open=.72 + .28 * j + .1 * wave(t, 5), sway=3.2 * wave(t, 2.6) * (1 - j) + (4.2 + .8 * wave(t, 5)) * j, ear=.2 + 7 * h + .6 * j, lid=-.1, st=.24), -.52 + .08 * j, 1.98 - .06 * j, SEAT + h, -80 + 4 * j)
    up = ease(t / .22); fl = wave(t, 7.5); lk = -62 * snap(t, .28) + 62 * snap(t, .74) - 62 * snap(t, 1.02) + 20 * snap(t, 1.42)
    put('hero', lambda F: pigeon(F, .5, pitch=-22, wings=((52 + 22 * ease((t - .5) / .4) + (26 - 12 * ease((t - .5) / .4)) * fl) * (1 - j) - 62 * j,) * 2, head=(10 + lk, 8 - 8 * tk, -14 * j + 3 * jy), hx=(0, 6 * j), feet=((10, 9, 12 + 5 * wave(t, 4)), (12, -9, 12 - 5 * wave(t, 4))), lid=-.45 - .25 * j, gaze=(0, 0), tuft=1, tail=-16, puff=1.05, leash=True, st=.045, open=min(1, max(tk * 1.2 + .12, (.55 + .08 * wave(t, 6)) * j))), .07 - .07 * ease((t - .5) / .5) - .02 * j, 1.46 - .02 * j, .28 + .36 * up + .02 * fl * (1 - j) + .05 * j, -84)
def cam(t):
    u = ease((t - .12) / 1.35); k = max(0, t - 1.47)
    aim((-.05, -.72 + .55 * u + .06 * k, 1.0), (-.20 + .025 * u, 1.8, .84 + .22 * u), 54 + 42 * u + 60 * k * .12, 2.3 - .55 * u, 9)
if __name__ == '__main__': W.run(25, draw, cam, place='home')
