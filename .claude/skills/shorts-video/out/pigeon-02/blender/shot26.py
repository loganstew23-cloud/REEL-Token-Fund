"""26: And now she want (.1-.6) a guest room (.8-1.4). Denise measures the empty gutter, he watches from the nest"""
import world as W; from world import *; from kit_p6 import *
C, A, L = (.78, -.10, 1.80), (.16, 1.42, 1.50), 82; YW = 20
def props(): roost(); nest3d(-.17, 1.46, 1.44, rx=.17, ry=.10, r=.065, n=1000)
def draw(t):
    hero(-.25, 1.46, 1.33, .28, yaw=YW, turn=1, head=4 + 10 * snap(t, .95) - 4 * snap(t, 1.35), gaze=(1, .1 - .5 * snap(t, .5)), lid=.50 + .14 * ease((t - .9) / .3) + .5 * blink(t, .55), puff=1 - .03 * ease((t - 1.1) / .4), key='pg26')
    h1, h2 = ease((t - .08) / .22), ease((t - .46) / .22); x = .285 + .10 * h1 + .14 * h2; z = 1.36 + .045 * (math.sin(math.pi * h1) + math.sin(math.pi * h2)); peck = pop(t, .86, .09, .10, .12); nod = pop(t, 1.22, .08, .03, .08) + pop(t, 1.44, .08, .03, .08)
    B = {}; loc = (x, 1.38, z)
    def ov(F): bonnet(F); B['p'] = beak_at(F, loc, .29, YW, d=.06)
    hero(*loc, .29, yaw=YW, key='dn26', cast=DC, over=ov, flip=True, turn=1, rot=56 * peck, head=2 + 52 * peck + 12 * nod, gaze=(1, .5 * peck), lid=.24 + .6 * blink(t, .42), flap=-24 * (math.sin(math.pi * h1) + math.sin(math.pi * h2)), tail=6 * nod)
    if '-v' in sys.argv: print('BEAK', t, B['p'])
    tapecase(.125, 1.36, 1.375, YW); tape((.155, 1.355, 1.40), B['p'])
    if t > .93:                                                              # her mark: a white cross on the lip
        for r in (45, -45): box('mk', (.275, 1.352 + r * .00004, 1.345), (.045, .004, .009), '#ffffff', (0, r, 0), 0)
def cam(t): k = t / 1.67; p = .05 * ease(t / .75); aim((C[0] - .04 * k + p, C[1] + .08 * k, C[2]), (A[0] + p, A[1], A[2]), L, 1.55 - .06 * k, 8)
if __name__ == '__main__': W.run(26, draw, cam, place='roof', props=props)
