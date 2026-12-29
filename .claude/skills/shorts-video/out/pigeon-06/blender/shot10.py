"""10: Not one damn egg (T0 20.33, 1.67 s). The hero is head-deep under a juror's jacket, looks for an egg, comes out disgusted"""
from kit_r2 import *
T0 = 20.33; OUT = .98; Y = 1.35
def draw(t):
    m = talk(T0 + t)['open']; out = snap(t, OUT, .14); up = 1 - ease((t - 1.22) / .20) + .16 * max(0, 1 - abs(t - 1.46) / .07); nz = (1 - out) * wave(t, 3.2)
    row(Y); put('step', lambda F: bx(F, (0, 0, 13), (70, 330, 26), WOOD2), 0, Y + .75, 0, -90); put('pew2', lambda F: pew(F, 330), 0, Y + .78, .26, -90)
    lift = 4 + 46 * (1 - up) + 92 * (1 - ease((t - OUT - .02) / .22)) + 5 * nz                # degrees of the jacket tail away from hanging
    def tail(F, o):
        T = o['torso']; a, b = math.radians(lift), math.radians(lift * .80 - 8); p0 = A3((-3, -17.5, 7)); p1 = p0 + 15 * A3((0, -math.sin(a), -math.cos(a) * .9 + .22 * math.sin(a))); p2 = p1 + 17 * A3((0, -math.sin(b), -math.cos(b)))
        F.tube([p0 + [0, 5, 3], p0, (p0 + p1) / 2 + [0, -.6, .8], p1, (p1 + p2) / 2 + [0, -.4, .6], p2], (12, 13.5, 14.5, 15, 15.5, 16), '#ff5a4a', 10, .09, T, side=(1, 0, 0), lump=.03, seed=3)
        F.tube([p2 + (p1 - p2) * .10, p2], 16.3, '#d84434', 10, .11, T, side=(1, 0, 0), lump=.02, seed=4)
        suit(F, T, fork=0, tie='#ffd24a', lapel='#d84434')
    sitter(t, 'tourist', .20, Y - .04, p=.2, st=.24, f=tail, hip=(6 * up, 5 * up + .5 * nz, 47 + 17 * up), lean=5 + 3 * up, twist=-8 * up, feet=((30, 11, 0, 0), (30, -9, 0, 0)), hands=((27, 10, 84 + 12 * up + nz), (25, -1, 80 + 12 * up + nz)), palm=((-1, -.2, .1), (-1, .2, .1)), grip=(.2, .2),
           head=(-34 + 10 * ease((t - 1.3) / .2), 10 + 8 * up, -9), lid=.02 + .9 * blink(t, .5, 1.42), gaze=(-.7 * up, -.5 * up), brow=1, smile=-1)
    sitter(t, 'gran', .74, Y, p=.6, head=(-44, 6, 0), lid=.0 + .9 * blink(t, .8), brow=.9, hands=((26, 9, 62), (24, -9, 80))); sitter(t, 'cousin', -.72, Y, p=.9, head=(20, 24, 10), lid=1)
    sitter(t, 'lady', .05, Y + .78, p=.2, z=.26, head=(-10 + 8 * wave(t, .6), 16, 8), brow=.8); sitter(t, 'sculptor', -.45, Y + .78, p=.5, z=.26, head=(14, -22, 14), lid=1, lean=-4); sitter(t, 'oldman', .58, Y + .78, p=.8, z=.26, head=(30, 12, 18), lid=1)
    look = snap(t, OUT + .10); shake = wave(t - 1.3, 3.4) * ease((t - 1.3) / .05) * (1 - ease((t - 1.52) / .1)); sw = 1 - out
    def h(F):
        o = hero(F, .60, pitch=17 * sw - 5 * out, z=-5 * sw, tail=-14 * sw + 6 * nz, feet=((-4, 8, 0), (8, -7, 0)), head=(-14 * sw + (12 * wave(t, 1.6)) * sw - 68 * look + 13 * shake, 14 * sw - 5 * m * out + 2, 14 * sw * wave(t, 1.1) - 9 * snap(t, 1.24)), hx=(15 * sw + 2 * nz - 2 * out, -31 * sw + 1.5 * m), lid=.20 * sw + .52 * out + .9 * blink(t, OUT + .05), st=.045, open=m); crumbs(F, o['body'])
    put('hero', h, -.385, Y - .05, .42, 0)
def cam(t): k = t / 1.67; aim((-.16 + .05 * k, .16 + .03 * k, 1.05), (-.03, Y, .95), 44 + 2 * k, 1.12, 7)
if __name__ == '__main__': import world as W; W.run(10, draw, cam, place='jury')
