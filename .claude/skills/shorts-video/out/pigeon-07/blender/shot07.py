"""07: peck at a light all damn day (T0 11.0, 1.83 s). Side view: a worker, nose nearly on the bright screen, two fingers peck the keys, nods in the beat; the hero on the desk beside him copies it with his beak on a second keyboard. KEVIN tiny in the back at his desk"""
from kit_r1 import *
T0 = 11.0; F0 = 2.7                                                         # pecks a second
def cam(t): k = t / 1.83; aim((.09 - .05 * k, .0 + .05 * k, 1.52), (.05, 1.72, 1.07), 50 + 3 * k, 1.75, 7)
def bigscreen(F, t, a=180):
    """bright screen, picture side towards -x (a=180) or +x (a=0)"""
    M = Rz(a); bx(F, (0, 0, 31), (4, 46, 32), '#2b2e3a', M, seed=1); bx(F, (-3, 0, 8), (4, 7, 16), '#2b2e3a', M, seed=2); bx(F, (-3, 0, .8), (15, 24, 1.6), '#2b2e3a', M, seed=3)
    F.add([ap(M, (2.3, y, z)) for y, z in ((-21, 17), (21, 17), (21, 45), (-21, 45))], [(0, 1, 2), (0, 2, 3)], '#3a7fae', 'glow')
    for i in range(4): l = 34 * (.35 + .6 * abs(math.sin(1.3 * i + .8 * t))); z = 39 - i * 6; F.add([ap(M, q) for q in ((2.6, -17, z), (2.6, -17 + l, z), (2.6, -17 + l, z + 3), (2.6, -17, z + 3))], [(0, 1, 2), (0, 2, 3)], '#2f63e0', 'glow')
def draw(t):
    floor(); back('wall', 5.2); m = talk(T0 + t)['open']; kevindesk(t, .07, 3.05, -86, h=104, s=.54)
    worker(t, 'auntie', 1.35, 4.2, 200, p=.2); put('ad', lambda F: (desk(F, 120, 50, 74), screen(F, (-6, 0, 74), '#ff7a5c', t)), .75, 4.0, 0, 20)
    stroll(t, 'teen', -1.75, 4.4, 0, v=.6, p=.3); put('pl', lambda F: plant(F, 1.0, 3), -.72, 3.4)
    put('ds', lambda F: (F.blob((0, 0, 0), (1, 1, 1), WOOD_, 0, 0, Sc(.001)), bx(F, (0, 0, 71.5), (118, 84, 5), WOOD_, seed=1), [bx(F, (s * 53, q * 36, 34.5), (6, 6, 69), '#8a5a34', seed=2) for s in (1, -1) for q in (1, -1)]), .22, 1.80, 0, 0)
    put('scr', lambda F: bigscreen(F, t), .05, 1.74, .74, 0); put('scr2', lambda F: bigscreen(F, t + 2, 0), .10, 1.74, .74, 0); put('k1', lambda F: keys(F, (0, 0, 0), t, 36, 14), -.09, 1.72, .74, 0); put('k2', lambda F: keys(F, (0, 0, 0), t + .1, 30, 12), .25, 1.62, .74, 0); put('mg', lambda F: mug(F, (0, 0, 0), 30, '#ffc52e'), .55, 2.06, .74)
    b = abs(wave(t, F0 / 2)); a1 = max(0, wave(t, F0)); a2 = max(0, -wave(t, F0))
    def f(F):
        o = person(F, 'tourist', hip=(0, 0, 46), lean=21 + 1.5 * b, feet=((30, 10, 0, 0), (28, -10, 0, 0)), hands=((40, 7, 80.5 + 5.5 * a1), (40, -7, 80.5 + 5.5 * a2)), palm=((0, 0, -1), (0, 0, -1)), grip=(.35, .35), head=(0, -6 + 13 * b, 0), brow=.7, lid=.10 + .9 * blink(t, .62, 1.45), st=.24); extra(F, 'tourist', o)
    put('man', f, -.49, 1.72, 0, 0); put('ch', lambda F: swivel(F, 0, '#e0342e'), -.51, 1.72, -.02, 0)
    # the hero: one quick peck for every nod of the man
    u = (t * F0 / 2 * 2) % 1; pk = ease(u / .22) * (1 - ease((u - .34) / .30)); look = snap(t, 1.36) ; pk *= 1 - look
    put('hero', lambda F: hero7(F, .52, open=m, st=.05, pitch=2 + 7 * pk, head=(8 + 58 * look, 2 + 14 * pk - 5 * look, -10 * look), hx=(-5 + 13 * pk + 3 * look, -2 * pk), lid=.36 + .9 * blink(t, 1.40), sw=9 * wave(t, F0), feet=((0, 7, 0), (4, -7, 0))), .455, 1.66, .74, 176)
WOOD_ = '#c98a4a'
if __name__ == '__main__': import world as W; W.run(7, draw, cam, fill=(1.7, -32, 26))
