"""15: They gave me my own ROOM. (T0 27.92) the barred door slides shut in front of him, he nods like a hotel guest"""
from kit_r3 import *
T0 = 27.92; SHUT = .52
def draw(t):
    m = talk(T0 + t)['open']; u = clamp((t - .04) / (SHUT - .04)); s = u * u * (1.6 - .6 * u); rat = math.exp(-9 * max(0, t - SHUT)) * (t > SHUT) * math.sin(70 * (t - SHUT)); X = .10 - 1.05 * (1 - s) + .006 * rat
    put('bunk', lambda F: bunk(F, 170), .42, 2.45, 0, -90)
    put('barsL', lambda F: bars(F, 110, 230, 22, '#3c424e', 2.2), -1.06, 1.14, 0, -90); put('barsR', lambda F: bars(F, 110, 230, 22, '#3c424e', 2.2), 1.06, 1.14, 0, -90)
    put('gate', lambda F: gate(F, 96, 215, 3), X, 1.07, 0, -90)
    n = lambda a: math.sin(math.pi * clamp((t - a) / .24)); nod = n(.78) + .8 * n(1.06); turn = 46 * snap(t, .10) - 76 * snap(t, SHUT + .02) + 30 * snap(t, .74) + 14 * snap(t, 1.34)
    put('hero', lambda F: hero(F, .5, z=1.0 * wave(t, .9) - 2 * abs(rat), pitch=-3 + 4 * nod, head=(turn, 2 - 4 * m + 22 * nod, 0), hx=(2 * nod, -2.5 * nod), lid=.36 + .28 * nod + .9 * blink(t, SHUT + .05) - .1 * snap(t, .1) * (1 - snap(t, .74)), gaze=(0, .2 * nod), feet=((-2, 7, 0), (4, -7, 0)), st=.045, open=m), -.045, 1.40, 0, -74)
def cam(t): aim((-.02 + .02 * t, -.25 + .05 * t, .50), (-.015, 1.4, .315), 106, 1.62, 5)
if __name__ == '__main__': import world as W; W.run(15, draw, cam, place='jail')
