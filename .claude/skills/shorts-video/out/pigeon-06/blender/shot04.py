"""04: So this is court (T0 6.5, 1.17 s). Low wide picture of the busy room, the hero lands on the rail in front, looks round"""
from kit_r1 import *
T0 = 6.5; LAND = .30
def cam(t): k = t / 1.17; aim((-.10 + .10 * k, -.02 + .05 * k, 1.02), (.02, 1.6, 1.20), 45 + 3 * k, 1.25, 7)
def draw(t):
    # the long room: judge's end behind us. Rail with the hero, then lawyers, public, walkers
    put('rail', lambda F: (panel_front(F, 0, 260, 0, 78, 3), bx(F, (0, 0, 80), (14, 262, 5), mix(WOOD, '#000000', .2), seed=5), F.tube([(7.5, -131, 81), (7.5, 131, 81)], 1.6, GOLD, 8, lump=0, mat='horn')), 0, 1.25, 0, -90)
    a = ease(t / LAND); fl = 1 - ease((t - LAND) / .14); sq = max(0, 1 - abs(t - LAND - .05) / .09); m = talk(T0 + t)['open']; fw = 60 * math.cos(2 * math.pi * 6.5 * t)
    wg = (28 + fw * (t < LAND), 28 + fw * (t < LAND)) if t < LAND + .16 else None
    if wg and t > LAND: wg = (28 - 70 * (1 - fl), 28 - 70 * (1 - fl))
    turn = 40 * snap(t, .48) - 78 * snap(t, .72) + 30 * snap(t, 1.0)
    hero_ = lambda F: crumbs(F, hero(F, .54, st=.045, open=m, z=-5 * sq, wings=wg, head=(turn, 5 - 5 * snap(t, .66), 8 * snap(t, .72)), pitch=-14 * (1 - a), hx=(3 * snap(t, .66), 3 * snap(t, .66)), lid=.36 - .1 * a, feet=((-2, 7, 0), (6, -7, 0)) if t > LAND - .03 else ((-14, 7, -3), (-10, -7, -4)))['body'])
    put('hero', hero_, -.02 - .30 * (1 - a), 1.24 + .15 * (1 - a), .825 + .45 * (1 - a) ** 1.3, -72)
    # the busy room
    put('dk', lambda F: desk(F, 130, 55), .10, 2.9, 0, -90)
    stander(t, 'blue', -.42, 3.35, -20, st=.4, hands=((36, 6, 120 + 12 * wave(t, 2.4)), (34, -16, 100)), grip=(.9, .4), p=.2, head=(0, 6 * wave(t, 2), 0))
    stander(t, 'orange', .42, 3.4, 200, st=.4, hands=((34, 14, 104), (36, -6, 124 + 12 * wave(t, 2.4, .5))), grip=(.4, .9), p=.7, head=(0, 6 * wave(t, 2, .5), 0))
    row(4.7, 420); sitter(t, 'tony', -.95, 4.65, -90, cry=1, st=.45); sitter(t, 'teen', .98, 4.65, -90, st=.45, hands=((32, 9, 78), (32, -9, 78 + 3 * wave(t, 5))), head=(0, 16, 0)); sitter(t, 'gran', 1.5, 4.65, -90, st=.45, p=.6); sitter(t, 'oldman', -.1, 4.65, -90, st=.45, lid=.98, head=(6, 22 + 4 * wave(t, .6), 14))
    stroll(t, 'bailiff', -1.5, 3.9, 0, v=.8, st=.42); stroll(t, 'lady', 1.7, 5.7, 180, v=.9, st=.5, p=.4); stroll(t, 'jogger', -.6, 6.2, 60, v=.7, st=.5, p=.2)
if __name__ == '__main__': import world as W; W.run(4, draw, cam, place='hall')
