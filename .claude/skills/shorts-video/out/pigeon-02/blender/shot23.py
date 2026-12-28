"""23: What the (.2) fuck (.59), Denise (.85)!"""
import kit_p5 as K, world as W; from kit_p5 import *
def draw(t):
    w = snap(t, .14, .10); a = ease((t - .50) / .10); o = .55 * w + .45 * a - .5 * ease((t - 1.05) / .25); s = ease((t - .90) / .13) * (1 - .2 * ease((t - 1.3) / .2)); j = .8 * wave(t, 8) * a; fl = 7 * wave(t, 7)
    star(-.240 + .075 * a, 1.80, 0, eye=1.32, lid=.05 + .24 * snap(t, .50), gaze=(1, -.1), head=-6 + 5 * a + j - 7 * pop(t, .18, .08, .1, .12), rot=-3 + 9 * a, flap=-(62 + fl) * o, far=-(88 - fl) * o, puff=1 + .05 * a, key='him23')
    wife(.232 + .040 * a, 1.84, 0, flip=True, eye=1.3 - .14 * s, lid=.05 + .30 * s + .5 * blink(t, 1.16), gaze=(1 - .5 * s, -1 * s), head=-1 - 12 * a + 15 * s, rot=2 - 12 * a + 4 * s, flap=-52 * s, far=-80 * s, key='wife23')
    sack_stand(-.12, 2.45, -.02, key='sack23')
    man('barber', .03, 4.7, 1.90, mid=apron, over=comb_ear, key='bar23', lean=-4, head=-22 + 3 * wave(t, 1.4), gaze=(.4, -1.4), brow=.9, mouth=.12, smile=-1.8, armF=12, elbF=-24, armB=14, elbB=-30, bob=2 + .7 * abs(wave(t, 1.4)), **foot('F', 6, 0, 2), **foot('B', -6, 0, 2))
    for j in range(2):                                                                        # he whistles
        u = (t * .8 + .1 + .5 * j) % 1; F = Fig('nt%d' % j); note(F, Rot(14 * wave(t, 1.2, .5 * j)) @ S(.01 + ease(u / .15) * (1 - ease((u - .8) / .2)))); o = F.build('nt%d' % j, (.34 + .24 * u + .03 * wave(t, 1, .3 * j), 4.6, 1.60 + .20 * u), 1.7); o.data.materials.clear(); o.data.materials.append(mat('note', '#ffd976', .5, 0, 1.6))
def props(): alley(); lamp('bk', (-.8, 2.6, 2.4), (.05, 4.7, 1.6), 34, .4, (1, .86, .66))
def cam(t): k = t / 1.5; aim((.0, .05, .72), (.045 + .02 * ease((t - .5) / .3), 1.82, .575), 80 + 6 * k, 1.76, 9)
if __name__ == '__main__': W.run(23, draw, cam, place='street', props=props)
