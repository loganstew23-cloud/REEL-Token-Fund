"""26: So we brothers now (.1-1.0). Side by side, same lean; the dog's head comes down on the pigeon like a hat"""
from kit_r6 import *
T0 = 60.75
def draw(t):
    couch_(); d = ease((t - .32) / .34); b = math.sin(math.pi * clamp((t - .64) / .22)); w = wave(t, .8)
    p = dogpose('fluffy', 'sit'); p['neck'] = 66 - 50 * d; p['z'] -= 7 * d; p['nod'] += 4 * d; r = -4 - 11 * d - 1.0 * w
    put('fluffy', lambda F: dog(F, 'fluffy', p, wag=wave(t, 3.2), head=(-4 + 20 * d, 6 - 2 * d + 1.5 * b, -4 - 4 * d), open=.62 + .12 * wave(t, 2.6), sway=-2.0 + 1.0 * wave(t, 1.3) - 1.8 * d, ear=.2 - .5 * d, lid=.05 + .95 * snap(t, .66, .22) + .8 * blink(t, .2), st=.24), -.60 + .03 * d, 2.02, SEAT - .02 * d, -78, roll=r)
    turn = 6 - 48 * snap(t, .06) + 42 * snap(t, .42)
    put('hero', lambda F: pigeon(F, .5, pitch=-3, head=(turn, 3 - 4 * talk(T0 + t)['open'] + 5 * d, -4 - 6 * d), hx=(0, -5 * d - 2.5 * b), lid=.36 - .1 * snap(t, .12) + .24 * snap(t, .74) + .9 * blink(t, .72), roll=-4 - 8 * d - w, puff=1 + .05 * b, leash=True, st=.045, **talk(T0 + t)), -.23, 1.60, SEAT, -86)
def cam(t): k = t / 1.17; aim((-.10, -.42 + .10 * k, 1.02), (-.385, 1.8, .925 - .02 * k), 98, 2.1, 9)
if __name__ == '__main__': W.run(26, draw, cam, place='home')
