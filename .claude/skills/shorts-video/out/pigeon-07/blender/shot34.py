"""34: Now it's just us and 900 chairs that spin. (T0 64.42, 2.83 s) hero and Kevin on two chairs, picture pulls back over hundreds of empty swivel chairs, on 'spin' (2.36) they whirl past each other in opposite directions. The chairs are linked copies made once (props), only turned per frame"""
from kit_r6 import *
T0 = 64.42; CH = []
def lowchair(F, col):
    for i in range(5): a = 2 * math.pi * i / 5; F.tube([(0, 0, 9), (24 * math.cos(a), 24 * math.sin(a), 4)], (2.6, 2.4), '#3a3f4e', 4, lump=0)
    F.tube([(0, 0, 7), (0, 0, 40)], 2.4, '#9aa0b0', 5, lump=0); F.blob((0, 0, 43), (24, 24, 5.5), col, 2, .015, seed=1); F.tube([(-19, 0, 42), (-25, 0, 52), (-25, 0, 62)], 2.2, '#3a3f4e', 4, lump=0); F.blob((-24, 0, 78), (5.5, 21, 22), col, 2, .015, seed=2)
    for s in (1, -1): F.tube([(-6, 24 * s, 42), (-4, 27 * s, 58), (10, 27 * s, 60)], 1.8, '#3a3f4e', 4, lump=0)
def props():
    q = np.random.RandomState(5); M = []
    for i, c in enumerate(CLOTH):
        have = set(bpy.data.objects); F = Fig(); lowchair(F, c); F.build('lc%d' % i, (0, 0, -9), .01, 0); M.append([o for o in bpy.data.objects if o not in have])
    n = 0
    for r in range(27):
        for c in range(17):
            x, y = (c - 8) * .72 + .36 * (r % 2) + q.uniform(-.07, .07), 2.75 + r * .66 + q.uniform(-.07, .07); k = int(q.randint(5)); g = q.uniform(0, 360)
            for o in M[k]: d = o.copy(); bpy.context.scene.collection.objects.link(d); d.location = (x, y, 0); CH.append((d, g, q.choice((-1, 1)) * q.uniform(.6, 1.4), r))
def lounge(t):
    floor(); put('carpet2', lambda F: carpet(F, 2400), 0, 11, -.004); back('win', 21, t, n=9, w=1800, h=470); side(-1, 6.9, w=3000, y=9, h=470); side(1, 6.9, w=3000, y=9, h=470)
def spun(t):
    """how far the two are in their whirl (s), eased start at 2.05"""
    u = max(0, t - 2.02); return u * u / (u + .10)
def draw(t):
    lounge(t); m = talk(T0 + t)['open']
    for o, g, v, r in CH: u = max(0, t - 1.0 - .012 * r); o.rotation_euler[2] = math.radians(g + v * (28 * t + 330 * u * u / (u + .5)))
    u = spun(t); go = clamp(u / .12); mv = ease(u / .74)
    for who, s in (('h', -1), ('k', 1)):
        x = s * (.31 - .66 * mv); y = 1.95 + s * .30 * math.sin(math.pi * mv); a = s * (9 * wave(t, .8) * (1 - go) - 900 * u); put('ch' + who, lambda F: swivel(F, 0, '#e0342e' if s < 0 else '#ffc52e'), x, y, 0, -90 + a + 6 * s)
        w = (12 + 8 * wave(t, 3), 12 + 8 * wave(t, 3, .3)) if u > .03 else None; look = s * 34 * (snap(t, .44) - snap(t, .92)); up = snap(t, 1.24) * (1 - snap(t, 1.9))
        if who == 'h': put('hero', lambda F: hero7(F, .52, tie=1, sw=(28 * go if u else 4 * wave(t, 1)), st=.05, pitch=-4 * go, wings=w, head=(-look - 50 * up, 2 - 4 * m, 8 * snap(t, .44) - 8 * snap(t, .92)), lid=.36 + .9 * blink(t, .92, 1.9) - .2 * go, open=max(m, .6 * go * (t > 2.5))), x, y, .485, -90 + a)
        else: kevin(t, x, y, .485, -90 + a, s=.48, st=.05, pitch=-4 * go, wings=w, head=(-look + 44 * snap(t, 1.40) * (1 - snap(t, 1.95)), 5 - 6 * go, 0), lid=.5 + .4 * blink(t, .5, 1.4) - .3 * go, open=.7 * go * (t > 2.4))
def cam(t):
    k = ease((t - .70) / 1.2); z = ease((t - 2.0) / .5); aim((.10 - .10 * k, .42 - .80 * k + .28 * z, 1.12 + .60 * k - .22 * z), (0, 1.95 + .3 * k, .74 + .02 * k), 50 - 9 * k + .8 * t + 4 * z, None if k > .5 else 1.6, 7)
if __name__ == '__main__': import world as W; W.run(34, draw, cam, props=props)
