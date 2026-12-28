"""22: He took me home, gave me a bowl"""
import world as W; from world import *; from kit_r5 import *
T0 = 52.8333; O = (-.39, 1.61, 0); BW = -75
def draw(t):
    tk = talk(T0 + t); k = ease(t / 1.12); aw = ease((t - 1.32) / .4); eat = snap(t, 1.20) - snap(t, 1.58); us = snap(t, 1.58)
    b = A3((75 - 11 * (1 - k), 15 - 10 * math.sin(math.pi * .5 * (1 - k)) , 31 * (1 - k)))
    put('hero', lambda F: pigeon(F, .5, pitch=-2 + 7 * eat - 5 * us, head=(-46 * snap(t, .14) + 74 * snap(t, .52) - 28 * snap(t, .92) + 13 * us, -4 * tk['open'] - 6 * snap(t, .14) + 34 * eat - 2 * us + 8 * snap(t, .92) * (1 - us), 7 * us), hx=(6 * eat - 1 * us, -8 * eat + 3 * us + .5 * wave(t, 1.1)), puff=1 + .07 * us, lid=clamp(.36 - .24 * us + .9 * blink(t, .53, 1.82), 0, 1), gaze=(.1, 0), tuft=us, feet=((-2, 7, 0), (6, -7, 0)), st=.045, **tk), .23, 1.10, 0, -128)
    h = L3((b[0] - 11.5, b[1], b[2] + 8.5), (46, 22, 34), aw)
    def man(F):
        person(F, 'oldman', hip=(-6 + 2 * k, 0, 38 - 5 * k), lean=44 + 21 * k - 7 * aw, feet=((22, 15, 0, 0), (-38, -12, 4, 48)), hands=(h, (30, -14, 40 - 6 * k)), grip=(.55 - .25 * aw, .4), palm=((.25, 0, -1), (0, 0, -1)), head=(26 + 6 * wave(t, .3), 16, 4), st=.24, smile=1.9, lid=.04 + .85 * blink(t, .75), brow=.25, gaze=(.15, -.35)); bowl(F, b)
    put('man', man, *O, BW); glow('lamp', (.05, .15, 1.05), 5)
def cam(t): k = ease(t / 2); aim((.02 + .03 * k, -.36 + .06 * k, .72), (.0 + .02 * k, 1.1, .365 - .01 * k), 47 + 4 * k, 1.45, 6)
if __name__ == '__main__': W.run(22, draw, cam, place='home', yaw=270, props=lambda: glow('lamp', (0, 0, 1), 0, r=.25, col=(1, .82, .6)))
