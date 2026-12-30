"""07: That shit was warm (T0 9.67, 1.42 s). He sits on the red button like on an egg, fluffed up; bliss on 'warm' (.71), red light all over him, everybody on TV is horrified"""
from kit_r1 import *
T0 = 9.6667; X, Y = 0, 2.0
def lamp_():
    for n, p, r in (('red', (0, 1.52, .93), .10), ('red2', (-.42, 1.95, 1.0), .08)): l = bpy.data.lights.new(n, 'POINT'); l.color = (1, .10, .05); l.shadow_soft_size = r; o = bpy.data.objects.new(n, l); o.location = p; bpy.context.scene.collection.objects.link(o); o.visible_camera = False
def cam(t): k = ease(t / 1.4); view(.60 - .05 * k, (.30 - .06 * k, .70, 1.05), (.0, Y, 1.165), 1.33, 7)
def draw(t):
    pl = .75 + .25 * wave(t, 2.1); wm = snap(t, .68, .22)
    for n, e in (('red', 16), ('red2', 9)): bpy.data.lights[n].energy = e * pl * (.8 + .5 * wm)
    heaven(hole=(0, 330, 260)); desk_(0, 2.1); m = talk(T0 + t)['open']
    tvs(t, .05, 3.7, .98, cols=3, rows=2, who=('gran', 'staff', 'teen', 'gary', 'lady', 'auntie'), dx=.46, st=.6, face=lambda i, w: dict(open=0 if w == 'gary' else .55 + .3 * wave(t, 1.3, .3 * i), smile=-.6, lid=0, brow=1 if w != 'gary' else -1))
    sit = snap(t, .02, .20); wig = 7 * wave(t, 3.0) * (1 - snap(t, .40, .3)); sh = 2.2 * wave(t, 9) * snap(t, .70) * (1 - snap(t, .98, .2))
    put('rb', lambda F: redbutton(F, press=.75 * sit, on=1), X, Y, DTOP, -90)
    put('hero', lambda F: hero8(F, .54, up=1.6 + .35 * wm, z=-19 + 9 * (1 - sit) + 1.2 * wave(t, .8), pitch=-4 - 5 * wm, roll=wig + sh, legs=False, puff=1.12 + .10 * sit + .15 * wm + .02 * wave(t, .8), head=(-10 * (1 - wm) + wig + sh, 2 - 9 * wm, 4 * wave(t, .7) * wm), hx=(-1 - 3 * wm, -7 + 2 * wm), lid=.36 + .10 * sit + .54 * wm, open=m, tail=10 * wm, st=.045), X, Y, DTOP + .125, -84)
    def hot(F):
        for i in range(9):
            q = np.random.RandomState(i); u = (t * q.uniform(.5, .8) + q.uniform()) % 1; s_ = 1 if i % 2 else -1; r = q.uniform(.7, 1.6) * math.sin(math.pi * u); F.blob((s_ * (20 + 5 * math.sin(5 * u + i)) + q.uniform(-4, 4), q.uniform(-10, 10), 6 + 48 * u), (r, r, r * 1.3), '#ffffff', 3, .02)
    put('steam', hot, X, Y, DTOP)
if __name__ == '__main__': W.run(7, draw, cam, props=lamp_, strength=.32, sun=(1.0, 40, 150), fill=(.45, -32, 26))
