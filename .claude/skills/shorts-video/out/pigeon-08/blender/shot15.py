"""15: everybody FLY (T0 21.75, 1.33 s). Busy street, camera low: little wings pop out of all backs, all duck, on 'fly' (.65) the whole street shoots up into the air screaming with joy, the camera looks up after them. Gary small at the back stays down (GARY = his spot, shot 16)"""
from kit_r2 import *
T0 = 21.75; GARY = (-.10, 6.2, -91)
def cam(t): u = ease((t - .58) / .5); aim((.04, -.35 - .05 * t, 1.02), (.02 * t, 3.0, .98 + .70 * u + .06 * t), 37 - 2 * u, None)
def draw(t):
    def bag_(F, o): m = A3(o['hold'][1]); F.tube([m + [0, -5, 0], m + [0, -5, -14]], .7, '#7a2fb8', 6, lump=0); F.tube([m + [0, 5, 0], m + [0, 5, -14]], .7, '#7a2fb8', 6, lump=0); F.blob(m + [0, 0, -24], (8, 14, 12), '#e0342e', 3, .04)
    rocket(t, 'gran', -.42, 2.35, -76, .85, .62, .1, st=.26, v=.35, f=bag_, up=((18, 40, 128), (22, -40, 104)), hold=((20, 16, 60), (12, -30, 58)), roll=5)
    rocket(t, 'cop', .56, 2.9, -100, 1.6, .66, .4, st=.3, v=.5, roll=-8)
    rocket(t, 'jogger', -1.12, 4.4, -78, 3.5, .60, .7, st=.4, v=1.0, roll=8)
    rocket(t, 'tourist', 1.36, 4.9, -108, 3.7, .68, .2, st=.42, roll=-5)
    rocket(t, 'teen', .02, 5.6, -92, 4.6, .64, .5, st=.45, up=((30, 40, 100), (-6, -46, 120)))
    rocket(t, 'sculptor', -.75, 7.4, -84, 7.0, .61, .6, st=.55)
    rocket(t, 'auntie', -1.75, 6.8, -75, 2.2, .70, .9, st=.5)
    rocket(t, 'staff', 1.9, 8.0, -105, 2.4, .63, .3, st=.5)
    j = snap(t, .60, .16); z = lift(t, .62, .17, 4.2); pop = snap(t, .27, .13); a = snap(t, .42, .14) * (1 - j)
    def pup(F):
        P = dogpose('sausage', 'walk', 1.6 * min(t, .45)); P['z'] -= 4 * a
        if j > 0: P['feet'] = [(f[0] + 9 * wave(t, 2.6, .27 * i), f[1], f[2] + 4 * j) for i, f in enumerate(P['feet'])]
        dog(F, 'sausage', P, head=(-14, -8 * j, 8 * wave(t, 1.4)), wag=wave(t, 5), open=.9 * j, ear=.2 + .8 * j, st=.34)
        F.M = getattr(F, 'M', None); pop > .02 and wings(F, Tr(12, 0, P['z'] - 24), .55 * pop, .8 * wave(t, 3.2) * j)
    put('pup', pup, .50, 1.80, z, -119, tilt=-16 * j)
    stander(t, 'gary', *GARY, st=.45, smile=-.6, brow=-.2, lid=.12, head=(0, -10 * snap(t, .8, .2), 0), f=lambda F, o: briefcase(F, Tr(*o['hold'][0]) @ Rz(90)))
    feathers(t, [(-.42, 2.1, .9, .62), (.56, 2.7, 1.0, .66), (-1.0, 4.0, 1.3, .60), (.50, 1.75, .5, .62), (.0, 5.0, 1.6, .64)])
if __name__ == '__main__': import world as W; W.run(15, draw, cam, place='street')
