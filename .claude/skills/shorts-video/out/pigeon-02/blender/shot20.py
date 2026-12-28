"""20: So (.11) I followed (.43) his ass (.97)"""
import kit_p5 as K, world as W; from kit_p5 import *
F0, F1 = .50, 1.06                                                            # both freeze while the barber looks back
def draw(t):
    u = min(t, F0) + max(0, t - F1); fr = ease((t - F0) / .06) * (1 - ease((t - F1) / .10))
    tn = 1 - 2 * snap(t, F0, .07) + 2 * snap(t, F1 - .06, .07); tn = tn if abs(tn) > .62 else math.copysign(.62, tn)      # never a sliver of a head
    ph = .10 + 1.3 * u; p = tiptoe(ph); p['head'] += 5 * fr; sackman(.02 + pace(ph), 3.9, turn=tn, key='sm20', gaze=(1, .5 * fr), lid=.25 * fr, brow=-.8 * fr, **p)
    q = .79 + 2.1 * u; w = 2.2 * wave(t, 5.5) * fr
    L = sneak(q); L[1] = tuple(a + (b - a) * fr for a, b in zip(L[1], (47, 13 + w, -16)))      # caught in mid-step, one leg in the air
    star(-.50 + 4 * 20 * .0042 * (q - .59), 1.56, 0, key='him20', legs=L, bob=-1 - 1.5 * math.cos(4 * math.pi * q), rot=20 - 5 * fr + w, head=-10 + 9 * wave(q, 2) * (1 - fr) - 12 * fr - w, eye=1 + .4 * fr, lid=.42 - .37 * fr, gaze=(1 - .4 * fr, -.7 * fr), tail=-6 - w, flap=-8 - 26 * fr, far=-8 - 40 * fr)
def cam(t): u = min(t, F0) + .3 * max(0, min(t, F1) - F0) + max(0, t - F1); aim((-.08 + .22 * u, -.02, .74), (-.12 + .60 * u, 1.56, .54), 64, 1.60, 6)
def props(): alley(can=(-.95, 4.2)); lamp('b20', (-.2, 1.7, 2.2), (.3, 3.9, 1.3), 34, .4, (1, .86, .66))
if __name__ == '__main__': W.run(20, draw, cam, place='street', props=props)
