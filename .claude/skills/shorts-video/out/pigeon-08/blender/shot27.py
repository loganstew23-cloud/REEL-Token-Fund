"""27: scientist hollered, 'that's impossible' (T0 39.58, 2.08 s). In his lab the professor hangs in the air upside down and shouts at us (his MOUTH), lets go of his notes on 'impossible' (1.12); glasses, balls of juice and a cow float by"""
from kit_r4 import *
T0 = 39.58
def cam(t): k = t / 2.08; aim((-.14 + .24 * k, -.12 + .16 * k, 1.42 - .04 * k), (.02, 2.0, 1.50), 59, 1.95, 11)
def draw(t):
    floor('#5aa79a'); back(y=5.2, h=800, w=900, col='#cfe6ea', band='#ff7a3c'); [side(s_, 2.4, 2.4, h=800, w=900, col='#bcdde4', band='#ff7a3c') for s_ in (1, -1)]
    def shelf(F):
        for z in (150, 205): bx(F, (14, 0, z), (26, 260, 5), '#c98a4a', seed=1); [flask(F, Tr(14, -112 + 25 * i, z + 2.5), ('#ff4f9a', '#35c06a', '#ffd24a', '#2f8fe0', '#ff7a1e', '#8a4fd0')[(i * 5 + z) % 6], 1.0 + .25 * (i % 3), .45 + .15 * (i % 4), (i + z // 50) % 3) for i in range(10)]
        bx(F, (14, 0, 104), (60, 300, 6), '#ffffff', seed=2); bx(F, (12, 0, 50), (50, 290, 100), '#3f8f9a', seed=3)
    put('shelf', shelf, 0, 5.2, 0, -90)
    fcow(t, 'cow', 1.12 - .26 * t, 3.75, 2.18 + .04 * wave(t, .5), 176, .55, pitch=-8 + 8 * t, roll=-6, turn=52, nod=8, lid=.25)
    sp = ease((t - .84) / .1) * (t < 1.95); op = talk(T0 + t)['open'] if .80 < t < 1.95 else 0; go = clamp(t - 1.18, 0, 9); fl = snap(t, 1.12, .12); kick = wave(t, 1.5)
    HD = (-10 + 16 * snap(t, .42, .16) - 6 * t, -4 - 6 * sp, 6 * wave(t, .7)); a = 176 + 4 * wave(t, .4); out = []
    def man(F):
        about(F, (0, 0, 118), 6 * wave(t, .5), 0, a)
        o = person(F, 'brain', lean=6 + 3 * kick, head=HD, hands=((30, 34 + 5 * fl, 112 + 8 * fl + 3 * kick), (27 - 4 * fl, -30 - 13 * fl, 118 + 10 * fl)), palm=((.2, -1, .3), (.4 * fl, .8 - .2 * fl, -.6 + 1.4 * fl)), grip=(.15, .55 - .45 * fl), feet=((-10 + 14 * kick, 12, 8, 30), (6 - 14 * kick, -12, 14, 30)), open=op, brow=.9, lid=.0 + .9 * blink(t, .30), smile=-.2, st=.2)
        extra(F, 'brain', o); out.append((ap(F.M, o['hold'][1]), F.M[:3, :3] @ np.eye(3)))
        F.tube([ap(o['torso'], (17.0, 0, 30)), ap(o['torso'], (15, 0, 42))], (5, 3), '#e0342e', 6, .3, lump=.02)
    put('man', man, .0, 2.05, .23, -90, cast=(1, 1, 1))
    h = out[0][0]
    def notes(F):
        for i in range(6): q = np.random.RandomState(i + 3); d = q.uniform(-1, 1, 3) * [26, 34, 55] + [20, 6, 8]; u = 1 - math.exp(-1.6 * go); w = (1 - ease(go / .15)); sheet_(F, Tr(*(h + d * u + [2 + .5 * i, 0, 0])) @ Rz(8 * i * (1 - w) * 3 + 90 * go * (-1) ** i) @ Ry(62 + 60 * go * (1 if i % 3 else -1)) @ Rx(6 * i + 30 * go), i, 2 + 3 * (1 - w))
    put('notes', notes, .0, 2.05, .23, -90)
    for i, (x, y, z, c, k, kn, r) in enumerate(((-.42, 1.80, 1.86, '#ff4f9a', 1.0, 0, 30), (.40, 1.9, 1.14, '#35c06a', 1.0, 1, -50), (-.40, 2.3, 1.10, '#ffd24a', 1.1, 2, 80), (-.66, 3.3, 2.62, '#ff7a1e', 1.2, 0, 140))):
        z += .05 * wave(t, .4, .3 * i) + .03 * t; put('fl%d' % i, lambda F: (about(F, (0, 0, 10), 0, r + 40 * t, 20 * i + 25 * t), flask(F, np.eye(4), c, k, .5, kn)), x + .03 * t * (-1) ** i, y, z, -90); put('goo%d' % i, lambda F: goo(F, (0, 0, 0), 4.2 + (i % 2) * 1.6, c, t + i, i + 1), x + (.14 if x < 0 else -.13), y - .05, z + .16 + .04 * t, -90)
if __name__ == '__main__': import world as W; W.run(27, draw, cam, place='room')
