"""test: busy park + pigeon talks the first line (video time 0..)"""
import world as W; from world import *
def draw(t):
    b = wave(t, 1.1); turn = -58 + 34 * snap(t, 1.55) - 30 * snap(t, 2.5) + 10 * snap(t, 3.4)
    put('hero', lambda F: pigeon(F, .5, pitch=-3 + 1 * b, head=(turn, 2 - 4 * talk(t)['open'], 3 * b), hx=(0, .6 * b), lid=.36 - .26 * snap(t, 2.5) + .9 * blink(t, .9, 2.52), gaze=(.1, 0), feet=((-2, 7, 0), (6, -7, 0)), **talk(t)), .14, 1.28, 0, -28)
    fluffy(t, -1.55, 8.4, -74, v=1.25, k=.7)
    man_bench(t, 1.62, 6.3, -112); boss_stroller(t, -3.0, 9.4, 0, .55); sniffers(t, .62, 5.2, 185)
    put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'sit'), wag=wave(t, 2), open=.35 + .1 * wave(t, 2.6), head=(20 * wave(t, .3), 0, 0), collar='#2f6fe0', st=.4), -1.62, 5.9, 0, -50)
    put('lady', lambda F: (person(F, 'lady', twist=10 * wave(t, .5), hands=((34, 26, 138 + 8 * wave(t, .5)), None), palm=((0, 0, 1), None), grip=(.5, .4), head=(0, 4, 0), smile=.6, st=.45), ball(F, (36, 26, 146 + 8 * wave(t, .5)))), 1.0, 9.0, 0, 215)
    put('spotty', lambda F: dog(F, 'spotty', dogpose('spotty', 'bow'), wag=wave(t, 3), open=.5, head=(0, -14, 0), st=.45), .12, 8.3, 0, 20)
    put('shiba', lambda F: (dog(F, 'shiba', dogpose('shiba', 'squat'), head=(-30, -6, 0), st=.45)), 2.45, 9.6, 0, 180)
    put('poopman', lambda F: (person(F, 'poopman', lean=16, hands=((26, 20, 92), None), palm=((0, 0, -1), None), head=(0, 14, 0), smile=.7, st=.45), bag(F, (28, 20, 86), 0)), 3.35, 9.8, 0, 185)
def cam(t):
    if W.sys.argv[2] == 'anim': k = t / 4.3; aim((.0, -.42 + .05 * k, .60), (.075 + .02 * k, 1.28, .405 - .01 * k), 74, 1.72, 7)       # close on the beak
    else: aim((.0, -.42, .74), (.06, 4, .60), 47, 1.75, 9)
if __name__ == '__main__': W.run(90, draw, cam)
