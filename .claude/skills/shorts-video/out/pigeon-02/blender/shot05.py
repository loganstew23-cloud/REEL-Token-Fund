"""05: Nest soft as hell (.3-1.1). She do all the decorating (1.6-2.2)"""
import world as W; from world import *; from kit_p1 import *
LA = .20; DX = .43
def draw(t):
    # he drops in, deep bounce, sinks to the neck
    fall = min(1, t / LA); sp = spring(t, LA + .10, 2.1, 3.6); dip = ease((t - LA + .04) / .14); low = 1.225
    z = 1.55 - .16 * fall ** 2 if t < LA else 1.39 - (1.39 - low) * dip - .055 * sp * dip; sq = max(0, dip * (.45 + .55 * sp)); bl = ease((t - .42) / .2)
    poke = pop(t, 1.66, .06, .10, .16) + .6 * pop(t, 2.42, .06, .06, .16); peep = pop(t, 1.72, .08, .42, .14)
    boxer(-.10, 1.50, z, .30, turn=1, over=lambda F: bliss(F, bl - 1.2 * peep), head=2 - 10 * bl + 7 * wave(t, .45) * bl + 5 * poke, lid=max(.05, .32 + .63 * bl - .5 * peep), gaze=(1, .2), legs=t < LA, flap=-62 * (1 - fall) - 26 * pop(t, LA, .04, .02, .2), puff=1.04 + .03 * wave(t, .5) * bl, tail=16 + 20 * dip + 10 * poke)
    softnest(0, sq); softnest(1, sq + .12 * poke)
    # Denise: hops in, tucks the curl into the rim, steps back, looks at it, moves it a bit
    q = min(1, max(0, (t - 1.14) / .26)); tk = pop(t, 1.60, .10, .16, .14); bk = ease((t - 2.02) / .2); rt = pop(t, 2.40, .10, .12, .14); st = pop(t, 2.22, .08, .02, .05)
    dx = DX + .30 * (1 - ease(q)) + .03 * bk - .03 * rt; dz = 1.36 + .13 * math.sin(math.pi * q); pk = tk + .92 * rt; inb = t < 1.74
    CX, CZ = .205, 1.535; ang = 25 * ease((t - 2.46) / .12)
    if t > 1.12:
        til = pop(t, 2.12, .10, .14, .10) - snap(t, 2.74) * .3; deco(dx, dz, t, pk, til, q, inb)
    if not inb: F = Fig('last'); curl(F, Rot(ang), '#2e2022', r0=4.6, w=.95, turns=1.7); F.build('last', (CX - .012 * ang / 25, 1.235, CZ + .012 * ang / 25), .75)
def deco(dx, dz, t, pk, til, q, inb):
    def ov(F):
        bonnet(F, 0)
        if inb: curl(F, F.head @ T(33, -45), '#2e2022', r0=11, w=2.3, turns=1.7)
    hero(dx, 1.40, dz, .29, key='den%d' % inb, cast=DC, over=ov, flip=True, turn=1 if pk > .05 or not 2.12 < t < 2.78 else .78, head=-4 + 46 * pk + 16 * til, rot=20 * pk, lid=max(.30, .95 * blink(t, 1.5, 2.06, 2.9)), gaze=(1, .5), tail=10 * pk + 5 * wave(t, .8), flap=-45 * (1 - q), puff=1 + .015 * wave(t, .6))
def cam(t):
    b = ease((t - .95) / .7); aim((-.02 + .10 * b, -.20, 1.60), (-.05 + .24 * b, 1.4, 1.58 - .08 * ease(t / .32)), 106 - 24 * b + 2 * t, 1.58, 6)
if __name__ == '__main__': W.run(5, draw, cam, place='roof', props=roost)
