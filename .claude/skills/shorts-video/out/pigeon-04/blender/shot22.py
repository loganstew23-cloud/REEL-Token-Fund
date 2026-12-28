"""22: I said, "Keep it down, lunch at noon." (T0 42.92, 2.08)"""
from kit_r4 import *
T0 = 42.92
def lamps(): glow('c0', (-.45, -.35, .55), 9, .12); glow('c1', (.5, -.3, .5), 7, .12)
def cam(t): k = t / 2.08; aim((.14 - .05 * k, -1.0 + .05 * k, .55), (.012, .62, .712), 83 + 3 * k, 1.46, 5.6)
def draw(t):
    m = talk(T0 + t)['open']; k = snap(t, .30); dn = snap(t, .30, .14); lu = snap(t, 1.16); no = snap(t, 1.54)
    pat = max(0, 1 - abs(t - .60) / .11) + max(0, 1 - abs(t - .84) / .12); up = snap(t, .28, .16) * (1 - snap(t, 1.10, .16)); a = -78 + up * (92 - 50 * pat)
    put('bars', lambda F: [F.tube([(0, (i - 3.5) * 26, 0), (0, (i - 3.5) * 26, 230)], 2.0, '#3c424e', 8, lump=.01, seed=i, mat='horn', ends=False) for i in range(8)] + [bx(F, (0, 0, 4), (5, 215, 6), '#3c424e', mat='horn')], 0, .28, 0, -90)
    put('hero', lambda F: hero(F, .5, pitch=-5 + 4 * pat, wings=(a, -78) if up > .02 else None, head=(12 - 26 * snap(t, .06) + 14 * k - 20 * lu + 22 * no, 4 + 5 * pat - 5 * m + 4 * no, 7 * lu * (1 - no)), hx=(6 * k, -3 * pat), lid=.36 + .16 * dn + .6 * blink(t, 1.02, 1.86), open=m, puff=1.03 + .02 * wave(t, .7), st=.045), .0, .62, .30, -90); bucket(.0, .62)
    cling(t, .62, 5.0, 45, 1, 0, near=1, st=.36, w=600, head=(-92 + 6 * wave(t, .5), 26, 0), brow=1.3, lid=-.3 + 1.1 * blink(t, .9), smile=-.5)
    flick = lambda i: 1 + .12 * math.sin(t * 17 + i * 5) + .08 * math.sin(t * 29 + i)
    glow('c0', (-.45, -.35, .55), 9 * flick(0)); glow('c1', (.5, -.3, .5), 7 * flick(1))
if __name__ == '__main__': W.run(22, draw, cam, 'jail', props=lamps)
