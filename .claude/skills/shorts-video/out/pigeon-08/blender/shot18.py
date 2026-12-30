"""18: little girl prayed for soup. She kneels at her bed between her cat and her dog, all three with an empty bowl on the head, big spoon in the folded hands; the bowl slips over her eyes (.45), on 'soup' (1.04) all look up, the bowl slides back: huge hungry eyes"""
from world import *; from kit_r3 import *
T0 = 25.58
def helmet(slip, col, r=12.6, tilt=0):
    """bowl upside down on a head. slip 0 on the crown .. 1 over the eyes, tilt back in deg"""
    def f(F, M): m = M @ Tr(-.6, 0, 6.0 - 6.6 * slip) @ Ry(-tilt) @ Rx(5 - 9 * slip); F.tube([(0, 0, 0), (0, 0, 5), (0, 0, 9.5), (0, 0, 12.4), (0, 0, 13.6)], A3((1, .97, .84, .62, .42)) * r, col, 26, M=m, lump=.005, mat='horn', ends=False); F.tube([(0, 0, 13.2), (0, 0, 15.6)], (r * .42, r * .46), col, 20, M=m, lump=0, mat='horn', ends=False); F.tube([(0, 0, -.4), (0, 0, .8)], r * 1.04, '#ffffff', 26, M=m, lump=0, mat='horn', ends=False)
    return f
def spoon(F, M, k=1.0): F.tube([(0, 0, -16 * k), (0, 0, 4 * k), (0, 0, 24 * k)], (1.3 * k, 1.2 * k, 1.5 * k), '#d99a4a', 8, M=M, lump=.02); F.blob((0, 0, 31 * k), (2.0 * k, 6.4 * k, 8.6 * k), '#d99a4a', 3, .01, M); F.blob((1.3 * k, 0, 31.4 * k), (1.4 * k, 4.8 * k, 6.8 * k), '#b87832', 3, .01, M)
def window(F):
    bx(F, (0, 0, 0), (4, 104, 112), '#ffffff', seed=1); bx(F, (1.6, 0, 0), (3, 92, 100), '#1d2c66', seed=2); [F.blob((3.4, y, z), (1.4, r, r), c, 3, .02) for y, z, r, c in ((20, 20, 16, '#f4ecd2'), (-20, 30, 10, '#f6d0b8'))]; q = np.random.RandomState(3); [F.blob((3.3, q.uniform(-42, 42), q.uniform(-45, 45)), (.6, 1.1, 1.1), '#fff2b0', 1, 0) for i in range(12)]; [bx(F, (3.6, 0, 0), s, '#ffffff', seed=3) for s in ((3, 4, 100), (3, 92, 4))]
def draw(t):
    floor('#c98a5a'); put('bk', lambda F: wall(F, 700, 430, '#ff9cc4', '#ffd24a'), 0, 3.7, 0, -90); [put('sd%d' % s, lambda F: wall(F, 700, 430, '#ff9cc4', '#ffd24a'), 2.2 * s, 1, 0, 180 if s > 0 else 0) for s in (1, -1)]; put('win', window, -.10, 3.62, 1.72, -90)
    put('stars', lambda F: [star(F, Tr(0, y, z), r, c) for y, z, r, c in ((95, 150, 9, '#8a4fd0'), (-92, 132, 8, '#18a08a'), (70, 95, 7, '#ff7a3c'), (-72, 60, 8, '#8a4fd0'), (110, 60, 7, '#ffffff'), (-112, 190, 9, '#ffffff'))], 0, 3.60, 0, -90)
    put('bed', lambda F: bunk(F, 260, '#8a4fd0'), 0, 1.98, -.06, 90, k=.0092)
    w = wave; s1 = snap(t, .44, .09); up = snap(t, 1.00, .15); slip = .18 + .72 * s1 * (1 - up); b = w(t, 1.7) * (1 - up)
    def g(F):
        o = kid(F, 'girl', **KNEEL, lean=8 - 6 * up + 1.5 * b, hands=((36, 2.0, 71 + 1.2 * b), (36, -2.0, 71 + 1.2 * b)), palm=((0, -1, .1), (0, 1, .1)), grip=(.35, .35), head=(4 * w(t, .5) * (1 - up), 12 + 6 * s1 * (1 - up) - 32 * up + 2 * b, 6 * w(t, .6) * (1 - up) + 5 * up), lid=(.95 if t < .3 else .5 - .74 * up) if t < 1.3 else -.24 + 1.1 * blink(t, 1.42), brow=.4 + .6 * up, smile=.5 + .5 * up, gaze=(0, .45 * up), hat=helmet(slip, '#2f63e0', tilt=24 * up), st=.2); extra(F, 'girl', o); spoon(F, Tr(37, 0, 72 + 1.2 * b) @ Rx(-37) @ Ry(16), .95)
    put('girl', g, 0, 2.72, 0, -90, k=.0074)
    for n, br, x, col, p in (('cat', 'cat', -.40, '#ff7a3c', .3), ('dog', 'sausage', .40, '#ffd24a', .7)):
        a = snap(t, 1.06 + .1 * p, .14)
        def h(F): HM = (cat if n == 'cat' else dog)(F, *(('cat',) if 0 else (dogpose('cat', 'sit'),) if n == 'cat' else ('sausage', dogpose('sausage', 'sit'))), head=(10 * w(t, .5, p) * (1 - a), 14 - 34 * a, 8 * w(t, .6, p)), lid=.7 * (1 - a) + .9 * blink(t, .5 + .2 * p) * (1 - a), wag=w(t, 2, p), open=.35 * a if n == 'dog' else 0, st=.3); return HM['head'] if isinstance(HM, dict) else HM[0]
        F = Fig(); HM = h(F); k = np.linalg.norm(HM[:3, 0]); helmet(.05, col, 12.6)(F, HM @ (Tr(-.5, 0, 1.0) @ Sc(.62))); F.build(n, (x, 2.66, .16), .0098, -90 + 14 * (1 if x < 0 else -1))
def cam(t): u = t / 1.58; aim((-.05 + .08 * u, .70 + .10 * ease(u), .98 - .06 * u), (0, 2.6, .66), 72 + 6 * ease(u), 1.95, 8)
if __name__ == '__main__': import world as W; W.run(18, draw, cam, place='room')
