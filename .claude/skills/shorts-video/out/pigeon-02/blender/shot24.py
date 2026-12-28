"""24: So I went home (.1) and looked at my bed (.9-1.4). Real close (2.1). He bends down step by step; last step = macro: it is all hair"""
import world as W; from world import *; from kit_p6 import *
NX = .13; CUT = 2.04
def props():
    """everything named mac* exists only after the cut"""
    global MAC
    roost(); MAC = [nest3d(NX, 1.42, 1.455, ry=.15, r=.11, n=2300, name='mac')]
    for j, (x, l, b) in enumerate(((.040, .060, -.010), (.060, .070, -.002), (.080, .069, .007), (.099, .058, .016))): MAC.append(whitehair('macw%d' % j, (x, 1.225, 1.425), (x + b, 1.205, 1.425 + l), .003, .0015, k=b * .6))      # unc's four lost hairs, still in a row
    MAC += [lamp('mack', (.55, .55, 2.0), (0, 1.3, 1.42), 7, .25, (1, .88, .70)), lamp('macr', (-.75, 1.75, 2.0), (0, 1.3, 1.42), 9, .3, (.62, .74, 1))]
def draw(t):
    mac = t >= CUT
    for o in MAC: o.hide_render = not mac
    if not mac:
        hairnest(NX, 1.46, 1.42, .75, 0); hairnest(NX, 1.34, 1.42, .75, 1)
        ld = ease(t / .24); fl = -62 * (1 - ease((t - .12) / .3)); s1, s2, s3 = snap(t, .88), snap(t, 1.28), snap(t, 1.68)
        hero(-.27, 1.40, 1.36 + .16 * (1 - ld), .30, turn=1, flap=fl, tail=-14 * (1 - ld), bob=4 * pop(t, .22, .07, .02, .16), rot=16 * s2 + 20 * s3, head=-4 - 8 * snap(t, .5) + 30 * s1 + 10 * s2 + 12 * s3, gaze=(1, .1 + .7 * s1), lid=.34 + .6 * blink(t, .72, 1.55) - .1 * s3, puff=1 + .015 * wave(t, .6))
        return
    u = t - CUT; w = snap(t, 2.46, .08)
    hero(-.29, 1.34, 1.345, .30, turn=1, rot=40, head=54 - 6 * w, gaze=(.9 - .5 * pop(t, 2.18, .05, .08, .05), .8), lid=.42 - .37 * w + .6 * blink(t, 2.86))
def cam(t):
    if t >= CUT: k = (t - CUT) / 1.04; aim((.03 + .01 * k, .45 + .04 * k, 1.70 - .01 * k), (.004, 1.3, 1.425), 128, .87, 7); return
    k = .5 * ease((t - .88) / .3) + .5 * ease((t - 1.28) / .3) + .6 * ease((t - 1.68) / .3) + .06 * t; aim((-.05, -.9 + .28 * k, 1.78), (-.04 + .06 * k, 1.4, 1.53 - .02 * k), 108 + 22 * k, 2.3 - .28 * k, 5)
if __name__ == '__main__': W.run(24, draw, cam, place='roofnight', props=props)
