"""30: Gary alone on the empty street with a whole house phone; everybody else flies in circles above him. HE says "Why everybody fly but me?" (T0 45.17), looks up"""
from kit_r5 import *
T0 = 45.1667
RING = (('gran', 0, 2.6, 4.2), ('jogger', .19, 3.2, 5.2), ('cop', .40, 2.7, 4.5), ('teen', .58, 2.7, 4.5), ('tourist', .80, 2.9, 3.9))
def draw(t):
    m = talk(T0 + t)['open']; up = snap(t, 1.02, .28)
    def g(F):
        gary(F, t, hip=(0, 1.4 * wave(t, .35), 62.6), lean=2 - 3 * up, twist=6 * wave(t, .3), head=(10 * wave(t, .45, .1) * (1 - up), 4 - 24 * up, 6 - 8 * snap(t, .55, .3)), open=m, smile=-.7, brow=.9, lid=.12 + .85 * blink(t, .42), gaze=(0, .7 * up), st=.26, lh=(14, 30, 74 + 14 * snap(t, .55, .25)), lpalm=(.2, -.2, 1), lgrip=.12, cord_to=(29, -40, 44))
    put('gary', g, -.02, 2.35, 0, -90)
    put('case', lambda F: briefcase(F, Tr(0, 0, 28)), -.42, 2.02, 0, 0); put('ph', lambda F: phone(F, (0, 0, 0), '#23242e', off=1), -.42, 2.02, .285, -80)
    for w, p, r, h in RING:
        a = 2 * math.pi * (p + .13 * t); flyer_(t, w, .1 + r * math.cos(a), 8.0 + r * math.sin(a), h + .25 * wave(t, .5, p), math.degrees(a) + 90, p=p, st=.6)
    for i, (x, z, r) in enumerate(((-10.5, 27, 150), (-7.2, 30.5, 105))): put('moon%d' % i, lambda F: moon(F, (0, 0, 0), r), x, 34, z, -90)
def cam(t): k = t / 1.83; aim((.26 - .10 * k, .30, .92), (-.02, 2.35, 1.50 + .07 * k), 45, None)
if __name__ == '__main__': import world as W; W.run(30, draw, cam, place='street')
