"""25: Kevin! (.1) Kevin, in a headband! (.8-1.5). The smoke tears open and there he is."""
from kit_p6 import *
KX, KY, KZ = 0, 2.3, .47
def props(): model('tree_stump_01', (KX, KY + .1, 0), 0)
def draw(t):
    ca = snap(t, .84, .1); w = wave(t, .55); hold = 1 - ca
    kev(KX - .05, KY, KZ, key='kevin25', red=1, lid=.46 - .38 * ca, flap=-46 - 7 * w * hold, far=212 + 7 * w * hold, turn=-1 + 1.72 * ca, head=-9 + 5 * w * hold + 7 * ca, gaze=(1 - .95 * ca, .1), sw=2 * w * hold, puff=1 + .05 * pop(t, .84, .06, .05, .2))
    for n, (who, x, y, h, fl, o) in enumerate((('moss', -.56, 5.3, 1.8, False, 0), ('sunny', .60, 5.0, 1.7, True, .4))):
        q = wave(t, .7, o); person(who, x, y, h, flip=fl, **{**HIGH, 'gaze': (1, -.4)}, **sit(armF=135 + 18 * q, elbF=-25 + 14 * q, armB=150 - 16 * q, elbB=-20 - 14 * q, head=-8 + 3 * q))
    cloud('halo', KX - .02, 7.2, 1.35, 1.05 + .04 * w, .6, (1, .62, .14), 3, 1, 1.0)
    for j in range(14):
        sd = 1 if j % 2 else -1; e = 1 - math.exp(-9 * (t + .05)); cloud(f'c{j}', KX + sd * (.12 + .06 * (j % 3) + .40 * e), KY + (-.2 if j % 4 < 2 else .3), .42 + .05 * j + .08 * e, .13 + .10 * e, .8 * math.exp(-4 * t), seed=j % 7)
def cam(t): aim((-.05 + .04 * t, -.6 + .05 * t, .44), (0, KY, .75), 164, 2.9, 9)
if __name__ == '__main__': W.run(25, draw, cam, 'woods', props=props)
