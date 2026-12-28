"""18: That ain't jail, that's a NEST with SECURITY. (T0 33.08) settled on the pillow like a hen, the guard walks past behind the bars"""
from kit_r3 import *
T0 = 33.08
def draw(t):
    m = talk(T0 + t)['open']; put('bunk', lambda F: bunk(F, 190), .36, 1.36, 0, 90); put('bars', lambda F: bars(F, 340, 330, 22, '#3c424e', 2.2), .0, 2.05, 0, -90)
    sit = ease((t - .10) / .55); wig = math.sin(2 * math.pi * 3.4 * t) * (.1 < t < .95) * (1 - ease((t - .6) / .35)); fl = 1 + .08 * sit + .05 * math.exp(-((t - 1.40) / .16) ** 2)
    v = snap(t, 1.72)
    put('hero', lambda F: pigeon(F, .5, z=-20.5 * sit + .8 * wave(t, .7), legs=sit < .7, feet=((-2, 6, 0), (4, -6, 0)), puff=fl, roll=6 * wig, tail=8 * wig, head=(-6 - 20 * snap(t, .22) * (1 - snap(t, .60)) + 12 * snap(t, 1.05) + 64 * v * (1 - snap(t, 2.22)), 3 - 5 * m, 5 * snap(t, 1.4) * (1 - v)), hx=(-6 * sit, -4 * sit), lid=clamp(.36 + .10 * sit + .9 * blink(t, .60, 1.72) + .40 * snap(t, 2.30, .25), 0, .95), st=.045, open=m), -.31, 1.30, .565, -64)
    stroll(t, 'cop', 1.05, 2.75, 180, .62, hat=police_cap, st=.36, name='cop')
def cam(t): aim((.02 - .03 * t, -.05 + .04 * t, 1.0), (-.17, 1.36, .81), 78, 1.36, 4.5)
if __name__ == '__main__': import world as W; W.run(18, draw, cam, place='jail', yaw=CORR, strength=1.3)
