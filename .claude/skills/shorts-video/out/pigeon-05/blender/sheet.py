"""lead's look test: 1 box + unc + hero, 2 people, 3 ghost + robber, 4 food, 5 door"""
import world as W; from world import *
def draw(t):
    if t == 1: box(); unc(); put('hero', lambda F: hero(F, open=.5), *bp(-10, -20, 101), -60); mourners(0, 4.6)
    if t == 2:
        for i, w in enumerate(('preacher', 'sister', 'mother', 'deacon', 'cousin', 'niece')): stander(1, w, -1.0 + .8 * (i % 3), 3.0 + 1.0 * (i // 3), -90, z=-.75 * (i < 3) + .1, st=.35)
    if t == 3: put('g', lambda F: (ghost(F, open=.7, t=1), ghost_feet(F, (4, 4, 0), (6, -5, 0))), -.35, 1.9, .55, -65); put('rob', lambda F: robber(F, open=.8, st=.3, hands=(None, (20, -20, 75))), .4, 2.4, 0, -100)
    if t == 4: put('tab', lambda F: (table(F), nine(F, [1, 1, 0, 1, .5, 1, 1, 1, 1]), steam(F, (0, 0, 88), 1)), 0, 2.3, 0, 90)
    if t == 5: put('dw', lambda F: doorwall(F, 60), 0, 4.0, 0, 90); put('p', lambda F: (blanket(F, bump=1),), -.4, 2, -.2, 0)
def cam(t):
    if t == 1: aim((.0, -.3, 1.75), (.15, 2.2, 1.08), 42)
    if t == 2: aim((0, -.4, 1.4), (0, 3, .95), 33)
    if t == 3: aim((0, -.4, 1.35), (0, 2.1, 1.0), 42)
    if t == 4: aim((0, -.1, 1.75), (0, 2.2, .85), 34)
    if t == 5: aim((0, -.8, 1.5), (0, 4, 1.2), 28)
if __name__ == '__main__': W.run(95, draw, cam, place=os.environ.get('PL', 'church'))
