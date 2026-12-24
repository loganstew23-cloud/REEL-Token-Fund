"""05: the square over his shoulder. His head snaps from one suspect to the next, then to us.
Lanes from the left: tall man, Unc, walker far behind, dog, lady. Lamp and hugger are out of the picture on the right."""
from kit_q2 import *
def turns(t): return 40 + 33 * snap(t, .1) - 65 * snap(t, .5) + 90 * snap(t, .92) - 100 * snap(t, 1.32) - 90 * snap(t, 1.7, .16)
def draw(t):
    U = .018; v = .10; w = step(.1 + v * t / (4 * 5 * U), 5, 5); syl = abs(wave(t, 2.6)); w.update(lean=6 + 3 * wave(t, 1.3), head=6 * wave(t, 2.6), armF=48 + 4 * wave(t, 2.6), elbF=-94, armB=56 + 24 * wave(t, 2.6, .2), elbB=-60)
    person('shouter', -.92 + v * t, 4.6, 1.80, 0, extra=grip, mouth=.4 + .6 * syl, smile=-.8, brow=-1.5, eye=1.25, blush=.9, **w)
    lady_dog(t + .1, 1.30, 5.3, rate=1.1)
    tall_peck(t, -2.95, 6.9, (.3, .95, 1.25), ((.7, 14), (1.65, -14)), flip=False)
    wx = -.02 + .18 * t; q = step(wx / (4 * 9 * .0174), 9, 4); q['head'] = 6 + 6 * abs(wave(t, 1)); person('walker', wx, 8.2, 1.74, mouth=.1, smile=.7, **q)
    bird3(-.29, 1.18, .80, yaw=52, turn=turns(t), head=-6 + 12 * pop(t, .97, .1, .25, .1) + 10 * snap(t, 1.7), lid=.32 + .6 * blink(t, 1.55) + .1 * snap(t, 1.85), tail=3 * wave(t, 1.2), gaze=(1, -.2), puff=1 + .02 * wave(t, .8))
def cam(t): aim((-.12 + .04 * t, .30, 1.95), (-.42 + .03 * t, 4.5, .42), 41, 4.2, 9)
if __name__ == '__main__': W.run(5, draw, cam, box=(-.23, 1.24))
