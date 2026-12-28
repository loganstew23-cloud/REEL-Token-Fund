"""22: It was Denise (.2-.6)! My WIFE (1.36)!"""
import kit_p5 as K, world as W; from kit_p5 import *
def draw(t):
    on = ease((t - .16) / .05) * (1 - .6 * pop(t, .25, .02, .02, .03)); bpy.data.lights['hit'].energy = 24 * on; bpy.data.lights['akey'].energy = 2 + 8 * on
    c = snap(t, .24, .08); q = pop(t, .24, .06, .08, .25); look = snap(t, 1.38, .08); sh = .7 * wave(t, 9) * ease((t - .35) / .1)      # caught: she jerks up, shivers
    wife(.235 + .012 * c + .03 * look, 1.85, 0, flip=True, curls=1, eye=1 + .34 * c, lid=.5 - .45 * c + .9 * blink(t, .80, .98), gaze=(.9 - .8 * c + .9 * look, .5 - .5 * c), head=26 - 33 * c - 6 * q + sh - 7 * look, rot=10 - 13 * c + 3 * q - 3 * look, turn=1 - .34 * c + .34 * look, flap=-58 * q - 16 * look, far=-80 * q - 14 * look, tail=8 * q)
    sack_stand(-.13, 2.42, -.02, key='sack22')
    if t > 1.16:                                                                              # my WIFE: his head shoots in
        k = ease((t - 1.24) / .12); star(-.70 + .43 * k, 1.74, -.03, eye=1.38, lid=.05, gaze=(1, 0), head=8 - 10 * k + 10 * snap(t, 1.50) + .6 * wave(t, 8), rot=16 - 8 * k, key='him22', puff=1.03)
def props():
    alley(key=(8, (-.9, -.1, 1.9), (0, 2.1, .4))); lamp('hit', (-.45, .30, 1.45), (.12, 1.9, .42), 24, .22, (1, .93, .8))
def cam(t): k = ease(t / 1.0); p = ease((t - 1.18) / .20); aim((.04, .10, .60), (.135 + .02 * k - .085 * p, 1.85, .42 + .055 * k - .03 * p), 84 + 34 * k - 26 * p, 1.72, 5)
if __name__ == '__main__': W.run(22, draw, cam, place='street', props=props)
